# Review packet #3872
head: d2f8c28c37f127c4a70d812945ddbefa4ef18364
base: aa8f3a2fe3a8ed079d76092d01637b71b170fd73

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=142583542104 success
arch-score / arch-score id=142583060930 success
arm id=142582393753 skipped
budget-raise-gate / budget-raise-gate id=142583060776 failure
cancel-superseded id=142582387915 success
codeql / Analyze (actions) id=142583060377 success
codeql / Analyze (javascript-typescript) id=142583060352 success
codeql / Analyze (python) id=142583060408 success
governance / env-matrix id=142583060793 success
governance / instrument-self-tests id=142583060467 success
governance / policy-docs id=142583060480 success
governance / record id=142583062818 skipped
governance / wave-script id=142583060471 success
hassfest / hassfest id=142583060542 success
kernel-points id=142583062933 skipped
pr-contract / pr-contract id=142615008317 in_progress
prelude id=142582387024 success
tests / arch-instrument id=142583910525 success
tests / briefs id=142583060741 success
tests / browser id=142583910552 success
tests / ci-ratchet id=142615010135 skipped
tests / claims-autofix id=142594982024 skipped
tests / closure-scope id=142583060795 success
tests / closures id=142583910527 success
tests / closures-autofix id=142615010072 skipped
tests / coverage id=142583910537 success
tests / coverage-ratchet id=142606017961 success
tests / fast (3.14, 1/4) id=142583910744 success
tests / fast (3.14, 2/4) id=142583910840 success
tests / fast (3.14, 3/4) id=142583910762 success
tests / fast (3.14, 4/4) id=142583910753 success
tests / graders-head-copy id=142606017969 success
tests / lane-proofs id=142606017839 success
tests / mutation id=142583060710 success
tests / mutation-autofix id=142611995247 skipped
tests / mutation-pins id=142611993592 skipped
tests / nightly-ha (2025.2.0) id=142583910580 success
tests / nightly-ha (stable) id=142583910653 success
tests / nightly-status id=142583060684 success
tests / replay id=142583910610 success
tests / typing id=142583910550 success
validate / validate-hacs id=142583060354 success

## Refusals
none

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


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/README.md b/README.md
index fe6d779d46..a9e98cd307 100644
--- a/README.md
+++ b/README.md
@@ -1092,6 +1092,7 @@ Each clears itself once the cause is gone.
 - **Valve target above comfort** — the mixing-valve target is read as the room temperature the circuit holds, not a water temperature, and it is above the top of your comfort band. Nothing is changed (it can be deliberate, for example slab charging); if it is a flow temperature, set the room temperature or 0 on **Mixing valve**.
 - **The heat pump's hot water set-point is below the configured temperature** — the pump's own set-point stops it reaching the disinfection or minimum temperature. The notice's fix writes the needed value to the pump's entity.
 - **The space-heating set-point entity is not reporting** — the set-point entity is missing or unreadable. Check it, or clear the slot.
+- **The heat pump reports a fault; the plan is suspended** — the pump's fault alarm has been on for 10 minutes, so the optimizer stops changing its mode and set-points and does not switch it off until the alarm clears; the notice then clears itself. Read the code on the pump's own display or app.
 - **The heat pump's mode reads cooling while the plan asks for heat** — the pump is in Cooling or Cooling + DHW, which a power cut, a reconnect or a fault reset can leave it in, and the plan or a boost asks for heat. The optimizer leaves a cooling pump alone, its power switch included, and never changes the mode back. Set a heating mode on the pump; the notice clears when the mode leaves cooling.
 - **The heat pump does not hold a setting the optimizer wrote** — the pump reads back something else after two writes. To change the pump by hand, turn **Optimizer Active** off first.
 - **Stored learning could not be read** — stored data from another version could not be read, so that part of what was learned starts again from defaults. The integration keeps running.
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index b42f032f11..91c335b57a 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -423,6 +423,8 @@ from .const import (
     DEFAULT_FREQ_CONTROL_MODE,
     CONF_PUMP_DUTY_MODE,
     DEFAULT_PUMP_DUTY_MODE,
+    CONF_FAULT_HOLD,
+    DEFAULT_FAULT_HOLD,
     PUMP_DUTY_MODES,
     CONF_MODE_LEG_HEAT_MIN_MINUTES,
     CONF_MODE_LEG_DHW_MIN_MINUTES,
@@ -1159,47 +1161,7 @@ def _select(options: list[str], translation_key: str) -> selector.SelectSelector
     )
 
 
-def _meter_source_selector() -> selector.SelectSelector:
-    """Meter, vendor estimate, or read from the entity's id (R10-HOTFIX-COP-UNMEASURED)."""
-    return selector.SelectSelector(
-        selector.SelectSelectorConfig(
-            options=[METER_SOURCE_AUTO, METER_SOURCE_METER, METER_SOURCE_ESTIMATE],
-            translation_key="meter_source",
-            mode=selector.SelectSelectorMode.DROPDOWN,
-        )
-    )
-
-
-def _freq_mode_selector() -> selector.SelectSelector:
-    """Observe or control (T7 #61).
-
-    An explicit two-option select rather than a boolean, because the
-    words matter: "control" is the moment actuation begins, and the user
-    should read that word, not flip an anonymous toggle.
-    """
-    return selector.SelectSelector(
-        selector.SelectSelectorConfig(
-            options=[FREQ_MODE_OBSERVE, FREQ_MODE_CONTROL],
-            translation_key="freq_control_mode",
-            mode=selector.SelectSelectorMode.DROPDOWN,
-        )
-    )
-
-
-def _solar_source_selector() -> selector.SelectSelector:
-    """Where irradiance comes from.
-
-    Kept as an explicit choice rather than "use Open-Meteo when no sensor
-    exists": silently calling an external API on a user's behalf is not a
-    decision an integration should make for them.
-    """
-    return selector.SelectSelector(
-        selector.SelectSelectorConfig(
-            options=list(SOLAR_SOURCES),
-            translation_key="solar_forecast_source",
-            mode=selector.SelectSelectorMode.DROPDOWN,
-        )
-    )
+_METER_SOURCES = [METER_SOURCE_AUTO, METER_SOURCE_METER, METER_SOURCE_ESTIMATE]
 
 
 def _solar_location_selector() -> selector.LocationSelector:
@@ -1720,12 +1682,14 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("entities", CONF_SPACE_SETPOINT_HIGH_LIMIT_C, _STORED, _WATER_LIMIT_C, when=_water_space_setpoint, group="indoor"),
     # -- entities_metering
     _F("entities_metering", CONF_SOLAR_RADIATION_ENTITY, _STORED, _entity_of('sensor'), group="solar"),
-    _F("entities_metering", CONF_SOLAR_FORECAST_SOURCE, DEFAULT_SOLAR_FORECAST_SOURCE, _solar_source_selector(), group="solar"),
+    # An explicit source, never "Open-Meteo when no sensor": an external call is the user's decision.
+    _F("entities_metering", CONF_SOLAR_FORECAST_SOURCE, DEFAULT_SOLAR_FORECAST_SOURCE, _select(list(SOLAR_SOURCES), "solar_forecast_source"), group="solar"),
     _F("entities_metering", CONF_SOLAR_LOCATION, _Computed(lambda cur, hass: _default_location(hass, cur)), _solar_location_selector(), group="solar"),
     _F("entities_metering", CONF_POWER_ENTITY, _STORED, _entity_of('sensor', 'power'), group="meters"),
-    _F("entities_metering", CONF_POWER_SOURCE, DEFAULT_METER_SOURCE, _meter_source_selector(), group="meters"),
+    # Meter, vendor estimate, or read from the entity's id (R10-HOTFIX-COP-UNMEASURED).
+    _F("entities_metering", CONF_POWER_SOURCE, DEFAULT_METER_SOURCE, _select(_METER_SOURCES, "meter_source"), group="meters"),
     _F("entities_metering", CONF_THERMAL_POWER_ENTITY, _STORED, _entity_of('sensor', 'power'), group="meters"),
-    _F("entities_metering", CONF_THERMAL_POWER_SOURCE, DEFAULT_METER_SOURCE, _meter_source_selector(), group="meters"),
+    _F("entities_metering", CONF_THERMAL_POWER_SOURCE, DEFAULT_METER_SOURCE, _select(_METER_SOURCES, "meter_source"), group="meters"),
     _F("entities_metering", CONF_ENERGY_ENTITY, _STORED, _entity_of('sensor', 'energy'), group="meters"),
     _F("entities_metering", CONF_HEAT_ENERGY_ENTITY, _STORED, _entity_of('sensor', 'energy'), group="meters"),
     _F("entities_metering", CONF_HEAT_METER_SEES_DHW, DEFAULT_HEAT_METER_SEES_DHW, selector.BooleanSelector(), group="meters"),
@@ -1733,7 +1697,8 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("entities_metering", CONF_COMPRESSOR_FREQ_ENTITY, _STORED, _entity_of('number'), group="compressor"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_SENSOR, _STORED, _entity_of('sensor', 'frequency'), group="compressor"),
     _F("entities_metering", CONF_FLOW_METER_ENTITY, _STORED, _entity_of('sensor'), group="compressor"),
-    _F("entities_metering", CONF_FREQ_CONTROL_MODE, DEFAULT_FREQ_CONTROL_MODE, _freq_mode_selector(), group="compressor"),
+    # Two words, not a toggle: "control" is the moment actuation begins (T7 #61).
+    _F("entities_metering", CONF_FREQ_CONTROL_MODE, DEFAULT_FREQ_CONTROL_MODE, _select([FREQ_MODE_OBSERVE, FREQ_MODE_CONTROL], "freq_control_mode"), group="compressor"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_MIN_HZ, DEFAULT_COMPRESSOR_FREQ_MIN_HZ, _number(1, 250, 1, 'Hz'), group="compressor"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_MAX_HZ, DEFAULT_COMPRESSOR_FREQ_MAX_HZ, _number(1, 250, 1, 'Hz'), group="compressor"),
     # -- entities_pump
@@ -1752,6 +1717,7 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     # The fault's own code text, 1 to FAULT_TEXT_ENTITIES_MAX entities, read only
     # by ``fault_log``; options-only like the flags below.
     _F("entities_pump", CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES, _STORED, _entity_of(['sensor', 'text', 'input_text'], multiple=True)),
+    _F("entities_pump", CONF_FAULT_HOLD, DEFAULT_FAULT_HOLD, selector.BooleanSelector()),
     # The pump's own electric heat and its night mode. Options-only, with no
     # row in ``topology._SLOTS`` -- the precedent is the compressor-frequency
     # pair above, which is options-only for the same reason: they are not
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 8b7b65233f..4fb93d5e0c 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1091,6 +1091,10 @@ DEFAULT_DHW_DISINFECTION_MODE: Final = "observe"
 CONF_PUMP_DUTY_MODE: Final = "pump_duty_mode"
 DEFAULT_PUMP_DUTY_MODE: Final = "off"
 PUMP_DUTY_MODES: Final = ("off", "observe", "control")
+#: Suspend actuation while the fault alarm (``CONF_HEAT_PUMP_FAULT_ENTITY``)
+#: holds (fault_hold.py); on by default, off keeps the old behaviour.
+CONF_FAULT_HOLD: Final = "fault_hold"
+DEFAULT_FAULT_HOLD: Final = True
 #: The shortest heating leg between two hot-water legs and the shortest
 #: hot-water leg the arbiter serves and the planner prices, minutes, 0 off
 #: (duty_legs.LegRule; tvofi, 2026-11-22: "as settings, default 10 min").
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 2cc7a97468..06e9cf2017 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -274,7 +274,7 @@ from .accuracy import (
 )
 from .comfort_learning import ComfortLearner, OverrideEvent
 from .defrost import DefrostDerate, DefrostWindow, in_frost_band
-from . import duty_switch, early_cutoff, frost_hold, pump_arbiter, pump_signals, supply_hold
+from . import duty_switch, early_cutoff, fault_hold, frost_hold, pump_arbiter, pump_signals, supply_hold
 from . import issues, setpoint_check
 from . import quiet_windows
 from . import room_record, rooms, slab_seed
@@ -7459,21 +7459,20 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             np.clip(displace_value, self._ecl110_displace_min, self._ecl110_displace_max)
         )
         displace_int = int(round(displace))
-        last_on = self._ecl110_last_payload.get("command", {}).get("heat_pump_on")
-        if boundary and float(displace_int) == self._ecl110_current_displace and last_on == bool(heat_pump_on):
+        if boundary and heat_curve.already_sent(self._ecl110_last_payload, self._ecl110_current_displace, displace_int, heat_pump_on):
             return
 
         legacy_payload = heat_curve.ecl110_legacy_payload(
             reason, heat_pump_on, displace_int, self._current_action
         )
 
-        self._ecl110_last_payload = legacy_payload
         self._ecl110_current_displace = float(displace_int)
 
-        await heat_curve.publish(
+        if await heat_curve.publish(
             self.hass, self.entry, getattr(self, "_ctx", self)._config, displace_int, legacy_payload,
-            mode_off=self._mode == MODE_OFF,
-        )
+            mode_off=self._mode == MODE_OFF, released=self._entry_released,
+        ):
+            self._ecl110_last_payload = legacy_payload  # a payload the fault hold kept back stays owed
 
     async def async_publish_current_action(self, reason: str = "optimizer", *, boundary: bool = False) -> None:
         """Publish the current action's MQTT command: the cycle's supply, the displace less
@@ -7581,11 +7580,11 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         await _best_effort_cycle_step(
             lambda: pump_arbiter.apply(self), "Pump arbiter apply skipped: %s"
         )
-        await _best_effort_cycle_step(lambda: early_cutoff.arm(early_cutoff.state_for(self), self.arbiter_inputs, boost.held_for(self), self.entry.async_on_unload, frost_off=lambda: frost_hold.take_off(pump_arbiter.state_for(self), self.arbiter_inputs())), "Early cut-off arm skipped: %s")
-        # Off and a stale plan write nothing but the restore of what is still
-        # armed: the retry of one that failed, and the hand-back on staleness.
+        await _best_effort_cycle_step(lambda: early_cutoff.arm(early_cutoff.state_for(self), self.arbiter_inputs, boost.held_for(self), self.entry.async_on_unload, entry=self.entry, frost_off=lambda: frost_hold.take_off(pump_arbiter.state_for(self), self.arbiter_inputs())), "Early cut-off arm skipped: %s")
+        # Off and a stale plan write only the restore of what is still armed: a failed
+        # one's retry, and the hand-back on staleness, which a latched fault holds.
         stale = _plan_let_go(self)
-        await off_restore.async_cycle(self.hass, self.entry, _ctx_of(self)._config, self._mode == MODE_OFF, stale)
+        await off_restore.async_cycle(self.hass, self.entry, _ctx_of(self)._config, self._mode == MODE_OFF, stale and not fault_hold.held(self.entry))
         if not self._current_action or self._mode == MODE_OFF:
             return
         if stale:
@@ -7611,8 +7610,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     async def _write_supply(self, on: bool) -> None:
         """The cycle's and the step tick's one supply gate: cut-off, mode, minimums, frost hold."""
         held = pump_arbiter.state_for(self)
-        value = frost_hold.gate(held, self.arbiter_inputs, supply_hold.hold_supply(held, self.arbiter_inputs, boost.held_for(self), supply_hold.supply_write(
-            held, self.arbiter_inputs(), early_cutoff.allow_on(early_cutoff.state_for(self), on), self._pump_signals)))
+        value = fault_hold.gate(self.entry, held, self.arbiter_inputs(), frost_hold.gate(held, self.arbiter_inputs, supply_hold.hold_supply(held, self.arbiter_inputs, boost.held_for(self), supply_hold.supply_write(
+            held, self.arbiter_inputs(), early_cutoff.allow_on(early_cutoff.state_for(self), on), self._pump_signals))))
         switch_entity = getattr(self, "_ctx", self)._config.heat_pump_switch_entity
         if switch_entity and value is not None:
             await pump_arbiter.write_supply(self, switch_entity, value)
@@ -10599,7 +10598,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         """
         entity_id = getattr(self, "_ctx", self)._config.compressor_freq_entity
         if not entity_id or self._freq_mode() != FREQ_MODE_CONTROL or self._mode == MODE_OFF or _plan_let_go(self) \
-                or not delivers_to(self.hass.states.get(entity_id)):  # a skipped write is never recorded (D16-s1-05)
+                or fault_hold.held(self.entry) or not delivers_to(self.hass.states.get(entity_id)):  # a skipped write is never recorded (D16-s1-05)
             return False
         _reported, hz_min, hz_max, _source = self._freq_entity_reading()
         target = self._freq_map.recommend(
diff --git a/custom_components/heatpump_optimizer/diagnostics.py b/custom_components/heatpump_optimizer/diagnostics.py
index efa9a95427..045897b0a1 100644
--- a/custom_components/heatpump_optimizer/diagnostics.py
+++ b/custom_components/heatpump_optimizer/diagnostics.py
@@ -78,7 +78,7 @@ from homeassistant.core import HomeAssistant
 from homeassistant.util import dt as dt_util
 
 from . import heat_curve
-from . import accuracy, boost, debugger, draw_range, early_cutoff, fault_log, flow_anchor, frost_hold
+from . import accuracy, boost, debugger, draw_range, early_cutoff, fault_hold, fault_log, flow_anchor, frost_hold
 from . import pump_arbiter, replay_doc, room_record
 from .const import CONF_COP_SCALE, CONF_TIBBER_TOKEN, DOMAIN, LOCATION_KEYS, PRIVATE_ENTITY_ID
 from .drift import stored_age_seconds
@@ -381,6 +381,7 @@ def _never_breaks(view: Callable[[Any], Any], coord: Any) -> Any:
 _VIEWS: tuple[tuple[str, Callable[[Any], Any]], ...] = (
     ("pump_duty", pump_arbiter.diagnostics_view),
     ("early_cutoff", lambda c: early_cutoff.diagnostics_view(early_cutoff.state_for(c))),
+    ("fault_hold", lambda c: fault_hold.diagnostics_view(c.entry)),
     ("frost_hold", lambda c: frost_hold.diagnostics_view(pump_arbiter.state_for(c), c.arbiter_inputs())),
     ("swap_passes", lambda c: flow_anchor.diagnostics_view(pump_arbiter.state_for(c).swaps)),
     ("draw_range", lambda c: draw_range.diagnostics_view(
diff --git a/custom_components/heatpump_optimizer/duty_ledger.py b/custom_components/heatpump_optimizer/duty_ledger.py
index 91295f2e0e..514dfbcafc 100644
--- a/custom_components/heatpump_optimizer/duty_ledger.py
+++ b/custom_components/heatpump_optimizer/duty_ledger.py
@@ -1,21 +1,72 @@
 """The pump arbiter's step verdicts: what the pump did over one step, against the plan.
 
-``pump_arbiter`` folds each pass into the step's ledger row (``_observe``);
-the row is closed here. A rise of :data:`TANK_RISE_C` over the step is hot
-water. Each step is ``delivered``, ``space-instead``, ``dhw-instead``,
-``idle-instead``, ``not-startable`` (a hot-water step left idle on a tank at
-or above the pump's own start temperature, the step's target less
-``dhw_hysteresis_entity``), ``unknown`` (no power meter and no tank rise) or
-``baseline``. A step kept on by ``frost_hold`` is ``frost-hold``. A concurrent
-Heating + DHW run reads as hot water; a big draw can hide a tank rise. Pure:
-a row in, a verdict out.
+``pump_arbiter`` folds each pass into the step's ledger row (:func:`observe`);
+the row is closed here. Kept in observe and in control, from what the
+integration already reads -- the measured electrical draw (running or not),
+the mode select (DHW only) and the tank temperature (a rise of
+:data:`TANK_RISE_C` over the step is hot water). Each step gets one verdict:
+
+* ``delivered``, ``space-instead``, ``dhw-instead`` or ``idle-instead``;
+* ``not-startable``: a hot-water step left idle on a tank at or above the
+  pump's own start temperature, the step's target less ``dhw_hysteresis_entity``;
+* ``device-fault``: a pass inside the step found the pump's fault alarm
+  holding actuation (``fault_hold``);
+* ``frost-hold``: a pass inside the step kept the pump on against the plan
+  (``frost_hold``), unless the step is also ``device-fault``;
+* ``unknown`` (no power meter and no tank rise) or ``baseline``.
+
+A concurrent Heating + DHW run reads as
+hot water; a big draw can hide a tank rise. A row is closed when its step
+ends, so the step in which a long fault began keeps its own verdict.
+
+A leaf over ``plan_step``: ``pump_arbiter`` computes what each pass read (the
+run threshold, the DHW mode, the start temperature) and passes it in, and owns
+the record (``ArbiterState``) the rows live on.
 """
 from __future__ import annotations
 
+from datetime import datetime, timedelta
 from typing import Any
 
-#: The tank rise over a step that reads as hot water, K.
+from .plan_step import plan_step_start
+
+#: A tank rise over one step that reads as hot water, K.
 TANK_RISE_C = 0.5
+#: How long into a step the meter still reads the last step (#2492 carry 8).
+#: The supply tick writes the switch in the step's first tick, and the
+#: arbiter's tick in that same minute reads the draw from before the write.
+RUN_SETTLE = timedelta(minutes=1)
+
+
+def observe(held: Any, inp: Any, duty: str | None, now: datetime, *, ran: bool | None,
+            dhw_mode: bool, start_below: Any, faulted: bool, frost: bool = False) -> None:
+    """Fold this pass into the current step's row; close the last one.
+
+    ``planned`` is re-frozen whenever a new plan is adopted inside the step.
+    The cycle's re-solve can move a slot onto the current step, and the
+    switch is written from that plan, so the step is scored against the
+    plan that actuated it, not the one in force at its first tick. ``ran`` is
+    ``None`` with no meter reading, or one inside :data:`RUN_SETTLE` of the
+    step's start, which folds into neither ``measured`` nor ``ran``.
+    """
+    held.last_duty = duty
+    start = plan_step_start(now)
+    tank = getattr(inp.state, "dhw_temperature", None)
+    row = held.step
+    if row is None or row["start"] != start:
+        if row is not None:
+            held.log.append(step_verdict(row, tank))
+        held.step = row = {"start": start, "planned": duty, "plan": inp.plan, "tank": tank,
+                           "measured": False, "ran": False, "dhw_mode": False, "faulted": False, "frost": False}
+        row["start_below"] = start_below
+    elif row["plan"] is not inp.plan:
+        row["planned"], row["plan"] = duty, inp.plan
+    if ran is not None and now - start >= RUN_SETTLE:
+        row["measured"] = True
+        row["ran"] = row["ran"] or ran
+    row["dhw_mode"] = row["dhw_mode"] or dhw_mode
+    row["faulted"] = row["faulted"] or faulted
+    row["frost"] = row.get("frost", False) or frost
 
 
 def _not_startable(row: dict[str, Any]) -> bool:
@@ -44,15 +95,17 @@ def step_verdict(row: dict[str, Any], tank: Any) -> dict[str, Any]:
     else:
         actual = "dhw" if rose else None
     planned = row["planned"]
-    if row.get("frost"):
-        verdict = "frost-hold"  # held on against the plan's idle step (frost_hold)
+    if row.get("faulted"):
+        result = "device-fault"
+    elif row.get("frost"):
+        result = "frost-hold"  # held on against the plan's idle step (frost_hold)
     elif planned is None:
-        verdict = "baseline"
+        result = "baseline"
     elif actual is None:
-        verdict = "unknown"
+        result = "unknown"
     elif actual == planned or (planned == "both" and actual != "idle"):
-        verdict = "delivered"
+        result = "delivered"
     else:
-        verdict = _missed(row, planned, actual)
+        result = _missed(row, planned, actual)
     return {"start": row["start"].isoformat(), "planned": planned,
-            "actual": actual, "verdict": verdict}
+            "actual": actual, "verdict": result}
diff --git a/custom_components/heatpump_optimizer/early_cutoff.py b/custom_components/heatpump_optimizer/early_cutoff.py
index 690a75bc53..5b996bd7f2 100644
--- a/custom_components/heatpump_optimizer/early_cutoff.py
+++ b/custom_components/heatpump_optimizer/early_cutoff.py
@@ -76,6 +76,7 @@ from homeassistant.core import callback
 from homeassistant.helpers.event import async_track_state_change_event
 from homeassistant.util import dt as dt_util
 
+from . import fault_hold
 from .boost import CHANNEL_DHW, CHANNEL_SPACE, BoostState
 from .const import MODE_AUTO, MODE_ECONOMY, ROOM_AIR_RANGE_C
 from .entry_config import EntryConfig
@@ -133,6 +134,8 @@ class CutoffInputs:
 
     inputs: Callable[[], ArbiterInputs]
     boosts: BoostState
+    #: The config entry, which keys the fault latch (:mod:`fault_hold`).
+    entry: Any
     #: Whether a frost hold keeps the pump on instead (``frost_hold.take_off``).
     frost_off: Callable[[], bool] = lambda: False
 
@@ -155,6 +158,7 @@ async def arm(
     on_unload: Callable[[Callable[[], None]], Any],
     now: datetime | None = None,
     *,
+    entry: Any,
     frost_off: Callable[[], bool] = lambda: False,
 ) -> None:
     """Start a plan cycle: the cycle's own write resumes the pump.
@@ -168,7 +172,7 @@ async def arm(
         # Once per record, listener or not: the wiring below reaches the
         # coordinator and has to be dropped with the entry.
         on_unload(lambda: detach(held))
-    held.wiring = CutoffInputs(inputs, boosts, frost_off)
+    held.wiring = CutoffInputs(inputs, boosts, entry, frost_off)
     inp = inputs()
     cfg = EntryConfig.from_mapping(inp.config)
     # In UTC: local wall-clock arithmetic is an hour off across a DST change.
@@ -314,6 +318,9 @@ def on_room_event(held: CutoffState, wiring: CutoffInputs, event: Any) -> None:
         return
     if _exempt(inp, wiring.boosts, now) is not None:
         return
+    if fault_hold.consult(wiring.entry, inp, now):  # a faulted pump is not switched off
+        held.last_held = "fault"
+        return
     limit = threshold(inp, now)
     if room <= limit:
         return
diff --git a/custom_components/heatpump_optimizer/entry_config.py b/custom_components/heatpump_optimizer/entry_config.py
index 10d327286c..c857a1d314 100644
--- a/custom_components/heatpump_optimizer/entry_config.py
+++ b/custom_components/heatpump_optimizer/entry_config.py
@@ -179,6 +179,7 @@ class EntryConfig(Mapping[str, Any]):
     dhw_quantile_targets_enabled: bool = _key(const.DEFAULT_DHW_QUANTILE_TARGETS_ENABLED, _flag)
     ecl110_mqtt_retain: bool = _key(const.DEFAULT_ECL110_RETAIN, _flag)
     external_heat_detection_enabled: bool = _key(const.DEFAULT_EXTERNAL_HEAT_ENABLED, _flag)
+    fault_hold: bool = _key(const.DEFAULT_FAULT_HOLD, _flag)
     frost_hold: bool = _key(const.DEFAULT_FROST_HOLD, _flag)
     fuse_guard_enabled: bool = _key(const.DEFAULT_FUSE_GUARD_ENABLED, _flag)
     immersion_feedback_enabled: bool = _key(const.DEFAULT_IMMERSION_FEEDBACK_ENABLED, _flag)
diff --git a/custom_components/heatpump_optimizer/fault_hold.py b/custom_components/heatpump_optimizer/fault_hold.py
new file mode 100644
index 0000000000..0d1c3cd6d9
--- /dev/null
+++ b/custom_components/heatpump_optimizer/fault_hold.py
@@ -0,0 +1,167 @@
+"""Suspend actuation while the pump reports a latched fault (R11-OWNER-FAULT-HOLD).
+
+A pump whose fault alarm stays on is not taking commands as the plan means
+them, and writing modes, set-points, an OFF, a frequency or a heat-curve
+offset into it only adds traffic a person then has to undo. A fault alarm that
+clears in well under a minute is the pump's own self-clearing kind, so the
+hold starts only once the alarm has been on for :data:`FAULT_HOLD_AFTER`.
+
+**Reading.** The fault slot (``CONF_HEAT_PUMP_FAULT_ENTITY``) is read with no
+age limit (``inputs.UNBOUNDED``): a fault a push-only source reported once and
+never again still reads on. Unavailable, unknown, not a flag and no slot are
+unusable: an unusable reading never starts a hold and never ends one. The
+60-minute horizon keeps governing the learner freeze in ``pump_signals``.
+
+**Latch**, in memory per config entry: ``since`` is the alarm state's
+``last_changed`` (bounded to now) at the first legible on, kept through a code
+change and through unusable readings; only a legible off resets it. Optimizer
+Off clears it, so the first consult after On re-seeds it from the entity's
+``last_changed`` and an old fault holds again at once; a reload does the same.
+
+**The one writer of the latch and of the ``pump_fault_hold`` repair**; every
+writer that suspends itself consults :func:`holding` or :func:`gate`. The
+repair is one domain-wide id, as ``pump_write_ignored`` is: it is cleared only
+when no entry holds. The solver keeps planning; only actuation stops.
+"""
+from __future__ import annotations
+
+import logging
+from dataclasses import dataclass
+from datetime import datetime, timedelta
+from typing import Any
+from weakref import WeakKeyDictionary, WeakSet
+
+from homeassistant.util import dt as dt_util
+
+from . import issues
+from .const import CONF_HEAT_PUMP_FAULT_ENTITY, MODE_OFF
+from .entry_config import EntryConfig
+from .inputs import UNBOUNDED, InputReader
+
+_LOGGER = logging.getLogger(__name__)
+
+#: How long the alarm reads on before actuation stops: past the owner's
+#: longest self-clearing fault (a few minutes), well short of a latched one.
+FAULT_HOLD_AFTER = timedelta(minutes=10)
+
+ISSUE = "pump_fault_hold"
+
+
+@dataclass
+class FaultLatch:
+    """One entry's latch: since when the alarm reads on, and whether it holds."""
+
+    since: datetime | None = None
+    holding: bool = False
+    entity: str | None = None
+    hass: Any = None
+
+
+_STATES: WeakKeyDictionary[Any, FaultLatch] = WeakKeyDictionary()
+#: Entries whose unload dropped a holding latch: the unload's restore runs
+#: again after :func:`release`, and its baseline row is still owed.
+_RELEASED_HOLDING: WeakSet[Any] = WeakSet()
+
+
+def _latch(entry: Any) -> FaultLatch:
+    return _STATES.setdefault(entry, FaultLatch())
+
+
+def holding(entry: Any, hass: Any, config: Any, *, off: bool, released: bool = False,
+            now: datetime | None = None) -> bool:
+    """Read the alarm, move the latch, raise or clear the repair on an edge.
+
+    ``off`` (the optimizer is Off) and the ``fault_hold`` option off clear the
+    latch and answer False; ``released`` (the entry is unloaded) answers False
+    and raises nothing.
+    """
+    latch = _latch(entry)
+    if released:
+        return False
+    _RELEASED_HOLDING.discard(entry)  # set up again: the latch reads afresh
+    cfg = EntryConfig.from_mapping(config)
+    if off or not cfg.fault_hold or not cfg.heat_pump_fault_entity:
+        latch.since = None
+        return _move(latch, hass, False)
+    now = dt_util.as_utc(now or dt_util.now())
+    reading = InputReader(hass, dict(config)).read_bool(CONF_HEAT_PUMP_FAULT_ENTITY, max_age_minutes=UNBOUNDED)
+    if reading.flag is False and reading.ok:
+        latch.since = None
+    elif reading.flag and reading.ok and latch.since is None:
+        changed = getattr(hass.states.get(reading.entity_id), "last_changed", None)
+        latch.since = min(dt_util.as_utc(changed), now) if changed is not None else now
+    latch.entity, latch.hass = reading.entity_id, hass
+    return _move(latch, hass, latch.since is not None and now - latch.since >= FAULT_HOLD_AFTER)
+
+
+def _move(latch: FaultLatch, hass: Any, on: bool) -> bool:
+    """Set the hold; raise the repair on its rising edge, clear it on its falling one."""
+    if on and not latch.holding:
+        since = latch.since.isoformat() if latch.since is not None else ""
+        _LOGGER.warning("%s has reported a fault since %s: the optimizer stops actuating the pump "
+                        "until it clears", latch.entity, since)
+        issues.set_issue(hass, ISSUE, True, placeholders={"entity": str(latch.entity), "since": since})
+    elif latch.holding and not on:
+        latch.holding = False
+        _clear(hass)
+    latch.holding = on
+    return on
+
+
+def _clear(hass: Any) -> None:
+    """Clear the domain-wide repair once no entry holds."""
+    if not any(other.holding and other.hass is hass for other in list(_STATES.values())):
+        issues.clear_issue(hass, ISSUE)
+
+
+def consult(entry: Any, inp: Any, now: datetime | None = None) -> bool:
+    """:func:`holding` for one pass's ``ArbiterInputs``."""
+    return holding(entry, inp.hass, inp.config, off=inp.mode == MODE_OFF, released=inp.entry_released, now=now)
+
+
+def held(entry: Any) -> bool:
+    """The latch as last moved, with no read."""
+    latch = _STATES.get(entry)
+    return latch is not None and latch.holding
+
+
+def gate(entry: Any, held_state: Any, inp: Any, value: bool | None) -> bool | None:
+    """``value``, with an OFF turned into "leave" while the fault holds.
+
+    An ON passes, a frost hold's included (``frost_hold.gate`` runs inside
+    this one). A left OFF marks ``held_state.supply_held`` (the arbiter's
+    record), so the step tick retries it each minute and it lands after the
+    clear; the cooling gate's message (``supply_hold.supply_write``) is
+    never printed for it, since that gate passed the OFF.
+    """
+    if value is not False or not consult(entry, inp):
+        return value
+    held_state.supply_held = True
+    _LOGGER.debug("Not switching the pump off: its fault alarm holds actuation")
+    return None
+
+
+def release(hass: Any, entry: Any) -> bool:
+    """Unload: whether the entry was holding; drop its latch and, if last, the repair.
+
+    A holding latch is remembered (:func:`unload_holds`) until the entry's
+    next consult, so the unload's second restore leaves the row owed too.
+    """
+    latch = _STATES.pop(entry, None)
+    was = latch is not None and latch.holding
+    if was:
+        _RELEASED_HOLDING.add(entry)
+        _clear(hass)
+    return was
+
+
+def unload_holds(entry: Any) -> bool:
+    """Whether an unload's restore leaves the baseline row owed: the latch holds, or held at release."""
+    return held(entry) or entry in _RELEASED_HOLDING
+
+
+def diagnostics_view(entry: Any) -> dict[str, Any]:
+    """The latch, for the diagnostics."""
+    latch = _STATES.get(entry) or FaultLatch()
+    return {"holding": latch.holding, "since": latch.since.isoformat() if latch.since else None,
+            "hold_after_minutes": FAULT_HOLD_AFTER.total_seconds() / 60.0}
diff --git a/custom_components/heatpump_optimizer/frost_hold.py b/custom_components/heatpump_optimizer/frost_hold.py
index cd234cb8a2..1ec3d36a1c 100644
--- a/custom_components/heatpump_optimizer/frost_hold.py
+++ b/custom_components/heatpump_optimizer/frost_hold.py
@@ -24,9 +24,10 @@ with no ``await`` between its read and its write, so it is atomic on the
 event loop.
 
 **The one writer** of the hold's ``ArbiterState`` fields: ``frost_holding``,
-which ``pump_arbiter`` reads, and the :class:`FrostRecord` only this module reads. The coordinator's supply gate calls :func:`gate` last, after
+which ``pump_arbiter`` reads, and the :class:`FrostRecord` only this module reads. The coordinator's supply gate calls :func:`gate` after
 ``supply_hold.hold_supply``, so the minimum run and pause never delay or
-carry a hold, and a held write (``None``) is never reinterpreted. The early
+carry a hold, and a held write (``None``) is never reinterpreted. Only
+``fault_hold.gate`` follows it: it passes the hold's ON and leaves its OFF. The early
 cut-off asks :func:`take_off` before it cuts.
 
 **The learners** (:func:`freeze_reason`): a held pump runs on its own curve,
diff --git a/custom_components/heatpump_optimizer/heat_curve.py b/custom_components/heatpump_optimizer/heat_curve.py
index 9cf36c7f03..b54df1fab1 100644
--- a/custom_components/heatpump_optimizer/heat_curve.py
+++ b/custom_components/heatpump_optimizer/heat_curve.py
@@ -56,7 +56,7 @@ from weakref import WeakKeyDictionary
 
 from homeassistant.util import dt as dt_util
 
-from . import off_restore
+from . import fault_hold, off_restore
 from .const import DOMAIN, HEAT_CURVE_KIND_PERSISTENT
 from .payload import CurrentAction, Ecl110Payload
 from .inputs import NumberReading, number_reading, setpoint_step, write_setpoint
@@ -211,6 +211,16 @@ def ecl110_legacy_payload(
     }
 
 
+def already_sent(last: Ecl110Payload, reported: float, displace_int: int, heat_pump_on: bool) -> bool:
+    """Whether a step boundary's command is the one in force: the displace
+    ``reported`` (the device's, or the last computed) and the ``last`` payload
+    :func:`publish` sent both carry it, with the same supply. A displace the
+    fault hold kept back (:mod:`fault_hold`) was never sent, so it is owed.
+    """
+    command = last.get("command", {})
+    return float(displace_int) == reported == command.get("displace") and command.get("heat_pump_on") == bool(heat_pump_on)
+
+
 async def publish_ecl110_topics(
     hass: Any,
     set_topic: str | None,
@@ -274,13 +284,20 @@ async def publish(
     legacy_payload: Ecl110Payload,
     *,
     mode_off: bool = False,
-) -> None:
+    released: bool = False,
+) -> bool:
     """Fan one displace out: the MQTT arms first, then the entity arm.
 
     ``entry`` keys the arm's record and its latches, so the coordinator
     carries no attribute and is not handed in. Either arm is armed for the
-    off restore before it writes.
+    off restore before it writes. Nothing is sent while the pump's fault
+    alarm holds (:mod:`fault_hold`): this is every displace's one sink, so the
+    cycle, the step tick, the peak guard's engage and its release are all
+    suspended. False where the hold kept the displace back, so the caller
+    records no send.
     """
+    if fault_hold.holding(entry, hass, config, off=mode_off, released=released):
+        return False
     await off_restore.async_arm(hass, entry, config, MQTT_CONSUMER)  # no topic: no restorer, a no-op
     await publish_ecl110_topics(
         hass,
@@ -294,6 +311,7 @@ async def publish(
     if config.heat_curve_displace_entity and not mode_off:
         persistent = config.heat_curve_target_kind == HEAT_CURVE_KIND_PERSISTENT
         await (write_persistent if persistent else write_displace)(hass, entry, config, displace_int)
+    return True
 
 
 def range_excludes_zero(reading: NumberReading) -> bool:
diff --git a/custom_components/heatpump_optimizer/pump_arbiter.py b/custom_components/heatpump_optimizer/pump_arbiter.py
index bd7f7f9b88..5bbd8570e5 100644
--- a/custom_components/heatpump_optimizer/pump_arbiter.py
+++ b/custom_components/heatpump_optimizer/pump_arbiter.py
@@ -141,6 +141,10 @@ step by :mod:`duty_ledger`. The last
 is not persisted. It is what decides whether control is worth turning on:
 ``delivered`` over the other verdicts is how often the pump already does
 what the plan wanted.
+
+**A latched fault suspends control** (:mod:`fault_hold`): while the pump's
+fault alarm holds, a pass writes nothing, an unload leaves the baseline row
+owed, and the ledger scores the step ``device-fault``.
 """
 from __future__ import annotations
 
@@ -160,7 +164,7 @@ from homeassistant.helpers.event import (
 )
 from homeassistant.util import dt as dt_util
 
-from . import arbiter_record, boost, draw_range, duty_ledger, duty_switch, flow_anchor, flow_limit, issues, off_restore, pump_mode, quiet_windows
+from . import arbiter_record, boost, draw_range, duty_ledger, duty_switch, fault_hold, flow_anchor, flow_limit, issues, off_restore, pump_mode, quiet_windows
 from .const import (
     CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
     CONF_HEAT_PUMP_DEFROST_ENTITY,
@@ -255,10 +259,6 @@ RETRY_MINUTES = 5.0
 
 
 _TICK = timedelta(minutes=1)
-#: How long into a step the meter still reads the last step (#2492 carry 8):
-#: the supply tick writes the switch in the step's first tick, and the
-#: arbiter's tick in that same minute reads the draw from before the write.
-RUN_SETTLE = _TICK
 
 #: The power-feedback loop on a water set-point (R10-WATER-SETPOINT-FEEDBACK,
 #: outside report #3380): a controller that integrates on target minus inlet
@@ -1766,35 +1766,13 @@ async def _write_night_schedule(coord: Any, inp: ArbiterInputs, now: datetime) -
         await _write(coord, inp, slot, values[slot], now)
 
 
-def _observe(held: ArbiterState, inp: ArbiterInputs, duty: str | None, now: datetime) -> None:
-    """Fold this pass into the current step's ledger row; close the last one.
-
-    ``planned`` is re-frozen whenever a new plan is adopted inside the step:
-    the cycle's re-solve can move a slot onto the current step, and the
-    switch is written from that plan, so the step is scored against the
-    plan that actuated it, not the one in force at its first tick. A meter
-    reading inside ``RUN_SETTLE`` of the step's start is the last step's tail
-    and folds into neither ``measured`` nor ``ran``.
-    """
-    held.last_duty = duty
-    start = plan_step_start(now)
-    tank = getattr(inp.state, "dhw_temperature", None)
-    row = held.step
-    if row is None or row["start"] != start:
-        if row is not None:
-            held.log.append(duty_ledger.step_verdict(row, tank))
-        held.step = row = {"start": start, "planned": duty, "plan": inp.plan, "tank": tank,
-                           "measured": False, "ran": False, "dhw_mode": False, "frost": False}
-        row["start_below"] = _dhw_start_below_c(inp)
-    elif row["plan"] is not inp.plan:
-        row["planned"], row["plan"] = duty, inp.plan
+def _observe(held: ArbiterState, inp: ArbiterInputs, duty: str | None, now: datetime, faulted: bool = False) -> None:
+    """Fold this pass into the step ledger (:func:`duty_ledger.observe`) with what it read."""
     power = inp.measured_power_kw
-    if power is not None and now - start >= RUN_SETTLE:
-        row["measured"] = True
-        row["ran"] = row["ran"] or float(power) >= ran_kw(inp)
     mode = pump_mode.resolve(getattr(_slot_state(inp, "mode"), "state", None))
-    row["dhw_mode"] = row["dhw_mode"] or mode == pump_mode.MODE_DHW
-    row["frost"] = row.get("frost", False) or held.frost_holding
+    duty_ledger.observe(held, inp, duty, now, ran=None if power is None else float(power) >= ran_kw(inp),
+                        dhw_mode=mode == pump_mode.MODE_DHW, start_below=_dhw_start_below_c(inp), faulted=faulted,
+                        frost=held.frost_holding)
 
 
 def _dhw_gate_c(inp: ArbiterInputs) -> float:
@@ -1820,7 +1798,9 @@ async def apply(coord: Any, now: datetime | None = None) -> None:
     """One arbitration pass; safe to call from the cycle and from the tick."""
     now = now or dt_util.now()
     held = state_for(coord)
-    mode = duty_mode(coord.arbiter_inputs().config)
+    inp = coord.arbiter_inputs()
+    faulted = fault_hold.consult(coord.entry, inp, now)  # every install, duty off too
+    mode = duty_mode(inp.config)
     if mode == DUTY_OFF:
         release_listeners(coord)
         return
@@ -1830,10 +1810,11 @@ async def apply(coord: Any, now: datetime | None = None) -> None:
         if inp.entry_released:
             return  # queued before the unload: arm and write nothing (D1-s3-02)
         _listen(coord)
-        await _arbitrate(coord, held, inp, mode, now)
+        await _arbitrate(coord, held, inp, mode, now, faulted)
 
 
-async def _arbitrate(coord: Any, held: ArbiterState, inp: ArbiterInputs, mode: str, now: datetime) -> None:
+async def _arbitrate(coord: Any, held: ArbiterState, inp: ArbiterInputs, mode: str, now: datetime,
+                     faulted: bool = False) -> None:
     if inp.mode == MODE_OFF or mode != DUTY_CONTROL:
         # Off writes nothing here: the baseline row and the space set-point's
         # baseline are written back by off_restore (tvofi, 2026-11-15; ROW,
@@ -1849,9 +1830,9 @@ async def _arbitrate(coord: Any, held: ArbiterState, inp: ArbiterInputs, mode: s
     if boost.release_blocked(coord, inp, now):
         await boost.persist(coord)
     duty = _step_duty(coord, held, inp, now)
-    _observe(held, inp, duty, now)
+    _observe(held, inp, duty, now, faulted)
     await duty_switch.note_pass(duty_switch.record_for(coord), now, _switch_context(boost.held_for(coord), held, inp, now))
-    if mode != DUTY_CONTROL or _pump_off(inp, held):
+    if mode != DUTY_CONTROL or _pump_off(inp, held) or _fault_stands(inp.hass, held, faulted):
         return
     await _adopt(inp, coord.entry, held, now)
     hold(coord, now)
@@ -1863,6 +1844,21 @@ async def _arbitrate(coord: Any, held: ArbiterState, inp: ArbiterInputs, mode: s
     await _write_night_schedule(coord, inp, now)
 
 
+def _fault_stands(hass: Any, held: ArbiterState, faulted: bool) -> bool:
+    """Whether a latched fault suspends this pass (:mod:`fault_hold`).
+
+    Nothing is compared or written: the space reading before the next write
+    is forgotten, as :func:`_pump_off` forgets it, and a pending retry dies
+    with its warning, so the pass after the clear writes the step's row and a
+    reset the fault left is never adopted as a person's edit.
+    """
+    if faulted:
+        held.space_before = None
+        held.retry.clear()
+        issues.clear_issue(hass, ISSUE_IGNORED)
+    return faulted
+
+
 def _step_duty(coord: Any, held: ArbiterState, inp: ArbiterInputs, now: datetime) -> str | None:
     """The step's duty after the block and the hot-water lease (which it advances)."""
     return _leased(inp, held, _without_block(coord, _planned_duty(coord, inp, now), now), now)
@@ -1890,7 +1886,7 @@ async def _lead_mode(coord: Any, on: bool) -> None:
     async with held.lock:
         await _load(coord)
         inp = coord.arbiter_inputs()
-        if inp.entry_released or inp.mode == MODE_OFF or not _pump_off(inp, held):
+        if inp.entry_released or inp.mode == MODE_OFF or not _pump_off(inp, held) or fault_hold.held(coord.entry):
             return
         duty = _step_duty(coord, held, inp, now)
         # A select moved while off drops the record; an unreadable one keeps it (D16-s2-03).
@@ -2173,11 +2169,13 @@ async def release(coord: Any) -> None:
     """Unload: let go of the listeners and save the record; nothing is written.
 
     The unload's restore (:mod:`off_restore`) has written the baseline row
-    and the space set-point's baseline back already.
+    and the space set-point's baseline back already, unless a latched fault
+    (:mod:`fault_hold`) held it; the latch and its repair go here.
     """
     release_listeners(coord)
     held = state_for(coord)
     release_supply(held)
+    fault_hold.release(coord.hass, coord.entry)
     if held.loaded:
         await _persist(coord)
 
@@ -2197,14 +2195,15 @@ async def _release_row(_hass: Any, entry: Any, _config: Any, reason: str) -> boo
     """The off restore of :data:`ROW`: write the baseline row, then each GCHV
     night register's own value (``night_before``); True once every slot took it.
 
-    While the power switch reads off the pump takes no write
-    (:func:`_pump_off`), so the row stays owed and the next cycle tries
-    again; an unload has no next cycle and writes regardless. Takes no
-    arbiter lock: a pass that forgets the record between two of these
-    writes drops only what is cleared here anyway.
+    While the power switch reads off the pump takes no write (:func:`_pump_off`),
+    so the row stays owed and the next cycle tries again; an unload has no next
+    cycle and writes regardless, but not into a latched fault (:mod:`fault_hold`),
+    on the restore run again after :func:`release` too: that row stays owed. Off
+    ends the hold, so its row is written. Takes no arbiter lock: a pass that
+    forgets the record between two of these writes drops only what is cleared here.
     """
     coord = getattr(entry, "runtime_data", None)
-    if coord is None:
+    if coord is None or (reason == "unload" and fault_hold.unload_holds(coord.entry)):
         return False
     inp, held, now = coord.arbiter_inputs(), state_for(coord), dt_util.now()
     if reason != "unload" and _pump_off(inp, held):
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 0e56ff68ec..349939b3d8 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -373,7 +373,7 @@
           "heat_pump_supply_temp_entity": "The heat pump's leaving water temperature (T1) sensor, suggested only while this slot is empty.",
           "heat_pump_return_temp_entity": "The heat pump's entering water temperature (Tw-in) sensor, suggested only while this slot is empty.",
           "heat_pump_capacity_limited_entity": "The heat pump's night mode (frequency reduction) active sensor, suggested only while this slot is empty.",
-          "heat_pump_fault_entity": "The pump's fault alarm (the Tuya integration's Fault Alarm, the GCHV package's HP Alarm), suggested only while this slot is empty. Keeping it pauses the optimizer's learning while the pump reports a fault, and discards a duty-switch measurement with a fault in it. The GCHV alarm registers also report non-blocking warnings, which read as a fault here too.",
+          "heat_pump_fault_entity": "The pump's fault alarm (the Tuya integration's Fault Alarm, the GCHV package's HP Alarm), suggested only while this slot is empty. Keeping it pauses the optimizer's learning while the pump reports a fault, and discards a duty-switch measurement with a fault in it. With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears. The GCHV alarm registers also report non-blocking warnings, which read as a fault here too.",
           "heat_pump_fault_text_entities": "The pump's fault description sensor (the Tuya integration's Fault Description), suggested only while this slot is empty. Each fault's codes, start and end are then kept for Download diagnostics."
         }
       }
@@ -1308,6 +1308,7 @@
           "heat_pump_online_entity": "Pump online",
           "heat_pump_fault_entity": "Fault alarm",
           "heat_pump_fault_text_entities": "Fault text",
+          "fault_hold": "Fault hold",
           "heat_pump_backup_heater_entity": "Space backup heater",
           "heat_pump_dhw_booster_entity": "Hot water tank booster",
           "heat_pump_capacity_limited_entity": "Capacity limited (night mode)",
@@ -1326,6 +1327,7 @@
           "heat_pump_online_entity": "Optional, and strongly recommended for a cloud-connected pump. On while the pump is actually reachable. A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network, which leaves every other sensor looking perfectly fresh; this is the one signal that says otherwise. On a local (LAN) connection the sensors go unavailable by themselves and this adds little.",
           "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex.",
           "heat_pump_fault_text_entities": "Optional. Up to 4 entities whose state is the pump's fault description: OK, or a comma list of codes such as \"E5, P3\" - the Tuya integration's Fault Description, or the GCHV Modbus package's four HP Alarm bitmap sensors. Each fault's codes, start and end are kept for the last 200 faults and appear in Download diagnostics. Any text other than OK, normal or an idle word is recorded as a code, whatever the entity is, so pick a fault description rather than a status sensor.",
+          "fault_hold": "On by default. Once the fault alarm above has been on for 10 minutes, the optimizer stops changing the heat pump's mode, set-points, compressor frequency and heat-curve offset, never switches it off, and raises a repair until the alarm clears; the plan keeps being made. Short self-clearing faults change nothing. A fault entity that also reports non-blocking warnings holds too: turn this off to keep writing through them.",
           "heat_pump_backup_heater_entity": "Optional. On while the pump's own electric backup heater is running in the space heating circuit. Resistive kilowatts on the meter are not the compressor being inefficient, so while this is on the optimizer stops reading the meter as an efficiency measurement. The heat still counts: it is real heat into the house, and the house learners keep running. Useful mainly if your pump publishes no power meter, where there is otherwise no way to notice the element at all.",
           "heat_pump_dhw_booster_entity": "Optional. On while the electric heater in the hot water tank is running. Treated the same way as the backup heater above, and each time it switches on it is also recorded as a hot water rescue - if those keep recurring, and you have turned on the immersion feedback option, the plan starts heating the tank a little earlier instead of paying resistive prices for the difference.",
           "heat_pump_capacity_limited_entity": "Optional. On while the pump is running at a reduced compressor speed, which most units call night mode or silent mode. What the pump draws and delivers then is not what it would do unconstrained, so the optimizer stops learning efficiency and capacity from those intervals. It keeps using the measured power for cost and heat accounting, because a speed-capped compressor still draws exactly what the meter says.",
@@ -1610,7 +1612,7 @@
           "heat_pump_return_temp_entity": "The package's entering water temperature (Tw-in) sensor, suggested only while this slot is empty.",
           "compressor_freq_sensor": "The package's actual compressor frequency sensor, suggested only while this slot is empty.",
           "heat_pump_capacity_limited_entity": "The package's night mode (frequency reduction) active sensor, suggested only while this slot is empty.",
-          "heat_pump_fault_entity": "The pump's fault alarm (the Tuya integration's Fault Alarm, the GCHV package's HP Alarm), suggested only while this slot is empty. Keeping it pauses the optimizer's learning while the pump reports a fault, and discards a duty-switch measurement with a fault in it. The GCHV alarm registers also report non-blocking warnings, which read as a fault here too.",
+          "heat_pump_fault_entity": "The pump's fault alarm (the Tuya integration's Fault Alarm, the GCHV package's HP Alarm), suggested only while this slot is empty. Keeping it pauses the optimizer's learning while the pump reports a fault, and discards a duty-switch measurement with a fault in it. With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears. The GCHV alarm registers also report non-blocking warnings, which read as a fault here too.",
           "heat_pump_fault_text_entities": "The pump's fault description sensor (the Tuya integration's Fault Description), suggested only while this slot is empty. Each fault's codes, start and end are then kept for Download diagnostics.",
           "after_save": "Saving writes through immediately; this chooses where the dialog goes next.",
           "prefill_offer": "When on, setting up a new entry offers this page if a heat-pump device added to this install can fill any of these settings. Off by default: the setup wizard is unchanged while it is off, and this switch is stored, so it survives a restart."
@@ -1954,6 +1956,10 @@
       "title": "The space-heating set-point entity is not reporting",
       "description": "The entity you chose as the space-heating set-point ({entity}) is missing or unreadable, so nothing can be said about the pump's current target. The space-heating set-point is never recommended; this notice only reports that the entity cannot be read. Check that it still exists and is available, or clear the slot. This notice clears as soon as the entity reports a temperature."
     },
+    "pump_fault_hold": {
+      "title": "The heat pump reports a fault; the plan is suspended",
+      "description": "{entity} has reported a fault since {since}. Until it clears, the optimizer stops changing the pump's mode and set-points and does not switch it off; this notice then clears itself. Read the fault code on the pump's own display or app. To switch the pump by hand, turn Optimizer active off first, or the optimizer switches it on again within a minute."
+    },
     "pump_mode_cooling": {
       "title": "The heat pump's mode reads cooling while the plan asks for heat",
       "description": "The heat pump's operating mode reads “{mode}”, and the plan or a boost asks the pump for heat. Cooling is left to you: while the mode reads cooling, the optimizer does not switch the pump on or off and does not change its mode or set-points, so the pump makes no heat for the house. If it should heat, set a heating mode on the pump or in its app; a power cut, a reconnect or a fault reset can leave the pump in cooling. This notice clears as soon as the mode no longer reads cooling."
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 67727db632..6e67a6c622 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -373,7 +373,7 @@
           "heat_pump_supply_temp_entity": "Der Sensor für die Austrittswassertemperatur (T1) der Wärmepumpe, wird nur vorgeschlagen, solange dieser Platz leer ist.",
           "heat_pump_return_temp_entity": "Der Sensor für die Eintrittswassertemperatur (Tw-in) der Wärmepumpe, wird nur vorgeschlagen, solange dieser Platz leer ist.",
           "heat_pump_capacity_limited_entity": "Der Sensor der Wärmepumpe für aktiven Nachtmodus (Frequenzreduzierung), wird nur vorgeschlagen, solange dieser Platz leer ist.",
-          "heat_pump_fault_entity": "Die Störungsmeldung der Wärmepumpe (Fault Alarm der Tuya-Integration, HP Alarm des GCHV-Pakets), nur vorgeschlagen, solange dieser Platz leer ist. Wird sie übernommen, pausiert der Optimierer sein Lernen, solange die Wärmepumpe eine Störung meldet, und verwirft eine Messung des Betriebswechsels mit einer Störung darin. Die GCHV-Alarmregister melden auch nicht blockierende Warnungen, die hier ebenfalls als Störung gelten.",
+          "heat_pump_fault_entity": "Die Störungsmeldung der Wärmepumpe (Fault Alarm der Tuya-Integration, HP Alarm des GCHV-Pakets), nur vorgeschlagen, solange dieser Platz leer ist. Wird sie übernommen, pausiert der Optimierer sein Lernen, solange die Wärmepumpe eine Störung meldet, und verwirft eine Messung des Betriebswechsels mit einer Störung darin. Mit Störungspause ein (Standard) setzt eine Störung, die 10 Minuten lang ein ist, auch die Ansteuerung der Pumpe aus, bis sie vorbei ist. Die GCHV-Alarmregister melden auch nicht blockierende Warnungen, die hier ebenfalls als Störung gelten.",
           "heat_pump_fault_text_entities": "Der Störungsbeschreibungs-Sensor der Wärmepumpe (Fault Description der Tuya-Integration), nur vorgeschlagen, solange dieser Platz leer ist. Codes, Beginn und Ende jeder Störung werden dann für Diagnose herunterladen gespeichert."
         }
       }
@@ -1308,6 +1308,7 @@
           "heat_pump_online_entity": "Pumpe online",
           "heat_pump_fault_entity": "Störungsmeldung",
           "heat_pump_fault_text_entities": "Störungstext",
+          "fault_hold": "Störungspause",
           "heat_pump_backup_heater_entity": "Zuheizer für Raumheizung",
           "heat_pump_dhw_booster_entity": "Heizstab im Warmwasserspeicher",
           "heat_pump_capacity_limited_entity": "Leistung begrenzt (Nachtmodus)",
@@ -1326,6 +1327,7 @@
           "heat_pump_online_entity": "Optional und bei einer cloudverbundenen Wärmepumpe dringend empfohlen. Ein, solange die Wärmepumpe tatsächlich erreichbar ist. Eine Cloud-Integration kann ihre letzten bekannten Werte weiter veröffentlichen, obwohl die Wärmepumpe selbst vom Netzwerk getrennt ist, sodass alle anderen Sensoren völlig aktuell aussehen; dies ist das einzige Signal, das etwas anderes sagt. Bei einer lokalen Verbindung (LAN) werden die Sensoren von selbst nicht verfügbar, und dies bringt wenig.",
           "heat_pump_fault_entity": "Optional. Ein, solange die Wärmepumpe eine Störung meldet. Der Optimierer pausiert sein Lernen, solange sie ein ist. Ohne eine Störungstext-Entität werden Beginn und Ende jeder Störung für Diagnose herunterladen gespeichert, bei einem numerischen Wert mit dem Code in Hex.",
           "heat_pump_fault_text_entities": "Optional. Bis zu 4 Entitäten, deren Zustand die Störungsbeschreibung der Wärmepumpe ist: OK oder eine kommagetrennte Liste von Codes wie \"E5, P3\" - die Fault Description der Tuya-Integration oder die vier HP Alarm bitmap-Sensoren des GCHV-Modbus-Pakets. Codes, Beginn und Ende jeder Störung werden für die letzten 200 Störungen gespeichert und erscheinen in Diagnose herunterladen. Jeder andere Text als OK, normal oder ein Ruhe-Wort wird als Code gespeichert, gleich welche Entität es ist, daher eine Störungsbeschreibung wählen und keinen Statussensor.",
+          "fault_hold": "Standardmäßig ein. Sobald die Störungsmeldung oben 10 Minuten lang ein ist, ändert der Optimierer Betriebsart, Sollwerte, Verdichterfrequenz und Heizkurvenverschiebung der Wärmepumpe nicht mehr, schaltet sie nie aus und meldet eine Reparatur, bis die Störung vorbei ist; der Plan wird weiter erstellt. Kurze, selbst endende Störungen ändern nichts. Eine Störungsentität, die auch nicht blockierende Warnungen meldet, pausiert ebenfalls: Schalten Sie dies aus, um weiter zu schreiben.",
           "heat_pump_backup_heater_entity": "Optional. Ein, solange der eigene elektrische Zuheizer der Wärmepumpe im Raumheizkreis läuft. Resistive Kilowatt am Zähler bedeuten nicht, dass der Verdichter ineffizient ist; solange dies eingeschaltet ist, wertet der Optimierer den Zähler daher nicht als Effizienzmessung. Die Wärme zählt weiterhin: Sie ist echte Wärme im Haus, und die Hauslernmodelle laufen weiter. Vor allem nützlich, wenn deine Wärmepumpe keinen Leistungsmesser veröffentlicht, da es sonst keine Möglichkeit gibt, das Heizelement überhaupt zu bemerken.",
           "heat_pump_dhw_booster_entity": "Optional. Ein, solange der elektrische Heizstab im Warmwasserspeicher läuft. Wird wie der Zuheizer oben behandelt, und jedes Einschalten wird zusätzlich als Warmwasser-Notfall erfasst – wiederholt sich das und du hast die Option für die Heizstab-Rückmeldung eingeschaltet, beginnt der Plan, den Speicher etwas früher zu heizen, statt für die Differenz resistive Preise zu zahlen.",
           "heat_pump_capacity_limited_entity": "Optional. Ein, solange die Wärmepumpe mit reduzierter Verdichterdrehzahl läuft, was die meisten Geräte Nachtmodus oder Flüstermodus nennen. Was die Wärmepumpe dann aufnimmt und abgibt, entspricht nicht ihrem uneingeschränkten Verhalten, daher lernt der Optimierer aus diesen Intervallen weder Effizienz noch Leistung. Für Kosten und Wärmebilanz verwendet er weiterhin die gemessene Leistung, denn ein drehzahlbegrenzter Verdichter nimmt genau das auf, was der Zähler anzeigt.",
@@ -1610,7 +1612,7 @@
           "heat_pump_return_temp_entity": "Der Sensor für die Eintrittswassertemperatur (Tw-in) des Pakets, nur vorgeschlagen, solange dieser Platz leer ist.",
           "compressor_freq_sensor": "Der Sensor für die tatsächliche Verdichterfrequenz des Pakets, nur vorgeschlagen, solange dieser Platz leer ist.",
           "heat_pump_capacity_limited_entity": "Der Sensor des Pakets für aktiven Nachtmodus (Frequenzreduzierung), nur vorgeschlagen, solange dieser Platz leer ist.",
-          "heat_pump_fault_entity": "Die Störungsmeldung der Wärmepumpe (Fault Alarm der Tuya-Integration, HP Alarm des GCHV-Pakets), nur vorgeschlagen, solange dieser Platz leer ist. Wird sie übernommen, pausiert der Optimierer sein Lernen, solange die Wärmepumpe eine Störung meldet, und verwirft eine Messung des Betriebswechsels mit einer Störung darin. Die GCHV-Alarmregister melden auch nicht blockierende Warnungen, die hier ebenfalls als Störung gelten.",
+          "heat_pump_fault_entity": "Die Störungsmeldung der Wärmepumpe (Fault Alarm der Tuya-Integration, HP Alarm des GCHV-Pakets), nur vorgeschlagen, solange dieser Platz leer ist. Wird sie übernommen, pausiert der Optimierer sein Lernen, solange die Wärmepumpe eine Störung meldet, und verwirft eine Messung des Betriebswechsels mit einer Störung darin. Mit Störungspause ein (Standard) setzt eine Störung, die 10 Minuten lang ein ist, auch die Ansteuerung der Pumpe aus, bis sie vorbei ist. Die GCHV-Alarmregister melden auch nicht blockierende Warnungen, die hier ebenfalls als Störung gelten.",
           "heat_pump_fault_text_entities": "Der Störungsbeschreibungs-Sensor der Wärmepumpe (Fault Description der Tuya-Integration), nur vorgeschlagen, solange dieser Platz leer ist. Codes, Beginn und Ende jeder Störung werden dann für Diagnose herunterladen gespeichert.",
           "after_save": "Das Speichern wirkt sofort; hier legst du fest, wohin der Dialog als Nächstes führt.",
           "prefill_offer": "Wenn aktiviert, bietet das Einrichten eines neuen Eintrags diese Seite an, falls ein zu dieser Installation hinzugefügtes Wärmepumpen-Gerät eine dieser Einstellungen füllen kann. Standardmäßig aus: Der Einrichtungsassistent bleibt unverändert, solange sie aus ist, und dieser Schalter wird gespeichert, übersteht also einen Neustart."
@@ -1954,6 +1956,10 @@
       "title": "Die Entität für den Sollwert der Raumheizung meldet nichts",
       "description": "Die Entität, die du als Sollwert der Raumheizung gewählt hast ({entity}), fehlt oder ist nicht lesbar, daher lässt sich nichts über das aktuelle Ziel der Pumpe sagen. Der Sollwert der Raumheizung wird nie empfohlen; dieser Hinweis meldet nur, dass die Entität nicht gelesen werden kann. Prüfe, ob sie noch existiert und verfügbar ist, oder leere das Feld. Dieser Hinweis verschwindet, sobald die Entität eine Temperatur meldet."
     },
+    "pump_fault_hold": {
+      "title": "Die Wärmepumpe meldet eine Störung; der Plan ist ausgesetzt",
+      "description": "{entity} meldet seit {since} eine Störung. Bis sie vorbei ist, ändert der Optimierer Betriebsart und Sollwerte der Pumpe nicht und schaltet sie nicht aus; diese Meldung verschwindet dann von selbst. Lesen Sie den Störungscode am Display oder in der App der Pumpe. Um die Pumpe von Hand zu schalten, schalten Sie zuerst Optimierer aktiv aus, sonst schaltet der Optimierer sie innerhalb einer Minute wieder ein."
+    },
     "pump_mode_cooling": {
       "title": "Der Modus der Wärmepumpe zeigt Kühlen, während der Plan Wärme anfordert",
       "description": "Der Betriebsmodus der Wärmepumpe zeigt „{mode}“, und der Plan oder ein Boost fordert Wärme von der Pumpe an. Kühlen bleibt dir überlassen: Solange der Modus Kühlen zeigt, schaltet der Optimierer die Pumpe weder ein noch aus und ändert weder ihren Modus noch ihre Sollwerte, sodass die Pumpe das Haus nicht heizt. Soll sie heizen, stelle an der Pumpe oder in ihrer App einen Heizmodus ein; ein Stromausfall, eine Neuverbindung oder ein Zurücksetzen nach einer Störung kann die Pumpe im Kühlmodus lassen. Dieser Hinweis verschwindet, sobald der Modus nicht mehr Kühlen zeigt."
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 0e56ff68ec..349939b3d8 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -373,7 +373,7 @@
           "heat_pump_supply_temp_entity": "The heat pump's leaving water temperature (T1) sensor, suggested only while this slot is empty.",
           "heat_pump_return_temp_entity": "The heat pump's entering water temperature (Tw-in) sensor, suggested only while this slot is empty.",
           "heat_pump_capacity_limited_entity": "The heat pump's night mode (frequency reduction) active sensor, suggested only while this slot is empty.",
-          "heat_pump_fault_entity": "The pump's fault alarm (the Tuya integration's Fault Alarm, the GCHV package's HP Alarm), suggested only while this slot is empty. Keeping it pauses the optimizer's learning while the pump reports a fault, and discards a duty-switch measurement with a fault in it. The GCHV alarm registers also report non-blocking warnings, which read as a fault here too.",
+          "heat_pump_fault_entity": "The pump's fault alarm (the Tuya integration's Fault Alarm, the GCHV package's HP Alarm), suggested only while this slot is empty. Keeping it pauses the optimizer's learning while the pump reports a fault, and discards a duty-switch measurement with a fault in it. With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears. The GCHV alarm registers also report non-blocking warnings, which read as a fault here too.",
           "heat_pump_fault_text_entities": "The pump's fault description sensor (the Tuya integration's Fault Description), suggested only while this slot is empty. Each fault's codes, start and end are then kept for Download diagnostics."
         }
       }
@@ -1308,6 +1308,7 @@
           "heat_pump_online_entity": "Pump online",
           "heat_pump_fault_entity": "Fault alarm",
           "heat_pump_fault_text_entities": "Fault text",
+          "fault_hold": "Fault hold",
           "heat_pump_backup_heater_entity": "Space backup heater",
           "heat_pump_dhw_booster_entity": "Hot water tank booster",
           "heat_pump_capacity_limited_entity": "Capacity limited (night mode)",
@@ -1326,6 +1327,7 @@
           "heat_pump_online_entity": "Optional, and strongly recommended for a cloud-connected pump. On while the pump is actually reachable. A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network, which leaves every other sensor looking perfectly fresh; this is the one signal that says otherwise. On a local (LAN) connection the sensors go unavailable by themselves and this adds little.",
           "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex.",
           "heat_pump_fault_text_entities": "Optional. Up to 4 entities whose state is the pump's fault description: OK, or a comma list of codes such as \"E5, P3\" - the Tuya integration's Fault Description, or the GCHV Modbus package's four HP Alarm bitmap sensors. Each fault's codes, start and end are kept for the last 200 faults and appear in Download diagnostics. Any text other than OK, normal or an idle word is recorded as a code, whatever the entity is, so pick a fault description rather than a status sensor.",
+          "fault_hold": "On by default. Once the fault alarm above has been on for 10 minutes, the optimizer stops changing the heat pump's mode, set-points, compressor frequency and heat-curve offset, never switches it off, and raises a repair until the alarm clears; the plan keeps being made. Short self-clearing faults change nothing. A fault entity that also reports non-blocking warnings holds too: turn this off to keep writing through them.",
           "heat_pump_backup_heater_entity": "Optional. On while the pump's own electric backup heater is running in the space heating circuit. Resistive kilowatts on the meter are not the compressor being inefficient, so while this is on the optimizer stops reading the meter as an efficiency measurement. The heat still counts: it is real heat into the house, and the house learners keep running. Useful mainly if your pump publishes no power meter, where there is otherwise no way to notice the element at all.",
           "heat_pump_dhw_booster_entity": "Optional. On while the electric heater in the hot water tank is running. Treated the same way as the backup heater above, and each time it switches on it is also recorded as a hot water rescue - if those keep recurring, and you have turned on the immersion feedback option, the plan starts heating the tank a little earlier instead of paying resistive prices for the difference.",
           "heat_pump_capacity_limited_entity": "Optional. On while the pump is running at a reduced compressor speed, which most units call night mode or silent mode. What the pump draws and delivers then is not what it would do unconstrained, so the optimizer stops learning efficiency and capacity from those intervals. It keeps using the measured power for cost and heat accounting, because a speed-capped compressor still draws exactly what the meter says.",
@@ -1610,7 +1612,7 @@
           "heat_pump_return_temp_entity": "The package's entering water temperature (Tw-in) sensor, suggested only while this slot is empty.",
           "compressor_freq_sensor": "The package's actual compressor frequency sensor, suggested only while this slot is empty.",
           "heat_pump_capacity_limited_entity": "The package's night mode (frequency reduction) active sensor, suggested only while this slot is empty.",
-          "heat_pump_fault_entity": "The pump's fault alarm (the Tuya integration's Fault Alarm, the GCHV package's HP Alarm), suggested only while this slot is empty. Keeping it pauses the optimizer's learning while the pump reports a fault, and discards a duty-switch measurement with a fault in it. The GCHV alarm registers also report non-blocking warnings, which read as a fault here too.",
+          "heat_pump_fault_entity": "The pump's fault alarm (the Tuya integration's Fault Alarm, the GCHV package's HP Alarm), suggested only while this slot is empty. Keeping it pauses the optimizer's learning while the pump reports a fault, and discards a duty-switch measurement with a fault in it. With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears. The GCHV alarm registers also report non-blocking warnings, which read as a fault here too.",
           "heat_pump_fault_text_entities": "The pump's fault description sensor (the Tuya integration's Fault Description), suggested only while this slot is empty. Each fault's codes, start and end are then kept for Download diagnostics.",
           "after_save": "Saving writes through immediately; this chooses where the dialog goes next.",
           "prefill_offer": "When on, setting up a new entry offers this page if a heat-pump device added to this install can fill any of these settings. Off by default: the setup wizard is unchanged while it is off, and this switch is stored, so it survives a restart."
@@ -1954,6 +1956,10 @@
       "title": "The space-heating set-point entity is not reporting",
       "description": "The entity you chose as the space-heating set-point ({entity}) is missing or unreadable, so nothing can be said about the pump's current target. The space-heating set-point is never recommended; this notice only reports that the entity cannot be read. Check that it still exists and is available, or clear the slot. This notice clears as soon as the entity reports a temperature."
     },
+    "pump_fault_hold": {
+      "title": "The heat pump reports a fault; the plan is suspended",
+      "description": "{entity} has reported a fault since {since}. Until it clears, the optimizer stops changing the pump's mode and set-points and does not switch it off; this notice then clears itself. Read the fault code on the pump's own display or app. To switch the pump by hand, turn Optimizer active off first, or the optimizer switches it on again within a minute."
+    },
     "pump_mode_cooling": {
       "title": "The heat pump's mode reads cooling while the plan asks for heat",
       "description": "The heat pump's operating mode reads “{mode}”, and the plan or a boost asks the pump for heat. Cooling is left to you: while the mode reads cooling, the optimizer does not switch the pump on or off and does not change its mode or set-points, so the pump makes no heat for the house. If it should heat, set a heating mode on the pump or in its app; a power cut, a reconnect or a fault reset can leave the pump in cooling. This notice clears as soon as the mode no longer reads cooling."
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 08f41f2fbb..0854292c42 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -373,7 +373,7 @@
           "heat_pump_supply_temp_entity": "Värmepumpens givare för utgående vattentemperatur (T1), föreslås bara medan fältet är tomt.",
           "heat_pump_return_temp_entity": "Värmepumpens givare för ingående vattentemperatur (Tw-in), föreslås bara medan fältet är tomt.",
           "heat_pump_capacity_limited_entity": "Värmepumpens givare för aktivt nattläge (frekvensbegränsning), föreslås bara medan fältet är tomt.",
-          "heat_pump_fault_entity": "Pumpens fellarm (Tuya-integrationens Fault Alarm, GCHV-paketets HP Alarm), föreslås bara medan fältet är tomt. Behålls den pausar optimeringen sin inlärning medan pumpen larmar, och en mätning av driftbytet med ett fel i kasseras. GCHV-larmregistren rapporterar också icke-blockerande varningar, som läses som fel även här.",
+          "heat_pump_fault_entity": "Pumpens fellarm (Tuya-integrationens Fault Alarm, GCHV-paketets HP Alarm), föreslås bara medan fältet är tomt. Behålls den pausar optimeringen sin inlärning medan pumpen larmar, och en mätning av driftbytet med ett fel i kasseras. Med Felpaus på (standard) pausar ett fel som varit på i 10 minuter också styrningen av pumpen tills det går över. GCHV-larmregistren rapporterar också icke-blockerande varningar, som läses som fel även här.",
           "heat_pump_fault_text_entities": "Pumpens felbeskrivningsgivare (Tuya-integrationens Fault Description), föreslås bara medan fältet är tomt. Varje fels koder, start och slut sparas då för Ladda ned diagnostik."
         }
       }
@@ -1308,6 +1308,7 @@
           "heat_pump_online_entity": "Pumpen är uppkopplad",
           "heat_pump_fault_entity": "Felindikering",
           "heat_pump_fault_text_entities": "Feltext",
+          "fault_hold": "Felpaus",
           "heat_pump_backup_heater_entity": "Elpatron för värme",
           "heat_pump_dhw_booster_entity": "Elpatron i varmvattenberedaren",
           "heat_pump_capacity_limited_entity": "Begränsad effekt (nattläge)",
@@ -1326,6 +1327,7 @@
           "heat_pump_online_entity": "Valfritt, men varmt rekommenderat för en molnansluten pump. På medan pumpen faktiskt går att nå. En molnintegration kan fortsätta publicera sina senast kända värden medan pumpen själv har tappat nätverket, vilket får alla andra givare att se alldeles färska ut. Det här är den enda signal som avslöjar det. Vid lokal anslutning (LAN) blir givarna otillgängliga av sig själva och fältet tillför då lite.",
           "heat_pump_fault_entity": "Valfritt. På medan pumpen larmar om ett fel. Optimeringen pausar sin inlärning medan den är på. Utan en feltextentitet sparas varje fels start och slut för Ladda ned diagnostik, med en numerisk avläsnings kod i hex.",
           "heat_pump_fault_text_entities": "Valfritt. Upp till 4 entiteter vars tillstånd är pumpens felbeskrivning: OK, eller en kommaseparerad lista med koder som \"E5, P3\" - Tuya-integrationens Fault Description, eller GCHV-Modbuspaketets fyra HP Alarm bitmap-givare. Varje fels koder, start och slut sparas för de senaste 200 felen och visas i Ladda ned diagnostik. All annan text än OK, normal eller ett viloord sparas som en kod, vilken entitet det än är, så välj en felbeskrivning och inte en statusgivare.",
+          "fault_hold": "På som standard. När felindikeringen ovan har varit på i 10 minuter slutar optimeraren ändra värmepumpens läge, börvärden, kompressorfrekvens och värmekurvans förskjutning, stänger aldrig av den och visar en reparation tills larmet går över; planen fortsätter att göras. Korta fel som går över av sig själva ändrar ingenting. En felentitet som också rapporterar varningar som inte stoppar pumpen pausar också: stäng av detta för att fortsätta skriva genom dem.",
           "heat_pump_backup_heater_entity": "Valfritt. På medan pumpens egen elpatron går i värmekretsen. Resistiva kilowatt på mätaren betyder inte att kompressorn är ineffektiv, så medan detta är på slutar optimeringen läsa mätaren som ett mått på verkningsgrad. Värmen räknas fortfarande: det är verklig värme in i huset, och husets inlärning fortsätter. Framför allt användbart om din pump inte publicerar någon effektmätare alls, för då finns det annars inget sätt att märka patronen.",
           "heat_pump_dhw_booster_entity": "Valfritt. På medan elpatronen i varmvattenberedaren går. Hanteras på samma sätt som elpatronen för värme ovan, och varje gång den slår till noteras det dessutom som en varmvattenräddning - om de återkommer, och du har slagit på återkopplingen för elpatron, börjar planen värma beredaren något tidigare i stället för att betala resistiva priser för mellanskillnaden.",
           "heat_pump_capacity_limited_entity": "Valfritt. På medan pumpen går med sänkt kompressorvarvtal, vilket de flesta aggregat kallar nattläge eller tystläge. Vad pumpen drar och levererar då är inte vad den skulle göra obegränsad, så optimeringen slutar lära sig verkningsgrad och kapacitet av de intervallen. Den fortsätter använda den uppmätta effekten för kostnad och energiredovisning, eftersom en varvtalsbegränsad kompressor ändå drar exakt det mätaren säger.",
@@ -1610,7 +1612,7 @@
           "heat_pump_return_temp_entity": "Paketets givare för ingående vattentemperatur (Tw-in), föreslås bara medan fältet är tomt.",
           "compressor_freq_sensor": "Paketets givare för kompressorns faktiska frekvens, föreslås bara medan fältet är tomt.",
           "heat_pump_capacity_limited_entity": "Paketets givare för aktivt nattläge (frekvensbegränsning), föreslås bara medan fältet är tomt.",
-          "heat_pump_fault_entity": "Pumpens fellarm (Tuya-integrationens Fault Alarm, GCHV-paketets HP Alarm), föreslås bara medan fältet är tomt. Behålls den pausar optimeringen sin inlärning medan pumpen larmar, och en mätning av driftbytet med ett fel i kasseras. GCHV-larmregistren rapporterar också icke-blockerande varningar, som läses som fel även här.",
+          "heat_pump_fault_entity": "Pumpens fellarm (Tuya-integrationens Fault Alarm, GCHV-paketets HP Alarm), föreslås bara medan fältet är tomt. Behålls den pausar optimeringen sin inlärning medan pumpen larmar, och en mätning av driftbytet med ett fel i kasseras. Med Felpaus på (standard) pausar ett fel som varit på i 10 minuter också styrningen av pumpen tills det går över. GCHV-larmregistren rapporterar också icke-blockerande varningar, som läses som fel även här.",
           "heat_pump_fault_text_entities": "Pumpens felbeskrivningsgivare (Tuya-integrationens Fault Description), föreslås bara medan fältet är tomt. Varje fels koder, start och slut sparas då för Ladda ned diagnostik.",
           "after_save": "Sparandet slår igenom direkt; detta val avgör vart dialogen går näst.",
           "prefill_offer": "När det är på erbjuder en ny installation den här sidan om en värmepumpsenhet som lagts till i installationen kan fylla någon av de här inställningarna. Avstängt som standard: installationsguiden är oförändrad så länge det är av, och reglaget sparas, så det överlever en omstart."
@@ -1954,6 +1956,10 @@
       "title": "Börvärdesenheten för rumsuppvärmning rapporterar inte",
       "description": "Enheten du valt som börvärde för rumsuppvärmning ({entity}) saknas eller går inte att läsa, så inget kan sägas om pumpens aktuella mål. Ett rumsuppvärmningsbörvärde rekommenderas aldrig; det här meddelandet säger bara att enheten inte går att läsa. Kontrollera att den fortfarande finns och är tillgänglig, eller töm fältet. Meddelandet försvinner så snart enheten rapporterar en temperatur."
     },
+    "pump_fault_hold": {
+      "title": "Värmepumpen rapporterar ett fel; planen är pausad",
+      "description": "{entity} har rapporterat ett fel sedan {since}. Tills det går över slutar optimeraren ändra pumpens läge och börvärden och stänger inte av den; meddelandet försvinner sedan av sig självt. Läs felkoden på pumpens egen display eller app. För att slå av eller på pumpen för hand, stäng först av Optimeraren aktiv, annars slår optimeraren på den igen inom en minut."
+    },
     "pump_mode_cooling": {
       "title": "Värmepumpens läge visar kyla medan planen begär värme",
       "description": "Värmepumpens driftläge visar ”{mode}”, och planen eller en boost begär värme av pumpen. Kyla lämnas åt dig: så länge läget visar kyla slår optimeraren varken på eller av pumpen och ändrar varken dess läge eller börvärden, så pumpen värmer inte huset. Om den ska värma, välj ett värmeläge på pumpen eller i dess app; ett strömavbrott, en återanslutning eller en felåterställning kan lämna pumpen i kylläge. Meddelandet försvinner så snart läget inte längre visar kyla."
diff --git a/dev/audit/config/scopes.json b/dev/audit/config/scopes.json
index d0ffc4d717..a56285e217 100644
--- a/dev/audit/config/scopes.json
+++ b/dev/audit/config/scopes.json
@@ -329,7 +329,7 @@
   ],
   "ledger": {
    "step": "M4",
-   "max_units": 4500,
+   "max_units": 4513,
    "_rule": "tvofi 2026-11-13: every comment and docstring of production, the instruments and the test suite, each round D5 runs. A seat holds at most max_units of text_ledger.py's D5 units for M4, so its cell is finishable; a seat that grows past it is re-cut here, never sampled."
   },
   "classify": [
diff --git a/dev/audit/harnesses/early_cutoff_closed_loop.py b/dev/audit/harnesses/early_cutoff_closed_loop.py
index db46ea05cb..31eeacf139 100644
--- a/dev/audit/harnesses/early_cutoff_closed_loop.py
+++ b/dev/audit/harnesses/early_cutoff_closed_loop.py
@@ -59,7 +59,7 @@ from datetime import UTC, datetime, timedelta
 from types import SimpleNamespace
 
 import numpy as np
-from harness import FakeHass, FakeState
+from harness import FakeEntry, FakeHass, FakeState
 from homeassistant.util import dt as dt_util
 from profiles import house, prices, solve_inputs
 
@@ -160,7 +160,7 @@ def run(label: str, plant_kind: str, cutoff: bool) -> None:
         if cutoff:
             dt_util.freeze(t0)
             asyncio.run(early_cutoff.arm(held, lambda inp=inp: inp, BoostState(),
-                                         unloads.append, t0))
+                                         unloads.append, t0, entry=FakeEntry()))
         for m in range(30):
             level = plan[m // 15]
             if plant_kind in ("OWNMIN", "HOT", "LIGHT") and level > MIN_RUNNING_DRAW_KW:
diff --git a/dev/audit/harnesses/r11_owner_fault_hold_mutants.py b/dev/audit/harnesses/r11_owner_fault_hold_mutants.py
new file mode 100644
index 0000000000..283a245b1e
--- /dev/null
+++ b/dev/audit/harnesses/r11_owner_fault_hold_mutants.py
@@ -0,0 +1,130 @@
+#!/usr/bin/env python3
+"""R11-OWNER-FAULT-HOLD (#3856): the mutation proof, one production predicate at a time.
+
+Each mutant deletes or weakens one line of the fault hold (``fault_hold.py``,
+its consults in ``pump_arbiter.py``, ``duty_ledger.py``, ``heat_curve.py``,
+``early_cutoff.py`` and ``coordinator.py``) in a ``git archive`` copy of the
+tree at REF, then runs the fault-hold block of ``tests/features.py`` (through
+``tools/audit/seat/features_block.py``, its prelude emitted in the copy) and
+``tests/block_duty.py``, and ``tests/features_plan.py`` for a mutant marked
+``PLAN`` and for the baseline. Printed per mutant: KILLED with the failing check
+names, or SURVIVED. The baseline line is the unmutated copy: 0 failing, or
+the run measures nothing. A mutant whose text no longer matches exactly once
+exits 2 rather than run a vacuous mutant.
+
+Command (repository root):
+    python3 dev/audit/harnesses/r11_owner_fault_hold_mutants.py [REF]   # REF: HEAD
+"""
+from __future__ import annotations
+
+import os
+import subprocess
+import sys
+import tempfile
+
+P = "custom_components/heatpump_optimizer/"
+START = 'R.section("R11-OWNER-FAULT-HOLD'
+END = 'R.section("duty-switch restart learning, part A'
+#: A mutant marked PLAN also runs ``tests/features_plan.py``, which holds its killing check.
+PLAN = "plan"
+M = [
+ ("hold-after comparison", "fault_hold.py", "latch.since is not None and now - latch.since >= FAULT_HOLD_AFTER", "latch.since is not None and now - latch.since > FAULT_HOLD_AFTER"),
+ ("hold-after dropped", "fault_hold.py", "latch.since is not None and now - latch.since >= FAULT_HOLD_AFTER", "latch.since is not None"),
+ ("unbounded read", "fault_hold.py", "read_bool(CONF_HEAT_PUMP_FAULT_ENTITY, max_age_minutes=UNBOUNDED)", "read_bool(CONF_HEAT_PUMP_FAULT_ENTITY)"),
+ ("legible-off reset", "fault_hold.py", "    if reading.flag is False and reading.ok:\n        latch.since = None\n", "    if reading.flag is False and reading.ok:\n        pass\n"),
+ ("unusable resets", "fault_hold.py", "    if reading.flag is False and reading.ok:", "    if not (reading.flag and reading.ok):"),
+ ("unusable starts", "fault_hold.py", "    elif reading.flag and reading.ok and latch.since is None:", "    elif latch.since is None:"),
+ ("since bounded to now", "fault_hold.py", "min(dt_util.as_utc(changed), now)", "dt_util.as_utc(changed)"),
+ ("released guard", "fault_hold.py", "    if released:\n        return False\n", ""),
+ ("opt-out", "fault_hold.py", "if off or not cfg.fault_hold or not cfg.heat_pump_fault_entity:", "if off or not cfg.heat_pump_fault_entity:"),
+ ("off clears", "fault_hold.py", "if off or not cfg.fault_hold or not cfg.heat_pump_fault_entity:", "if not cfg.fault_hold or not cfg.heat_pump_fault_entity:"),
+ ("rising-edge repair", "fault_hold.py", "        issues.set_issue(hass, ISSUE, True,", "        (lambda *a, **k: None)(hass, ISSUE, True,"),
+ ("falling-edge clear", "fault_hold.py", "        latch.holding = False\n        _clear(hass)\n", "        latch.holding = False\n"),
+ ("same-hass filter", "fault_hold.py", "other.holding and other.hass is hass", "other.holding"),
+ ("gate False-only", "fault_hold.py", "    if value is not False or not consult(entry, inp):", "    if value is None or not consult(entry, inp):"),
+ ("gate held mark", "fault_hold.py", "    held_state.supply_held = True\n", ""),
+ ("release clears", "fault_hold.py", "        _RELEASED_HOLDING.add(entry)\n        _clear(hass)\n", "        _RELEASED_HOLDING.add(entry)\n"),
+ ("apply consult", "pump_arbiter.py", "faulted = fault_hold.consult(coord.entry, inp, now)", "faulted = False"),
+ ("_arbitrate return", "pump_arbiter.py", " or _fault_stands(inp.hass, held, faulted):", ":"),
+ ("retry drop", "pump_arbiter.py", "        held.retry.clear()\n", ""),
+ ("ignored-issue clear", "pump_arbiter.py", "        issues.clear_issue(hass, ISSUE_IGNORED)\n    return faulted", "    return faulted"),
+ ("space_before drop", "pump_arbiter.py", "    if faulted:\n        held.space_before = None\n", "    if faulted:\n"),
+ ("_lead_mode skip", "pump_arbiter.py", " or fault_hold.held(coord.entry):\n            return\n        duty = _step_duty", ":\n            return\n        duty = _step_duty"),
+ ("release row skip", "pump_arbiter.py", "if coord is None or (reason == \"unload\" and fault_hold.unload_holds(coord.entry)):", "if coord is None:"),
+ ("ledger faulted mark", "pump_arbiter.py", "start_below=_dhw_start_below_c(inp), faulted=faulted,", "start_below=_dhw_start_below_c(inp),"),
+ ("verdict fault-first", "duty_ledger.py", '    if row.get("faulted"):', '    if False:'),
+ ("observe keeps faulted", "duty_ledger.py", 'row["faulted"] = row["faulted"] or faulted', 'row["faulted"] = faulted'),
+ ("diagnostics row", "diagnostics.py", '    ("fault_hold", lambda c: fault_hold.diagnostics_view(c.entry)),\n', ''),
+ ("publish return", "heat_curve.py", "    if fault_hold.holding(entry, hass, config, off=mode_off, released=released):\n        return False\n", ""),
+ ("cut-off consult", "early_cutoff.py", "    if fault_hold.consult(wiring.entry, inp, now):", "    if False:"),
+ ("frequency guard", "coordinator.py", "                or fault_hold.held(self.entry) or not delivers_to(", "                or not delivers_to("),
+ ("switch gate wired", "coordinator.py", "value = fault_hold.gate(self.entry, held, self.arbiter_inputs(), frost_hold.gate(", "value = (lambda *a: a[3])(self.entry, held, self.arbiter_inputs(), frost_hold.gate("),
+ ("cut-off entry wired", "coordinator.py", "self.entry.async_on_unload, entry=self.entry, frost_off=", "self.entry.async_on_unload, frost_off="),
+ ("Off row held too", "pump_arbiter.py", "if coord is None or (reason == \"unload\" and fault_hold.unload_holds(coord.entry)):", "if coord is None or fault_hold.unload_holds(coord.entry):"),
+ ("stale hand-back held", "coordinator.py", "stale and not fault_hold.held(self.entry))", "stale)"),
+ ("consult released", "fault_hold.py", "off=inp.mode == MODE_OFF, released=inp.entry_released", "off=inp.mode == MODE_OFF"),
+ ("consult Off", "fault_hold.py", "off=inp.mode == MODE_OFF, released=inp.entry_released", "off=False, released=inp.entry_released"),
+ ("publish mode_off", "heat_curve.py", "fault_hold.holding(entry, hass, config, off=mode_off, released=released)", "fault_hold.holding(entry, hass, config, off=False, released=released)"),
+ ("diagnostics since", "fault_hold.py", '"since": latch.since.isoformat() if latch.since else None', '"since": None'),
+ ("unload mark set", "fault_hold.py", "        _RELEASED_HOLDING.add(entry)\n", ""),
+ ("unload mark read", "fault_hold.py", "return held(entry) or entry in _RELEASED_HOLDING", "return held(entry)"),
+ ("unload mark cleared", "fault_hold.py", "    _RELEASED_HOLDING.discard(entry)  # set up again: the latch reads afresh\n", ""),
+ # The step tick's boundary dedup (#3897) over a displace the hold kept back; PLAN runs tests/features_plan.py too.
+ ("boundary dedup reads the send", "heat_curve.py", "float(displace_int) == reported == command.get(\"displace\")", "float(displace_int) == reported", PLAN),
+ ("publish reports the hold", "heat_curve.py", "    if fault_hold.holding(entry, hass, config, off=mode_off, released=released):\n        return False\n", "    if fault_hold.holding(entry, hass, config, off=mode_off, released=released):\n        return True\n", PLAN),
+ ("held publish records no send", "coordinator.py", "        ):\n            self._ecl110_last_payload = legacy_payload", "        ) or True:\n            self._ecl110_last_payload = legacy_payload", PLAN),
+]
+
+
+def run(copy: str, prelude: str, plan: bool = False) -> list[str]:
+    env = {**os.environ, "PYTHONPATH": "tests/hastub"}
+    out: list[str] = []
+    for cmd in ([sys.executable, "tools/audit/seat/features_block.py", "--prelude",
+                 f"exec(open({prelude!r}).read())", START, END],
+                [sys.executable, "tests/block_duty.py"],
+                *([[sys.executable, "tests/features_plan.py"]] if plan else [])):
+        r = subprocess.run(cmd, cwd=copy, capture_output=True, text=True, env=env, timeout=1500)
+        txt = r.stdout + r.stderr
+        fails = [line.strip()[5:] for line in txt.splitlines() if line.strip().startswith("FAIL ")]
+        if not fails and r.returncode != 0:
+            fails = ["CRASH " + (txt.strip().splitlines() or ["no output"])[-1]]
+        out += fails
+    return out
+
+
+def main(argv: list[str]) -> int:
+    ref = argv[0] if argv else "HEAD"
+    with tempfile.TemporaryDirectory() as copy:
+        archive = subprocess.run(["git", "archive", ref, "custom_components", "tests", "tools"],
+                                 capture_output=True, check=True).stdout
+        subprocess.run(["tar", "-x", "-C", copy], input=archive, check=True)
+        prelude = os.path.join(copy, "fh_prelude.py")
+        subprocess.run([sys.executable, "tools/audit/seat/features_block.py", "--emit-prelude", prelude, START, END],
+                       cwd=copy, capture_output=True, check=True, env={**os.environ, "PYTHONPATH": "tests/hastub"})
+        base = run(copy, prelude, plan=True)
+        print(f"BASELINE {len(base)} failing")
+        for b in base:
+            print(f"    - {b[:150]}")
+        survived = 0
+        for name, f, old, new, *flag in M:
+            path = os.path.join(copy, P + f)
+            src = open(path, encoding="utf-8").read()
+            if src.count(old) != 1:
+                print(f"STALE {name} ({f}): the mutant's text is not on this tree once")
+                return 2
+            open(path, "w", encoding="utf-8").write(src.replace(old, new))
+            try:
+                fails = run(copy, prelude, plan=PLAN in flag)
+            finally:
+                open(path, "w", encoding="utf-8").write(src)
+            survived += not fails
+            print(f"{'KILLED' if fails else 'SURVIVED'} {name} ({f}): {len(fails)} failing")
+            for x in fails[:4]:
+                print(f"    - {x[:150]}")
+        print(f"RESULT mutants={len(M)}")
+        print(f"RESULT survived={survived}")
+    return 0 if survived == 0 and not base else 1
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/audit/harnesses/r11_owner_fault_latch.py b/dev/audit/harnesses/r11_owner_fault_latch.py
new file mode 100644
index 0000000000..8365c29442
--- /dev/null
+++ b/dev/audit/harnesses/r11_owner_fault_latch.py
@@ -0,0 +1,122 @@
+#!/usr/bin/env python3
+"""R11-OWNER-FAULT-HOLD (#3856): a fault-alarm timeline replayed through the production latch.
+
+Drives ``fault_hold.holding`` minute by minute over a fault-alarm timeline and
+prints counts only: no entity id, state word or time of a bundle is printed. A
+bundle is a user's private data and is never committed.
+
+Arms (each prints RESULT lines):
+
+  synthetic  24 hours of one-minute control passes with one multi-hour latch
+             (03:00-07:30), four sub-minute faults and two few-minute faults
+             (3 and 6 minutes). A pass that is not held would actuate (mode,
+             set-points, an OFF), so it counts one actuating pass. Printed:
+             ``latched_actuating`` (actuating passes past FAULT_HOLD_AFTER of
+             the latch, expected 0), ``short_held`` (held passes inside the
+             short faults, expected 0) and ``repairs`` (rising edges).
+             ``--opt-out`` runs the same timeline with ``fault_hold`` off, the
+             null control: it reproduces today's counts, every pass actuating.
+  bundle     ``--timeline T``: a JSON list of ``[iso time, state]`` pairs, the
+             fault entity's history extracted from a diagnostics bundle or the
+             recorder. Printed: ``latches`` (holds that started), ``short_faults``
+             (on-spells shorter than FAULT_HOLD_AFTER) and ``short_held``.
+
+Command (repository root):
+    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_fault_latch.py synthetic [--opt-out]
+    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_fault_latch.py bundle --timeline T
+"""
+from __future__ import annotations
+
+import json
+import logging
+import sys
+from datetime import datetime, timedelta, timezone
+
+from harness import FakeEntry, FakeHass, FakeState
+
+from heatpump_optimizer import fault_hold
+
+ENTITY = "binary_sensor.pump_fault"
+T0 = datetime(2026, 1, 10, 0, 0, tzinfo=timezone.utc)
+
+
+def _synthetic() -> list[tuple[datetime, str]]:
+    """The 24-hour timeline: (when, state) changes."""
+    out = [(T0, "off")]
+    spells = [(180, 450)]  # the latch, minutes from 00:00
+    spells += [(m, m + 0.5) for m in (60, 600, 900, 1200)]  # sub-minute
+    spells += [(720, 723), (1300, 1306)]  # few-minute
+    for on, off in sorted(spells):
+        out += [(T0 + timedelta(minutes=on), "on"), (T0 + timedelta(minutes=off), "off")]
+    return out
+
+
+def replay(changes: list[tuple[datetime, str]], *, hold: bool = True, step=timedelta(minutes=1)):
+    """Per pass: (when, alarm on, held), the latch driven at every ``step``."""
+    hass = FakeHass({})
+    entry = FakeEntry(entry_id="replay")
+    config = {"heat_pump_fault_entity": ENTITY, "fault_hold": hold}
+    changes = sorted(changes)
+    now, end, i, state, passes = changes[0][0], changes[-1][0] + timedelta(hours=1), 0, None, []
+    while now <= end:
+        while i < len(changes) and changes[i][0] <= now:
+            state = changes[i][1]
+            hass.states.set(ENTITY, FakeState(state, last_updated=changes[i][0]))
+            i += 1
+        passes.append((now, state == "on", fault_hold.holding(entry, hass, config, off=False, now=now)))
+        now += step
+    return passes, getattr(hass, "issues", [])
+
+
+def _spells(changes):
+    """(on, off) of each on-spell."""
+    out, start = [], None
+    for when, state in sorted(changes):
+        if state == "on" and start is None:
+            start = when
+        elif state != "on" and start is not None:
+            out.append((start, when))
+            start = None
+    return out
+
+
+def _counts(changes, passes):
+    after = fault_hold.FAULT_HOLD_AFTER
+    spells = _spells(changes)
+    short = [(a, b) for a, b in spells if b - a < after]
+    long_ = [(a, b) for a, b in spells if b - a >= after]
+    inside = lambda t, ss, lead=timedelta(0): any(a + lead <= t < b for a, b in ss)  # noqa: E731
+    return {
+        "latched_actuating": sum(1 for t, _on, held in passes if inside(t, long_, after) and not held),
+        "short_held": sum(1 for t, _on, held in passes if inside(t, short) and held),
+        "short_faults": len(short),
+        "latches": sum(1 for (_t, _o, h), (_t2, _o2, h2) in zip(passes, passes[1:]) if h2 and not h),
+    }
+
+
+def main(argv: list[str]) -> int:
+    logging.disable(logging.CRITICAL)  # the latch's warning names the entity
+    if argv[:1] == ["synthetic"]:
+        changes = _synthetic()
+        passes, issues = replay(changes, hold="--opt-out" not in argv)
+        counts = _counts(changes, passes)
+        print(f"RESULT latched_actuating={counts['latched_actuating']}")
+        print(f"RESULT short_held={counts['short_held']}")
+        print(f"RESULT short_faults={counts['short_faults']}")
+        print(f"RESULT repairs={counts['latches']}")
+        print(f"RESULT actuating_passes={sum(1 for _t, _o, h in passes if not h)}")
+        return 0
+    if argv[:1] == ["bundle"] and "--timeline" in argv:
+        raw = json.loads(open(argv[argv.index("--timeline") + 1], encoding="utf-8").read())
+        changes = [(datetime.fromisoformat(t).astimezone(timezone.utc), str(s)) for t, s in raw]
+        passes, _issues = replay(changes)
+        counts = _counts(changes, passes)
+        for key in ("latches", "short_faults", "short_held"):
+            print(f"RESULT {key}={counts[key]}")
+        return 0
+    print(__doc__)
+    return 2
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index 08ae49c61f..2bc67ae27b 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -310,7 +310,7 @@
   "source": "docs/architecture.md:The Home Assistant boundary",
   "claim": "the named modules are the complete set of module-level importers",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "named=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'fault_log.py', 'frontend.py', 'frost_hold.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], measured=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'fault_log.py', 'frontend.py', 'frost_hold.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], unnamed=[]",
+  "result": "named=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'fault_hold.py', 'fault_log.py', 'frontend.py', 'frost_hold.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], measured=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'fault_hold.py', 'fault_log.py', 'frontend.py', 'frost_hold.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], unnamed=[]",
   "verdict": "true",
   "truth": "unnamed module-level importers: "
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 430890229c..e8fd47e414 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -38,7 +38,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C32 | `docs/architecture.md` | fewer than half of the modules import the `homeassistant` package at module level | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | sentence present=True, the module-level importers are fewer than half the package=True | **true** |  |
 | C33 | `docs/architecture.md` | the module map is the package's module list | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | missing=[], phantom=[] | **true** | 0 modules are absent from the map:  |
 | C34 | `docs/architecture.md:The Home Assistant boundary` | the boundary sentence names each module once, and only modules on disk | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | named twice=[], not on disk=[] | **true** |  |
-| C35 | `docs/architecture.md:The Home Assistant boundary` | the named modules are the complete set of module-level importers | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | named=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'fault_log.py', 'frontend.py', 'frost_hold.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], measured=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'fault_log.py', 'frontend.py', 'frost_hold.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], unnamed=[] | **true** | unnamed module-level importers:  |
+| C35 | `docs/architecture.md:The Home Assistant boundary` | the named modules are the complete set of module-level importers | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | named=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'fault_hold.py', 'fault_log.py', 'frontend.py', 'frost_hold.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], measured=['__init__.py', 'accuracy.py', 'arbiter_record.py', 'away.py', 'binary_sensor.py', 'boost.py', 'button.py', 'circulation.py', 'climate.py', 'config_flow.py', 'coordinator.py', 'currency.py', 'datetime.py', 'debugger.py', 'defrost.py', 'dhw_learning.py', 'diagnostics.py', 'duty_switch.py', 'early_cutoff.py', 'entity.py', 'fault_hold.py', 'fault_log.py', 'frontend.py', 'frost_hold.py', 'heat_curve.py', 'issues.py', 'legionella.py', 'notifier.py', 'number_restore.py', 'off_restore.py', 'open_meteo.py', 'pump_arbiter.py', 'repairs.py', 'room_record.py', 'running_signal.py', 'sensor.py', 'services.py', 'store.py', 'supply_hold.py', 'switch.py'], unnamed=[] | **true** | unnamed module-level importers:  |
 | C36 | `docs/architecture.md:The Home Assistant boundary` | everything outside the named set is free of homeassistant, so each module can be driven with no Home Assistant running | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 0 modules outside the named set import homeassistant at module level | **true** | modules outside the named set import homeassistant at module level and cannot be imported without it:  |
 | C37 | `docs/architecture.md:module map` | __init__.py -- the 15 services | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=15 measured=15 | **true** |  |
 | C38 | `docs/architecture.md:module map` | services.yaml -- The 15 service definitions | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=15 measured=15 | **true** |  |
diff --git a/dev/programme/delivery/3872.md b/dev/programme/delivery/3872.md
new file mode 100644
index 0000000000..1547ec1ba3
--- /dev/null
+++ b/dev/programme/delivery/3872.md
@@ -0,0 +1 @@
+- [#3872](https://github.com/tvofi/heatpump_optimizer/pull/3872) — **open**, Fault hold: suspend actuation while the pump reports a latched fault (R11-OWNER-FAULT-HOLD)
diff --git a/docs/architecture.md b/docs/architecture.md
index 31ca1e053a..4984b1983c 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -216,6 +216,8 @@ custom_components/heatpump_optimizer/
 │                         #   after a hot-water -> space swap
 ├── duty_ledger.py        # The arbiter's step verdicts: what the pump did
 │                         #   over one step against the plan
+├── fault_hold.py         # Latches the pump's fault alarm after 10 minutes and
+│                         #   suspends every actuator write while it holds
 ├── supply_hold.py        # The supply switch's minimum run and pause, held
 │                         #   across a re-solve, a cycle or a restart
 ├── frost_hold.py         # Below the frost threshold, or with no outdoor
@@ -317,7 +319,7 @@ These modules import `homeassistant` at module level: `__init__`,
 `config_flow`, `coordinator`, `open_meteo`, `frontend`, the six entity
 platforms `sensor`, `binary_sensor`, `button`, `climate`, `switch`, `datetime`,
 and the supporting modules `accuracy`, `arbiter_record`, `away`, `boost`, `circulation`, `currency`, `debugger`, `defrost`,
-`dhw_learning`, `diagnostics`, `duty_switch`, `early_cutoff`, `entity`, `fault_log`, `frost_hold`, `heat_curve`, `issues`, `legionella`, `notifier`, `number_restore`, `off_restore`, `pump_arbiter`, `repairs`, `room_record`, `running_signal`, `services`,
+`dhw_learning`, `diagnostics`, `duty_switch`, `early_cutoff`, `entity`, `fault_hold`, `fault_log`, `frost_hold`, `heat_curve`, `issues`, `legionella`, `notifier`, `number_restore`, `off_restore`, `pump_arbiter`, `repairs`, `room_record`, `running_signal`, `services`,
 `store`, `supply_hold`. No module outside that set touches it: `inputs` takes
 its clock from its caller, and falls back to the standard library's UTC now.
 
diff --git a/docs/configuration.md b/docs/configuration.md
index d3b5d85467..81abcff338 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -160,7 +160,7 @@ empty skips the screen. Where each suggestion comes from is listed under
 | Return water temperature | read from the device | Suggested only while the slot is empty. |
 | Actual frequency sensor (recommended for control) | read from the device | Suggested only while the slot is empty. |
 | Capacity limited (night mode) | read from the device | Suggested only while the slot is empty. |
-| Fault alarm | read from the device | Suggested only while the slot is empty: the Tuya integration's *Fault Alarm*, the GCHV Modbus package's *HP Alarm*. Keeping it brings the install under the readers of that slot: learning pauses while the pump reports a fault, and a duty-switch measurement with a fault in it is discarded. The GCHV alarm registers also report non-blocking warnings, and *HP Alarm* reads on for those too. |
+| Fault alarm | read from the device | Suggested only while the slot is empty: the Tuya integration's *Fault Alarm*, the GCHV Modbus package's *HP Alarm*. Keeping it brings the install under the readers of that slot: learning pauses while the pump reports a fault, and a duty-switch measurement with a fault in it is discarded. With *Fault hold* on, a fault on for 10 minutes suspends actuation (see [A pump that reports a fault](#a-pump-that-reports-a-fault)). The GCHV alarm registers also report non-blocking warnings, and *HP Alarm* reads on for those too. |
 | Fault text | read from the device | Suggested only while the slot is empty, as a one-entity list: the Tuya integration's *Fault Description*. A GCHV package's four alarm sensors are not suggested; pick them on **Heat pump telemetry**. |
 | After saving | Menu | The options page's own navigation control, shown on this form too; setup continues to the finish menu whatever it says. |
 
@@ -671,8 +671,9 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 | Hot water start hysteresis | none | `sensor` / `number` / `input_number`, K | Optional. The pump's own hot water start hysteresis, a temperature difference; the plan places no charge on a tank at or above the hot water target less this. |
 | Defrosting | from setup | a binary sensor | On while the pump reverses to melt frost off the outdoor coil. |
 | Pump online | from setup | a binary sensor | On while the pump is actually reachable. |
-| Fault alarm | from setup | a binary sensor | On while the pump is reporting a fault. The optimizer pauses its learning while it is on, and discards a duty-switch measurement with a fault in it. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. |
+| Fault alarm | from setup | a binary sensor | On while the pump is reporting a fault. The optimizer pauses its learning while it is on, and discards a duty-switch measurement with a fault in it. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. With *Fault hold* on, a fault on for 10 minutes suspends actuation (see [A pump that reports a fault](#a-pump-that-reports-a-fault)). |
 | Fault text | none | 1 to 4 `sensor` / `text` / `input_text` entities | The pump's fault description: `OK`, or a comma list of codes such as `E5, P3`. Each fault's codes, start and end are kept for the last 200 faults, across restarts, and appear under `fault_log` in Download diagnostics; a fault that clears inside a minute is still recorded. A state of `OK`, `normal`, `none`, `no fault`, empty, or an off or idle word is no fault; **any other text is recorded as a code**, whatever the entity is, a status sensor or your own `input_text` included, so pick a fault description. On the Tuya integration this is the *Fault Description* sensor (pre-filled). On the GCHV Modbus package pick its four *HP Alarm bitmap 1–4* sensors: each reads `OK` or the names of its set bits, ending in the code, such as `IPM protection (P6)`. |
+| Fault hold (`fault_hold`) | On | on / off | Once the fault alarm has been on for 10 minutes, the optimizer stops changing the pump's mode, set-points, compressor frequency and heat-curve offset and never switches it off, until the alarm clears. A fault entity that also reports non-blocking warnings holds too: turn this off to keep writing through them. |
 | Space backup heater | none | a flag entity | On while the pump's own electric backup heater runs in the space heating circuit. Those kilowatts are not the compressor, so the optimizer stops reading the meter as an efficiency measurement while it is on — but the heat still counts, because it is real heat into the house. Worth filling in mainly on a pump that publishes no power meter, where there is otherwise no way to notice the element at all. |
 | Hot water tank booster | none | a flag entity | On while the electric heater in the hot water tank runs. Treated like the backup heater above, and each switch-on is also recorded as a hot water rescue: if those recur and you have turned on immersion feedback, the plan starts heating the tank a little earlier. |
 | Capacity limited (night mode) | none | a flag entity | On while the pump runs at a reduced compressor speed — night or silent mode on most units. Efficiency and capacity are not learned from those intervals, because what the machine shows then is the cap's. Cost and heat accounting still use the measured power: a speed-capped compressor draws exactly what the meter says. |
@@ -1014,7 +1015,7 @@ writes, at every 15-minute plan step:
 **Observe** writes nothing. In *Observe* and *Control* the optimizer keeps a
 ledger of the last 24 hours: per 15-minute step, the duty the plan wanted
 against what the pump did, and a verdict — *delivered*, *space-instead*,
-*dhw-instead*, *idle-instead*, *not-startable* (a hot-water step left idle on a tank at or above the pump's own start temperature), *unknown* or *baseline* (no plan duty). What the
+*dhw-instead*, *idle-instead*, *not-startable* (a hot-water step left idle on a tank at or above the pump's own start temperature), *device-fault* (a step in which the pump's fault alarm held actuation; the step in which a long fault began keeps its own verdict, because a row is closed when its step ends), *unknown* or *baseline* (no plan duty). What the
 pump did is read from what the integration already reads: the **power
 entity** (running or not), the operating mode (*DHW (Hot Water)*) and the
 **tank temperature** (a rise of 0.5 °C over the step counts as hot water).
@@ -1026,6 +1027,29 @@ whether *Control* is worth turning on: the share of *delivered* steps is how
 often the pump already does what the plan wanted. *Off* (the default) does
 neither.
 
+#### A pump that reports a fault
+
+With a **Fault alarm** entity configured and *Fault hold* on (the default),
+an alarm that has been on for 10 minutes suspends actuation until it reads
+off: no mode, set-point, silent-switch or night-schedule write, no compressor
+frequency, no heat-curve offset on either the MQTT topics or the entity, no
+early cut-off, and no switch-off (a switch-on still passes; a switch-off the
+plan wanted is written once the alarm clears). The plan keeps being made. A
+repair, *The heat pump reports a fault; the plan is suspended*, is raised for
+the duration and clears itself. Faults that clear within 10 minutes change
+nothing. The alarm is read at any age, so a fault a source reported once and
+never again still holds; *unavailable*, *unknown* and a word that is not a
+flag neither start a hold nor end one. A stale plan hands nothing back while
+the hold lasts (it does once the alarm clears), and an unload under the hold
+leaves the pump's mode and hot-water set-point as they are, owed to the next
+Off, unload or stale plan. Turning the optimizer Off
+ends the hold and hands everything back at once, and turning it On again holds
+at once on a fault that is still old. The
+diagnostics download shows the latch under `fault_hold`; the heat-curve
+displace the diagnostics report under the hold is the one computed, which was
+not sent. To switch the pump by hand while it is faulted, turn **Optimizer
+active** off first.
+
 ### Room thermometers
 
 | Setting | Default | Range | What it means |
diff --git a/tests/block_duty.py b/tests/block_duty.py
index 95eb8a72c9..38ce29e25f 100644
--- a/tests/block_duty.py
+++ b/tests/block_duty.py
@@ -23,6 +23,7 @@ from heatpump_optimizer import boost as boost_mod  # noqa: E402
 from heatpump_optimizer import duty_ledger  # noqa: E402
 from heatpump_optimizer import entity as entity_mod  # noqa: E402
 from heatpump_optimizer import pump_arbiter as arb  # noqa: E402
+from heatpump_optimizer import duty_ledger  # noqa: E402
 from heatpump_optimizer import setpoint_check  # noqa: E402
 from heatpump_optimizer import switch as switch_mod  # noqa: E402
 from heatpump_optimizer.const import (  # noqa: E402
@@ -1168,6 +1169,10 @@ def hysteresis_checks() -> None:
 
     check("an idle hot water step on a tank above the start temperature is not-startable",
           lambda: verdict() == "not-startable")
+    check("a step a pass held under a latched fault is device-fault, before every other verdict "
+          "(R11-OWNER-FAULT-HOLD)",
+          lambda: [verdict(planned=p, faulted=True) for p in ("dhw", "space", "both", None)]
+          == ["device-fault"] * 4 and verdict(faulted=False) == "not-startable")
     check("an idle hot water step on a tank exactly at the start temperature is not-startable",
           lambda: verdict(51.0) == "not-startable")
     check("an idle hot water step on a tank below the start temperature is idle-instead",
diff --git a/tests/closures.json b/tests/closures.json
index a45b037d8b..a30774723e 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -221,6 +221,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -419,6 +420,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -553,6 +555,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
@@ -676,6 +679,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
@@ -813,6 +817,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
@@ -953,6 +958,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -1107,6 +1113,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
@@ -1231,6 +1238,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -1377,6 +1385,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -1535,6 +1544,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -1950,6 +1960,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -2518,6 +2529,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -2736,6 +2748,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -2907,6 +2920,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
@@ -3044,6 +3058,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -3189,6 +3204,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -3354,6 +3370,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -3565,6 +3582,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
@@ -3757,6 +3775,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -4174,6 +4193,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -4376,6 +4396,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
@@ -4500,6 +4521,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
@@ -4681,6 +4703,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -4798,6 +4821,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
@@ -4955,6 +4979,7 @@
    "custom_components/heatpump_optimizer/entry_config.py",
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
@@ -5477,6 +5502,8 @@
    "dev/audit/harnesses/r11_money_currency_precedence.py",
    "dev/audit/harnesses/r11_outside_3849_unlatched_price.py",
    "dev/audit/harnesses/r11_owner_criteria.py",
+   "dev/audit/harnesses/r11_owner_fault_hold_mutants.py",
+   "dev/audit/harnesses/r11_owner_fault_latch.py",
    "dev/audit/harnesses/r11_owner_fault_text.py",
    "dev/audit/harnesses/r11_owner_step_kick.py",
    "dev/audit/harnesses/r11_plan_page_inventory.py",
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index 7e2473349a..1a25812ac3 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -5530,6 +5530,53 @@ def check_ha_free_imports():
     )
 
 
+#: The word each shipped catalogue writes after a count of minutes; a language
+#: missing here fails the pre-fill hold check below rather than passing unread.
+_MINUTES_WORD = {"en": "minutes", "sv": "minuter", "de": "Minuten"}
+#: The two pre-fill pages whose fault-alarm help is read, in every catalogue.
+_PREFILL_FAULT_KEYS = (("config", "device_prefill"), ("options", "modbus_prefill"))
+
+
+def prefill_fault_hold_findings(catalogues: dict[str, dict], doc: str, minutes: int) -> list[str]:
+    """Fault alarm rows that do not carry the fault hold (R11-OWNER-FAULT-HOLD).
+
+    The option's own help says a fault on for ``fault_hold.FAULT_HOLD_AFTER``
+    suspends actuation; a pre-fill row naming only the learning freeze and the
+    duty-switch void undersells what keeping the suggested alarm does. Each
+    pre-fill help names the option by its catalogue's own label and the hold's
+    minutes; so do configuration.md's pre-fill and entities-table rows."""
+    bad = []
+    for name, cat in catalogues.items():
+        lang = "en" if name == "strings.json" else name.split("/")[-1][:-len(".json")]
+        label = cat["options"]["step"]["entities_pump"]["data"]["fault_hold"]
+        figure = f"{minutes} {_MINUTES_WORD.get(lang, '?')}"
+        for flow, step in _PREFILL_FAULT_KEYS:
+            text = cat[flow]["step"][step]["data_description"]["heat_pump_fault_entity"]
+            if label not in text or figure not in text:
+                bad.append(f"{name}:{flow}.{step}: lacks {label!r} or {figure!r}")
+    rows = [line for line in doc.splitlines() if line.startswith("| Fault alarm |")]
+    rows = [r for r in rows if "| read from the device |" in r or "| from setup |" in r]
+    if len(rows) != 2:
+        bad.append(f"configuration.md: {len(rows)} pre-fill and entities-table Fault alarm rows, not 2")
+    for row in rows:
+        if "*Fault hold*" not in row or f"{minutes} minutes" not in row:
+            bad.append(f"configuration.md: {row[:40]!r} lacks *Fault hold* or {minutes} minutes")
+    return bad
+
+
+def check_prefill_fault_hold() -> None:
+    R.section("pre-fill Fault alarm rows carry the fault hold (R11-OWNER-FAULT-HOLD)")
+    from heatpump_optimizer import fault_hold
+    minutes = int(fault_hold.FAULT_HOLD_AFTER.total_seconds() // 60)
+    catalogues = {name: json.loads((PKG / name).read_text()) for name in ("strings.json", *SHIPPED_CATALOGUES)}
+    doc = DOCS["configuration.md"]
+    bad = prefill_fault_hold_findings(catalogues, doc, minutes)
+    R.check(f"every pre-fill Fault alarm row names Fault hold and its {minutes} minutes",
+            not bad, "; ".join(bad[:6]))
+    R.check("null: the same rows read against a hold one minute longer are found",
+            len(prefill_fault_hold_findings(catalogues, doc, minutes + 1)) >= 2 * len(catalogues) + 1)
+
+
 def check_comment_length() -> None:
     """The comment ratchet (tests/comment_ratchet.py): no test comment gains a sentence over 40 words."""
     import comment_ratchet
@@ -5589,6 +5636,7 @@ def main() -> int:
     check_combi_dhw_split()
     check_ha_free_imports()
     check_comment_length()
+    check_prefill_fault_hold()
     return R.close("checks")
 
 
diff --git a/tests/dst_checks.py b/tests/dst_checks.py
index 7d5c11b9c2..f59483d40a 100644
--- a/tests/dst_checks.py
+++ b/tests/dst_checks.py
@@ -2428,7 +2428,7 @@ def _ec_cut_at(arm_at, switch_since, reading_at):
     cfg = SimpleNamespace(get_comfort_temp=lambda hour, when=None: 21.0)
     dt_util.freeze(arm_at)
     inp = replace(inp, opt_config=cfg)
-    asyncio.run(_ec.arm(held, lambda: inp, _EcBoost(), lambda _f: None, dt_util.now()))
+    asyncio.run(_ec.arm(held, lambda: inp, _EcBoost(), lambda _f: None, dt_util.now(), entry=FakeEntry()))
     dt_util.freeze(reading_at)
     _ec.on_room_event(held, held.wiring, SimpleNamespace(
         data={"new_state": FakeState("22.5", unit="°C")}))
diff --git a/tests/entities.py b/tests/entities.py
index 377f9e3d1f..4fe89e7e22 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -4009,6 +4009,11 @@ def _p2_registry(sources):
                      "the pump's run length is the age of the switch's VALUE "
                      "(last_changed); state_stamp answers when the entity was "
                      "last heard from, which a re-reported 'on' resets",
+                 # R11-OWNER-FAULT-HOLD: when the alarm's VALUE turned on.
+                 "fault_hold.py::holding":
+                     "seeds the latch from the fault alarm's last_changed, the "
+                     "instant its VALUE turned on; state_stamp answers when the "
+                     "entity was last heard from, which a re-reported 'on' resets",
                  # R10-HEAT-METER: where a mode split falls, never an age.
                  "pump_signals.py::read":
                      "carries the live mode's last_changed as the instant its "
diff --git a/tests/features.py b/tests/features.py
index a4fbc5adbb..a25b9719b3 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -65819,11 +65819,13 @@ from heatpump_optimizer import off_restore as _pa_orr  # noqa: E402
 
 
 def _pa_unload(coord):
-    """The unload's two halves, as ``async_unload_entry`` runs them: the restore, which
-    writes the baseline row back (ADR-004), then the arbiter's release, which writes nothing."""
+    """The unload as ``async_unload_entry`` runs it: the restore, which writes the baseline
+    row back (ADR-004), the arbiter's release (``async_shutdown``), which writes nothing,
+    then the restore once more behind the released latch."""
     coord.entry.runtime_data = coord
     _pa_aio.run(_pa_orr.async_restore(coord.hass, coord.entry, coord._config, "unload"))
     _pa_aio.run(_pa.release(coord))
+    _pa_aio.run(_pa_orr.async_restore(coord.hass, coord.entry, coord._config, "unload"))
 
 
 def _pa_enter_off(coord):
@@ -84666,7 +84668,7 @@ class _EcCoord(_PaCoord):
 
     def arm(self, at=None):
         _pa_aio.run(_ec.arm(_ec.state_for(self), self.arbiter_inputs,
-                            _ec_boost_mod.held_for(self), self.entry.async_on_unload, at))
+                            _ec_boost_mod.held_for(self), self.entry.async_on_unload, at, entry=self.entry))
 
     def room(self, value):
         ev = _PaNS(data={"new_state": FakeState(str(value), unit="°C")})
@@ -91855,8 +91857,607 @@ import json  # noqa: E402
 from pathlib import Path as _DsPath  # noqa: E402
 from harness import FakeCoordinator as _DsFakeCoord, FakeEntry as _DsFakeEntry  # noqa: E402
 
+R.section("R11-OWNER-FAULT-HOLD: a latched fault suspends actuation (#3856)")
+# The pump's fault alarm held for hours while the arbiter kept switching its
+# mode and writing set-points into it. ``fault_hold`` latches the alarm after
+# FAULT_HOLD_AFTER (10 min) and every actuator consults it. Each check's null
+# control is the same fixture with the alarm on for less than the hold, or off,
+# or the option off: today's writes.
+from heatpump_optimizer import fault_hold as _fz  # noqa: E402
+from heatpump_optimizer import duty_ledger as _fz_dl  # noqa: E402
+from heatpump_optimizer import heat_curve as _fz_hc  # noqa: E402
+from heatpump_optimizer import issues as _fz_issues  # noqa: E402
+
+_FZ_FAULT = "binary_sensor.pump_fault"
+
+
+def _fz_coord(since=-11, state="on", duties="dds-", duty="control", hold=True, entity=_FZ_FAULT, switch=None):
+    """A control ``_PaCoord`` whose fault alarm reads ``state`` since minute ``since`` of 06:00."""
+    c = _PaCoord(_PA_TUYA, duties=duties, duty=duty)
+    extra = {"heat_pump_fault_entity": entity, "fault_hold": hold}
+    if switch is not None:
+        extra["heat_pump_switch_entity"] = "switch.hp"
+        c.hass.states.set("switch.hp", FakeState(switch, last_updated=_PA_T0 - timedelta(hours=1)))
+    c._config = EntryConfig.from_mapping({**dict(c._config), **extra})
+    if entity and state is not None:
+        c.hass.states.set(entity, FakeState(state, last_updated=_PA_T0 + timedelta(minutes=since)))
+    return c
+
+
+def _fz_fault(c, state, at):
+    c.hass.states.set(c._config["heat_pump_fault_entity"], FakeState(state, last_updated=_PA_T0 + timedelta(minutes=at)))
+
+
+def _fz_pump_writes(c):
+    return [w for w in c.writes() if w[0] in ("select", "number", "switch")]
+
+
+def _fz_issue(c, issue_id=_fz.ISSUE):
+    return [i for i in getattr(c.hass, "issues", []) if i[1] == issue_id]
+
+
+# 1. Control, the alarm on for 11 minutes: no mode, set-point or silent write.
+_fz_held = _fz_coord(since=-11)
+_pa_run(_fz_held, 0)
+_fz_short = _fz_coord(since=-9)
+_pa_run(_fz_short, 0)
+_fz_clear = _fz_coord(state="off")
+_pa_run(_fz_clear, 0)
+R.check("a fault alarm on for 11 minutes: the control pass writes nothing into the pump",
+        _fz_pump_writes(_fz_held) == [], f"{_fz_pump_writes(_fz_held)}")
+R.check("null control: the same pass with the alarm on for 9 minutes writes the step's row",
+        bool(_fz_pump_writes(_fz_short)) and _fz_pump_writes(_fz_short) == _fz_pump_writes(_fz_clear),
+        f"{_fz_pump_writes(_fz_short)} vs {_fz_pump_writes(_fz_clear)}")
+_fz_frow = {m: _fz_coord(since=m) for m in (-11, -9)}
+for _fz_c in _fz_frow.values():
+    _pa.state_for(_fz_c).frost_holding = True
+    _pa_run(_fz_c, 0)
+R.check("a frost hold under the fault writes no hold row; null control: with the alarm on for 9 minutes it does",
+        _fz_pump_writes(_fz_frow[-11]) == [] and bool(_fz_pump_writes(_fz_frow[-9])),
+        f"{[_fz_pump_writes(c) for c in _fz_frow.values()]}")
+
+# 2. A step boundary Heating -> DHW under the hold writes no mode.
+def _fz_settle(c, minutes):
+    """One pass whose writes the device holds, as ``_pa_settled``; returns them."""
+    _pa_run(c, minutes)
+    got = c.writes()
+    for _domain, _svc, data in c.hass.services.calls:
+        c.device(data["entity_id"], str(data.get("option", data.get("value"))))
+    c.hass.services.calls.clear()
+    return got
+
+
+def _fz_boundary(**kw):
+    """The mode writes of the pass at the 06:15 boundary of a hot-water then heating plan."""
+    c = _fz_coord(duties="ds--", **kw)
+    for m in (0, 14):
+        _fz_settle(c, m)
+    return [w for w in _fz_settle(c, 15) if w[0] == "select"]
+
+
+_fz_step = _fz_boundary(since=-30)
+_fz_step_null = _fz_boundary(state="off")
+R.check("a step boundary under the hold writes no mode", _fz_step == [], f"{_fz_step}")
+R.check("null control: the same boundary with no fault writes the pump's mode",
+        bool(_fz_step_null), f"{_fz_step_null}")
+
+# 3. Drift under the hold: no re-send, the retry and its warning dropped; after
+# the clear the pump is written again and the reset never adopted.
+def _fz_drift_run(fault):
+    """Writes by phase when the pump resets its hot-water set-point a minute after the write."""
+    c = _fz_coord(state="off")
+    _fz_settle(c, 0)
+    held = _pa.state_for(c)
+    held.retry["mode"] = _PA_T0
+    _fz_issues.set_issue(c.hass, _pa.ISSUE_IGNORED, True, placeholders={"detail": "x"})
+    if fault:
+        _fz_fault(c, "on", -20)
+    c.device("number.dhw_set", "53")
+    during = (_fz_settle(c, 1), dict(held.retry), _fz_issue(c, _pa.ISSUE_IGNORED), held.space_before)
+    _fz_fault(c, "off", 2)
+    after = [w for m in range(3, 9) for w in _fz_settle(c, m)]
+    return during, after, c.set_modes
+
+
+_fz_drift = _fz_drift_run(True)
+_fz_drift_null = _fz_drift_run(False)
+R.check("drift under the hold is not re-sent, and the retry and the ignored-write warning are dropped",
+        _fz_drift[0] == ([], {}, [], None), f"{_fz_drift[0]}")
+R.check("after the clear the pump's reset set-point is written back, never adopted",
+        ("number", "set_value", 48) in _fz_drift[1] and _fz_drift[2] == [], f"{_fz_drift[1:]}")
+R.check("null control: with no fault the same reset is written back at once",
+        ("number", "set_value", 48) in _fz_drift_null[0][0], f"{_fz_drift_null[0]}")
+
+# 4. The switch gate: an OFF is left and marked held; an ON passes.
+_fz_g = _fz_coord(since=-30)
+_fz_gs = _pa.ArbiterState()
+_sa_dt.freeze(_PA_T0)
+_fz_gate = (_fz.gate(_fz_g.entry, _fz_gs, _fz_g.arbiter_inputs(), False), _fz_gs.supply_held,
+            _fz.gate(_fz_g.entry, _pa.ArbiterState(), _fz_g.arbiter_inputs(), True),
+            _fz.gate(_fz_g.entry, _pa.ArbiterState(), _fz_g.arbiter_inputs(), None))
+_fz_gn = _fz_coord(since=-9)
+_fz_gns = _pa.ArbiterState()
+_fz_gate_null = (_fz.gate(_fz_gn.entry, _fz_gns, _fz_gn.arbiter_inputs(), False), _fz_gns.supply_held)
+_sa_dt.freeze(None)
+R.check("the switch gate leaves an OFF under the hold and marks it held for the step tick; ON and None pass",
+        _fz_gate == (None, True, True, None), f"{_fz_gate}")
+R.check("null control: the same OFF with the alarm on for 9 minutes passes, unmarked",
+        _fz_gate_null == (False, False), f"{_fz_gate_null}")
+
+
+# 4b. The real coordinator's gate (``_write_supply``), with the frost hold
+# latched (no outdoor reading): frost's switch-on passes the fault, frost's
+# leave stays a leave, and with frost opted out the fault leaves the OFF.
+async def _fz_frost(switch, frost=True, since=-30):
+    hass = FakeHass({"switch.hp": FakeState(switch, last_updated=_PA_T0 - timedelta(hours=1)),
+                     _FZ_FAULT: FakeState("on", last_updated=_PA_T0 + timedelta(minutes=since))})
+    coord = Coord(hass, FakeEntry(data={**_LC_DATA, "heat_pump_switch_entity": "switch.hp", "pump_duty_mode": "observe",
+                                        "heat_pump_fault_entity": _FZ_FAULT, "frost_hold": frost}))
+    coord._mode, coord._input_health, coord._weather_forecast = "auto", None, []
+    _sa_dt.freeze(_PA_T0)
+    try:
+        await coord._write_supply(False)
+    finally:
+        _sa_dt.freeze(None)
+    return [c[1] for c in hass.services.calls if c[0] == "switch"], _pa.state_for(coord).supply_held
+
+
+_fz_fr = [_asyncio.run(_fz_frost(*a)) for a in (("off",), ("on",), ("on", False), ("on", False, -9))]
+R.check("fault over frost in _write_supply: frost's switch-on passes, its leave stays a leave, opted out the OFF is left; "
+        "null control: a 9-minute alarm writes the OFF",
+        _fz_fr == [(["turn_on"], False), ([], False), ([], True), (["turn_off"], False)], f"{_fz_fr}")
+
+
+async def _fz_switch_run(fault):
+    """Switch calls by minute through the real coordinator: OFF at 06:00, the alarm clears at 06:03."""
+    ticks = []
+    armed = _sa_pa.async_track_time_interval
+    _sa_pa.async_track_time_interval = lambda _h, fn, _i: (ticks.append(fn), (lambda: None))[1]
+    hass = FakeHass({"switch.hp": FakeState("on", last_updated=_SA_T0 - timedelta(hours=1)),
+                     _FZ_FAULT: FakeState("on" if fault else "off", last_updated=_SA_T0 - timedelta(minutes=30))})
+    coord = Coord(hass, FakeEntry(data={**_LC_DATA, "heat_pump_switch_entity": "switch.hp", "pump_duty_mode": "observe",
+                                        "heat_pump_fault_entity": _FZ_FAULT}, entry_id=f"fh{next(_PA_IDS)}"))
+    coord._mode = "auto"
+    coord._optimization_result = _r11ar_plan("--", _SA_T0)  # a real result: #3897's step tick re-cuts it
+    out = {}
+    try:
+        for m in range(6):
+            now = _SA_T0 + timedelta(minutes=m)
+            _sa_dt.freeze(now)
+            coord._last_optimization = now
+            if m == 3:
+                hass.states.set(_FZ_FAULT, FakeState("off", last_updated=now))
+            if m == 0:
+                _sa_boost.adopt_plan(coord, {"heat_pump_on": False, "power": 0.0})
+                await coord._apply_action()
+            else:
+                for tick in list(ticks):
+                    await tick(now)
+            out[m] = [s for d, s, _d in hass.services.calls if d == "switch"]
+            hass.services.calls.clear()
+        out["cutoff_entry"] = _sa_ec.state_for(coord).wiring.entry is coord.entry
+    finally:
+        _sa_dt.freeze(None)
+        _sa_pa.async_track_time_interval = armed
+    return out
+
+
+_fz_sw = _asyncio.run(_fz_switch_run(True))
+_fz_sw_null = _asyncio.run(_fz_switch_run(False))
+R.check("the cycle's OFF under the hold is left, and the step tick writes it once the alarm clears",
+        _fz_sw[0] == [] and _fz_sw[1] == [] and _fz_sw[3] + _fz_sw[4] == ["turn_off"], f"{_fz_sw}")
+R.check("the cycle arms the early cut-off with its entry, the key of the fault latch",
+        _fz_sw["cutoff_entry"] is True, f"{_fz_sw}")
+R.check("null control: with no fault the cycle switches off at once",
+        _fz_sw_null[0] == ["turn_off"], f"{_fz_sw_null}")
+
+# 4b. A switch-on under the hold writes no mode ahead of it (``_lead_mode``).
+_fz_lead = _fz_coord(since=-30, switch="off")
+_fz_lead_null = _fz_coord(since=-30, switch="off", hold=False)
+_sa_dt.freeze(_PA_T0)
+for _fz_c in (_fz_lead, _fz_lead_null):
+    _pa_run(_fz_c, 0)
+    _fz_c.hass.services.calls.clear()
+    _asyncio.run(_pa._lead_mode(_fz_c, True))
+_sa_dt.freeze(None)
+R.check("a switch-on under the hold writes no mode ahead of it", _fz_lead.writes() == [], f"{_fz_lead.writes()}")
+R.check("null control: with the option off the same switch-on writes the step's mode first",
+        [w[0] for w in _fz_lead_null.writes()] == ["select"], f"{_fz_lead_null.writes()}")
+
+
+# 5. The early cut-off does not switch a faulted pump off.
+def _fz_cut(fault_since, frost=False):
+    plan = SimpleNamespace(timestamps=[_PA_T0 + timedelta(minutes=15 * i) for i in range(8)],
+                           power_schedule=[1.5] * 8, dhw_power_schedule=[0.0] * 8,
+                           room_temp_trajectory=[21.0] * 9, duty_floor_kw=None)
+    hass = FakeHass({"switch.hp": FakeState("on", last_updated=_PA_T0 - timedelta(hours=1)),
+                     "sensor.room": FakeState("21.0"),
+                     _FZ_FAULT: FakeState("on", last_updated=_PA_T0 + timedelta(minutes=fault_since))})
+    hass.async_create_task = lambda coro: _asyncio.run(coro)
+    held, entry = _sa_ec.CutoffState(), _pa_entry(entry_id=f"fh{next(_PA_IDS)}")
+    inp = _pa.ArbiterInputs(
+        hass=hass, config={"indoor_temp_entity": "sensor.room", "heat_pump_switch_entity": "switch.hp",
+                           "optimization_interval": 30, "heat_pump_fault_entity": _FZ_FAULT},
+        mode=_PA_AUTO, plan=plan, plan_stale=False, entry_released=False,
+        state=SimpleNamespace(dhw_temperature=50.0, lower_floor_temperature=21.0),
+        thermal=None, params=SimpleNamespace(dhw_enabled=False, two_zone_enabled=False),
+        action={"heat_pump_on": True}, measured_power_kw=None, disinfecting=False, entry=entry,
+        opt_config=SimpleNamespace(get_comfort_temp=lambda hour, when=None: 21.0))
+    _sa_dt.freeze(_PA_T0)
+    _asyncio.run(_sa_ec.arm(held, lambda: inp, _sa_boost.BoostState(), lambda _f: None, _PA_T0, entry=entry, frost_off=lambda: frost))
+    _sa_dt.freeze(_PA_T0 + timedelta(minutes=12))
+    _sa_ec.on_room_event(held, held.wiring, SimpleNamespace(data={"new_state": FakeState("22.5", unit="°C")}))
+    _sa_dt.freeze(None)
+    return [c[1] for c in hass.services.calls], held.last_held
+
+
+_fz_ec = _fz_cut(-30)
+_fz_ec_null = _fz_cut(5)
+R.check("a warm room under the hold does not cut the pump", _fz_ec == ([], "fault"), f"{_fz_ec}")
+R.check("null control: the alarm on for 7 minutes, the same reading cuts", _fz_ec_null[0] == ["turn_off"], f"{_fz_ec_null}")
+_fz_ec_frost = (_fz_cut(-30, frost=True), _fz_cut(5, frost=True))
+R.check("with a frost hold too, the fault is consulted first; null control: a 7-minute alarm leaves it to frost_hold",
+        _fz_ec_frost == (([], "fault"), ([], "frost_hold")), f"{_fz_ec_frost}")
+
+
+# 6. Every displace (cycle, peak-guard engage and release) goes through
+# ``heat_curve.publish``: nothing is sent under the hold.
+def _fz_publish(fault_since, released=False):
+    hass = FakeHass({_FZ_FAULT: FakeState("on", last_updated=_PA_T0 + timedelta(minutes=fault_since))})
+    cfg = EntryConfig.from_mapping({"heat_pump_fault_entity": _FZ_FAULT,
+                                    "ecl110_displace_set_topic": "ecl/displace/set"})
+    entry = _pa_entry(entry_id=f"fh{next(_PA_IDS)}")
+    _sa_dt.freeze(_PA_T0)
+    _asyncio.run(_fz_hc.publish(hass, entry, cfg, -3, {"displace": -3}, released=released))
+    _sa_dt.freeze(None)
+    return [c[0] for c in hass.services.calls], [i[1] for i in getattr(hass, "issues", [])]
+
+
+_fz_pub = _fz_publish(-30)
+_fz_pub_null = _fz_publish(-5)
+_fz_pub_rel = _fz_publish(-30, released=True)
+R.check("a displace under the hold is not published", _fz_pub == ([], [_fz.ISSUE]), f"{_fz_pub}")
+R.check("null control: the alarm on for 5 minutes, the displace is published",
+        "mqtt" in _fz_pub_null[0] and _fz_pub_null[1] == [], f"{_fz_pub_null}")
+R.check("an unloaded entry's displace raises no fault repair", _fz_pub_rel[1] == [], f"{_fz_pub_rel}")
+
+_fz_fq = _freq_coord(mode="control")
+_fz_fq_null = _freq_coord(mode="control")
+_fz.holding(_fz_fq.entry, FakeHass({_FZ_FAULT: FakeState("on", last_updated=_PA_T0)}),
+            {"heat_pump_fault_entity": _FZ_FAULT}, off=False, now=_PA_T0 + timedelta(minutes=11))
+_fz_fq_read = []
+for _fz_c in (_fz_fq, _fz_fq_null):
+    _fz_c.hass.states.set("number.freq", FakeState("45"))  # an entity HA delivers to (#3897's delivers_to guard)
+    _fz_c._freq_entity_reading =lambda c=_fz_c: (_fz_fq_read.append(c), (None, 0.0, 0.0, "number"))[1]
+    _asyncio.run(_fz_c._command_frequency())
+R.check("the compressor frequency is not commanded under the hold: the guard returns before the target is read",
+        _fz_fq not in _fz_fq_read, f"{len(_fz_fq_read)}")
+R.check("null control: the same control-stage coordinator with no latch goes on to read its target",
+        _fz_fq_null in _fz_fq_read, f"{len(_fz_fq_read)}")
+
+
+# 7. The latch: Off -> On and a reload hold at once on an old fault; an
+# unusable reading never starts a hold and never ends one.
+def _fz_latch(states, steps, entity=_FZ_FAULT, hold=True):
+    """``holding`` at each (minute, off, state-or-None) step; the state, given, is set first."""
+    hass = FakeHass(states)
+    entry = _pa_entry(entry_id=f"fh{next(_PA_IDS)}")
+    cfg = {"heat_pump_fault_entity": entity, "fault_hold": hold}
+    out = []
+    for minute, off, state in steps:
+        if state is not None:
+            hass.states.set(entity, state)
+        out.append(_fz.holding(entry, hass, cfg, off=off, now=_PA_T0 + timedelta(minutes=minute)))
+    return out, [i[1] for i in getattr(hass, "issues", [])], entry
+
+
+_fz_on70 = FakeState("on", last_updated=_PA_T0 - timedelta(minutes=70))
+_fz_r2 = _fz_latch({_FZ_FAULT: _fz_on70}, [(0, False, None), (1, True, None), (2, False, None)])
+_fz_reload = _fz_latch({_FZ_FAULT: _fz_on70}, [(0, False, None)])
+R.check("a fault on for 70 minutes on an on-change source holds at the first consult, after Off -> On and after a reload",
+        _fz_r2[0] == [True, False, True] and _fz_reload[0] == [True], f"{_fz_r2[0]} {_fz_reload[0]}")
+R.check("null control: the same source reading off holds at no consult",
+        _fz_latch({_FZ_FAULT: FakeState("off", last_updated=_PA_T0 - timedelta(minutes=70))},
+                  [(0, False, None), (2, False, None)])[0] == [False, False])
+_fz_unus = {
+    word: _fz_latch({}, [(0, False, FakeState("on", last_updated=_PA_T0)), (5, False, FakeState(word, last_updated=_PA_T0 + timedelta(minutes=5))),
+                         (12, False, None), (13, False, FakeState("on", last_updated=_PA_T0 + timedelta(minutes=13)))])[0]
+    for word in ("unavailable", "unknown")
+}
+R.check("unavailable and unknown keep the latch's start: the hold comes at minute 10 of the first on, not the second",
+        all(v == [False, False, True, True] for v in _fz_unus.values()), f"{_fz_unus}")
+_fz_unus_end = {
+    word: _fz_latch({_FZ_FAULT: _fz_on70}, [(0, False, None), (1, False, FakeState(word, last_updated=_PA_T0 + timedelta(minutes=1)))])[0]
+    for word in ("unavailable", "unknown")
+}
+R.check("an unusable reading never ends an active hold", all(v == [True, True] for v in _fz_unus_end.values()), f"{_fz_unus_end}")
+_fz_status = _fz_latch({"sensor.pump_status": FakeState("heating", last_updated=_PA_T0 - timedelta(hours=2))},
+                       [(0, False, None)], entity="sensor.pump_status")[0]
+_fz_unav = _fz_latch({_FZ_FAULT: FakeState("unavailable", last_updated=_PA_T0 - timedelta(hours=2))}, [(0, False, None)])[0]
+R.check("a status word that is not a flag, and an unavailable alarm, never start a hold",
+        _fz_status == [False] and _fz_unav == [False], f"{_fz_status} {_fz_unav}")
+_fz_edge = [_fz_latch({_FZ_FAULT: FakeState("on", last_updated=_PA_T0 - _fz.FAULT_HOLD_AFTER + timedelta(seconds=d))},
+                      [(0, False, None)])[0][0] for d in (0, 1)]
+R.check("the hold starts exactly at FAULT_HOLD_AFTER and not a second before it", _fz_edge == [True, False], f"{_fz_edge}")
+_fz_skew = _fz_latch({}, [(0, False, FakeState("on", last_updated=_PA_T0 + timedelta(minutes=5))), (10, False, None)])[0]
+R.check("a fault stamp ahead of the consult is bounded to it: the hold starts 10 minutes after the first legible on",
+        _fz_skew == [False, True], f"{_fz_skew}")
+R.check("a legible off ends the hold",
+        _fz_latch({_FZ_FAULT: _fz_on70}, [(0, False, None), (1, False, FakeState("off", last_updated=_PA_T0 + timedelta(minutes=1)))])[0] == [True, False])
+
+# 8. The repair: raised on the rising edge, cleared on the falling edge, at Off and at unload.
+_fz_rep = {}
+for _fz_name, _fz_steps in (("rise", [(0, False, None)]),
+                            ("fall", [(0, False, None), (1, False, FakeState("off", last_updated=_PA_T0 + timedelta(minutes=1)))]),
+                            ("off", [(0, False, None), (1, True, None)])):
+    _fz_rep[_fz_name] = _fz_latch({_FZ_FAULT: _fz_on70}, _fz_steps)[1]
+_fz_unl_hass = FakeHass({_FZ_FAULT: _fz_on70})
+_fz_unl_entry = _pa_entry(entry_id=f"fh{next(_PA_IDS)}")
+_fz.holding(_fz_unl_entry, _fz_unl_hass, {"heat_pump_fault_entity": _FZ_FAULT}, off=False, now=_PA_T0)
+_fz_rep["unload"] = (_fz.release(_fz_unl_hass, _fz_unl_entry), [i[1] for i in getattr(_fz_unl_hass, "issues", [])])
+_fz_relh = FakeHass({_FZ_FAULT: _fz_on70})
+_fz_rep["released"] = (_fz.holding(_pa_entry(entry_id="fhrel"), _fz_relh, {"heat_pump_fault_entity": _FZ_FAULT},
+                                   off=False, released=True, now=_PA_T0), getattr(_fz_relh, "issues", []))
+_fz_rep["nine"] = _fz_latch({_FZ_FAULT: FakeState("on", last_updated=_PA_T0 - timedelta(minutes=9))}, [(0, False, None)])[1]
+R.check("the fault repair is raised on the hold's rising edge", _fz_rep["rise"] == [_fz.ISSUE], f"{_fz_rep}")
+R.check("and cleared on its falling edge, at Off and at unload",
+        _fz_rep["fall"] == [] and _fz_rep["off"] == [] and _fz_rep["unload"] == (True, []), f"{_fz_rep}")
+R.check("an unloaded entry and a 9-minute fault raise none",
+        _fz_rep["released"] == (False, []) and _fz_rep["nine"] == [], f"{_fz_rep}")
+_fz_two = FakeHass({_FZ_FAULT: _fz_on70})
+_fz_e1, _fz_e2 = _pa_entry(entry_id="fh2a"), _pa_entry(entry_id="fh2b")
+for _fz_e in (_fz_e1, _fz_e2):
+    _fz.holding(_fz_e, _fz_two, {"heat_pump_fault_entity": _FZ_FAULT}, off=False, now=_PA_T0)
+_fz.holding(_fz_e1, _fz_two, {"heat_pump_fault_entity": _FZ_FAULT}, off=True, now=_PA_T0)
+_fz_two_kept = [i[1] for i in getattr(_fz_two, "issues", [])]
+_fz.holding(_fz_e2, _fz_two, {"heat_pump_fault_entity": _FZ_FAULT}, off=True, now=_PA_T0)
+R.check("the one domain-wide repair stays while another entry still holds, and goes with the last",
+        _fz_two_kept == [_fz.ISSUE] and getattr(_fz_two, "issues", []) == [], f"{_fz_two_kept}")
+
+# 9. The ledger: a step in which any pass held is device-fault; a short fault
+# keeps today's verdict; the onset step keeps its own.
+def _fz_ledger(since, duty="observe", duties="dsds", state="on", onset=None, clear=None):
+    """Verdicts over an hour of passes; ``onset``/``clear``: the alarm turns on/off at that minute."""
+    c = _fz_coord(since=since, duties=duties, duty=duty, state="off" if onset is not None else state)
+    for m in range(0, 61):
+        if m == onset:
+            _fz_fault(c, "on", m)
+        if m == clear:
+            _fz_fault(c, "off", m)
+        _pa_run(c, m)
+    return [r["verdict"] for r in _pa.state_for(c).log]
+
+
+_fz_lg = _fz_ledger(-30)
+_fz_lg_short = _fz_ledger(-30, state="off")
+_fz_lg_onset = _fz_ledger(-30, onset=10)
+R.check("every held step of the ledger is device-fault (hot water, space)",
+        _fz_lg == ["device-fault"] * 4, f"{_fz_lg}")
+R.check("null control: the same steps with no fault keep today's verdicts",
+        "device-fault" not in _fz_lg_short and len(_fz_lg_short) == 4, f"{_fz_lg_short}")
+R.check("the step in which a fault began keeps its own verdict; the next is device-fault",
+        _fz_lg_onset[0] == _fz_lg_short[0] and _fz_lg_onset[1:] == ["device-fault"] * 3, f"{_fz_lg_onset}")
+_fz_lg_clear = _fz_ledger(-30, clear=20)
+R.check("a step whose fault clears inside it stays device-fault: any held pass marks the step",
+        _fz_lg_clear[:2] == ["device-fault"] * 2 and _fz_lg_clear[2:] == _fz_lg_short[2:], f"{_fz_lg_clear}")
+_fz_row = {"start": _PA_T0, "planned": "both", "tank": 50.0, "measured": True, "ran": True, "dhw_mode": True}
+_fz_vd = [_fz_dl.step_verdict({**_fz_row, **mark}, 50.0)["verdict"]
+          for mark in ({"faulted": True}, {"faulted": True, "frost": True}, {"frost": True}, {})]
+R.check("device-fault is decided before every other verdict, a both step and a frost hold included",
+        _fz_vd == ["device-fault", "device-fault", "frost-hold", "delivered"], f"{_fz_vd}")
+
+# 9b. The diagnostics download carries the latch (``diagnostics._VIEWS``).
+from heatpump_optimizer import diagnostics as _fz_diag  # noqa: E402
+_fz_dv = dict(_fz_diag._VIEWS).get("fault_hold")
+_fz_dvc = _fz_coord(since=-30)
+_pa_run(_fz_dvc, 0)
+_fz_dv_null = _fz_coord(state="off")
+_pa_run(_fz_dv_null, 0)
+R.check("the diagnostics download shows the fault latch under fault_hold",
+        _fz_dv is not None and _fz_dv(_fz_dvc)["holding"] is True and _fz_dv(_fz_dv_null)["holding"] is False,
+        f"{_fz_dv and (_fz_dv(_fz_dvc), _fz_dv(_fz_dv_null))}")
+
+# 10. Duty off: the cycle's consult still moves the latch, so the switch,
+# the cut-off, the frequency and the curve are held there too.
+_fz_doff = _fz_coord(since=-30, duty="off")
+_pa_run(_fz_doff, 0)
+_fz_doff_null = _fz_coord(since=-30, duty="off", hold=False)
+_pa_run(_fz_doff_null, 0)
+R.check("with duty off a pass still latches the fault", _fz.held(_fz_doff.entry) and not _fz.held(_fz_doff_null.entry))
+
+# 11. A numeric bitmap holds like the binary alarm; zero does not.
+_fz_bits = {raw: _fz_latch({"sensor.fault_code": FakeState(raw, last_updated=_PA_T0 - timedelta(minutes=30))},
+                           [(0, False, None)], entity="sensor.fault_code")[0] for raw in ("3", "0")}
+R.check("a raw fault bitmap holds on non-zero and not on zero", _fz_bits == {"3": [True], "0": [False]}, f"{_fz_bits}")
+
+# 12. The off restore's baseline row (``pump_arbiter._release_row``) is not
+# written into a faulted pump at unload: it stays owed. Off ends the hold, so
+# entering Off hands the row back at once, as with no fault. The space
+# set-point's own restore is not the row and still runs (the design's
+# unload-row carry).
+def _fz_row_writes(c):
+    """The row's writes (mode select, hot-water set-point): every pump write but the space set-point's."""
+    return [(d, (data or {}).get("entity_id"), (data or {}).get("option", (data or {}).get("value")))
+            for d, _s, data in c.hass.services.calls
+            if d in ("select", "number", "switch") and (data or {}).get("entity_id") != "number.water_set"]
+
+
+def _fz_handback(fault, how):
+    """(row writes, latch held) of the hand-back after a written control pass; the alarm on 30 minutes when ``fault``."""
+    c = _fz_coord(state="off")
+    _pa_run(c, 0)
+    if fault:
+        _fz_fault(c, "on", -30)
+    _pa_run(c, 1)
+    c.hass.services.calls.clear()
+    _sa_dt.freeze(_PA_T0 + timedelta(minutes=2))
+    try:
+        if how == "unload":
+            _pa_unload(c)
+            return _fz_row_writes(c), _fz.held(c.entry)
+        _pa_enter_off(c)
+        at_change = _fz_row_writes(c)
+        _pa_run(c, 2)  # Off's own pass: its consult clears the latch
+        return at_change, _fz.held(c.entry)
+    finally:
+        _sa_dt.freeze(None)
+
+
+_fz_unl, _fz_unl_null = _fz_handback(True, "unload"), _fz_handback(False, "unload")
+R.check("unload under the hold writes no baseline row, and drops the latch", _fz_unl == ([], False), f"{_fz_unl}")
+R.check("null control: unload with no fault writes the baseline row", bool(_fz_unl_null[0]), f"{_fz_unl_null}")
+
+
+def _fz_reunload(consult):
+    """Row writes of an unload restore after an unload under the hold, the alarm since cleared;
+    the entry consulted again first (set up afresh) when ``consult``."""
+    c = _fz_coord(state="off")
+    _pa_run(c, 0)
+    _fz_fault(c, "on", -30)
+    _pa_run(c, 1)
+    _sa_dt.freeze(_PA_T0 + timedelta(minutes=2))
+    try:
+        _pa_unload(c)
+        _fz_fault(c, "off", 1)
+        if consult:
+            _fz.holding(c.entry, c.hass, c._config, off=False)
+        c.hass.services.calls.clear()
+        _pa_aio.run(_pa_orr.async_restore(c.hass, c.entry, c._config, "unload"))
+        return _fz_row_writes(c)
+    finally:
+        _sa_dt.freeze(None)
+
+
+_fz_reu, _fz_reu_null = _fz_reunload(True), _fz_reunload(False)
+R.check("the unload's held mark lasts only until the entry's next consult: the next unload writes the owed row",
+        bool(_fz_reu), f"{_fz_reu}")
+R.check("null control: with no consult between them the mark holds and the row stays owed",
+        _fz_reu_null == [], f"{_fz_reu_null}")
+_fz_off, _fz_off_null = _fz_handback(True, "off"), _fz_handback(False, "off")
+R.check("Off ends the hold: entering Off under it writes the baseline row at the mode change, and Off's pass clears the latch",
+        bool(_fz_off[0]) and _fz_off[0] == _fz_off_null[0] and _fz_off[1] is False, f"{_fz_off} vs {_fz_off_null}")
+R.check("null control: with no fault the same mode change writes the baseline row",
+        bool(_fz_off_null[0]), f"{_fz_off_null}")
+
+
+# 12b. A stale plan's hand-back (``off_restore.async_cycle``'s stale half:
+# supply on, frequency and valve back) is an actuation: under the hold the
+# cycle restores nothing, and the keys stay armed for after the clear.
+async def _fz_stale_scn(fault):
+    hass = _r11ar_hass()
+    hass.states.set(_FZ_FAULT, FakeState("off", last_updated=_R11AR_T0 - timedelta(hours=2)))
+    entry = _r11ar_Entry(data={**_r11ar_config(), "heat_pump_fault_entity": _FZ_FAULT},
+                         entry_id=f"fhst_{next(_R11AR_IDS)}")
+    c = _r11ar_coord(hass, entry)
+    await _r11ar_drive(c)
+    now = _R11AR_T0 + timedelta(minutes=61)
+    if fault:
+        hass.states.set(_FZ_FAULT, FakeState("on", last_updated=now - timedelta(minutes=30)))
+    _r11ar_dt.freeze(now)
+    c._last_optimization = now - timedelta(hours=10)
+    await c._apply_action()
+    calls = _r11ar_settle(hass)
+    _r11ar_dt.freeze(None)
+    return c._plan_is_stale(), {e: _r11ar_n(calls, e) for e in _R11AR_FOUR[:3]}, _fz.held(entry)
+
+
+_fz_st = _r11ar_aio.run(_fz_stale_scn(True))
+_fz_st_null = _r11ar_aio.run(_fz_stale_scn(False))
+R.check("a stale plan under the hold hands nothing back: no supply, frequency or valve write",
+        _fz_st[0] is True and _fz_st[2] is True and set(_fz_st[1].values()) == {0}, f"{_fz_st!r}")
+R.check("null control: the same stale cycle with no fault writes the supply switch back",
+        _fz_st_null[0] is True and _fz_st_null[1]["switch.hp"] == 1, f"{_fz_st_null!r}")
+
+# 13. The opt-out: no hold, no repair over a 60-minute fault.
+_fz_opt = _fz_latch({_FZ_FAULT: FakeState("on", last_updated=_PA_T0 - timedelta(minutes=60))},
+                    [(0, False, None), (30, False, None)], hold=False)
+R.check("fault_hold off: a 60-minute fault holds nothing and raises nothing", _fz_opt[:2] == ([False, False], []), f"{_fz_opt[:2]}")
+_fz_optc = _fz_coord(since=-60, hold=False)
+_pa_run(_fz_optc, 0)
+R.check("fault_hold off: the control pass writes as today", bool(_fz_pump_writes(_fz_optc)))
+
+# 14. The option: offered beside the fault alarm, on by default, translated.
+from heatpump_optimizer import config_flow as _fz_cf  # noqa: E402
+_fz_rows = [f for f in _fz_cf._OPTION_FIELDS if f.key == "fault_hold"]
+R.check("the options flow offers fault_hold on the pump page, on by default, after the fault alarm and its fault text",
+        len(_fz_rows) == 1 and _fz_rows[0].default is True and _fz_rows[0].step == "entities_pump"
+        and [f.key for f in _fz_cf._OPTION_FIELDS].index("fault_hold")
+        == [f.key for f in _fz_cf._OPTION_FIELDS].index("heat_pump_fault_text_entities") + 1,
+        f"{_fz_rows}")
+_fz_tr = {}
+for _fz_lang in ("en", "sv", "de"):
+    _fz_doc = _json.loads((_Path(_fz_cf.__file__).parent / "translations" / f"{_fz_lang}.json").read_text(encoding="utf-8"))
+    _fz_tr[_fz_lang] = (bool(_fz_doc["options"]["step"]["entities_pump"]["data"].get("fault_hold")),
+                        set(_fz_doc["issues"].get(_fz.ISSUE, {})) == {"title", "description"})
+R.check("the option and the repair are translated in every shipped language",
+        _fz_tr == {k: (True, True) for k in ("en", "sv", "de")}, f"{_fz_tr}")
+
+# 15. Each call site hands the latch its own Off and unload: the checks above
+# drive ``holding`` directly, so these drive ``consult`` (through
+# ``pump_arbiter.apply``) and ``heat_curve.publish`` with the pass's own state.
+_fz_cs_rel = _fz_coord(since=-30)
+_fz_cs_rel._entry_released = True
+_pa_run(_fz_cs_rel, 0)
+_fz_cs_rel_null = _fz_coord(since=-30)
+_pa_run(_fz_cs_rel_null, 0)
+R.check("a pass queued before the unload (entry_released) with a 30-minute fault raises no fault repair",
+        _fz_issue(_fz_cs_rel) == [], f"{_fz_issue(_fz_cs_rel)}")
+R.check("null control: the same pass on a loaded entry raises the fault repair",
+        len(_fz_issue(_fz_cs_rel_null)) == 1, f"{_fz_issue(_fz_cs_rel_null)}")
+
+
+def _fz_then(mode):
+    """(held, repairs) after a held pass, then one more pass in ``mode``."""
+    c = _fz_coord(since=-30)
+    _pa_run(c, 0)
+    c._mode = mode
+    _pa_run(c, 1)
+    return _fz.held(c.entry), len(_fz_issue(c))
+
+
+_fz_cs_off = _fz_then(_PA_OFF)
+_fz_cs_off_null = _fz_then(_PA_AUTO)
+R.check("an Optimizer Off pass after a held pass clears the latch and the fault repair",
+        _fz_cs_off == (False, 0), f"{_fz_cs_off}")
+R.check("null control: the same next pass in auto keeps the latch and the repair",
+        _fz_cs_off_null == (True, 1), f"{_fz_cs_off_null}")
+
+
+def _fz_publish_then(mode_off):
+    """Calls, latch and repairs of a publish after a held one, the second at ``mode_off``."""
+    hass = FakeHass({_FZ_FAULT: FakeState("on", last_updated=_PA_T0 - timedelta(minutes=30))})
+    cfg = EntryConfig.from_mapping({"heat_pump_fault_entity": _FZ_FAULT,
+                                    "ecl110_displace_set_topic": "ecl/displace/set"})
+    entry = _pa_entry(entry_id=f"fh{next(_PA_IDS)}")
+    _sa_dt.freeze(_PA_T0)
+    try:
+        _asyncio.run(_fz_hc.publish(hass, entry, cfg, -3, {"displace": -3}))
+        first = ([c[0] for c in hass.services.calls], _fz.held(entry))
+        _asyncio.run(_fz_hc.publish(hass, entry, cfg, 0, {"displace": 0}, mode_off=mode_off))
+    finally:
+        _sa_dt.freeze(None)
+    return first, ([c[0] for c in hass.services.calls], _fz.held(entry), [i[1] for i in getattr(hass, "issues", [])])
+
+
+_fz_cs_pub = _fz_publish_then(True)
+_fz_cs_pub_null = _fz_publish_then(False)
+R.check("the Off displace under a held latch is published, and clears the latch and the fault repair",
+        _fz_cs_pub == (([], True), (["mqtt"], False, [])), f"{_fz_cs_pub}")
+R.check("null control: the same second displace outside Off is not published and the hold stays",
+        _fz_cs_pub_null == (([], True), ([], True, [_fz.ISSUE])), f"{_fz_cs_pub_null}")
+
+_fz_dv_since = {m: _fz_coord(since=m) for m in (-30, -45)}
+for _fz_c in _fz_dv_since.values():
+    _pa_run(_fz_c, 0)
+_fz_dv_since = {m: _fz_dv(c)["since"] for m, c in _fz_dv_since.items()}
+R.check("the diagnostics row's since is the latch's start, the alarm's last change",
+        _fz_dv_since == {m: (_PA_T0 + timedelta(minutes=m)).isoformat() for m in (-30, -45)}, f"{_fz_dv_since}")
+R.check("null control: with no fault the diagnostics row's since is empty",
+        _fz_dv(_fz_dv_null)["since"] is None, f"{_fz_dv(_fz_dv_null)}")
+
+
 R.section("R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on")
-# The supply gate's last stage (``frost_hold.gate``): below the threshold
+# The supply gate's frost stage (``frost_hold.gate``): below the threshold
 # (+2 °C by default), or with no outdoor reading, an OFF the integration would
 # write becomes a hold. Every check carries its null control: the same input
 # with the option off, or on the warm side of the latch, gives today's OFF.
@@ -92012,7 +92613,7 @@ def _fh_cut(frost):
         state=SimpleNamespace(outdoor_temperature=0.0), thermal=None, params=None, action={},
         measured_power_kw=None, disinfecting=False)
     held = _fh_ec.CutoffState(cycle_end=_SA_T0 + timedelta(hours=1))
-    wiring = _fh_ec.CutoffInputs(lambda: inp, _sh_none, lambda: frost)
+    wiring = _fh_ec.CutoffInputs(lambda: inp, _sh_none, _pa_entry(entry_id="fh-cut"), lambda: frost)
     real_exempt, real_threshold = _fh_ec._exempt, _fh_ec.threshold
     _fh_ec._exempt, _fh_ec.threshold = (lambda *_a: None), (lambda *_a: 21.0)
     try:
@@ -92128,11 +92729,11 @@ R.check(
 )
 # The cut-off's wiring defaults to no hold: an arm with no frost answer cuts as before.
 _fh_arm_held = _fh_ec.CutoffState()
-_asyncio.run(_fh_ec.arm(_fh_arm_held, lambda: _fh_inp(-3.0), _sh_none, lambda _f: None, _SA_T0))
+_asyncio.run(_fh_ec.arm(_fh_arm_held, lambda: _fh_inp(-3.0), _sh_none, lambda _f: None, _SA_T0, entry=_pa_entry(entry_id="fh-arm")))
 R.check(
     "frost hold: an early cut-off armed or wired with no frost answer never holds",
     _fh_arm_held.wiring.frost_off() is False
-    and _fh_ec.CutoffInputs(lambda: _fh_inp(-3.0), _sh_none).frost_off() is False,
+    and _fh_ec.CutoffInputs(lambda: _fh_inp(-3.0), _sh_none, _pa_entry(entry_id="fh-wire")).frost_off() is False,
     f"{_fh_arm_held.wiring}",
 )
 
diff --git a/tests/features_frozen_budgets.json b/tests/features_frozen_budgets.json
index 9bc629d093..c20a09411a 100644
--- a/tests/features_frozen_budgets.json
+++ b/tests/features_frozen_budgets.json
@@ -1,5 +1,5 @@
 {
- "lines": 106526,
+ "lines": 107127,
  "seam_pins": {},
  "spans": [
   "Input staleness watchdog (item 12)",
@@ -239,6 +239,7 @@
   "supply switch at step boundaries (#2492, R10-SAV-ACTUATION)",
   "supply switch: the cycle writes the step it lands in",
   "supply switch: minimum run and pause, restart",
+  "R11-OWNER-FAULT-HOLD: a latched fault suspends actuation (#3856)",
   "R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on",
   "duty-switch restart learning, part A (design duty-switch-restart-learning)",
   "R10-CEILING-PROBE: the experiment's step reaches the pump; the ceiling store",
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 6eb97c7aa6..d92821e24f 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -667,6 +667,36 @@ R.check(
     str(_ml_t2f),
 )
 
+# T2x (R11-OWNER-MODE-LEGS carry 0 to R11-OWNER-FAULT-HOLD, built here because #3872 merges second): a fault hold
+# standing over a hot-water leg younger than its minimum writes nothing, so the hold wins over the leg. The alarm has
+# been on since 23:50:30, so ``fault_hold`` latches at 00:00:30, one pass after the leg starts. Every number is invented.
+_ML_FAULT = {**_ML_ON, "fault_hold": True, "heat_pump_fault_entity": "binary_sensor.pump_fault"}
+
+
+def _ml_fault(state, clears_at=None):
+    def hook(c, s):
+        if s == 0:
+            c.hass.states.set("binary_sensor.pump_fault", FakeState(state, last_updated=_DS_T0 - timedelta(seconds=570)))
+        if clears_at is not None and s == clears_at:
+            c.hass.states.set("binary_sensor.pump_fault", FakeState("off", last_updated=_DS_T0 + timedelta(seconds=s)))
+    return hook
+
+
+_ml_t2x = {
+    "fault": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FAULT, hook=_ml_fault("on")),
+    "no fault": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FAULT, hook=_ml_fault("off")),
+    "fault clears at 00:05": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FAULT, hook=_ml_fault("on", 300)),
+}
+R.check(
+    "T2x, a fault hold standing from 00:00:30 over a 1-min hot-water leg writes no mode, not even Heating at 00:10 "
+    "when the leg's minimum ends; null controls, the same re-solve with no fault switches at 00:10, and a fault "
+    "clearing at 00:05 hands the still-young leg back to its minimum, Heating at 00:10",
+    _ml_t2x == {"fault": [(0, _ML_D)], "no fault": [(0, _ML_D), (600, _ML_H)],
+                "fault clears at 00:05": [(0, _ML_D), (600, _ML_H)]},
+    str(_ml_t2x),
+)
+
+
 # --- R11-SEAM-inputs-freshness: age and expiry of live inputs ---
 R.section("R11-SEAM-inputs-freshness: the entry's reader, its clock, and live-input expiry")
 # The fixtures this span's checks read from tests/features.py, rebuilt here (a seam script shares no process with the frozen file).
@@ -1023,6 +1053,34 @@ R.check(
     f"{(_rb_e0, _rb_e1, _rb_e2, _rb_e3)}",
 )
 
+# R11-OWNER-FAULT-HOLD over that dedup: a displace the fault hold kept back was
+# never sent, so the first boundary after the clear still sends it. Null
+# control: the same boundary value with no fault in between is deduplicated.
+_RB_FAULT = "binary_sensor.pump_fault"
+
+
+def _rb_fault_seq(fault):
+    c = _rb_coord(**{_rb_set_key: "ecl110/displace/set", "heat_pump_fault_entity": _RB_FAULT})
+    sent = lambda: [d["payload"] for dom, svc, d in c.hass.services.calls if (dom, svc) == ("mqtt", "publish")]  # noqa: E731
+    now = _sa_dt.now()
+    c.hass.states.set(_RB_FAULT, FakeState("off", last_updated=now - _rb_td(hours=2)))
+    _rb_asyncio.run(c.async_publish_ecl110_command(5.0, True))
+    if fault:
+        c.hass.states.set(_RB_FAULT, FakeState("on", last_updated=now - _rb_td(minutes=30)))
+    _rb_asyncio.run(c.async_publish_ecl110_command(6.0, True, boundary=True))
+    c.hass.states.set(_RB_FAULT, FakeState("off", last_updated=now))
+    _rb_asyncio.run(c.async_publish_ecl110_command(6.0, True, boundary=True))
+    return sent()
+
+
+_rb_fh = {"fault": _rb_fault_seq(True), "no fault": _rb_fault_seq(False)}
+R.check(
+    "a boundary displace the fault hold kept back is sent at the first boundary after the clear; null control, "
+    "with no fault the same boundary value is sent once and then deduplicated",
+    _rb_fh == {"fault": ["5", "6"], "no fault": ["5", "6"]},
+    repr(_rb_fh),
+)
+
 # coordinator._cut_action: the re-cut (no optimizer) re-lays the boost overlay;
 # a cut by the cycle's optimizer leaves the overlay to the cycle.
 _rb_cut = _rb_coord()
diff --git a/tests/features_surface.py b/tests/features_surface.py
index 627cfdbce4..b6bffb7d98 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -1040,7 +1040,7 @@ _cr_now = datetime.now(timezone.utc)
 # A plan colder than any comfort target, so the target is what sets the threshold.
 _cr_ctx._optimization_result = _CrNS(timestamps=[_cr_now - timedelta(minutes=15), _cr_now + timedelta(minutes=15)],
                                      room_temp_trajectory=[5.0, 5.0, 5.0])
-_cr_aio.run(_cr_ec.arm(_cr_held_ec, _cr_ctx.arbiter_inputs, None, lambda _f: None))
+_cr_aio.run(_cr_ec.arm(_cr_held_ec, _cr_ctx.arbiter_inputs, None, lambda _f: None, entry=_cr_ctx.entry))
 
 
 def _cr_threshold():
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 29ff895764..ace9442bb4 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -67,6 +67,7 @@
 # v10.1.13: Checked actuator writes and live-input freshness. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
+config_flow # R11-OWNER-FAULT-HOLD (#3872): the pump-entities page gains the fault_hold option (a BooleanSelector, default on) beside the Fault alarm entity, so the seed, the seeded render and the plain render each gain the key; all three moved leaves are "present on one side only", ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture stores the option, so every other fixture is byte-identical to the merge base (env_drift.py --all, one environment), which is the null.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
diff --git a/tests/golden/config_flow.json b/tests/golden/config_flow.json
index dfe98eaea6..9806c9a393 100644
--- a/tests/golden/config_flow.json
+++ b/tests/golden/config_flow.json
@@ -1065,6 +1065,7 @@
   "ecl110_mqtt_retain": true,
   "external_heat_detection_enabled": true,
   "external_heat_entity": "sensor.seed_external_heat_entity",
+  "fault_hold": true,
   "floor_return_temp_entity": "sensor.seed_floor_return_temp_entity",
   "flow_curve_cop_enabled": true,
   "flow_meter_entity": "sensor.seed_flow_meter_entity",
@@ -2351,6 +2352,12 @@
     "required": "Optional",
     "selector": "EntitySelector"
    },
+   "fault_hold": {
+    "config": null,
+    "default": "True",
+    "required": "Optional",
+    "selector": "BooleanSelector"
+   },
    "heat_pump_backup_heater_entity": {
     "config": {
      "filter": "[{'domain': ['binary_sensor', 'switch', 'input_boolean', 'sensor']}]"
@@ -5139,6 +5146,12 @@
    "required": "Optional",
    "selector": "EntitySelector"
   },
+  "fault_hold": {
+   "config": null,
+   "default": "True",
+   "required": "Optional",
+   "selector": "BooleanSelector"
+  },
   "heat_pump_backup_heater_entity": {
    "config": {
     "filter": "[{'domain': ['binary_sensor', 'switch', 'input_boolean', 'sensor']}]"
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
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index b8c798a819..4a25cf72f1 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 17091,
+ "class_excess_loc": 17090,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 11,
  "max_cc": 44,
- "max_class_loc": 7652,
+ "max_class_loc": 7651,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21464,
+ "module_excess_loc": 21428,
  "name_kept_members": 38,
- "recorded_at": "da4b59e381fb5b23bdcd288ef8a9cd92c35a6904",
+ "recorded_at": "f2d001c5ba0ae6ac0b6dc89529a2d93b45a4d920",
  "seam_cut_total": 414,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
