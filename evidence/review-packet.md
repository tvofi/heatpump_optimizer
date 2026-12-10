# Review packet #4223
head: 4ae5f6d3f1676f85017347f9765e6c0ba5350634
base: 3fe682eb283976047bcb9c9900f2a87886bb389a

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: none

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4223's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 2008e13c: R11-OUTSIDE-DHW-RESTART-HEATING-CUT: R11-OUTSIDE-DHW-RESTART-HEATING-CUT resolved on origin/handoff/audit-r11-roster
NOTE body item fdea0996: R11-OUTSIDE-DHW-RESTART-HEATING-CUT: R11-OUTSIDE-DHW-RESTART-HEATING-CUT resolved on origin/handoff/audit-r11-roster
NOTE body item fde74ff7: R11-OUTSIDE-DHW-APPROACH-LEARNER: R11-OUTSIDE-DHW-APPROACH-LEARNER resolved on origin/handoff/audit-r11-roster
NOTE body item b77079c7: dismissed:red at the base, outside this diff's reach
CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub python3 tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         GOLDEN_MODE=drift PYTHONPATH=tests/hastub python3 tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/env_drift.py
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tools/audit/enumerate.py d12-cells | wc -l
             `tools/audit/enumerate.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head

FIGURES: 10 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.72d0a180.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.72d0a180.json
new file mode 100644
index 0000000000..78a4e52fbc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.72d0a180.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg BOOLOP 72d0a180",
+  "killed_by": "tests/features_plan.py",
+  "old": "        released = rec.leg_observed and duty not in (current, \"defrost\", None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`released = rec.leg_observed or duty not in (current, \"defrost\", None)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.76222989.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.76222989.json
new file mode 100644
index 0000000000..77d258fe02
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.76222989.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg BOOLOP 76222989",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if leg is not None and current is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if leg is not None or current is not None:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.CMP_BOUND.f0fae033.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.CMP_BOUND.f0fae033.json
new file mode 100644
index 0000000000..6faac40a4d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.CMP_BOUND.f0fae033.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg CMP_BOUND f0fae033",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if duty not in (\"space\", \"dhw\") or since is None or utc_elapsed_seconds(now, since) < 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if duty not in (\"space\", \"dhw\") or since is None or utc_elapsed_seconds(now, since) <= 0.0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.76222989.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.76222989.json
new file mode 100644
index 0000000000..0106df9318
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.76222989.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg GUARD_OFF 76222989",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if leg is not None and current is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.f0fae033.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.f0fae033.json
new file mode 100644
index 0000000000..7d72a5cb91
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.f0fae033.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg GUARD_OFF f0fae033",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if duty not in (\"space\", \"dhw\") or since is None or utc_elapsed_seconds(now, since) < 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.7a0e1eff.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.7a0e1eff.json
new file mode 100644
index 0000000000..8b15658959
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.7a0e1eff.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg RETURN_DEL 7a0e1eff",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return None if released else (current, leg[1], leg[2], False)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.832d459e.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.832d459e.json
new file mode 100644
index 0000000000..4d3c983049
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.832d459e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg RETURN_DEL 832d459e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return duty, since, None, True",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.31fb802e.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.31fb802e.json
deleted file mode 100644
index bdb42dbf4d..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.31fb802e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg GUARD_OFF 31fb802e",
-  "killed_by": "tests/features_plan.py",
-  "old": "    if rec.leg is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.a072cfb2.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.a072cfb2.json
new file mode 100644
index 0000000000..a4ac2be813
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.a072cfb2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg GUARD_OFF a072cfb2",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if leg is None or wanted not in (\"space\", \"dhw\") or leg[0] == wanted:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.b99e4db9.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.b99e4db9.json
deleted file mode 100644
index b8996903c7..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.b99e4db9.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg GUARD_OFF b99e4db9",
-  "killed_by": "tests/features_plan.py",
-  "old": "    if wanted not in (\"space\", \"dhw\") or current is None or current == wanted:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.536695c7.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.536695c7.json
new file mode 100644
index 0000000000..3288a7cf52
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.536695c7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg RETURN_DEL 536695c7",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return current",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=17."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.2b970c16.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.2b970c16.json
deleted file mode 100644
index d559c8cb80..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.2b970c16.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg RETURN_DEL 2b970c16",
-  "killed_by": "tests/features_plan.py",
-  "old": "    return _kept_leg(rec, duty, now, rule, legs[i:], start)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=69. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.c367d247.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.c367d247.json
new file mode 100644
index 0000000000..feeddac66a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.c367d247.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg RETURN_DEL c367d247",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return _kept_leg(rec, duty, now, rule, legs[i:], start, observed)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_mode.py/served_duty.RETURN_DEL.5d2f1fc7.json b/tests/mutation_ledger/killed_by/pump_mode.py/served_duty.RETURN_DEL.5d2f1fc7.json
new file mode 100644
index 0000000000..a134a1d85a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_mode.py/served_duty.RETURN_DEL.5d2f1fc7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_mode.py:served_duty RETURN_DEL 5d2f1fc7",
+  "killed_by": "tests/structure.py",
+  "old": "    return None if raw is None else _DUTY_WORDS.get(_fold(raw))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.BOOLOP.dfca782e.json b/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.BOOLOP.dfca782e.json
new file mode 100644
index 0000000000..f6b1caf442
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.BOOLOP.dfca782e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:observed_duty BOOLOP dfca782e",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return (duty, since) if dhw_enabled and duty is not None else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return (duty, since) if dhw_enabled or duty is not None else None`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.RETURN_DEL.dfca782e.json b/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.RETURN_DEL.dfca782e.json
new file mode 100644
index 0000000000..2148fcdfc4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.RETURN_DEL.dfca782e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:observed_duty RETURN_DEL dfca782e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return (duty, since) if dhw_enabled and duty is not None else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.BOOLOP.8b9ca8de.json b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.BOOLOP.8b9ca8de.json
new file mode 100644
index 0000000000..a7e78fcc17
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.BOOLOP.8b9ca8de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:read_duty BOOLOP 8b9ca8de",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not (reading.ok and reading.text):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not (reading.ok or reading.text):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.GUARD_OFF.8b9ca8de.json b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.GUARD_OFF.8b9ca8de.json
new file mode 100644
index 0000000000..311597a62e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.GUARD_OFF.8b9ca8de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:read_duty GUARD_OFF 8b9ca8de",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if not (reading.ok and reading.text):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.RETURN_DEL.59a560a8.json b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.RETURN_DEL.59a560a8.json
new file mode 100644
index 0000000000..e58704b02b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.RETURN_DEL.59a560a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:read_duty RETURN_DEL 59a560a8",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return pump_mode.served_duty(reading.text), getattr(state, \"last_changed\", None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/with_dhw_under_way.GUARD_OFF.16420352.json b/tests/mutation_ledger/killed_by/pump_signals.py/with_dhw_under_way.GUARD_OFF.16420352.json
new file mode 100644
index 0000000000..5f74ce4184
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/with_dhw_under_way.GUARD_OFF.16420352.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:with_dhw_under_way GUARD_OFF 16420352",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if duty in (\"dhw\", \"space\", \"idle\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}


## Review scope: delta (later round over the reviewed head 9a417e05fb8108cdf001e6837508061a9926b2b5)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at 9a417e05fb8108cdf001e6837508061a9926b2b5
Fix review: blocked 9a417e05fb8108cdf001e6837508061a9926b2b5 mutation-vacuous: duty_switch.py:662 the `utc_elapsed_seconds(now, since) < 0.0` disjunct of _current_leg's guard disabled still survives tests/features_plan.py at this head (188 checks pass); the round-1 block is unresolved; and vacuous_probe rule C coordinator.py:6185 line revert has no recorded result in the body

bus-nonce: dc97e73845e45041f5294fdaa13ff40b

Round 2 of this PR's review: a delta round over the reviewed head d60e7c0b3b4717f50776f13d70d3ff2f9fdb5080.

## Block

1. The round-1 block is unresolved. Since d60e7c0b3b, the branch adds `ada5c12007`, which is record-only (the `dev/programme/delivery/4223.md` row), and `9a417e05fb`, a merge of origin/main (#4067). The PR's own diff differs from round 1 in two places only: the #4223 delivery line and the `module_excess_loc` budget pair, which was rebased from 21478->21483 to 21516->21521 and is still +5 (ev/own_diff_delta.txt). No check was added: `tests/features_plan.py` has 18 `#3529` references at both heads. At this head, `custom_components/heatpump_optimizer/duty_switch.py:662` (`_current_leg`) still reads `if duty not in ("space", "dhw") or since is None or utc_elapsed_seconds(now, since) < 0.0:`. With the third disjunct disabled (`< 0.0` -> `< -1e9`) on a `git archive` copy of the head, `env PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `ALL 188 FEATURE CHECKS (PLAN SEAM) PASSED` with rc=0. The unmutated head prints the same (ev/features_plan_M7_future_start_disabled.txt, ev/features_plan_head.txt). The owed check is the one round 1 stated: a future-start row whose expected result differs from the guard-off result, for example `("space", 11:58:00)` against `_rc_short` at 11:52:00 with `duty="dhw"` expecting `dhw`. It must be shown red with the disjunct deleted and green at the head.
2. Round note R11-RCA-MUTATION-VACUOUS: `vacuous_probe.py --head 9a417e05fb --base <merge-base> --body <PR body>` prints `VACUOUS-PROBE C LINE-REVERT UNMEASURED: custom_components/heatpump_optimizer/coordinator.py:6185` and `VACUOUS-PROBE: FAIL -- 8 changed production file(s); rule A 0, B 0, C 1` (ev/vacuous_probe.txt). At d60e7c0b3b, round 1 read `rule A 0, B 0, C 0`. The line revert at coordinator.py:6185 (`duty_switch.solve_fields(duty_switch.record_for(self), state, ...)`) needs a killed-by result or a disposition in the body.

## Findings

- Follow-up: D12 row m7 (mapped role, cooling) is still not driven by a check. Round 1's structural verification at `pump_arbiter.py:1364` stands, because the production diff is unchanged. Carry: dismissed: structurally verified at pump_arbiter.py:1364, the flag path is m6's; carried over from round 1 unchanged

## Evidence

- HEAD reviewed: 9a417e05fb8108cdf001e6837508061a9926b2b5 (ev/HEAD.txt). The PR head at dispatch and the PR body were read by REST.
- `review_carry.py d60e7c0b3b 9a417e05fb` prints `FRESH-REVIEW`. The own-diff comparison in ev/own_diff_delta.txt shows the only differences. The delta adds no production change, so the review is not widened.
- `git merge-tree --write-tree origin/main 9a417e05fb`: rc=0, merges cleanly (ev/merge_tree.txt).
- CI: `merge_train.py classify 9a417e05fb --pr 4223` printed `WAIT 9a417e05fb8108cdf001e6837508061a9926b2b5 pending: gate red: none` (rc 3, ev/classify.txt). `owed-reds` = `tests / mutation`, `tests / typing`, `validate / validate-hacs`. The block is on a test gap, which no CI outcome changes.
- The review packet refused `head-ready` because its live-head read uses GraphQL, which is unavailable from this seat. The packet was still written. The head was confirmed by REST.
- Other closure scripts against the same mutant, all with rc=0: `block_duty.py` `ALL 249 BLOCK DUTY CHECKS PASSED`, `features_actuation.py` `ALL 124 FEATURE CHECKS (ACTUATION SEAM) PASSED`, `features_surface.py` `ALL 635 FEATURE CHECKS (surface) PASSED` (ev/M7_others.txt). `tests/features.py` (frozen) had not finished when this verdict was cut, so that file is not verified here.
- Seat comms: init ran (`resumed 3b18dc41c3c4`), the heartbeat loop ran under Monitor, and ckpt and inbox ran with no commands received.

## Delta diff: git diff 9a417e05fb8108cdf001e6837508061a9926b2b5 4ae5f6d3f1676f85017347f9765e6c0ba5350634
diff --git a/.claude/workflows/audit-find.js b/.claude/workflows/audit-find.js
index c3a714b8c4..55dd6b7261 100644
--- a/.claude/workflows/audit-find.js
+++ b/.claude/workflows/audit-find.js
@@ -320,8 +320,8 @@ const isolatedHere = RUN.filter((s) => ISOLATED.has(s.dim))
 // agreement.mjs's finding-class-id and finder-report-form pairs refuse a block
 // that parts from the schema. Never edit it by hand.
 // FINDING-SCHEMA:BEGIN -- generated by tools/audit/fold_ledger.py sync
-const CLASS_GUESS = /^((I1|I2|I3|I4|I5|N-approval-rebuy|N-body-lint-bounce|N-comment-style|N-confounded-learner|N-copy-style|N-dead-input|N-dispatch-overreach|N-dropped-refresh|N-duplicated-rule|N-entity-metadata|N-entry-data-placement|N-event-misattribution|N-finally-return|N-future-clamp|N-future-instant|N-gate-yield|N-host-platform-unrun|N-instrument-locator|N-inverted-aggregate|N-leaf-imports-solver|N-livehead-operator-cancel|N-log-flood|N-missing-unit-scale|N-mode-coupled-write|N-move-stale-path|N-name-sort|N-no-expiry|N-objective-as-money|N-order-coupling|N-orphan-doc|N-orphaned-handoff|N-p2b-assembly-reader|N-partial-payload-parse|N-partial-window-extrapolation|N-period-rollover|N-postreview-merge-red|N-provisional-gate-red-read-final|N-reap-lock|N-registry-leak|N-relay-handoff-starvation|N-restart|N-restore-race|N-shared-config|N-silent-stop|N-silent-zero|N-solve-recompute|N-stale-step-actuation|N-staleness|N-stamp-claim-conflict|N-step-grid|N-structure-blind|N-swallowed-failure|N-table-value|N-train-only-predicate|N-unbounded-retention|N-unbudgeted-background|N-uncleared-issue|N-unmetered-reference|N-unordered-tiebreak|N-unreleased-hold|N-untranslated-splice|N-vocabulary-drift|N-wrong-law|P1|P10|P11|P2|P3|P4|P5|P6|P7|P8|P9|R10-SELFTEST-RED-INTRODUCED|R10-SELFTEST-TABLE-SHRINK|R10-TOPIC-FAMILY|R11-SELFTEST-TABLE-ADDITIONS|R9-ROW-STALE|new))$/
-const FINDING_REPORT = {"title": "Audit finder report", "type": "object", "required": ["dimension", "baseline_sha", "coverage", "unfinished", "findings", "non_findings", "harnesses", "leads"], "properties": {"dimension": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)$"}, "baseline_sha": {"type": "string", "minLength": 7}, "exposure": {"type": "string", "description": "Sources the finder had to read that carry earlier audit findings (D5/D6), or GitHub's own records (D11); empty otherwise"}, "coverage": {"type": "array", "description": "The denominator, one row per method step of the brief this seat owns (D<k>.M<n>; COMMON.md, 'The denominator'): what the step ranges over, how much of it this seat examined, and what it did not reach. dev/audit/config/rotation.json records it and the next round's dispatch opens with not_reached", "items": {"type": "object", "required": ["step", "enumerator", "universe", "examined", "not_reached", "redispatched", "evidence"], "properties": {"step": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)\\.M[0-9]+$"}, "enumerator": {"type": "string", "minLength": 1, "description": "The command that, run alone from the export root, prints this step's universe one item per line; where the step has no item list, the command printing the population it read"}, "universe": {"type": "integer", "minimum": 0, "description": "Lines the enumerator printed at the baseline"}, "examined": {"type": "integer", "minimum": 0, "description": "Items of it this seat ran the step's method on; never more than universe"}, "not_reached": {"type": "array", "maxItems": 200, "items": {"type": "string", "minLength": 1}, "description": "Every item not examined, by the enumerator's own name for it, or by the enumerator's groups (a file, a class, a grid plane) where the items outnumber the cap; empty exactly when examined equals universe"}, "redispatched": {"type": "array", "description": "Each item the task handed over from the round before (its C<n> id), and whether it was examined this time", "items": {"type": "object", "required": ["item", "state"], "properties": {"item": {"type": "string", "pattern": "^C[0-9]+$"}, "state": {"enum": ["examined", "not_reached"]}}}}, "evidence": {"type": "string"}}}}, "unfinished": {"type": "array", "description": "Steps this seat could not finish, and what is left; the next round's dispatch hands each back as first work", "items": {"type": "object", "required": ["step", "what"], "properties": {"step": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)\\.M[0-9]+$"}, "what": {"type": "string"}}}}, "findings": {"type": "array", "items": {"type": "object", "required": ["id", "scope", "step", "title", "severity", "claim", "evidence", "instrumented_symbol", "perturbation", "metric_definition", "phenomenon_property", "seam_rule", "stop_rule_class", "class_guess", "files", "proposed_fix_scope"], "properties": {"id": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)(-s[0-9]+)?-[0-9]{2}$", "description": "D<k>-<nn>, or D<k>-s<seat>-<nn> when a round runs more than one finder seat per dimension"}, "scope": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)-s[0-9]+$", "description": "The finder seat whose cells the finding measures, a seat of dev/audit/config/scopes.json; the finding's id starts with it"}, "step": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)\\.M[0-9]+$", "description": "The brief's method step the finding came from"}, "title": {"type": "string", "maxLength": 120}, "severity": {"enum": ["critical", "high", "medium", "low"]}, "claim": {"type": "string", "description": "One sentence, falsifiable"}, "mechanism": {"type": "string"}, "evidence": {"type": "object", "required": ["command", "harness_path", "value", "unit", "baseline_sha", "machine", "cpu_or_wall", "contention_note", "tolerance", "load1", "thread_factor"], "properties": {"command": {"type": "string"}, "harness_path": {"type": "string", "pattern": "^(?:tools/audit/round|dev/audit/rounds/round)[0-9]+/D(1[0-7]|[0-9]|X0)/"}, "value": {"type": ["number", "string"]}, "unit": {"type": "string"}, "baseline_sha": {"type": "string"}, "machine": {"type": "string"}, "cpu_or_wall": {"enum": ["cpu", "wall", "count", "bytes", "ratio", "n/a"]}, "contention_note": {"type": "string", "description": "What else was running; 'quiet' only for a quiet-window re-take"}, "tolerance": {"type": "string", "description": "e.g. '±3 %' or 'exact'"}, "load1": {"type": "number"}, "thread_factor": {"type": "number"}}}, "instrumented_symbol": {"type": "string", "description": "module:symbol the harness hooks"}, "perturbation": {"type": "object", "required": ["change", "expected_direction"], "properties": {"change": {"type": "string"}, "expected_direction": {"enum": ["up", "down", "to_zero", "sign_flip"]}, "observed_value": {"type": ["number", "string"]}}}, "metric_definition": {"type": "string", "maxLength": 200}, "phenomenon_property": {"type": "string", "description": "The phenomenon stated as a property; the fixer is held to it, not the block's text (fixer.md step 8)"}, "seam_rule": {"type": "string", "description": "The command that enumerates the class's seams, in the same form as harness_path"}, "null_control": {"type": "object", "properties": {"command": {"type": "string"}, "value": {"type": ["number", "string"]}, "note": {"type": "string"}}}, "leave_one_out": {"type": "object", "properties": {"cells": {"type": "integer", "minimum": 5}, "min": {"type": "number"}, "max": {"type": "number"}, "drop_most_favourable": {"type": "number"}}}, "reproduction_steps": {"type": "array", "items": {"type": "string"}}, "proposed_fix_scope": {"type": "string"}, "files": {"type": "array", "items": {"type": "string"}}, "expected_golden_drift": {"type": "array", "items": {"type": "string"}}, "stop_rule_class": {"enum": ["bug", "hygiene"]}, "class_guess": {"enum": ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10", "I1", "I2", "I3", "I4", "I5", "N-future-instant", "P11", "N-restart", "N-solve-recompute", "N-structure-blind", "N-name-sort", "N-shared-config", "N-approval-rebuy", "N-finally-return", "N-step-grid", "N-reap-lock", "N-staleness", "N-silent-zero", "N-orphaned-handoff", "N-postreview-merge-red", "R9-ROW-STALE", "N-registry-leak", "N-future-clamp", "N-no-expiry", "N-log-flood", "N-gate-yield", "N-move-stale-path", "N-period-rollover", "N-confounded-learner", "N-leaf-imports-solver", "N-order-coupling", "N-restore-race", "N-silent-stop", "N-body-lint-bounce", "N-train-only-predicate", "N-p2b-assembly-reader", "N-vocabulary-drift", "N-unmetered-reference", "N-livehead-operator-cancel", "N-dispatch-overreach", "R10-TOPIC-FAMILY", "N-relay-handoff-starvation", "N-stamp-claim-conflict", "R10-SELFTEST-RED-INTRODUCED", "N-provisional-gate-red-read-final", "R10-SELFTEST-TABLE-SHRINK", "N-host-platform-unrun", "N-uncleared-issue", "N-dropped-refresh", "N-unordered-tiebreak", "N-swallowed-failure", "N-entry-data-placement", "N-entity-metadata", "N-mode-coupled-write", "N-unreleased-hold", "N-stale-step-actuation", "N-partial-window-extrapolation", "N-dead-input", "N-table-value", "N-wrong-law", "N-objective-as-money", "N-missing-unit-scale", "N-partial-payload-parse", "N-inverted-aggregate", "N-event-misattribution", "N-untranslated-splice", "N-copy-style", "N-comment-style", "N-orphan-doc", "N-instrument-locator", "N-duplicated-rule", "N-unbudgeted-background", "N-unbounded-retention", "R11-SELFTEST-TABLE-ADDITIONS", "new"], "description": "The finder's guess at the bug class: an id in dev/audit/config/bugclasses.json, or new. The verifier's V3 lens confirms or corrects it; the judge assigns the class. The enum is exactly that file's ids plus new (check-wave-script.mjs holds the two equal), so a class the judge adds lands in both in one pull request"}}, "allOf": [{"if": {"properties": {"evidence": {"properties": {"cpu_or_wall": {"enum": ["cpu", "wall"]}}}}}, "then": {"required": ["null_control"]}}]}}, "non_findings": {"type": "array", "description": "What was checked and held, each with the executed number that showed it", "items": {"type": "object", "required": ["claim", "command", "value"], "properties": {"claim": {"type": "string"}, "command": {"type": "string"}, "value": {"type": "string"}}}}, "harnesses": {"type": "array", "items": {"type": "string", "pattern": "^(?:tools/audit/round|dev/audit/rounds/round)[0-9]+/D(1[0-7]|[0-9]|X0)/"}}, "leads": {"type": "array", "description": "What this seat noticed outside its cells (COMMON.md, the scope wall): not a finding and no harness. The driver routes each to the leads seat, which converts one only with an executed number", "items": {"type": "object", "required": ["owner_seat", "file", "symbol", "what"], "properties": {"owner_seat": {"type": "string", "pattern": "^(D(1[0-7]|[0-9]|X0)-s[0-9]+|unknown)$", "description": "The seat whose cells hold it (check_scopes.py --seat lists a seat's cells), or unknown"}, "file": {"type": "string"}, "symbol": {"type": "string"}, "what": {"type": "string"}}}}}}
+const CLASS_GUESS = /^((I1|I2|I3|I4|I5|N-approval-rebuy|N-body-lint-bounce|N-comment-style|N-confounded-learner|N-copy-style|N-dead-input|N-dispatch-overreach|N-dropped-refresh|N-duplicated-rule|N-entity-metadata|N-entry-data-placement|N-event-misattribution|N-finally-return|N-future-clamp|N-future-instant|N-gate-yield|N-host-platform-unrun|N-instrument-locator|N-inverted-aggregate|N-leaf-imports-solver|N-livehead-operator-cancel|N-log-flood|N-missing-unit-scale|N-mode-coupled-write|N-move-stale-path|N-name-sort|N-no-expiry|N-objective-as-money|N-order-coupling|N-orphan-doc|N-orphaned-handoff|N-p2b-assembly-reader|N-partial-payload-parse|N-partial-window-extrapolation|N-period-rollover|N-postreview-merge-red|N-provisional-gate-red-read-final|N-reap-lock|N-registry-leak|N-relay-handoff-starvation|N-restart|N-restore-race|N-shared-config|N-silent-stop|N-silent-zero|N-solve-recompute|N-stale-step-actuation|N-staleness|N-stamp-claim-conflict|N-step-grid|N-structure-blind|N-swallowed-failure|N-table-value|N-train-only-predicate|N-unbounded-retention|N-unbudgeted-background|N-uncleared-issue|N-unmetered-reference|N-unordered-tiebreak|N-unreleased-hold|N-untranslated-splice|N-vocabulary-drift|N-wrong-law|P1|P10|P11|P2|P3|P4|P5|P6|P7|P8|P9|R10-SELFTEST-RED-INTRODUCED|R10-SELFTEST-TABLE-SHRINK|R10-TOPIC-FAMILY|R11-SELFTEST-LIVE-CAP-RACE|R11-SELFTEST-TABLE-ADDITIONS|R9-ROW-STALE|new))$/
+const FINDING_REPORT = {"title": "Audit finder report", "type": "object", "required": ["dimension", "baseline_sha", "coverage", "unfinished", "findings", "non_findings", "harnesses", "leads"], "properties": {"dimension": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)$"}, "baseline_sha": {"type": "string", "minLength": 7}, "exposure": {"type": "string", "description": "Sources the finder had to read that carry earlier audit findings (D5/D6), or GitHub's own records (D11); empty otherwise"}, "coverage": {"type": "array", "description": "The denominator, one row per method step of the brief this seat owns (D<k>.M<n>; COMMON.md, 'The denominator'): what the step ranges over, how much of it this seat examined, and what it did not reach. dev/audit/config/rotation.json records it and the next round's dispatch opens with not_reached", "items": {"type": "object", "required": ["step", "enumerator", "universe", "examined", "not_reached", "redispatched", "evidence"], "properties": {"step": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)\\.M[0-9]+$"}, "enumerator": {"type": "string", "minLength": 1, "description": "The command that, run alone from the export root, prints this step's universe one item per line; where the step has no item list, the command printing the population it read"}, "universe": {"type": "integer", "minimum": 0, "description": "Lines the enumerator printed at the baseline"}, "examined": {"type": "integer", "minimum": 0, "description": "Items of it this seat ran the step's method on; never more than universe"}, "not_reached": {"type": "array", "maxItems": 200, "items": {"type": "string", "minLength": 1}, "description": "Every item not examined, by the enumerator's own name for it, or by the enumerator's groups (a file, a class, a grid plane) where the items outnumber the cap; empty exactly when examined equals universe"}, "redispatched": {"type": "array", "description": "Each item the task handed over from the round before (its C<n> id), and whether it was examined this time", "items": {"type": "object", "required": ["item", "state"], "properties": {"item": {"type": "string", "pattern": "^C[0-9]+$"}, "state": {"enum": ["examined", "not_reached"]}}}}, "evidence": {"type": "string"}}}}, "unfinished": {"type": "array", "description": "Steps this seat could not finish, and what is left; the next round's dispatch hands each back as first work", "items": {"type": "object", "required": ["step", "what"], "properties": {"step": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)\\.M[0-9]+$"}, "what": {"type": "string"}}}}, "findings": {"type": "array", "items": {"type": "object", "required": ["id", "scope", "step", "title", "severity", "claim", "evidence", "instrumented_symbol", "perturbation", "metric_definition", "phenomenon_property", "seam_rule", "stop_rule_class", "class_guess", "files", "proposed_fix_scope"], "properties": {"id": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)(-s[0-9]+)?-[0-9]{2}$", "description": "D<k>-<nn>, or D<k>-s<seat>-<nn> when a round runs more than one finder seat per dimension"}, "scope": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)-s[0-9]+$", "description": "The finder seat whose cells the finding measures, a seat of dev/audit/config/scopes.json; the finding's id starts with it"}, "step": {"type": "string", "pattern": "^D(1[0-7]|[0-9]|X0)\\.M[0-9]+$", "description": "The brief's method step the finding came from"}, "title": {"type": "string", "maxLength": 120}, "severity": {"enum": ["critical", "high", "medium", "low"]}, "claim": {"type": "string", "description": "One sentence, falsifiable"}, "mechanism": {"type": "string"}, "evidence": {"type": "object", "required": ["command", "harness_path", "value", "unit", "baseline_sha", "machine", "cpu_or_wall", "contention_note", "tolerance", "load1", "thread_factor"], "properties": {"command": {"type": "string"}, "harness_path": {"type": "string", "pattern": "^(?:tools/audit/round|dev/audit/rounds/round)[0-9]+/D(1[0-7]|[0-9]|X0)/"}, "value": {"type": ["number", "string"]}, "unit": {"type": "string"}, "baseline_sha": {"type": "string"}, "machine": {"type": "string"}, "cpu_or_wall": {"enum": ["cpu", "wall", "count", "bytes", "ratio", "n/a"]}, "contention_note": {"type": "string", "description": "What else was running; 'quiet' only for a quiet-window re-take"}, "tolerance": {"type": "string", "description": "e.g. '±3 %' or 'exact'"}, "load1": {"type": "number"}, "thread_factor": {"type": "number"}}}, "instrumented_symbol": {"type": "string", "description": "module:symbol the harness hooks"}, "perturbation": {"type": "object", "required": ["change", "expected_direction"], "properties": {"change": {"type": "string"}, "expected_direction": {"enum": ["up", "down", "to_zero", "sign_flip"]}, "observed_value": {"type": ["number", "string"]}}}, "metric_definition": {"type": "string", "maxLength": 200}, "phenomenon_property": {"type": "string", "description": "The phenomenon stated as a property; the fixer is held to it, not the block's text (fixer.md step 8)"}, "seam_rule": {"type": "string", "description": "The command that enumerates the class's seams, in the same form as harness_path"}, "null_control": {"type": "object", "properties": {"command": {"type": "string"}, "value": {"type": ["number", "string"]}, "note": {"type": "string"}}}, "leave_one_out": {"type": "object", "properties": {"cells": {"type": "integer", "minimum": 5}, "min": {"type": "number"}, "max": {"type": "number"}, "drop_most_favourable": {"type": "number"}}}, "reproduction_steps": {"type": "array", "items": {"type": "string"}}, "proposed_fix_scope": {"type": "string"}, "files": {"type": "array", "items": {"type": "string"}}, "expected_golden_drift": {"type": "array", "items": {"type": "string"}}, "stop_rule_class": {"enum": ["bug", "hygiene"]}, "class_guess": {"enum": ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10", "I1", "I2", "I3", "I4", "I5", "N-future-instant", "P11", "N-restart", "N-solve-recompute", "N-structure-blind", "N-name-sort", "N-shared-config", "N-approval-rebuy", "N-finally-return", "N-step-grid", "N-reap-lock", "N-staleness", "N-silent-zero", "N-orphaned-handoff", "N-postreview-merge-red", "R9-ROW-STALE", "N-registry-leak", "N-future-clamp", "N-no-expiry", "N-log-flood", "N-gate-yield", "N-move-stale-path", "N-period-rollover", "N-confounded-learner", "N-leaf-imports-solver", "N-order-coupling", "N-restore-race", "N-silent-stop", "N-body-lint-bounce", "N-train-only-predicate", "N-p2b-assembly-reader", "N-vocabulary-drift", "N-unmetered-reference", "N-livehead-operator-cancel", "N-dispatch-overreach", "R10-TOPIC-FAMILY", "N-relay-handoff-starvation", "N-stamp-claim-conflict", "R10-SELFTEST-RED-INTRODUCED", "N-provisional-gate-red-read-final", "R10-SELFTEST-TABLE-SHRINK", "N-host-platform-unrun", "N-uncleared-issue", "N-dropped-refresh", "N-unordered-tiebreak", "N-swallowed-failure", "N-entry-data-placement", "N-entity-metadata", "N-mode-coupled-write", "N-unreleased-hold", "N-stale-step-actuation", "N-partial-window-extrapolation", "N-dead-input", "N-table-value", "N-wrong-law", "N-objective-as-money", "N-missing-unit-scale", "N-partial-payload-parse", "N-inverted-aggregate", "N-event-misattribution", "N-untranslated-splice", "N-copy-style", "N-comment-style", "N-orphan-doc", "N-instrument-locator", "N-duplicated-rule", "N-unbudgeted-background", "N-unbounded-retention", "R11-SELFTEST-TABLE-ADDITIONS", "R11-SELFTEST-LIVE-CAP-RACE", "new"], "description": "The finder's guess at the bug class: an id in dev/audit/config/bugclasses.json, or new. The verifier's V3 lens confirms or corrects it; the judge assigns the class. The enum is exactly that file's ids plus new (check-wave-script.mjs holds the two equal), so a class the judge adds lands in both in one pull request"}}, "allOf": [{"if": {"properties": {"evidence": {"properties": {"cpu_or_wall": {"enum": ["cpu", "wall"]}}}}}, "then": {"required": ["null_control"]}}]}}, "non_findings": {"type": "array", "description": "What was checked and held, each with the executed number that showed it", "items": {"type": "object", "required": ["claim", "command", "value"], "properties": {"claim": {"type": "string"}, "command": {"type": "string"}, "value": {"type": "string"}}}}, "harnesses": {"type": "array", "items": {"type": "string", "pattern": "^(?:tools/audit/round|dev/audit/rounds/round)[0-9]+/D(1[0-7]|[0-9]|X0)/"}}, "leads": {"type": "array", "description": "What this seat noticed outside its cells (COMMON.md, the scope wall): not a finding and no harness. The driver routes each to the leads seat, which converts one only with an executed number", "items": {"type": "object", "required": ["owner_seat", "file", "symbol", "what"], "properties": {"owner_seat": {"type": "string", "pattern": "^(D(1[0-7]|[0-9]|X0)-s[0-9]+|unknown)$", "description": "The seat whose cells hold it (check_scopes.py --seat lists a seat's cells), or unknown"}, "file": {"type": "string"}, "symbol": {"type": "string"}, "what": {"type": "string"}}}}}}
 // FINDING-SCHEMA:END
 // The driver's own addition: where the seat wrote its REPORT.md.
 const reportSchema = { ...FINDING_REPORT, required: [...FINDING_REPORT.required, 'report_path'], properties: { ...FINDING_REPORT.properties, report_path: { type: 'string' } } }
diff --git a/.github/workflows/nightly.yml b/.github/workflows/nightly.yml
index ae9bff1162..e313b7c7d0 100644
--- a/.github/workflows/nightly.yml
+++ b/.github/workflows/nightly.yml
@@ -556,6 +556,9 @@ jobs:
         run: |
           set -uo pipefail
           status=""
+          # The day a new survivor row is first recorded (`since`), which
+          # the routing step below ages.
+          export RUN_DAY="$(date -u +%F)"
           if [ -z "$TOKEN" ]; then
             status="skip-no-writer"
           else
@@ -579,7 +582,7 @@ jobs:
               at = ""
           changed = m.drain_changed(at, head)
           status = m.apply_drained(pins, head, changed)
-          if status in m.DRAIN_QUIET and m.record_survivors(pins, os.environ["GITHUB_RUN_ID"],
+          if status in m.DRAIN_QUIET and m.record_survivors(pins, os.environ["GITHUB_RUN_ID"], os.environ["RUN_DAY"],
                                                             m.unpinned_sites(m.load_budgets(), m.inventory())):
               status = "changed"
           if status == "changed":
@@ -616,6 +619,23 @@ jobs:
           python3 -I -c 'import sys; sys.path.append("tests"); import mutation_table as m; sys.exit(m.drain_report(sys.argv[1]))' \
             "${{ steps.record.outputs.status }}"
 
+      # Survivor routing on the main the push left: every register row is
+      # owned within ROUTING_AGE_DAYS of its `since`, every accepted gap is
+      # owned and inside its `due`, and every group owner is a live,
+      # carry_receivable group of the newest round roster, read from the
+      # highest handoff/audit-r<N>-roster ref (which the checkout does not
+      # carry). An unreadable roster or an empty live list is red with its
+      # cause, never a pass. After the push, so a routing red never holds back
+      # the night's kills; nightly-status reads it as a non-blocking red.
+      - name: Grade the survivor routing on main
+        if: ${{ !cancelled() }}
+        run: |
+          set -euo pipefail
+          git fetch -q origin main
+          git reset -q --hard origin/main
+          python3 -I -c 'import sys; sys.path.append("tests"); import mutation_table as m; sys.exit(m.nightly_routing(sys.argv[1]))' \
+            "$(date -u +%F)"
+
   slow:
     needs: [nightly-gate]
     if: >-
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index b0694a713e..8c82efe618 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,36 @@
+## v10.3.0
+
+**Minor stamp: 21 merges since v10.2.6: the card's plan chart can show the price of a kWh of heat per step (outside request #4167), an optional house-circuit flow meter, firewood's cost subtracted from the saving, and fixes for idle-draw learning and installs without indoor readings; the rest is plan page, CI and tooling.**
+
+No action is needed to update. The new heat-price series is hidden by default; the house-circuit meter is optional.
+
+### Integration changes
+
+- #4201 The solver publishes the COP it priced each step at, and the plan views add a `heat_price` per space and hot-water step (price divided by that COP; empty while the pump is cooling). The card draws two hidden-by-default series, `heat_space` and `heat_dhw`, on the price axis (R11-OUTSIDE-THERMAL-PRICE, closes #4167).
+- #4200 An optional house-circuit flow meter is read at the replay's emitter node, with three options-flow slots, and system identification books the pump's measured heat per sample (R11-OWNER-FLOW-METER-HEAT-P2).
+- #4067 Firewood's cost is subtracted from the planned and monthly saving at the configured firewood price, labelled estimated; a per-source fuel interface carries it, with wood as its first supplier (R11-OWNER-WOOD-COST-SAVING).
+- #4195 On a control surface no flow set-point drives, an interval the plan left idle teaches the idle draw, so standby consumption is no longer booked as space draw (R11-D12-idle-floor).
+- #4120 With no fresh indoor reading, the room temperature is no longer seeded with the 21.0 default (R11-D12-no-indoor-house).
+- #4205 A hot-water share entered from running heating that an idle step ends is treated as a cut-short charge in the minimum-run rule (R11-OUTSIDE-RUNS-RESIDUE carry 3).
+- #4153 Mutation pins for the coordinator and repairs survivors (R11-MUTPIN-coordinator, R11-MUTPIN-repairs).
+
+### Evidence, tests and tooling
+
+No change to the integration's behaviour.
+
+- #4220 plan page: Gantt accepts a lapse after its slip; plan beat and page read liveness.
+- #4213 the round-11 fold-in triage record.
+- #4214 CI absorbs main's measured self-test reads.
+- #4163 the test-barriers reintake.
+- #4215 beatd's group kill survives a PermissionError.
+- #4218 mutation table baseline.
+- #4217 fixer and fix-review read the prehandoff check lines.
+- #4138 the nightly mutation drain is planned once and nightly lanes gate on moved inputs.
+- #4209 audit scope recut for dev/audit/harnesses.
+- #4210 guard_pins reads the System water heading for a non-store buffer.
+- #4193 internal mirror update.
+- #4207, #4225, #4228 record: delivery rows.
+
 ## v10.2.6
 
 **Patch stamp: 12 merges since v10.2.5: `set_thermal_parameters` refuses hot-water keys on an install without hot water and takes an optional `entry_id`, setup and health text follows the install's layout, and two catalogue descriptions name the wood-mix probe; the rest is the plan page, CI and tooling.**
diff --git a/VERSION b/VERSION
index 9a6a89b35c..0719d81025 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.2.6
+10.3.0
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index 23d46c90ea..e080f426a1 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -411,6 +411,9 @@ from .const import (
     CONF_COMPRESSOR_FREQ_ENTITY,
     CONF_COMPRESSOR_FREQ_SENSOR,
     CONF_FLOW_METER_ENTITY,
+    CONF_HOUSE_FLOW_METER_ENTITY,
+    CONF_HOUSE_SUPPLY_TEMP_ENTITY,
+    CONF_HOUSE_RETURN_TEMP_ENTITY,
     CONF_THERMAL_POWER_ENTITY,
     CONF_THERMAL_POWER_SOURCE,
     CONF_POWER_SOURCE,
@@ -503,7 +506,7 @@ from . import (
 from .wood_fuel import wood_furnace_on
 from .entry_config import placed
 from . import cop_law
-from .flow_meter import needs_probes
+from .flow_meter import house_meter_page, house_meter_refusal, house_probe_suggestions, needs_probes
 from .thermal_model import (
     ThermalParameters,
     dhw_enabled_from_config,
@@ -1709,6 +1712,10 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("entities_metering", CONF_COMPRESSOR_FREQ_ENTITY, _STORED, _entity_of('number'), group="compressor"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_SENSOR, _STORED, _entity_of('sensor', 'frequency'), group="compressor"),
     _F("entities_metering", CONF_FLOW_METER_ENTITY, _STORED, _entity_of('sensor'), group="compressor"),
+    # The house circuit's meter, on the emitters' water; its probes pre-fill from that water's (flow_meter).
+    _F("entities_metering", CONF_HOUSE_FLOW_METER_ENTITY, _STORED, _entity_of('sensor'), group="compressor"),
+    _F("entities_metering", CONF_HOUSE_SUPPLY_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="compressor"),
+    _F("entities_metering", CONF_HOUSE_RETURN_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="compressor"),
     # Two words, not a toggle: "control" is the moment actuation begins (T7 #61).
     _F("entities_metering", CONF_FREQ_CONTROL_MODE, DEFAULT_FREQ_CONTROL_MODE, _select([FREQ_MODE_OBSERVE, FREQ_MODE_CONTROL], "freq_control_mode"), group="compressor"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_MIN_HZ, DEFAULT_COMPRESSOR_FREQ_MIN_HZ, _number(1, 250, 1, 'Hz'), group="compressor"),
@@ -1992,14 +1999,10 @@ def _field_marker(row: _F, current: dict[str, Any], hass: HomeAssistant) -> Any:
             return vol.Optional(
                 row.key, description={"suggested_value": existing}
             )
-        if row.key == CONF_HOUSE_POWER_ENTITY:
-            suggestion = topology.suggest_house_power_entity(
-                None, _house_power_candidates(hass)
-            )
-            if suggestion:
-                return vol.Optional(
-                    row.key, description={"suggested_value": suggestion}
-                )
+        suggestion = (topology.suggest_house_power_entity(None, _house_power_candidates(hass))
+                      if row.key == CONF_HOUSE_POWER_ENTITY else house_probe_suggestions(current).get(row.key))
+        if suggestion:
+            return vol.Optional(row.key, description={"suggested_value": suggestion})
         return vol.Optional(row.key)
     if default is _SUGGESTED:
         return _suggested_optional(current, row.key)
@@ -3520,10 +3523,11 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
             cleaned = _clear_absent(flat, step_id, merged) if clear else flat
             if check is not None:
                 errors = await check(cleaned, current)
-            errors = errors or _written_entity_collision(merged) or needs_probes(cleaned, current)
+            errors = errors or _written_entity_collision(merged) or needs_probes(cleaned, current) or house_meter_refusal(
+                cleaned, current)
             if not errors:
                 return await self._save_or_menu(
-                    finish(cleaned, merged) if finish is not None else cleaned
+                    house_meter_page(finish(cleaned, merged) if finish is not None else cleaned, current)
                 )
             current = {**current, **cleaned}
         return self.async_show_form(
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 252fadd90c..0c8d3351cc 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1338,6 +1338,11 @@ CONF_COMPRESSOR_FREQ_SENSOR: Final = "compressor_freq_sensor"
 #: source; past a DHW diverter on the space side, or before it with
 #: ``CONF_HEAT_METER_SEES_DHW`` on. Measured heat (``flow_meter``).
 CONF_FLOW_METER_ENTITY: Final = "flow_meter_entity"
+# Optional house-circuit meter on the emitters' water, after any valve or buffer:
+# the heat they received (``flow_meter.read_house_heat_kw``), never the pump's.
+CONF_HOUSE_FLOW_METER_ENTITY: Final = "house_flow_meter_entity"
+CONF_HOUSE_SUPPLY_TEMP_ENTITY: Final = "house_supply_temp_entity"
+CONF_HOUSE_RETURN_TEMP_ENTITY: Final = "house_return_temp_entity"
 #: Optional sensor carrying the heat the pump delivers, in W or kW (#1955
 #: fold e). The direct reading of what the flow meter estimates, so it
 #: outranks the meter whenever it is configured, and with a power entity it
@@ -1905,6 +1910,8 @@ INPUT_MAX_AGE_MINUTES[CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY] = 30.0
 INPUT_MAX_AGE_MINUTES[CONF_HEAT_PUMP_RETURN_TEMP_ENTITY] = 30.0
 # Flow is read with those two temperatures, so it shares their horizon.
 INPUT_MAX_AGE_MINUTES[CONF_FLOW_METER_ENTITY] = 30.0
+INPUT_MAX_AGE_MINUTES.update(dict.fromkeys(  # the house circuit's three, on the pump loop's horizon
+    (CONF_HOUSE_FLOW_METER_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY), 30.0))
 # A thermal meter is read with the electrical one it is divided by.
 INPUT_MAX_AGE_MINUTES[CONF_THERMAL_POWER_ENTITY] = 30.0
 
@@ -1933,6 +1940,7 @@ INPUT_ON_CHANGE_MAX_AGE_MINUTES: Final = {
     CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: math.inf,
     CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: math.inf,
     CONF_FLOW_METER_ENTITY: math.inf,
+    **dict.fromkeys((CONF_HOUSE_FLOW_METER_ENTITY, CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY), math.inf),
     # Heat holds 0 kW while the pump idles, as electricity does.
     CONF_THERMAL_POWER_ENTITY: math.inf,
     # The room probe's own humidity channel: the room's quiet-store bound.
@@ -1970,6 +1978,7 @@ INPUT_PLAUSIBLE_RANGE_C: Final = {
     CONF_WOOD_TANK_TOP_ENTITY: WATER_RANGE_C,
     CONF_WOOD_TANK_BOTTOM_ENTITY: WATER_RANGE_C,
     CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: WATER_RANGE_C,
+    **dict.fromkeys((CONF_HOUSE_SUPPLY_TEMP_ENTITY, CONF_HOUSE_RETURN_TEMP_ENTITY), WATER_RANGE_C),
     CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: WATER_RANGE_C,
     CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY: WATER_RANGE_C,
     CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY: WATER_RANGE_C,
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index b6e1c24d89..5e9f1ac0f0 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -242,7 +242,7 @@ from . import driving_grade
 from . import battery as battery_view
 from . import comfort_band
 from . import draw_range
-from . import heat_energy
+from . import heat_energy, heat_price
 from . import learning_freeze
 from . import heat_curve
 from . import mixing_valve
@@ -1027,8 +1027,12 @@ def _replay_step(
     dt_h: float,
     hour_of_day: float,
     measured_heat_kw: float | None,
+    house_heat_kw: float | None = None,
 ) -> ThermalState:
-    """The interval replay's model step: the worker's job, shipped by name (P10)."""
+    """The interval replay's model step: the worker's job, shipped by name (P10).
+
+    ``house_heat_kw`` is the house circuit's metered heat, the emitter node's
+    delivery on a valved step (``ThermalModel.simulate_step``)."""
     wind_speed, precipitation = weather
     return model.simulate_step(
         state,
@@ -1045,6 +1049,7 @@ def _replay_step(
         # byte-inert.
         hour_of_day=hour_of_day,
         measured_heat_kw=measured_heat_kw,
+        house_heat_kw=house_heat_kw,
     )
 
 
@@ -1081,7 +1086,7 @@ async def _replay_interval(
     temperature they read off the prediction, so the replay is one function;
     ``heat_kw`` is what the interval delivered (:func:`_interval_measured_heat_kw`,
     or a counter span's), and ``label`` names the learner in the debug line a
-    failed simulation leaves. The inputs are read here, on the loop;
+    failed simulation leaves. The inputs, the house meter among them, are read here, on the loop;
     :func:`_replay_step` runs in the process worker.
     """
     try:
@@ -1089,7 +1094,7 @@ async def _replay_interval(
             coord.hass, _replay_step, coord._thermal_model, previous_state,
             previous_power, outdoor, coord._current_weather(), dt_h,
             previous_time.hour + previous_time.minute / 60.0,
-            heat_kw,
+            heat_kw, coord._flow_bias.house_heat_kw,
         )
     except Exception as err:  # noqa: BLE001
         _LOGGER.debug("%s learning simulation failed: %s", label, err)
@@ -4796,8 +4801,11 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             hi.append(round(float(value) + sigma, 2))
         return lo, hi
 
-    def _build_plan_views(self, result: OptimizationResult, action: CurrentAction | None = None) -> PlanViews:
-        """Full-resolution space heating and DHW plans for the plan sensors; ``active_now`` is ``action``'s.
+    def _build_plan_views(
+        self, result: OptimizationResult, action: CurrentAction | None = None, cooling: bool = False,
+    ) -> PlanViews:
+        """Full-resolution space heating and DHW plans for the plan sensors; ``active_now`` is ``action``'s,
+        and no row carries a heat price while ``cooling`` (the pump's mode reads cooling).
 
         Same horizon as ``schedule`` / ``dhw_schedule`` (those keys used to
         stop at 24 steps / 6 h). Charting the plan needs slots and a
@@ -4861,33 +4869,25 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             other_powers=raw_space,
         )
 
-        def reason_at(codes: list[str], index: int) -> str | None:
-            return codes[index] if codes and index < len(codes) else None
-
-        known = result.price_known or []
-
-        def price_known_at(index: int) -> bool:
-            return bool(known[index]) if index < len(known) else True
-
-        surplus = result.pv_surplus or []
-
-        def surplus_at(index: int) -> float | None:
-            return surplus[index] if index < len(surplus) else None
+        def at(values: Any, index: int, fill: Any = None) -> Any:
+            return values[index] if values and index < len(values) else fill
 
+        space_heat, dhw_heat = (heat_price.heat_prices(result.prices, c, n, cooling) for c in (result.space_cop, result.dhw_cop))
         space_forecast: list[SpaceForecastStep] = [
             {
                 "t": timestamps[i].isoformat(),
                 "price": prices[i],
                 # Marks where the plan rests on the learned diurnal prior
                 # rather than on published market data.
-                "price_known": price_known_at(i),
+                "price_known": bool(at(result.price_known, i, True)),
                 "outdoor": outdoor[i],
                 "space_power": space_power[i],
                 "room": room[i],
                 "upper": upper[i],
                 "lower": lower[i],
-                "reason": reason_at(result.space_reasons, i),
-                "pv_surplus": surplus_at(i),
+                "reason": at(result.space_reasons, i),
+                "pv_surplus": at(result.pv_surplus, i),
+                "heat_price": space_heat[i],
             }
             for i in range(n)
         ]
@@ -4895,13 +4895,14 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             {
                 "t": timestamps[i].isoformat(),
                 "price": prices[i],
-                "price_known": price_known_at(i),
+                "price_known": bool(at(result.price_known, i, True)),
                 "outdoor": outdoor[i],
                 "dhw_power": dhw_power[i],
                 "dhw_temp": dhw_temp[i],
                 "dhw_temp_lo": dhw_temp_lo[i],
                 "dhw_temp_hi": dhw_temp_hi[i],
-                "reason": reason_at(result.dhw_reasons, i),
+                "reason": at(result.dhw_reasons, i),
+                "heat_price": dhw_heat[i],
             }
             for i in range(n)
         ]
@@ -5777,11 +5778,11 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     ) -> bool:
         """Redistribute the heat loss between the two zones (item 31).
 
-        Only reachable with a real lower-floor sensor. Without one the lower zone
-        is inferred from the floor return water, and the inference is derived
-        from the same sensor as the slab -- so the regressor has no independent
-        variance and fitting against it would be fitting against the model's own
-        prior. Item 30 is what makes this measurable at all.
+        Only reachable with a real lower-floor sensor: without one the lower zone is
+        the floor return-water estimate, derived from the slab's own sensor, so it
+        would fit the model's own prior. Frozen with no indoor entity, as the house
+        learner is (``learner_room_unread``): the replay couples the lower zone to an
+        upper one started at the house state, the 21.0 stand-in. Item 30 makes it measurable.
 
         The split, not the level. ``house_heat_loss_scale`` multiplies both zones
         and is fitted from the upper one; this ratio multiplies only the lower.
@@ -5797,12 +5798,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         params = ctx._thermal_params
         observed = ctx._current_state.lower_floor_temperature
 
-        # A configured sensor is the whole precondition. `_update_current_state`
-        # falls back to the return-temp estimate when it is missing or stale, and
-        # that estimate carries no information about this coefficient.
         if not params.two_zone_enabled or not ctx._config.lower_floor_temp_entity:
             return False
-        heat_kw, clean, frozen, fold = _replay_gate(self, interval, span_heat_kw, self._learning_frozen(
+        heat_kw, clean, frozen, fold = _replay_gate(self, interval, span_heat_kw, learner_room_unread(
+            ctx._config, rooms.whole_since(self, params.two_zone_enabled)) or self._learning_frozen(
             CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_LOWER_FLOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY,
             sample=learning_freeze.Sample.SPACE_HEAT, evidence=_space_evidence(self, self._commanded_split()),
         ))
@@ -6633,7 +6632,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # The pump's own water (#1067; ``flow_meter.observe_water``), after the
         # mode read its run state reads. Written every cycle INCLUDING the
         # unreadable case: ``observe_temps`` clears what it is not given.
-        observe_water(self._flow_bias, reader, self.effective_config, running_signal.running_now(running_signal.signal_for(self)), self._pump_signals)
+        observe_water(self._flow_bias, reader, self.effective_config, running_signal.running_now(running_signal.signal_for(self)), self._pump_signals, pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None)
         self._check_pump_mode_expired()
         # The arbiter's own gate, wired here: the coordinator owns both
         # sides of the seam, so setpoint_check needs no import-time hook
@@ -8061,7 +8060,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
 
         if result:
             _apply_result_payload(
-                data, result, self._current_action, self._build_plan_views(result, self._current_action)
+                data, result, self._current_action, self._build_plan_views(result, self._current_action, cooling=(
+                    pump_arbiter.cooling_mode(self.arbiter_inputs(), self._pump_signals) is not None))
             )
         else:
             _apply_unsolved_payload(data)
@@ -10199,7 +10199,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             fixed_cost = kwh * fixed_price
             costs["fixed"] = fixed_cost
             out["fixed_sek"] = round(fixed_cost, 2)
-        if kwh > 0 and len(costs) > 1:
+        if len(costs) > 1:
             out["cheapest"] = min(costs, key=lambda name: costs[name])
         return out
 
@@ -10829,9 +10829,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             learner_samples=self._house_heat_loss_samples,
             max_power_kw=params.max_electrical_power,
             cop=self._thermal_model.compute_cop(state.outdoor_temperature),
-            plan_power_kw=float(self._current_action.get("power", 0.0)),
-            # The slab pair must be the configured house's own (#943).
-            house=HousePlant.of_params(params),
+            plan_power_kw=float(self._current_action.get("power", 0.0)), interval_start=heat_energy.meter_of(self).cycle[0],
+            # The slab pair must be the configured house's own (#943); the heat's interval is the meter's cycle.
+            house=HousePlant.of_params(params), measured_heat_kw=_interval_measured_heat_kw(self),
         )
         if override is None:
             return
diff --git a/custom_components/heatpump_optimizer/flow_lift.py b/custom_components/heatpump_optimizer/flow_lift.py
index 25b8e27b09..98cc4c8c9d 100644
--- a/custom_components/heatpump_optimizer/flow_lift.py
+++ b/custom_components/heatpump_optimizer/flow_lift.py
@@ -148,11 +148,15 @@ class FlowCurveBias:
     #: This cycle's thermal output in kW read off the flow meter, or
     #: ``None`` (#2016). Set by ``observe_temps``; not persisted.
     heat_output_kw: float | None = None
+    #: This cycle's house-circuit heat in kW (``flow_meter.read_house_heat_kw``),
+    #: or ``None``; the interval replay's emitter node. Not persisted.
+    house_heat_kw: float | None = None
 
     def observe_temps(
         self,
         supply: float | None,
         heat_output_kw: float | None = None,
+        house_heat_kw: float | None = None,
     ) -> None:
         """Record this cycle's readings, or clear them: the supply
         water temperature and the flow meter's thermal output.
@@ -169,6 +173,7 @@ class FlowCurveBias:
             else None
         )
         self.heat_output_kw = heat_output_kw
+        self.house_heat_kw = house_heat_kw
 
     def observe(self, measured_supply: float, curve_supply: float) -> None:
         """Fold one (measured, curve) pair into the bias."""
diff --git a/custom_components/heatpump_optimizer/flow_meter.py b/custom_components/heatpump_optimizer/flow_meter.py
index a230fbc7d9..d1c75d3f59 100644
--- a/custom_components/heatpump_optimizer/flow_meter.py
+++ b/custom_components/heatpump_optimizer/flow_meter.py
@@ -17,12 +17,15 @@ Kept free of Home Assistant imports so it can be unit-tested directly, like
 """
 from __future__ import annotations
 
+import logging
 from typing import Any
 
-from . import const
+from . import const, mixing_valve
 from .flow_lift import read_water_temps
 from .heat_energy import SPACE, observed_duty
-from .thermal_model import FLOW_HEAT_KEYS, UNMETERED_POWER_FREEZE, probe_install
+from .thermal_model import FLOW_HEAT_KEYS, UNMETERED_POWER_FREEZE, ThermalParameters, probe_install
+
+_LOGGER = logging.getLogger(__name__)
 
 #: The least flow, kg/s (1.2 L/min), the meter reads as water moving while the
 #: compressor runs on a duty it sees. Below it the loop's pump is off, air-locked
@@ -138,6 +141,94 @@ def read_heat_output_kw(
     )
 
 
+#: The house circuit's meter: flow, supply probe, return probe (all three or none).
+HOUSE_HEAT_KEYS: tuple[str, ...] = (
+    const.CONF_HOUSE_FLOW_METER_ENTITY, const.CONF_HOUSE_SUPPLY_TEMP_ENTITY,
+    const.CONF_HOUSE_RETURN_TEMP_ENTITY)
+
+
+def read_house_heat_kw(reader: Any, config: Any, cooling: bool = False) -> float | None:
+    """The heat the house circuit's emitters receive this cycle, kW, or ``None``.
+
+    Flow x c_p x (house supply - house return) on the emitters' water, after
+    any valve or buffer (R11-OWNER-FLOW-METER-HEAT-P2). ``None`` with any of
+    :data:`HOUSE_HEAT_KEYS` unset, unreadable or stale, an unlisted flow unit,
+    a cooling mode (``cooling``), or a drop of zero or less with water moving
+    (a cooling circuit, or swapped probes). A flow under
+    :data:`MIN_RUN_FLOW_KG_S` is 0.0: the circuit pump is off and the emitters
+    receive nothing, whatever the compressor does. Never the pump's output:
+    it enters no ``read_heat_output_kw``, ``measured_heat`` or COP evidence.
+    """
+    cfg = config or {}
+    if cooling or not all(cfg.get(k) for k in HOUSE_HEAT_KEYS):
+        return None
+    flow = reader.read_flow_kg_s(const.CONF_HOUSE_FLOW_METER_ENTITY)
+    supply = reader.read(const.CONF_HOUSE_SUPPLY_TEMP_ENTITY)
+    returned = reader.read(const.CONF_HOUSE_RETURN_TEMP_ENTITY)
+    if not (flow.ok and supply.ok and returned.ok):
+        return None
+    if flow.value < MIN_RUN_FLOW_KG_S:
+        return 0.0
+    return thermal_output_kw(flow.value, supply.value, returned.value)
+
+
+def _separated(cfg: Any) -> bool:
+    """A valve or a probed buffer separates the pump's loop from the house's."""
+    return mixing_valve.is_throttling(cfg.get(const.CONF_MIXING_VALVE_MODE)) or bool(
+        cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY))
+
+
+def house_probe_suggestions(config: Any) -> dict[str, Any]:
+    """The house probe slots' pre-fill from entities already on the same water.
+
+    Behind a valve: the valve outlet, and on one zone the floor return. A
+    probed buffer without a valve: its probe for the supply. Otherwise the
+    pump's own probes, the house's water on a direct plant. A suggestion is
+    rendered, never written (:func:`house_meter_page`).
+    """
+    cfg = config or {}
+    _, supply, ret = HOUSE_HEAT_KEYS
+    if mixing_valve.is_throttling(cfg.get(const.CONF_MIXING_VALVE_MODE)):
+        return {supply: cfg.get(const.CONF_VALVE_OUTLET_TEMP_ENTITY), ret: None if
+                ThermalParameters.from_config(cfg).two_zone_enabled else cfg.get(const.CONF_FLOOR_RETURN_TEMP_ENTITY)}
+    if cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY):
+        return {supply: cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY), ret: None}
+    return {supply: cfg.get(const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY), ret: cfg.get(const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)}
+
+
+def house_meter_refusal(page: Any, current: Any) -> dict[str, str]:
+    """The options flow's refusals of the house meter, judged like
+    :func:`needs_probes` on a save that changes one of :data:`HOUSE_HEAT_KEYS`.
+    Refused: a house flow sensor without both house probes, and one on the
+    layout whose slab bypasses the valve, where only the radiators' water
+    passes the meter."""
+    saved = {**current, **page}
+    flow, *probes = HOUSE_HEAT_KEYS
+    if not any(k in page and page[k] != current.get(k) for k in HOUSE_HEAT_KEYS) or not saved.get(flow):
+        return {}
+    if not all(map(saved.get, probes)):
+        return {"base": "house_flow_meter_needs_probes"}
+    params = ThermalParameters.from_config(saved)
+    return {"base": "house_flow_meter_direct_slab"} if params.two_zone_enabled and params.slab_fed_direct else {}
+
+
+def house_meter_page(page: dict[str, Any], current: Any) -> dict[str, Any]:
+    """What a page saves of the house meter: without a house flow sensor in
+    force a probe slot's value is dropped, so a kept pre-fill stores nothing
+    (a cleared slot still clears).
+    A pump-loop probe in a house slot while a valve or buffer separates the
+    loops is logged, never refused."""
+    saved = {**current, **page}
+    flow, *probes = HOUSE_HEAT_KEYS
+    if not saved.get(flow):
+        return {k: v for k, v in page.items() if k not in probes or not v}
+    pump = {saved.get(k) for k in FLOW_HEAT_KEYS[1:]} - {None, ""}
+    if _separated(saved) and pump & {saved.get(k) for k in probes}:
+        _LOGGER.warning("House meter: a heat pump loop probe sits in a house probe slot, "
+                        "but a valve or buffer separates the two loops' water")
+    return page
+
+
 def replay_freeze(
     frozen: str | None, config: Any, heat_kw: float | None
 ) -> str | None:
@@ -202,16 +293,20 @@ def space_reference_cop(
 
 
 def observe_water(
-    bias: Any, reader: Any, config: Any, running: bool | None = None, signals: Any = None
+    bias: Any, reader: Any, config: Any, running: bool | None = None, signals: Any = None,
+    cooling: bool = False,
 ) -> None:
-    """Fold this cycle's supply temperature and heat output into the flow-bias holder.
+    """Fold this cycle's supply temperature, heat output and house-circuit heat
+    into the flow-bias holder.
 
     ``running`` is the compressor's settled class and ``signals`` this cycle's
-    ``pump_signals`` read, whose duty :func:`metered_run` reads.
+    ``pump_signals`` read, whose duty :func:`metered_run` reads; ``cooling``
+    the pump's cooling mode, which :func:`read_house_heat_kw` refuses.
     """
     temps = read_water_temps(reader)
     duty = None if signals is None else observed_duty(signals.mode.key, signals.mode_live)
     run = metered_run(running, duty, probe_install(config).heat_sees_dhw)
     bias.observe_temps(
-        temps[0], heat_output_kw=read_heat_output_kw(reader, config, temps, run)
+        temps[0], heat_output_kw=read_heat_output_kw(reader, config, temps, run),
+        house_heat_kw=read_house_heat_kw(reader, config, cooling),
     )
diff --git a/custom_components/heatpump_optimizer/heat_price.py b/custom_components/heatpump_optimizer/heat_price.py
new file mode 100644
index 0000000000..4213b5f7bb
--- /dev/null
+++ b/custom_components/heatpump_optimizer/heat_price.py
@@ -0,0 +1,93 @@
+"""The thermal energy price of each plan step (#4167, requested by rasenschachmatt).
+
+A step's heat price is the electricity price the plan priced the step at,
+divided by the COP the plan priced its heat at: currency per kWh of heat. The
+COPs are the solver's own, published on the result
+(``OptimizationResult.space_cop`` and ``dhw_cop``) by the two functions below.
+They call the COP law the solve does, ``compute_cop`` and ``compute_cop_dhw``,
+behind which the nameplate law, a performance map and a learned scale all sit.
+The chart divides nothing, and nothing computes a second COP for it.
+
+The figure excludes the part-load derate (``heat_per_cop_kw``), which is
+undefined on a step the pump is not planned to run.
+"""
+
+from __future__ import annotations
+
+import math
+from typing import Any
+
+import numpy as np
+
+from . import mixing_valve
+
+#: Decimal places a published heat price keeps, the price's own precision.
+HEAT_PRICE_DECIMALS = 3
+
+
+def space_cops(
+    model: Any,
+    outdoor_temps: np.ndarray,
+    humidity: list[float | None],
+    buffer_temps: np.ndarray | None,
+) -> list[float]:
+    """Per step, the space-heating COP at the step's start, as the simulator prices it, at
+    ``humidity[i]``, the step's humidity as the solve resolves it (``None``: the ambient).
+
+    Behind a throttling valve the tank is the flow, so the law reads the
+    planned tank temperature at the step's start (``buffer_temps[i]``), as
+    ``_simulate_step_single`` and ``_simulate_step_two_zone`` do; where
+    ``_substeps_and_loss`` splits a step, this is its first sub-step's COP.
+    A throttled plan without a tank trajectory to read returns ``[]``.
+    """
+    n = len(outdoor_temps)
+    flows: list[float | None] = [None] * n
+    if mixing_valve.is_throttling(model.params.mixing_valve_mode):
+        if buffer_temps is None or len(buffer_temps) < n:
+            return []
+        flows = [float(t) for t in buffer_temps[:n]]
+    return [
+        float(model.compute_cop(float(outdoor_temps[i]), humidity=humidity[i], flow_temp=flows[i]))
+        for i in range(n)
+    ]
+
+
+def dhw_cops(
+    planner: Any,
+    outdoor_temps: np.ndarray,
+    humidity: np.ndarray | None,
+    dhw_temps: np.ndarray | None,
+    combi_dhw_fraction: float | None,
+) -> list[float]:
+    """Per step, the hot-water COP the planner prices the published tank trajectory at.
+
+    ``DhwPlanner._dhw_cop_profile`` at the trajectory's start-of-step
+    temperatures, the profile its refine settles on. ``[]`` on a combi store,
+    whose hot water is drawn from the space store and priced there, or
+    without a trajectory.
+    """
+    n = len(outdoor_temps)
+    if combi_dhw_fraction is not None or dhw_temps is None or len(dhw_temps) < n:
+        return []
+    return [float(c) for c in planner._dhw_cop_profile(outdoor_temps, dhw_temps[:n], humidity)]
+
+
+def heat_prices(
+    prices: list[float], cops: list[float], n: int, cooling: bool,
+) -> list[float | None]:
+    """Per step of ``n``, ``prices[i] / cops[i]`` rounded to ``HEAT_PRICE_DECIMALS``, else ``None``.
+
+    ``None`` where the price is missing, the COP list is short, the COP is
+    not finite or not positive, and on every step while the pump reads
+    cooling, where a heating price would describe heat nobody buys. A zero
+    or negative price divides as is, its sign kept.
+    """
+    out: list[float | None] = []
+    for i in range(n):
+        price = prices[i] if i < len(prices) else None
+        cop = cops[i] if i < len(cops) else None
+        if cooling or price is None or cop is None or not math.isfinite(cop) or cop <= 0:
+            out.append(None)
+        else:
+            out.append(round(float(price) / cop, HEAT_PRICE_DECIMALS))
+    return out
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index 1985f49b78..c0c7fe7adc 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.2.6"
+  "version": "10.3.0"
 }
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index 0d16ff6667..3e7bdce802 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -55,7 +55,7 @@ from typing import Any, Callable, Iterable
 import numpy as np
 from scipy.optimize import minimize
 
-from . import mixing_valve, pv, slot_drivers
+from . import heat_price, mixing_valve, pv, slot_drivers
 from .const import (
     DEFAULT_CYCLING_COST,
     DEFAULT_PRICE_RISK_LAMBDA,
@@ -910,6 +910,11 @@ def _floor_demand_at_target(
     return u * (target - outdoor_temp) - a - b
 
 
+def _float_list(values: Any, keep: bool = True) -> list[float]:
+    """``values`` as plain floats, pickle-safe for the process route; ``[]`` when absent or not ``keep``."""
+    return [float(v) for v in values] if values is not None and keep else []
+
+
 def _settlement_schedule(
     opt: "HeatPumpOptimizer",
     h: "_Horizon",
@@ -2690,6 +2695,9 @@ class OptimizationResult:
     dhw_heating_cost: float = 0.0
     #: ``heat_energy.combi_dhw_fraction`` of this solve; ``None`` off a combi store.
     combi_dhw_fraction: float | None = None
+    #: Per step, the COP the plan priced each channel's heat at (``heat_price``; #4167); empty without one.
+    space_cop: list[float] = field(default_factory=list)
+    dhw_cop: list[float] = field(default_factory=list)
 
     # Predictive insights
     predictive_info: dict[str, Any] = field(default_factory=dict)
@@ -4062,23 +4070,10 @@ class HeatPumpOptimizer:
             power_schedule=space_power.tolist(),
             room_temp_trajectory=room_temps.tolist(),
             slab_temp_trajectory=slab_temps.tolist(),
-            buffer_temp_trajectory=(
-                [float(v) for v in buffer_temps]
-                if buffer_temps is not None
-                and mixing_valve.is_throttling(self.model.params.mixing_valve_mode)
-                else []
-            ),
-            valve_target_schedule=(
-                [float(v) for v in h.valve_targets]
-                if h.valve_targets is not None
-                else []
-            ),
-            wood_temp_trajectory=(
-                [float(v) for v in wood_temps]
-                if wood_temps is not None
-                and self.model.params.two_tank_modelled
-                else []
-            ),
+            buffer_temp_trajectory=_float_list(
+                buffer_temps, mixing_valve.is_throttling(self.model.params.mixing_valve_mode)),
+            valve_target_schedule=_float_list(h.valve_targets),
+            wood_temp_trajectory=_float_list(wood_temps, self.model.params.two_tank_modelled),
             objective_value=objective_value,
             timestamps=h.timestamps,
             prices=h.money_prices.tolist(),
@@ -4105,16 +4100,14 @@ class HeatPumpOptimizer:
             ],
             upper_setpoints=upper_setpoints,
             lower_setpoints=lower_setpoints,
-            dhw_power_schedule=(
-                dhw_power.tolist() if dhw_power is not None else []
-            ),
+            dhw_power_schedule=_float_list(dhw_power),
             baseline_power_schedule=_baseline_power_list(baseline_power),
             settlement_schedule=_settlement_schedule(self, h, trajectories, buffer_temps, baseline_power),
-            dhw_temp_trajectory=(
-                dhw_temps.tolist() if dhw_temps is not None else []
-            ),
+            dhw_temp_trajectory=_float_list(dhw_temps),
             dhw_heating_cost=dhw_cost,
             combi_dhw_fraction=combi_dhw_fraction,
+            space_cop=heat_price.space_cops(
+                self.model, h.outdoor_temps, [_step_humidity(h.humidity, i) for i in range(h.n_steps)], buffer_temps),
             space_reasons=_mark_blocked_reasons(
                 _mark_manual_reasons(
                     mark_room_floor(classify_space_steps(
@@ -6118,6 +6111,7 @@ class HeatPumpOptimizer:
                 "dhw_hold_hours": round(float(self.model.dhw_hold_hours()), 1),
             },
         )
+        result.dhw_cop = heat_price.dhw_cops(planner, h.outdoor_temps, h.humidity, dhw_temps, self._combi_dhw_fraction)
         return result
 
     def _settlement_caps(
diff --git a/custom_components/heatpump_optimizer/payload.py b/custom_components/heatpump_optimizer/payload.py
index 0f8bd0a24d..8df85a60e6 100644
--- a/custom_components/heatpump_optimizer/payload.py
+++ b/custom_components/heatpump_optimizer/payload.py
@@ -743,6 +743,8 @@ class SpaceForecastStep(TypedDict, total=False):
     lower: float | None
     reason: str | None
     pv_surplus: float | None
+    #: ``price`` over the step's planned COP, per kWh of heat (``heat_price``).
+    heat_price: float | None
 
 
 class DhwForecastStep(TypedDict, total=False):
@@ -755,6 +757,7 @@ class DhwForecastStep(TypedDict, total=False):
     dhw_temp_lo: float | None
     dhw_temp_hi: float | None
     reason: str | None
+    heat_price: float | None
 
 
 class SpacePlan(TypedDict, total=False):
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index c28517922c..5d52a7a308 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -1320,6 +1320,9 @@
               "compressor_freq_entity": "Compressor frequency entity",
               "compressor_freq_sensor": "Actual frequency sensor (recommended for control)",
               "flow_meter_entity": "Water flow sensor (optional)",
+              "house_flow_meter_entity": "House circuit flow sensor (optional)",
+              "house_supply_temp_entity": "House circuit supply temperature (optional)",
+              "house_return_temp_entity": "House circuit return temperature (optional)",
               "freq_control_mode": "Frequency mode",
               "compressor_freq_min_hz": "Lowest compressor frequency",
               "compressor_freq_max_hz": "Highest compressor frequency"
@@ -1328,6 +1331,9 @@
               "compressor_freq_entity": "A number entity exposing the compressor frequency, typically from a Modbus or ESPHome integration. With it configured the optimizer learns a kW-per-Hz map and recommends a frequency — observation only, until you explicitly switch the mode below to control.",
               "compressor_freq_sensor": "A sensor carrying the compressor's ACTUAL frequency, if your integration exposes one separately. Many number entities are setpoint registers that simply echo the last written value — read from an echo, the watchdog can never see divergence and the learned map follows the setpoint instead of the machine. Leave empty only if the number entity's state genuinely tracks the real frequency. Without a number entity this sensor alone is enough to observe; control needs the number.",
               "flow_meter_entity": "A sensor carrying the water flow in the heat pump's own loop, in L/min, L/s, m³/h or kg/s: the same water as the heat pump's supply and return temperature sensors, which it needs, upstream of any mixing valve or wood tank. With a diverter valve, place it after the valve on the space-heating side (recommended: it never sees hot water), or before it and turn on \"covers hot water\". It gives the measured heat the pump delivers, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it.",
+              "house_flow_meter_entity": "A sensor carrying the water flow in the house circuit, after any mixing valve or buffer tank, on the emitters' own water. With both house temperature sensors it gives the heat the radiators or floor actually received, which the house heat-loss learners read in place of the modelled delivery. It needs both house temperature sensors.",
+              "house_supply_temp_entity": "The temperature of the water going out to the radiators or floor, after any valve. Pre-filled from a sensor already on that water when there is one; kept only when a house flow sensor is set.",
+              "house_return_temp_entity": "The temperature of the water coming back from the radiators or floor. Pre-filled from a sensor already on that water when there is one; kept only when a house flow sensor is set.",
               "freq_control_mode": "Observe learns and recommends but never writes. Switch to control only after you have validated the entity against your real hardware: writes go via number.set_value, at most one per five minutes, clamped to the entity's own range, and a reported frequency diverging from the commanded one for three ticks stands the controller back down to observe. Control needs the number entity.",
               "compressor_freq_min_hz": "The compressor's frequency range, used when only the sensor is configured, or when the number entity does not publish its own minimum and maximum. The learned map is divided across this range.",
               "compressor_freq_max_hz": "The top of that range. A number entity's own maximum always wins over this."
@@ -1699,6 +1705,8 @@
       "dhw_window_too_short": "A hot water time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "freq_control_needs_number": "Control writes the frequency through a number entity. Choose one, or keep the mode on observe: a frequency sensor alone can only be observed.",
       "flow_meter_needs_probes": "A water flow sensor needs both of the heat pump's supply and return temperature sensors, on the same water. Set them on the heat pump page, or clear the flow sensor.",
+      "house_flow_meter_needs_probes": "A house circuit flow sensor needs both house supply and return temperature sensors, on the same water. Set them, or clear the house flow sensor.",
+      "house_flow_meter_direct_slab": "A house circuit flow sensor cannot be used where the floor takes tank water past the valve: only the radiators' water would pass it. Clear the house flow sensor.",
       "silent_mode_window_too_short": "A silent mode time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "silent_mode_fraction_uncapped": "A kept silent mode schedule needs the power kept in silent mode below 1.0: at 1.0 the schedule caps nothing. Lower it, or clear the schedule.",
       "disinfection_control_needs_entity": "Control turns the pump's disinfection switch on and off, so it needs one. Pick the switch above, or set the mode back to observe.",
diff --git a/custom_components/heatpump_optimizer/sysid.py b/custom_components/heatpump_optimizer/sysid.py
index e9489bc335..0abfd5ef02 100644
--- a/custom_components/heatpump_optimizer/sysid.py
+++ b/custom_components/heatpump_optimizer/sysid.py
@@ -289,14 +289,17 @@ def _valve_regulates(
 
 
 def _valve_drive(
-    model: ThermalModel, state: ThermalState, q: float, outdoor: float, dt: float
+    model: ThermalModel, state: ThermalState, q: float, outdoor: float, dt: float,
+    measured: bool = False,
 ) -> ThermalState:
     """One step of recorded thermal power ``q`` into the candidate plant.
 
     ``q`` is electrical power times the coordinator's ``compute_cop(outdoor)``.
     Behind a throttling valve the pump charges the tank, whose temperature is
     the flow and costs COP, so ``q`` is turned back into electrical power and
-    the plant prices the lift itself (#1524).
+    the plant prices the lift itself (#1524). A ``measured`` ``q`` is the
+    pump's metered heat, which already carries the lift: it charges the tank
+    as it is.
     """
     if not is_throttling(model.params.mixing_valve_mode):
         return model.simulate_step(
@@ -305,7 +308,7 @@ def _valve_drive(
         )
     return model.simulate_step(
         state, electrical_power=q / model.compute_cop(outdoor),
-        outdoor_temp=outdoor, dt_hours=dt,
+        outdoor_temp=outdoor, dt_hours=dt, measured_heat_kw=q if measured else None,
     )
 
 
@@ -457,6 +460,8 @@ class SysIdSample:
     ``when`` -- the override the same ``step`` call returns governs it -- not
     a metered draw: the meter's reading of that interval closes it a cycle
     later, and reaches ``draw_range.fold`` (R10-CEILING-PROBE item 10).
+    ``measured`` marks a ``power_kw`` overwritten by the pump's measured heat
+    of that interval (``SystemIdentification.step``'s ``measured_heat_kw``).
     """
 
     when: datetime
@@ -464,6 +469,7 @@ class SysIdSample:
     outdoor_temp: float
     power_kw: float
     phase: str
+    measured: bool = False
 
 
 @dataclass
@@ -762,13 +768,13 @@ def _simulate_slab_path(
     ua: float,
     room_cap: float,
     gains: float,
-    slab_mass: float,
-    slab_transfer: float,
+    slab_pair: tuple[float, float],
     first_room_c: float,
     outdoor_c: np.ndarray,
     thermal_kw: np.ndarray,
     dt_hours: np.ndarray,
     two_zone: ThermalParameters | None = None,
+    measured: np.ndarray | None = None,
 ) -> np.ndarray:
     """Roll a candidate two-state plant over the recorded thermal power.
 
@@ -783,15 +789,17 @@ def _simulate_slab_path(
     ``two_zone`` is the declared two-zone plant (#1524): the candidate is
     then that plant with its zones' heat loss scaled to total ``ua`` and
     their masses to total ``room_cap``, observed through the upper zone the
-    coordinator's indoor reading is, with the lower zone hidden.
+    coordinator's indoor reading is, with the lower zone hidden. ``measured``
+    flags the entries of ``thermal_kw`` that are metered heat (:func:`_valve_drive`).
     """
-    model = _candidate_model(ua, room_cap, gains, slab_mass, slab_transfer, two_zone)
+    model = _candidate_model(ua, room_cap, gains, *slab_pair, two_zone)
     state = _held_state(model, first_room_c, float(outdoor_c[0]))
     rooms = [state.upper_floor_temperature]
-    for q, out, dt in zip(thermal_kw, outdoor_c, dt_hours):
+    flags = np.zeros(len(thermal_kw), dtype=bool) if measured is None else measured
+    for q, out, dt, flag in zip(thermal_kw, outdoor_c, dt_hours, flags):
         n_sub = max(1, int(np.ceil(float(dt) / SYSID_ROLLOUT_STEP_HOURS - 1e-9)))
         for _ in range(n_sub):
-            state = _valve_drive(model, state, float(q), float(out), float(dt) / n_sub)
+            state = _valve_drive(model, state, float(q), float(out), float(dt) / n_sub, bool(flag))
         rooms.append(state.upper_floor_temperature)
     return np.asarray(rooms)
 
@@ -891,7 +899,7 @@ def _lm_solve(
 
 def _slab_series(
     usable: list[SysIdSample],
-) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
+) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
     """The recorded series the two-state rollout needs, or None.
 
     ``None`` means fewer than five usable intervals — the one-state fit's
@@ -900,6 +908,7 @@ def _slab_series(
     rooms = np.asarray([s.room_temp for s in usable], dtype=float)
     outdoors = np.asarray([s.outdoor_temp for s in usable], dtype=float)
     powers = np.asarray([s.power_kw for s in usable], dtype=float)
+    measured = np.asarray([s.measured for s in usable], dtype=bool)
     dts = np.asarray(
         [
             utc_elapsed_seconds(b.when, a.when) / 3600.0
@@ -909,7 +918,7 @@ def _slab_series(
     )
     if len(dts) < 5:
         return None
-    return rooms, outdoors, powers, dts
+    return rooms, outdoors, powers, dts, measured
 
 
 def _slab_refusal(
@@ -979,6 +988,7 @@ def _path_error(
     outdoors: np.ndarray,
     powers: np.ndarray,
     dts: np.ndarray,
+    measured: np.ndarray,
     slab_pair: tuple[float, float],
     two_zone: ThermalParameters | None,
 ) -> _PathError:
@@ -990,8 +1000,8 @@ def _path_error(
     def error(x: np.ndarray) -> np.ndarray:
         predicted = _simulate_slab_path(
             float(np.exp(x[0])), float(np.exp(x[1])), float(x[2]),
-            slab_pair[0], slab_pair[1], float(rooms[0]),
-            outdoors[:-1], powers[:-1], dts, two_zone,
+            slab_pair, float(rooms[0]),
+            outdoors[:-1], powers[:-1], dts, two_zone, measured[:-1],
         )
         return np.asarray(predicted[1:] - rooms[1:])
 
@@ -999,7 +1009,7 @@ def _path_error(
 
 
 def _told_path_error(
-    series: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray],
+    series: tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray],
     slab_pair: tuple[float, float],
     two_zone: ThermalParameters | None,
 ) -> Callable[[float, float], _PathError]:
@@ -1257,9 +1267,10 @@ def _declared_night_halfwidth(
     powers = np.array([hold] * settle_rows + [step_kw] * n_step + [0.0] * n_relax)
     outdoors, dts = np.full(powers.size + 1, outdoor), np.full(powers.size, dt)
     rooms = _simulate_slab_path(
-        ua0, cr0, g, *slab_pair, baseline, outdoors[:-1], powers, dts, two_zone
+        ua0, cr0, g, slab_pair, baseline, outdoors[:-1], powers, dts, two_zone
     )
-    told = _told_path_error((rooms, outdoors, np.append(powers, 0.0), dts), slab_pair, two_zone)
+    told = _told_path_error(
+        (rooms, outdoors, np.append(powers, 0.0), dts, np.zeros(powers.size + 1, dtype=bool)), slab_pair, two_zone)
     x0 = np.array([np.log(max(ua0, 1e-3)), np.log(max(cr0, 1e-2)), g])
     w = SLAB_INTERCEPT_PRIOR_SD_KW
     return float(np.hypot(
@@ -1730,8 +1741,11 @@ def step_detached(
     D9-s1-03 (P10): a step can size the injection, price the night on the
     declared plant and fit the finished experiment, which is CPU work the
     event loop must not carry. The coordinator ships a copy to the process
-    worker and takes back the advanced state and the override.
+    worker and takes back the advanced state and the override. A
+    ``measured_heat_kw`` in ``kwargs`` is booked first, over its ``interval_start``
+    to the step's ``now`` (:meth:`SystemIdentification.book_measured`).
     """
+    experiment.book_measured(kwargs.pop("measured_heat_kw", None), kwargs.pop("interval_start", None), kwargs.get("now"))
     override = experiment.step(**kwargs)
     return vars(experiment), override
 
@@ -2150,6 +2164,16 @@ class SystemIdentification:
 
         return None
 
+    def book_measured(self, heat_kw: float | None, start: datetime | None, end: datetime | None) -> None:
+        """The measured heat of the interval ``start`` to ``end`` closing now
+        (``coordinator._interval_measured_heat_kw``), over the estimate on the last sample, which
+        the fit pairs with the rate to the one the next :meth:`step` appends. A last sample over half
+        that interval, the cycle in force, from ``start`` began another (a skipped step): it, a relax
+        sample, an empty series, an ``end`` not past ``start`` and any ``None`` keep the estimate."""
+        if heat_kw is not None and start is not None and end is not None and end > start and self.samples and (
+                last := self.samples[-1]).phase in (PHASE_SETTLING, PHASE_STEP) and abs(last.when - start) * 2 <= end - start:
+            self.samples[-1] = replace(last, power_kw=heat_kw, measured=True)
+
     def _end_step(self, now: datetime) -> None:
         """A fit relaxes; a probe or a sweep ends, and the plan resumes after this interval."""
         if self.kind != KIND_FIT:
@@ -2663,7 +2687,7 @@ class SystemIdentification:
             return SysIdResult(
                 completed=False, reason="not enough usable intervals"
             )
-        rooms, _, _, dts = series
+        rooms, _, _, dts, _ = series
         slab_mass, slab_transfer = self._slab_pair
         ua0, cr0 = self._slab_prior
         if bool(np.any((dts <= 1e-3) | (dts > 2.0))):
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index cd6228f1ad..90fc31c3ce 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -36,6 +36,7 @@ import logging
 import math
 from collections.abc import Mapping
 from dataclasses import astuple, dataclass, field, replace
+from functools import partial
 from typing import Any, cast
 
 import numpy as np
@@ -44,8 +45,9 @@ from . import const
 from . import cop_law
 from . import mixing_valve
 from .valve_store import (
-    SecondSource, SourceStep, buffer_capacity, lift_delivery, single_valve_rates,
-    source_lifts, source_steps, source_track, two_tank_active, two_zone_lift, valve_flow_set,
+    MeteredStep, SecondSource, SourceStep, buffer_capacity, lift_delivery, metered_step, single_valve_rates,
+    source_lifts, source_steps, source_track, two_tank_active, two_zone_flow_set, two_zone_lift,
+    two_zone_uas, valve_flow_set,
     valve_ua,
 )
 from .mixing_valve import MODE_NONE as MIXING_VALVE_MODE_NONE
@@ -2267,8 +2269,7 @@ def combi_space_net_kw(
 
 def _valve_two_zone_delivery(
     p: ThermalParameters, state: ThermalState, thermal_power: float, ext: float,
-    q_buf_loss: float, valve_target: float | None, outdoor_temp: float,
-    zone_loss: tuple[float, float], dt_hours: float, two_tank: bool,
+    q_buf_loss: float, flow_set: float, dt_hours: float, two_tank: bool, *, emitter_factor: float = 1.0,
 ) -> tuple[float, float, float, float, float]:
     """What the two-zone emitters get from the store behind a valve:
     ``(q_rad, q_floor, wood_draw, q_wood_loss, C_w)``, the last three for the
@@ -2279,28 +2280,19 @@ def _valve_two_zone_delivery(
     store cost it. The caller owns the tank state; nothing here writes back,
     and the step's own ``state`` travels as it is -- unpacking its four
     temperatures into parameters would put this signature over the
-    ten-parameter guard for a record the caller already holds.
+    ten-parameter guard for a record the caller already holds. ``flow_set``
+    is the curve the valve holds (``valve_store.two_zone_flow_set``).
     """
     T_upper = state.upper_floor_temperature
     T_slab = state.slab_temperature
     T_buf = state.buffer_tank_temperature
     wood_temp = state.wood_tank_temperature
-    rad_fraction = p.radiator_power_fraction
     c_buf = buffer_capacity(p)
     # The emitter UA is backed out of the nameplate output at a design
     # flow-to-zone difference, so when the valve saturates wide open (tank at
     # or below the curve) this reproduces the delivery the unthrottled branch
     # would give at the design point rather than inventing a new balance.
-    design_power = p.max_electrical_power * p.cop_nominal_floored
-    design_dt = p.emitter_design_delta_t_floored
-    ua_rad = rad_fraction * design_power / design_dt
-    ua_floor = (1.0 - rad_fraction) * design_power / design_dt
-
-    # The plan lowers the curve between charging and the price peak
-    # so the tank keeps its heat for when it is worth most, which a
-    # fixed target physically cannot do.
-    flow_set = valve_flow_set(
-        p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])
+    ua_rad, ua_floor = two_zone_uas(p)
     # The valve mixes return water into the flow, so the emitters see
     # the curve temperature, never raw tank water -- that is what makes
     # stored heat leave at house-demand rate instead of dumping within
@@ -2315,7 +2307,7 @@ def _valve_two_zone_delivery(
     t_mix = min(supply_temp, flow_set)
     q_rad_from_buf = mixing_valve.emitter_delivery(
         mix_temp=t_mix, zone_temp=T_upper, ua=ua_rad
-    )
+    ) * emitter_factor
     # In the valve_upper_direct_slab layout (v3.16.0) only the
     # radiator circuit sits behind the valve; the slab drinks raw
     # tank water, so its delivery follows the tank temperature with
@@ -2327,7 +2319,7 @@ def _valve_two_zone_delivery(
         mix_temp=(T_buf if p.slab_fed_direct else t_mix),
         zone_temp=T_slab,
         ua=ua_floor,
-    )
+    ) * emitter_factor
 
     # ...and the tank cannot deliver heat it does not have. Capping the
     # emitters at the curve made the discharge physical for any tank big
@@ -3124,6 +3116,11 @@ class ThermalModel:
     #: The priced second source's heat this step, kW, sub-step averaged like
     #: the refused ledgers (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510).
     _step_source_kw: float = 0.0
+    #: The house meter's emitter node (``valve_store.metered_step``): the valve
+    #: laws' factor, the emitters' kWh this step, the last metered step.
+    _emitter_factor: float = 1.0
+    _step_emitter_kwh: float = 0.0
+    _step_house: MeteredStep = MeteredStep()
 
     def __init__(self, params: ThermalParameters) -> None:
         """Initialize the thermal model."""
@@ -3722,9 +3719,10 @@ class ThermalModel:
         if throttled:
             q_slab, dT_buf, refused, source_kw = single_valve_rates(
                 p, new_buf, state.slab_temperature, thermal_power + buffer_exo_kw,
-                outdoor_temp, u_eff, valve_target, dt_hours, source,
+                outdoor_temp, u_eff, valve_target, dt_hours, source, emitter_factor=self._emitter_factor,
             )
             thermal_power, new_buf = float(q_slab), float(new_buf + dT_buf * dt_hours)
+            self._step_emitter_kwh += thermal_power * dt_hours
             self._step_buffer_refused = float(refused)
             self._step_source_kw = float(source_kw)
 
@@ -3840,15 +3838,17 @@ class ThermalModel:
         # A priced second source's share of each circuit (R11-OUTSIDE-HYBRID-SOURCE).
         src_rad = src_floor = 0.0
         if throttled:
+            flow_set = two_zone_flow_set(p, valve_target, outdoor_temp, (u_upper, u_lower))
             (q_rad_from_buf, q_floor_from_buf, wood_draw, q_wood_loss,
              C_w) = _valve_two_zone_delivery(
-                p, state, thermal_power, ext, q_buf_loss, valve_target,
-                outdoor_temp, (u_upper, u_lower), dt_hours, two_tank,
+                p, state, thermal_power, ext, q_buf_loss, flow_set, dt_hours, two_tank,
+                emitter_factor=self._emitter_factor,
             )
             if source is not None:
                 q_rad_from_buf, q_floor_from_buf, src_rad, src_floor = lift_delivery(
                     p, state, (q_rad_from_buf, q_floor_from_buf), thermal_power, q_buf_loss,
-                    valve_target, outdoor_temp, (u_upper, u_lower), dt_hours, source)
+                    flow_set, dt_hours, source, emitter_factor=self._emitter_factor)
+            self._step_emitter_kwh += (q_rad_from_buf + q_floor_from_buf + src_rad + src_floor) * dt_hours
         else:
             # No valve: whatever the pump makes reaches the emitters. These two
             # sum to `thermal_power` identically, so the tank is a pass-through
@@ -3956,6 +3956,7 @@ class ThermalModel:
         measured_heat_kw: float | None = None,
         buffer_exo_kw: float = 0.0,
         source: SourceStep | None = None,
+        house_heat_kw: float | None = None,
     ) -> ThermalState:
         """Simulate one time step (dispatches to single or two-zone).
 
@@ -3981,13 +3982,22 @@ class ThermalModel:
         ``WeatherSeries.second_source``'s step (``valve_store.SourceStep``):
         a priced source in series on a valve's flow, its heat booked on
         ``_step_source_kw``; ``None`` or no capacity is the step without one.
+        ``house_heat_kw`` is the house circuit's metered heat for an elapsed
+        interval (``flow_meter.read_house_heat_kw``), the emitters' delivery
+        on a valved step (``valve_store.metered_step``); ``None`` is today's.
         """
+        if house_heat_kw is not None:
+            return metered_step(self, house_heat_kw, dt_hours, partial(
+                self.simulate_step, state, electrical_power, outdoor_temp, wind_speed, precipitation,
+                solar_radiation, dt_hours, external_heat_kw, valve_target, humidity, hour_of_day,
+                measured_heat_kw, buffer_exo_kw, source))
         # Only a throttled step books the buffer cap, so the scratch would
         # otherwise carry a stale value from an earlier step. The wood
         # ledger likewise: only the two-zone step can book it.
         self._step_buffer_refused = 0.0
         self._step_wood_refused = 0.0
         self._step_source_kw = 0.0
+        self._step_emitter_kwh = 0.0
         # Explicit-Euler stability: with u·dt/C past ~2 the update
         # overshoots equilibrium and oscillates divergently. The parameter
         # boundary floors the masses, but a floored mass against a large
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 548f17edbb..83183c217f 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -1320,6 +1320,9 @@
               "compressor_freq_entity": "Entität der Verdichterfrequenz",
               "compressor_freq_sensor": "Sensor der Ist-Frequenz (für die Steuerung empfohlen)",
               "flow_meter_entity": "Wasserdurchflusssensor (optional)",
+              "house_flow_meter_entity": "Durchflusssensor des Hauskreises (optional)",
+              "house_supply_temp_entity": "Vorlauftemperatur des Hauskreises (optional)",
+              "house_return_temp_entity": "Rücklauftemperatur des Hauskreises (optional)",
               "freq_control_mode": "Frequenzmodus",
               "compressor_freq_min_hz": "Niedrigste Verdichterfrequenz",
               "compressor_freq_max_hz": "Höchste Verdichterfrequenz"
@@ -1328,6 +1331,9 @@
               "compressor_freq_entity": "Eine Number-Entität, die die Verdichterfrequenz bereitstellt, typischerweise aus einer Modbus- oder ESPHome-Integration. Ist sie konfiguriert, lernt der Optimierer eine kW-pro-Hz-Kennlinie und empfiehlt eine Frequenz – nur beobachtend, bis du den Modus unten ausdrücklich auf Steuerung umstellst.",
               "compressor_freq_sensor": "Ein Sensor mit der TATSÄCHLICHEN Frequenz des Verdichters, falls deine Integration eine solche separat bereitstellt. Viele Number-Entitäten sind Sollwertregister, die lediglich den zuletzt geschriebenen Wert zurückgeben – liest man aus einem solchen Echo, kann die Überwachung nie eine Abweichung erkennen, und die gelernte Kennlinie folgt dem Sollwert statt der Maschine. Lass ihn nur leer, wenn der Zustand der Number-Entität tatsächlich der echten Frequenz folgt. Ohne Number-Entität genügt dieser Sensor allein zum Beobachten; für die Steuerung wird die Number-Entität benötigt.",
               "flow_meter_entity": "Ein Sensor mit dem Wasserdurchfluss im Kreis der Wärmepumpe selbst, in L/min, L/s, m³/h oder kg/s: dasselbe Wasser wie die Vor- und Rücklauffühler der Wärmepumpe, die er braucht, vor jedem Mischventil und Holzspeicher. Mit Umschaltventil: nach dem Ventil auf der Heizungsseite einbauen (empfohlen: er sieht nie Warmwasser) oder davor, dann „schließt Warmwasser ein“ einschalten. Er liefert die gemessene Wärme der Pumpe, neben jedem Leistungs- oder Frequenzsignal; ein Wärmemengenzähler oder ein thermischer Leistungsmesser hat Vorrang.",
+              "house_flow_meter_entity": "Ein Sensor für den Wasserdurchfluss im Hauskreis, nach einem Mischventil oder Pufferspeicher, am Wasser der Heizflächen. Mit beiden Temperaturfühlern des Hauskreises ergibt er die Wärme, die Heizkörper oder Fußboden tatsächlich erhalten haben; die Lernverfahren für den Wärmeverlust des Hauses lesen sie statt der modellierten Abgabe. Er braucht beide Temperaturfühler des Hauskreises.",
+              "house_supply_temp_entity": "Die Temperatur des Wassers zu den Heizkörpern oder zum Fußboden, nach einem Ventil. Vorausgefüllt mit einem Sensor, der bereits an diesem Wasser sitzt; gespeichert nur mit einem Durchflusssensor des Hauskreises.",
+              "house_return_temp_entity": "Die Temperatur des Wassers, das von den Heizkörpern oder vom Fußboden zurückkommt. Vorausgefüllt mit einem Sensor, der bereits an diesem Wasser sitzt; gespeichert nur mit einem Durchflusssensor des Hauskreises.",
               "freq_control_mode": "Beobachten lernt und empfiehlt, schreibt aber nie. Wechsle erst auf Steuerung, nachdem du die Entität an deiner echten Hardware validiert hast: Geschrieben wird über number.set_value, höchstens einmal pro fünf Minuten, begrenzt auf den eigenen Bereich der Entität, und weicht eine gemeldete Frequenz drei Zyklen lang von der angeforderten ab, fällt der Regler zurück auf Beobachten. Die Steuerung benötigt die Number-Entität.",
               "compressor_freq_min_hz": "Der Frequenzbereich des Verdichters, verwendet, wenn nur der Sensor konfiguriert ist oder die Number-Entität kein eigenes Minimum und Maximum veröffentlicht. Die gelernte Kennlinie wird über diesen Bereich aufgeteilt.",
               "compressor_freq_max_hz": "Das obere Ende dieses Bereichs. Das eigene Maximum einer Number-Entität hat stets Vorrang."
@@ -1699,6 +1705,8 @@
       "dhw_window_too_short": "Ein Warmwasser-Zeitfenster ist kürzer als {min_window_minutes} Minuten. Der Plan wird in {min_window_minutes}-Minuten-Schritten erstellt, daher kann ein kürzeres Fenster zwischen zwei Schritte fallen und nie wirksam werden.",
       "freq_control_needs_number": "Steuern schreibt die Frequenz über eine Number-Entität. Wähle eine aus oder belasse den Modus auf Beobachten: Ein Frequenzsensor allein kann nur beobachtet werden.",
       "flow_meter_needs_probes": "Ein Wasserdurchflusssensor braucht beide Vor- und Rücklauftemperaturfühler der Wärmepumpe am selben Wasser. Lege sie auf der Wärmepumpen-Seite fest oder entferne den Durchflusssensor.",
+      "house_flow_meter_needs_probes": "Ein Durchflusssensor des Hauskreises braucht beide Vor- und Rücklauftemperaturfühler des Hauskreises am selben Wasser. Lege sie fest oder entferne den Durchflusssensor des Hauskreises.",
+      "house_flow_meter_direct_slab": "Ein Durchflusssensor des Hauskreises ist nicht nutzbar, wenn der Fußboden Speicherwasser am Ventil vorbei erhält: nur das Wasser der Heizkörper flösse hindurch. Entferne den Durchflusssensor des Hauskreises.",
       "silent_mode_window_too_short": "Ein Flüstermodus-Zeitfenster ist kürzer als {min_window_minutes} Minuten. Der Plan wird in {min_window_minutes}-Minuten-Schritten erstellt, daher kann ein kürzeres Fenster zwischen zwei Schritte fallen und nie wirksam werden.",
       "silent_mode_fraction_uncapped": "Ein übernommener Flüstermodus-Zeitplan braucht eine im Flüstermodus beibehaltene Leistung unter 1.0: bei 1.0 begrenzt der Zeitplan nichts. Senken Sie sie oder leeren Sie den Zeitplan.",
       "disinfection_control_needs_entity": "Steuern schaltet den Desinfektionsschalter der Pumpe ein und aus und braucht daher einen. Wähle oben den Schalter oder setze den Modus zurück auf Beobachten.",
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index c28517922c..5d52a7a308 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -1320,6 +1320,9 @@
               "compressor_freq_entity": "Compressor frequency entity",
               "compressor_freq_sensor": "Actual frequency sensor (recommended for control)",
               "flow_meter_entity": "Water flow sensor (optional)",
+              "house_flow_meter_entity": "House circuit flow sensor (optional)",
+              "house_supply_temp_entity": "House circuit supply temperature (optional)",
+              "house_return_temp_entity": "House circuit return temperature (optional)",
               "freq_control_mode": "Frequency mode",
               "compressor_freq_min_hz": "Lowest compressor frequency",
               "compressor_freq_max_hz": "Highest compressor frequency"
@@ -1328,6 +1331,9 @@
               "compressor_freq_entity": "A number entity exposing the compressor frequency, typically from a Modbus or ESPHome integration. With it configured the optimizer learns a kW-per-Hz map and recommends a frequency — observation only, until you explicitly switch the mode below to control.",
               "compressor_freq_sensor": "A sensor carrying the compressor's ACTUAL frequency, if your integration exposes one separately. Many number entities are setpoint registers that simply echo the last written value — read from an echo, the watchdog can never see divergence and the learned map follows the setpoint instead of the machine. Leave empty only if the number entity's state genuinely tracks the real frequency. Without a number entity this sensor alone is enough to observe; control needs the number.",
               "flow_meter_entity": "A sensor carrying the water flow in the heat pump's own loop, in L/min, L/s, m³/h or kg/s: the same water as the heat pump's supply and return temperature sensors, which it needs, upstream of any mixing valve or wood tank. With a diverter valve, place it after the valve on the space-heating side (recommended: it never sees hot water), or before it and turn on \"covers hot water\". It gives the measured heat the pump delivers, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it.",
+              "house_flow_meter_entity": "A sensor carrying the water flow in the house circuit, after any mixing valve or buffer tank, on the emitters' own water. With both house temperature sensors it gives the heat the radiators or floor actually received, which the house heat-loss learners read in place of the modelled delivery. It needs both house temperature sensors.",
+              "house_supply_temp_entity": "The temperature of the water going out to the radiators or floor, after any valve. Pre-filled from a sensor already on that water when there is one; kept only when a house flow sensor is set.",
+              "house_return_temp_entity": "The temperature of the water coming back from the radiators or floor. Pre-filled from a sensor already on that water when there is one; kept only when a house flow sensor is set.",
               "freq_control_mode": "Observe learns and recommends but never writes. Switch to control only after you have validated the entity against your real hardware: writes go via number.set_value, at most one per five minutes, clamped to the entity's own range, and a reported frequency diverging from the commanded one for three ticks stands the controller back down to observe. Control needs the number entity.",
               "compressor_freq_min_hz": "The compressor's frequency range, used when only the sensor is configured, or when the number entity does not publish its own minimum and maximum. The learned map is divided across this range.",
               "compressor_freq_max_hz": "The top of that range. A number entity's own maximum always wins over this."
@@ -1699,6 +1705,8 @@
       "dhw_window_too_short": "A hot water time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "freq_control_needs_number": "Control writes the frequency through a number entity. Choose one, or keep the mode on observe: a frequency sensor alone can only be observed.",
       "flow_meter_needs_probes": "A water flow sensor needs both of the heat pump's supply and return temperature sensors, on the same water. Set them on the heat pump page, or clear the flow sensor.",
+      "house_flow_meter_needs_probes": "A house circuit flow sensor needs both house supply and return temperature sensors, on the same water. Set them, or clear the house flow sensor.",
+      "house_flow_meter_direct_slab": "A house circuit flow sensor cannot be used where the floor takes tank water past the valve: only the radiators' water would pass it. Clear the house flow sensor.",
       "silent_mode_window_too_short": "A silent mode time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "silent_mode_fraction_uncapped": "A kept silent mode schedule needs the power kept in silent mode below 1.0: at 1.0 the schedule caps nothing. Lower it, or clear the schedule.",
       "disinfection_control_needs_entity": "Control turns the pump's disinfection switch on and off, so it needs one. Pick the switch above, or set the mode back to observe.",
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index f9ae0f350f..41eb345c21 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -1320,6 +1320,9 @@
               "compressor_freq_entity": "Entitet för kompressorfrekvens",
               "compressor_freq_sensor": "Sensor för faktisk frekvens (rekommenderas för styrning)",
               "flow_meter_entity": "Givare för vattenflöde (valfri)",
+              "house_flow_meter_entity": "Flödesgivare för huskretsen (valfri)",
+              "house_supply_temp_entity": "Framledningstemperatur för huskretsen (valfri)",
+              "house_return_temp_entity": "Returtemperatur för huskretsen (valfri)",
               "freq_control_mode": "Frekvensläge",
               "compressor_freq_min_hz": "Lägsta kompressorfrekvens",
               "compressor_freq_max_hz": "Högsta kompressorfrekvens"
@@ -1328,6 +1331,9 @@
               "compressor_freq_entity": "En number-entitet som exponerar kompressorfrekvensen, oftast från en Modbus- eller ESPHome-integration. Med den konfigurerad lär sig optimeraren en kW-per-Hz-karta och rekommenderar en frekvens — enbart observation tills du uttryckligen byter läget nedan till styrning.",
               "compressor_freq_sensor": "En sensor som bär kompressorns FAKTISKA frekvens, om din integration exponerar en separat. Många number-entiteter är börvärdesregister som bara ekar det senast skrivna värdet — läst från ett eko kan väktaren aldrig se någon avvikelse och den inlärda kartan följer börvärdet i stället för maskinen. Lämna tomt bara om number-entitetens tillstånd verkligen följer den riktiga frekvensen. Utan en number-entitet räcker den här sensorn ensam för att observera; styrning kräver number-entiteten.",
               "flow_meter_entity": "En givare för vattenflödet i värmepumpens egen krets, i L/min, L/s, m³/h eller kg/s: samma vatten som värmepumpens framlednings- och returgivare, som den behöver, före varje shuntventil och vedtank. Med växelventil: placera den efter ventilen på värmesidan (rekommenderas: den ser aldrig varmvatten), eller före den och slå på \"omfattar varmvatten\". Den ger den uppmätta värmen pumpen levererar, bredvid varje effekt- eller frekvenssignal; en värmemängdsmätare eller värmeeffektmätare går före.",
+              "house_flow_meter_entity": "En givare för vattenflödet i huskretsen, efter en shuntventil eller ackumulatortank, på värmekretsens eget vatten. Med båda huskretsens temperaturgivare ger den värmen som radiatorerna eller golvet faktiskt fick, och husets värmeförlustinlärning läser den i stället för den modellerade leveransen. Den behöver båda huskretsens temperaturgivare.",
+              "house_supply_temp_entity": "Temperaturen på vattnet ut till radiatorerna eller golvet, efter en ventil. Förifylld från en givare som redan sitter på det vattnet; sparas bara med en flödesgivare för huskretsen.",
+              "house_return_temp_entity": "Temperaturen på vattnet tillbaka från radiatorerna eller golvet. Förifylld från en givare som redan sitter på det vattnet; sparas bara med en flödesgivare för huskretsen.",
               "freq_control_mode": "Observera lär sig och rekommenderar men skriver aldrig. Byt till styrning först när du har validerat entiteten mot din verkliga hårdvara: skrivningar går via number.set_value, högst en per fem minuter, begränsade till entitetens eget intervall, och en rapporterad frekvens som avviker från den kommenderade i tre cykler ställer ner styrningen till observation igen. Styrning kräver number-entiteten.",
               "compressor_freq_min_hz": "Kompressorns frekvensintervall, som används när bara sensorn är konfigurerad eller när number-entiteten inte publicerar sitt eget minimum och maximum. Den inlärda kartan delas upp över det här intervallet.",
               "compressor_freq_max_hz": "Intervallets övre gräns. En number-entitets eget maximum går alltid före det här."
@@ -1697,6 +1703,8 @@
       "dhw_window_too_short": "En varmvattenperiod är kortare än {min_window_minutes} minuter. Planen görs i steg om {min_window_minutes} minuter, så en kortare period kan hamna mellan två steg och aldrig få någon verkan.",
       "freq_control_needs_number": "Styrning skriver frekvensen via en number-entitet. Välj en, eller behåll läget observera: en frekvenssensor ensam kan bara observeras.",
       "flow_meter_needs_probes": "En flödesgivare behöver både värmepumpens framlednings- och returgivare, på samma vatten. Ange dem på värmepumpssidan, eller töm flödesgivaren.",
+      "house_flow_meter_needs_probes": "En flödesgivare för huskretsen behöver både huskretsens framlednings- och returgivare, på samma vatten. Ange dem, eller töm flödesgivaren för huskretsen.",
+      "house_flow_meter_direct_slab": "En flödesgivare för huskretsen kan inte användas där golvet tar tankvatten förbi ventilen: bara radiatorernas vatten skulle passera den. Töm flödesgivaren för huskretsen.",
       "silent_mode_window_too_short": "Ett tidsfönster för tyst läge är kortare än {min_window_minutes} minuter. Planen görs i steg om {min_window_minutes} minuter, så ett kortare fönster kan hamna mellan två steg och aldrig få effekt.",
       "silent_mode_fraction_uncapped": "Ett behållet schema för tyst läge behöver en effekt i tyst läge under 1.0: vid 1.0 begränsar schemat ingenting. Sänk den, eller töm schemat.",
       "disinfection_control_needs_entity": "Styra slår på och av pumpens desinfektionsbrytare, så det kräver en sådan. Välj brytaren ovan, eller ställ tillbaka läget på observera.",
diff --git a/custom_components/heatpump_optimizer/valve_store.py b/custom_components/heatpump_optimizer/valve_store.py
index 20472af520..ff86af2611 100644
--- a/custom_components/heatpump_optimizer/valve_store.py
+++ b/custom_components/heatpump_optimizer/valve_store.py
@@ -11,7 +11,7 @@ from __future__ import annotations
 
 import math
 from dataclasses import dataclass, replace
-from typing import TYPE_CHECKING, Any, Callable, cast
+from typing import TYPE_CHECKING, Any, Callable, NamedTuple, cast
 
 import numpy as np
 
@@ -102,11 +102,12 @@ def _tank_bounded_draw(
 def single_valve_rates(
     p: ThermalParameters, T_buf: Any, T_slab: Any, thermal_power: Any,
     outdoor_temp: float, u_eff: float, valve_target: float | None,
-    dt_hours: float, source: SourceStep | None = None,
+    dt_hours: float, source: SourceStep | None = None, *, emitter_factor: float = 1.0,
 ) -> tuple[Any, Any, Any, Any]:
     """The single-zone tank behind a valve: (slab delivery kW, dT_buf K/h,
     refused kW, second-source kW), floats or batch arrays through one
-    expression.
+    expression. ``emitter_factor`` scales the circuit's kW at the curve
+    before the store/source split and the tank bound (:func:`metered_step`).
 
     The two-zone throttled law with every emitter on the slab: the pump
     charges the tank, the valve feeds the slab at the curve (or the tank
@@ -125,13 +126,13 @@ def single_valve_rates(
         # A priced source in series on the flow (R11-OUTSIDE-HYBRID-SOURCE):
         # the tank gives its share, the source the rest, the slab both.
         (q_slab,), (source_kw,) = series_lift(
-            [(np.maximum(0.0, ua * (flow_set - T_slab)), T_slab)], flow_set, T_buf,
+            [(np.maximum(0.0, ua * (flow_set - T_slab)) * emitter_factor, T_slab)], flow_set, T_buf,
             lambda drawn: _tank_bounded_draw(
                 drawn, thermal_power, q_buf_loss, c_buf, T_buf, T_slab, dt_hours),
             cast(SourceStep, source), p.emitter_design_delta_t_floored,
         )
     else:
-        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))
+        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab)) * emitter_factor
         q_slab = _tank_bounded_draw(
             drawn, thermal_power, q_buf_loss, c_buf, T_buf, T_slab, dt_hours
         )
@@ -423,6 +424,7 @@ def two_zone_uas(p: ThermalParameters) -> tuple[float, float]:
 def two_zone_lift(
     p: ThermalParameters, temps: tuple[Any, Any, Any], flow_set: Any,
     thermal_power: Any, q_buf_loss: Any, dt_hours: float, source: SourceStep,
+    *, emitter_factor: float = 1.0,
 ) -> tuple[Any, Any, Any, Any]:
     """The two-zone valve's circuits under a priced second source, kW.
 
@@ -434,8 +436,8 @@ def two_zone_lift(
     ua_rad, ua_floor = two_zone_uas(p)
     floor_temp = np.minimum(T_upper, T_slab)
     (st_rad, st_floor), (src_rad, src_floor) = series_lift(
-        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)), T_upper),
-         (np.maximum(0.0, ua_floor * (flow_set - T_slab)), T_slab)],
+        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)) * emitter_factor, T_upper),
+         (np.maximum(0.0, ua_floor * (flow_set - T_slab)) * emitter_factor, T_slab)],
         flow_set, T_buf,
         lambda drawn: _tank_bounded_draw(
             drawn, thermal_power, q_buf_loss, buffer_capacity(p), T_buf,
@@ -453,23 +455,95 @@ def two_tank_active(p: ThermalParameters, state: ThermalState) -> bool:
     return p.two_tank_modelled and state.wood_tank_temperature is not None
 
 
+def two_zone_flow_set(
+    p: ThermalParameters, valve_target: float | None, outdoor_temp: float, zone_loss: tuple[float, float],
+) -> Any:
+    """The curve the two-zone valve holds this step, which the store law and
+    the source's lift both read. The plan lowers it between charging and the
+    price peak so the tank keeps its heat for when it is worth most, which a
+    fixed target physically cannot do."""
+    ua_rad, ua_floor = two_zone_uas(p)
+    return valve_flow_set(p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])
+
+
 def lift_delivery(
     p: ThermalParameters, state: ThermalState, delivery: tuple[float, float],
-    thermal_power: float, q_buf_loss: float, valve_target: float | None,
-    outdoor_temp: float, zone_loss: tuple[float, float], dt_hours: float,
-    source: SourceStep | None,
+    thermal_power: float, q_buf_loss: float, flow_set: float, dt_hours: float,
+    source: SourceStep | None, *, emitter_factor: float = 1.0,
 ) -> tuple[float, float, float, float]:
     """The scalar two-zone valve step's ``(q_rad, q_floor)`` from the store
-    and the source's kW on each circuit: ``delivery`` (the store law's) and
-    no source heat where no source lifts this step, else ``two_zone_lift``
-    at the curve the valve holds."""
+    and the source's kW on each circuit. Where no source lifts this step:
+    ``delivery`` (the store law's, already scaled) and no source heat. Else
+    ``two_zone_lift`` at the curve ``flow_set``, ``emitter_factor`` applied
+    there once."""
     if not (source_active(source) and source_lifts(p, True, two_tank_active(p, state))):
         return delivery[0], delivery[1], 0.0, 0.0
-    ua_rad, ua_floor = two_zone_uas(p)
-    flow_set = valve_flow_set(
-        p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])
     lift = two_zone_lift(
         p, (state.upper_floor_temperature, state.slab_temperature,
             state.buffer_tank_temperature),
-        flow_set, thermal_power, q_buf_loss, dt_hours, cast(SourceStep, source))
+        flow_set, thermal_power, q_buf_loss, dt_hours, cast(SourceStep, source),
+        emitter_factor=emitter_factor)
     return float(lift[0]), float(lift[1]), float(lift[2]), float(lift[3])
+
+
+#: The metered step's fixed point (R11-OWNER-FLOW-METER-HEAT-P2, note dr-nsub):
+#: corrective passes after the first forced one, and the relative error of the
+#: delivered mean against the metered kW that stops them. Three corrections
+#: bring every row the tank bound leaves free within 0.0019 on the 10/35/100 L
+#: grid (``dev/audit/harnesses/r11_flow_meter_house_nsub.py``); a fourth moves
+#: no row the probe measured.
+METERED_CORRECTIONS = 3
+METERED_TOLERANCE = 1e-4
+
+
+class MeteredStep(NamedTuple):
+    """The last metered step (:func:`metered_step`): the metered kW less the
+    published pass's emitter mean, a modelled zero left unforced, the last
+    pass outside tolerance, and the passes run."""
+
+    shortfall_kw: float = 0.0
+    unforced: bool = False
+    unconverged: bool = False
+    passes: int = 1
+
+
+def metered_step(
+    model: ThermalModel, house_kw: float, dt_hours: float, step: Callable[[], ThermalState],
+) -> ThermalState:
+    """One valved step whose emitters deliver the metered ``house_kw``.
+
+    ``step`` runs the model's step from the same opening state each call. The
+    first run, unforced, books the emitters' modelled mean m; the next runs
+    the valve laws with the factor k = ``house_kw`` / m, constant over its
+    sub-steps. A subdivided step's tank feeds its own later sub-steps back.
+    So k is corrected by metered over delivered (k <- k x metered / d), at
+    most ``METERED_CORRECTIONS`` times. It stops once the delivered mean is
+    within ``METERED_TOLERANCE`` of the metered, or is not positive. The last pass is published: its state, and ``_step_house``
+    (:class:`MeteredStep`), whose shortfall is the tank bound's refusal. A
+    modelled mean of zero or less is left unforced: nothing is fabricated.
+    An unvalved or direct-slab layout is the step itself: there the pump's
+    heat is the emitters'.
+    """
+    p = model.params
+    model._step_house = MeteredStep()
+    if not mixing_valve.is_throttling(p.mixing_valve_mode) or (p.two_zone_enabled and p.slab_fed_direct):
+        return step()
+    result, passes = step(), 1
+    delivered_kw = model._step_emitter_kwh / dt_hours
+    if delivered_kw <= 0.0:
+        model._step_house = MeteredStep(house_kw, house_kw > 0.0)
+        return result
+    factor = 1.0
+    try:
+        for _ in range(METERED_CORRECTIONS + 1):
+            factor *= house_kw / delivered_kw
+            model._emitter_factor = factor
+            result, passes = step(), passes + 1
+            delivered_kw = model._step_emitter_kwh / dt_hours
+            if abs(delivered_kw - house_kw) <= METERED_TOLERANCE * house_kw or delivered_kw <= 0.0:
+                break
+    finally:
+        model._emitter_factor = 1.0
+    shortfall = house_kw - delivered_kw
+    model._step_house = MeteredStep(shortfall, False, abs(shortfall) > METERED_TOLERANCE * house_kw, passes)
+    return result
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index bbd36bd387..a92cbf3252 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.2.6";
+const CARD_VERSION = "10.3.0";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
@@ -96,6 +96,9 @@ const STRINGS = {
     "health.input_floor_return_temp_entity_floor": "Floor heating return temperature sensor",
     "health.input_floor_return_temp_entity_radiators": "Radiator loop return temperature sensor",
     "health.input_flow_meter_entity": "Water flow sensor",
+    "health.input_house_flow_meter_entity": "House circuit flow sensor",
+    "health.input_house_supply_temp_entity": "House circuit supply temperature",
+    "health.input_house_return_temp_entity": "House circuit return temperature",
     "health.input_grid_fee_entity": "Live fee sensor",
     "health.input_heat_pump_backup_heater_entity": "Space backup heater",
     "health.input_heat_pump_duty_entity": "Duty under way",
@@ -362,6 +365,10 @@ const STRINGS = {
     "series.dhw_temp": "DHW tank temperature",
     "series.house_temp": "House temperature",
     "series.solar": "Solar irradiance",
+    "series.heat_space": "Heat price, heating",
+    "series.heat_dhw": "Heat price, hot water",
+    "series.heat_note": "Electricity price ÷ planned COP at the start of the step, before part-load losses.",
+    "series.heat_unit": "/kWh heat",
     "wood.alert":
       "Burning wood is cheaper than at least one remaining heat-pump hour.",
     "away.toggle": "Away",
@@ -1043,6 +1050,9 @@ const STRINGS = {
     "health.input_floor_return_temp_entity_floor": "Givare för golvvärmens returtemperatur",
     "health.input_floor_return_temp_entity_radiators": "Givare för radiatorkretsens returtemperatur",
     "health.input_flow_meter_entity": "Givare för vattenflöde",
+    "health.input_house_flow_meter_entity": "Flödesgivare för huskretsen",
+    "health.input_house_supply_temp_entity": "Framledningstemperatur för huskretsen",
+    "health.input_house_return_temp_entity": "Returtemperatur för huskretsen",
     "health.input_grid_fee_entity": "Sensor för aktuell avgift",
     "health.input_heat_pump_backup_heater_entity": "Elpatron för värme",
     "health.input_heat_pump_duty_entity": "Pågående drift",
@@ -1302,6 +1312,10 @@ const STRINGS = {
     "series.dhw_temp": "Varmvattentankens temperatur",
     "series.house_temp": "Innetemperatur",
     "series.solar": "Solinstrålning",
+    "series.heat_space": "Värmepris, uppvärmning",
+    "series.heat_dhw": "Värmepris, varmvatten",
+    "series.heat_note": "Elpris ÷ planerad COP vid stegets början, före dellastförluster.",
+    "series.heat_unit": "/kWh värme",
     "wood.alert":
       "Vedeldning är billigare än minst en återstående värmepumpstimme.",
     "away.toggle": "Borta",
@@ -1938,6 +1952,9 @@ const STRINGS = {
     "health.input_floor_return_temp_entity_floor": "Rücklauftemperatursensor Fußbodenheizung",
     "health.input_floor_return_temp_entity_radiators": "Rücklauftemperatursensor Heizkörperkreis",
     "health.input_flow_meter_entity": "Wasserdurchflusssensor",
+    "health.input_house_flow_meter_entity": "Durchflusssensor des Hauskreises",
+    "health.input_house_supply_temp_entity": "Vorlauftemperatur des Hauskreises",
+    "health.input_house_return_temp_entity": "Rücklauftemperatur des Hauskreises",
     "health.input_grid_fee_entity": "Live-Entgelt-Sensor",
     "health.input_heat_pump_backup_heater_entity": "Zuheizer für Raumheizung",
     "health.input_heat_pump_duty_entity": "Laufender Betrieb",
@@ -2182,6 +2199,10 @@ const STRINGS = {
     "series.dhw_temp": "Temperatur Warmwasserspeicher",
     "series.house_temp": "Haustemperatur",
     "series.solar": "Sonneneinstrahlung",
+    "series.heat_space": "Wärmepreis, Heizung",
+    "series.heat_dhw": "Wärmepreis, Warmwasser",
+    "series.heat_note": "Strompreis ÷ geplanter COP zu Beginn des Schritts, vor Teillastverlusten.",
+    "series.heat_unit": "/kWh Wärme",
     "wood.alert": "Holz zu verbrennen ist günstiger als mindestens eine verbleibende Wärmepumpenstunde.",
     "away.toggle": "Abwesend",
     "away.return": "Zurück",
@@ -2886,6 +2907,46 @@ const SERIES_DEFS = [
     dash: "6 3",
     style: "stepArea",
   },
+  // The heat price (#4167, requested by rasenschachmatt): the step's
+  // electricity price over the COP the plan priced its heat at, published
+  // per row by the integration, so the card divides nothing. One series per
+  // channel, since space heat and hot water run at different COPs in one
+  // step. `hiddenByDefault` keeps every existing card's chart as it was
+  // until the user turns one on; `chipNeedsData` drops the chip where the
+  // install has no such price (no hot-water channel, a combi store, cooling).
+  {
+    key: "heat_space",
+    labelKey: "series.heat_space",
+    axis: "price",
+    unitKey: "series.heat_unit",
+    noteKey: "series.heat_note",
+    panel: "price",
+    color: "#0b7d8c",
+    colorDark: "#2bb3c4",
+    sensor: "space",
+    field: "heat_price",
+    areaOpacity: 0,
+    style: "stepArea",
+    hiddenByDefault: true,
+    chipNeedsData: true,
+  },
+  {
+    key: "heat_dhw",
+    labelKey: "series.heat_dhw",
+    axis: "price",
+    unitKey: "series.heat_unit",
+    noteKey: "series.heat_note",
+    panel: "price",
+    color: "#a8326e",
+    colorDark: "#e0609a",
+    sensor: "dhw",
+    field: "heat_price",
+    areaOpacity: 0,
+    dash: "2 2",
+    style: "stepArea",
+    hiddenByDefault: true,
+    chipNeedsData: true,
+  },
 ];
 
 const VIEW_W = 900;
@@ -7225,6 +7286,7 @@ class PlanSource {
   /** The unit a series renders with. Only the price unit is dynamic: its
    * currency comes from the config, the plan sensor or Home Assistant. */
   seriesUnit(def) {
+    if (def.unitKey) return `${this.currency()}${L(def.unitKey)}`;
     return def.axis === "price" ? this.priceUnit() : def.unit;
   }
 
@@ -9177,7 +9239,7 @@ function seriesPath(s, scaleX, scaleY, plotB) {
         ` L ${pts[0].x.toFixed(2)} ${baseY.toFixed(2)} Z`;
       const fillOpacity =
         s.style === "stepBars" ? 0.35 : s.areaOpacity !== undefined ? s.areaOpacity : 0.18;
-      out.push(
+      if (fillOpacity) out.push(
         `<path class="series" data-key="${s.key}" pointer-events="none" d="${areaD}" fill="${s.color}" fill-opacity="${fillOpacity}" stroke="none"/>`
       );
       // `dash` is the non-colour channel two same-style series need to be
@@ -9719,10 +9781,13 @@ class Legend {
 
   load(cfg) {
     const hidden = {};
-    // Config-provided initial visibility (false => hidden).
+    for (const s of SERIES_DEFS) if (s.hiddenByDefault) hidden[s.key] = true;
+    // Config-provided initial visibility: `false` hides, `true` shows a
+    // series that starts hidden.
     if (cfg.series) {
       for (const [k, v] of Object.entries(cfg.series)) {
         if (v === false) hidden[k] = true;
+        else if (v === true && hidden[k]) hidden[k] = false;
       }
     }
     // localStorage overrides config so user toggles survive reloads.
@@ -9777,7 +9842,7 @@ class Legend {
     const chips = SERIES_DEFS.map((def) => {
       const s = series.find((x) => x.key === def.key);
       const hasData = s ? s.hasData : false;
-      if (def.style === "band" && !hasData) return "";
+      if ((def.style === "band" || def.chipNeedsData) && !hasData) return "";
       const hidden = !!this.hidden[def.key];
       const cls = "chip" + (hidden ? " off" : "") + (hasData ? "" : " nodata");
       const label = L(def.labelKey);
@@ -9820,7 +9885,7 @@ class Legend {
             unit,
             names: extras.map((line) => lineLabel(def, line, isLowerModelled)).join(", "),
           })
-        : `${label} (${unit})`;
+        : `${label} (${unit})${def.noteKey ? ` – ${L(def.noteKey)}` : ""}`;
       return `<button type="button" class="${cls}" data-key="${
         def.key
       }" aria-pressed="${hidden ? "false" : "true"}"${
@@ -17194,7 +17259,9 @@ class HeatpumpOptimizerCardEditor extends HTMLElement {
     const cfg = this._config || {};
     const series = {};
     for (const d of SERIES_DEFS) {
-      series[d.key] = !(cfg.series && cfg.series[d.key] === false);
+      series[d.key] = d.hiddenByDefault
+        ? !!(cfg.series && cfg.series[d.key] === true)
+        : !(cfg.series && cfg.series[d.key] === false);
     }
     return { ...DEFAULTS, ...cfg, series };
   }
@@ -17262,10 +17329,11 @@ class HeatpumpOptimizerCardEditor extends HTMLElement {
         config[key] = v[key];
       }
     }
-    // Series: only "start hidden" is worth storing; `true` is the default.
+    // Series: only a choice that differs from the series' default is stored.
     const series = {};
     for (const d of SERIES_DEFS) {
-      if (v.series && v.series[d.key] === false) series[d.key] = false;
+      const shown = v.series ? v.series[d.key] : undefined;
+      if (shown === !!d.hiddenByDefault) series[d.key] = shown;
     }
     if (Object.keys(series).length) config.series = series;
     else delete config.series;
diff --git a/dev/audit/config/bugclasses.json b/dev/audit/config/bugclasses.json
index 17d03b5e5d..d0461d8dd3 100644
--- a/dev/audit/config/bugclasses.json
+++ b/dev/audit/config/bugclasses.json
@@ -5351,6 +5351,22 @@
         "dev/audit/rca/R11-RCA-SELFTEST-TABLE-DRIFT.md"
       ]
     },
+    "instrument-selftest-main-red": {
+      "class": "R11-SELFTEST-LIVE-CAP-RACE",
+      "level": "class",
+      "subject": "instrument-self-tests red on main and every open pull request: a D5 seat's text units, a sum two merges each fit, passed ledger.max_units (8 instances 2026-11-26..12-09, 2 on main)",
+      "trigger": "owner order 2026-12-09: recurring main red on instrument-self-tests owes an RCA and a permanent countermeasure",
+      "date": "2026-12-10",
+      "status": "proposed",
+      "parts_missing": [],
+      "process_state": "(c) every pull request ran the steps and they passed; a per-head run cannot measure a sum over the merge of two heads",
+      "countermeasure": "elimination: check_scopes.py --self-test reads hermetic caps and pins the cap at its boundary; owner_only_channel.py's SCOPES arm lifts the caps; the committed cap is read at the round's baseline only",
+      "landed": null,
+      "in_tree_home": "dev/audit/rca/instrument-selftest-main-red.md",
+      "doc": [
+        "dev/audit/rca/instrument-selftest-main-red.md"
+      ]
+    },
     "R10-RCA-FEATURES-WEEKEND-CLOCK": {
       "class": null,
       "level": "instance-or-process",
@@ -6853,6 +6869,46 @@
       "class_rca_on_record": true
     }
   },
+  "R11-SELFTEST-LIVE-CAP-RACE": {
+    "kind": "instrument",
+    "mechanism": "A per-pull-request self-test asserts a sum over the tree against a committed cap: check_scopes.py --self-test's live arms and owner_only_channel.py's SCOPES arm refused the live scopes whenever a D5 seat's text_ledger units passed ledger.max_units, so two pull requests each inside the headroom merged over it (#4146 +10 and #4197 +6 on 4490 of 4500) and main and every later head went red on a breach no diff introduced",
+    "rounds": [],
+    "instances": [],
+    "per_round": {},
+    "total": 0,
+    "max_per_round": 0,
+    "detector": "python3 -I tools/audit/check_scopes.py --repo <checkout> --ref <baseline>: `over ledger.max_units N: <seat> holds M units`, run by .claude/workflows/audit-find.js Prepare at the round's baseline",
+    "detector_idea": null,
+    "barrier": "tools/audit/check_scopes.py --self-test reads hermetic_caps (each ledger cap its dimension's largest seat at the tree plus one) and pins the cap at its boundary instead; dev/audit/harnesses/owner_only_channel.py's SCOPES arm lifts the caps it does not test; the committed cap is read only by the default invocation at the round's baseline",
+    "status": "barriered",
+    "nearest_existing": "R11-SELFTEST-TABLE-ADDITIONS",
+    "mechanism_difference": "R11-SELFTEST-TABLE-ADDITIONS is a set a merge adds to that the table lags; here a sum two merges each fit spends a shared cap, so no head is red until both land",
+    "aliases": [
+      "D5 seat over ledger.max_units reddens instrument-self-tests"
+    ],
+    "non_round_note": "Process defect from dev/audit/rca/instrument-selftest-main-red.md, not an audit finding, not counted in total. Instances: the D5 re-cuts and the cap raise of scopes.json from 2026-11-26 to 2026-12-09.",
+    "non_round_instances": [
+      "7df39f349a",
+      "#3872",
+      "d65faa1998",
+      "d9a364219b",
+      "a20ca56b80",
+      "7d28869eee",
+      "#4182",
+      "037b184326"
+    ],
+    "rca": [
+      "instrument-selftest-main-red"
+    ],
+    "rules": [],
+    "rca_planned": [],
+    "trigger": {
+      "per_round": false,
+      "cross_round": false,
+      "barriered_any": false,
+      "class_rca_on_record": true
+    }
+  },
   "N-host-platform-unrun": {
     "kind": "instrument",
     "mechanism": "A shell self-test asserts on output of a host program that differs between the operator's macOS seat and every Linux host that runs it before merge (BSD wc pads its count; the seat's python3 is a shim resolved under HOME), so it is green on Linux CI and red only on the macOS seat, at the opener, the dearest point: three prepr.sh --self-test failures in round 10",
diff --git a/dev/audit/config/finding.schema.json b/dev/audit/config/finding.schema.json
index 09fbaf7355..2b4a8f899c 100644
--- a/dev/audit/config/finding.schema.json
+++ b/dev/audit/config/finding.schema.json
@@ -100,7 +100,7 @@
         "files": {"type": "array", "items": {"type": "string"}},
         "expected_golden_drift": {"type": "array", "items": {"type": "string"}},
         "stop_rule_class": {"enum": ["bug", "hygiene"]},
-"class_guess": {"enum": ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10", "I1", "I2", "I3", "I4", "I5", "N-future-instant", "P11", "N-restart", "N-solve-recompute", "N-structure-blind", "N-name-sort", "N-shared-config", "N-approval-rebuy", "N-finally-return", "N-step-grid", "N-reap-lock", "N-staleness", "N-silent-zero", "N-orphaned-handoff", "N-postreview-merge-red", "R9-ROW-STALE", "N-registry-leak", "N-future-clamp", "N-no-expiry", "N-log-flood", "N-gate-yield", "N-move-stale-path", "N-period-rollover", "N-confounded-learner", "N-leaf-imports-solver", "N-order-coupling", "N-restore-race", "N-silent-stop", "N-body-lint-bounce", "N-train-only-predicate", "N-p2b-assembly-reader", "N-vocabulary-drift", "N-unmetered-reference", "N-livehead-operator-cancel", "N-dispatch-overreach", "R10-TOPIC-FAMILY", "N-relay-handoff-starvation", "N-stamp-claim-conflict", "R10-SELFTEST-RED-INTRODUCED", "N-provisional-gate-red-read-final", "R10-SELFTEST-TABLE-SHRINK", "N-host-platform-unrun", "N-uncleared-issue", "N-dropped-refresh", "N-unordered-tiebreak", "N-swallowed-failure", "N-entry-data-placement", "N-entity-metadata", "N-mode-coupled-write", "N-unreleased-hold", "N-stale-step-actuation", "N-partial-window-extrapolation", "N-dead-input", "N-table-value", "N-wrong-law", "N-objective-as-money", "N-missing-unit-scale", "N-partial-payload-parse", "N-inverted-aggregate", "N-event-misattribution", "N-untranslated-splice", "N-copy-style", "N-comment-style", "N-orphan-doc", "N-instrument-locator", "N-duplicated-rule", "N-unbudgeted-background", "N-unbounded-retention", "R11-SELFTEST-TABLE-ADDITIONS", "new"], "description": "The finder's guess at the bug class: an id in dev/audit/config/bugclasses.json, or new. The verifier's V3 lens confirms or corrects it; the judge assigns the class. The enum is exactly that file's ids plus new (check-wave-script.mjs holds the two equal), so a class the judge adds lands in both in one pull request"}
+"class_guess": {"enum": ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9", "P10", "I1", "I2", "I3", "I4", "I5", "N-future-instant", "P11", "N-restart", "N-solve-recompute", "N-structure-blind", "N-name-sort", "N-shared-config", "N-approval-rebuy", "N-finally-return", "N-step-grid", "N-reap-lock", "N-staleness", "N-silent-zero", "N-orphaned-handoff", "N-postreview-merge-red", "R9-ROW-STALE", "N-registry-leak", "N-future-clamp", "N-no-expiry", "N-log-flood", "N-gate-yield", "N-move-stale-path", "N-period-rollover", "N-confounded-learner", "N-leaf-imports-solver", "N-order-coupling", "N-restore-race", "N-silent-stop", "N-body-lint-bounce", "N-train-only-predicate", "N-p2b-assembly-reader", "N-vocabulary-drift", "N-unmetered-reference", "N-livehead-operator-cancel", "N-dispatch-overreach", "R10-TOPIC-FAMILY", "N-relay-handoff-starvation", "N-stamp-claim-conflict", "R10-SELFTEST-RED-INTRODUCED", "N-provisional-gate-red-read-final", "R10-SELFTEST-TABLE-SHRINK", "N-host-platform-unrun", "N-uncleared-issue", "N-dropped-refresh", "N-unordered-tiebreak", "N-swallowed-failure", "N-entry-data-placement", "N-entity-metadata", "N-mode-coupled-write", "N-unreleased-hold", "N-stale-step-actuation", "N-partial-window-extrapolation", "N-dead-input", "N-table-value", "N-wrong-law", "N-objective-as-money", "N-missing-unit-scale", "N-partial-payload-parse", "N-inverted-aggregate", "N-event-misattribution", "N-untranslated-splice", "N-copy-style", "N-comment-style", "N-orphan-doc", "N-instrument-locator", "N-duplicated-rule", "N-unbudgeted-background", "N-unbounded-retention", "R11-SELFTEST-TABLE-ADDITIONS", "R11-SELFTEST-LIVE-CAP-RACE", "new"], "description": "The finder's guess at the bug class: an id in dev/audit/config/bugclasses.json, or new. The verifier's V3 lens confirms or corrects it; the judge assigns the class. The enum is exactly that file's ids plus new (check-wave-script.mjs holds the two equal), so a class the judge adds lands in both in one pull request"}
       },
       "allOf": [
         {
diff --git a/dev/audit/harnesses/owner_only_channel.py b/dev/audit/harnesses/owner_only_channel.py
index eb62f85102..a46129701f 100755
--- a/dev/audit/harnesses/owner_only_channel.py
+++ b/dev/audit/harnesses/owner_only_channel.py
@@ -270,6 +270,12 @@ def p10() -> None:
 
 def scopes_shape() -> None:
     table = json.loads((ROOT / "dev/audit/config/scopes.json").read_text())
+    # This arm pins the owner-only dimension's shape, not the tree's headroom under a ledger cap,
+    # which two merges can spend between them (dev/audit/rca/instrument-selftest-main-red.md): the
+    # caps are lifted here, and check_scopes.py's own --self-test reads the cap at its boundary.
+    for d in table.values():
+        if isinstance(d, dict) and "ledger" in d:
+            d["ledger"]["max_units"] = sys.maxsize
     steps, src = ["M1", "M2", "M3", "M4"], ["S1", "S2", "S3", "S4", "S5"]
     good = {"s1": [{"files": ["**"], "steps": ["M1", "M2"], "axis": ["S1"]}], "s2": [{"files": ["**"], "steps": ["M3", "M4"], "axis": ["S1"]}],
             "s3": [{"files": ["**"], "steps": steps, "axis": ["S2"]}], "s4": [{"files": ["**"], "steps": steps, "axis": ["S3"]}],
diff --git a/dev/audit/harnesses/r10_plan_page_mutants.py b/dev/audit/harnesses/r10_plan_page_mutants.py
index ef73e6c868..97968c3d03 100644
--- a/dev/audit/harnesses/r10_plan_page_mutants.py
+++ b/dev/audit/harnesses/r10_plan_page_mutants.py
@@ -49,7 +49,16 @@ import mutant_guard  # noqa: E402 -- restores the mutated file on a kill (SIGTER
 
 MUTANTS = [
     ("M0", PAGE, None, None),
-    ("live", PAGE, "elif _stage(entry) in replan.LIVE_STAGES:", "elif False:"),
+    ("live", PAGE, "elif pg.get(\"live\"):", "elif False:"),
+    # R11-PLAN-PAGE-TWO-TAB: liveness is replan's, the lede's refs clause is evidence-only,
+    # and the next round stays off this round's tab and closure (carry 0's null control).
+    ("live-by-stage-word", PAGE, "elif pg.get(\"live\"):", "elif _stage(entry) in replan.LIVE_STAGES:"),
+    ("demoted-suffix", PAGE, "        if g in demoted:\n", "        if False:\n"),
+    ("page-round-exclusion", PAGE, "    roster = roster_lib.round_roster(roster, round_n) if later else roster\n", ""),
+    ("page-round-issues", PAGE, "    if theirs - mine:\n", "    if False:\n"),
+    ("plan-round-exclusion", PLAN, "    plan = build_plan(roster_lib.round_roster(roster, round_n), durations,",
+     "    plan = build_plan(roster, durations,"),
+    ("lede-refs-unconditional", PAGE, "if gen.get(\"liveness\") == \"evidence\" else \"\")", "if True else \"\")"),
     ("blocked", PAGE, "elif blk and not part:", "elif False:"),
     ("hotfix-mark", PAGE, "g not in done and roster_lib.is_hotfix(entry),",
      "g not in done and False,"),
@@ -172,10 +181,10 @@ MUTANTS = [
      "return min(found)[1] if found else None"),
     ("phases-no-host-path", PHASES, "        return p.name\n", "        return str(p)\n"),
     ("phases-drawn", PAGE,
-     '"phases": plan_phases.section(*phases, axis=time_axis(plan)) if phases else "",',
-     '"phases": "",'),
-    ("phases-shared-axis", PAGE, "plan_phases.section(*phases, axis=time_axis(plan))",
-     "plan_phases.section(*phases, axis=None)"),
+     '"phases": plan_phases.section(*phases, axis=time_axis(plan),',
+     '"phases": "" if True else plan_phases.section(*phases, axis=time_axis(plan),'),
+    ("phases-shared-axis", PAGE, "plan_phases.section(*phases, axis=time_axis(plan),",
+     "plan_phases.section(*phases, axis=None,"),
     ("phases-keep-groups-page", PAGE, '        "flow": flow_section(plan, rows, flow),',
      '        "flow": "" if phases else flow_section(plan, rows, flow),'),
     ("phases-cut-off-axis", PHASES, "if b < t0 or a > t_end:", "if False:"),
diff --git a/dev/audit/harnesses/r11_flow_meter_house_nsub.py b/dev/audit/harnesses/r11_flow_meter_house_nsub.py
new file mode 100644
index 0000000000..a7a9bbcdbc
--- /dev/null
+++ b/dev/audit/harnesses/r11_flow_meter_house_nsub.py
@@ -0,0 +1,92 @@
+#!/usr/bin/env python3
+"""The house meter's metered step on subdivided valved steps (note dr-nsub).
+
+R11-OWNER-FLOW-METER-HEAT-P2's cost and error harness: the fixer's probe at
+handoff-wip 9ef39e8f35 (BLOCKED.md), extended to drive the production
+``simulate_step(house_heat_kw=...)`` and to time a pass. A single-zone
+throttled step behind a buffer of 10/35/100/300 L (n_sub 26/8/3/1) on one
+opening state; the metered kW is f times the unforced emitter mean, f in
+{0.5, 0.8, 1.2, 1.5}. Run from a worktree root, at the base and the head:
+
+    PYTHONPATH=tests/hastub:custom_components \
+        python3 dev/audit/harnesses/r11_flow_meter_house_nsub.py
+
+Columns: buffer L, n_sub, f, the relative error of the published delivered
+mean against the metered kW with the correction cap at 0 (one forced pass,
+the approved note's shape) and at the production cap, the passes run, the
+not-converged flag and the shortfall kW. A base without the house keyword
+prints ``NO-KEYWORD`` and exits 0 (nothing to measure there). The null
+control is the 300 L row: n_sub 1, both arms +0.0000.
+
+``PASS_US`` is the least of 7 medians of 2000 unforced 10 L steps (n_sub 26),
+printed at both ends; a metered step costs at most ``passes`` of them.
+"""
+from __future__ import annotations
+
+import inspect
+import statistics
+import sys
+import time
+
+from heatpump_optimizer import thermal_model as tm
+from heatpump_optimizer import valve_store
+
+DT = 0.25
+
+
+def model(vol: float):
+    p = tm.ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=vol)
+    m = tm.ThermalModel(p)
+    s = tm.ThermalState(room_temperature=20.0, slab_temperature=24.0,
+                        outdoor_temperature=0.0, buffer_tank_temperature=45.0)
+    return m, s
+
+
+def run(vol: float, f: float, cap: int):
+    m, s = model(vol)
+    n = m._substeps_and_loss(0.0, 0.0, DT)[0]
+    m.simulate_step(s, 1.0, 0.0)
+    house = m._step_emitter_kwh / DT * f
+    saved = valve_store.METERED_CORRECTIONS
+    valve_store.METERED_CORRECTIONS = cap
+    try:
+        m.simulate_step(s, 1.0, 0.0, house_heat_kw=house)
+    finally:
+        valve_store.METERED_CORRECTIONS = saved
+    got = m._step_emitter_kwh / DT
+    o = m._step_house
+    return n, got / house - 1, o.passes, o.unconverged, o.shortfall_kw
+
+
+def pass_us() -> float:
+    """The least of 7 medians of 2000 unforced 10 L steps, microseconds."""
+    m, s = model(10)
+    medians = []
+    for _ in range(7):
+        times = []
+        for _ in range(2000):
+            t0 = time.perf_counter()
+            m.simulate_step(s, 1.0, 0.0)
+            times.append(time.perf_counter() - t0)
+        medians.append(statistics.median(times))
+    return min(medians) * 1e6
+
+
+def main() -> int:
+    print(f"PASS_US {pass_us():.0f}")
+    if "house_heat_kw" not in inspect.signature(tm.ThermalModel.simulate_step).parameters:
+        print("NO-KEYWORD: this tree's simulate_step takes no house_heat_kw")
+        return 0
+    cap = valve_store.METERED_CORRECTIONS
+    print(f"cap {cap}")
+    print("vol n_sub f err_single err_iter passes unconverged shortfall_kw")
+    for vol in (10, 35, 100, 300):
+        for f in (0.5, 0.8, 1.2, 1.5):
+            n, e0, _, _, _ = run(vol, f, 0)
+            _, e, passes, unconv, short = run(vol, f, cap)
+            print(f"RESULT {vol} {n} {f} {e0:+.4f} {e:+.4f} {passes} {int(unconv)} {short:+.4f}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/harnesses/r11_owner_flow_meter_house.py b/dev/audit/harnesses/r11_owner_flow_meter_house.py
new file mode 100644
index 0000000000..beaf856c7d
--- /dev/null
+++ b/dev/audit/harnesses/r11_owner_flow_meter_house.py
@@ -0,0 +1,161 @@
+"""R11-OWNER-FLOW-METER-HEAT, item (d): does a house-circuit meter after the valve help the house learner?
+
+Ported by R11-OWNER-FLOW-METER-HEAT-P2's fixer from the design branch's
+prototype (acd3d9156f) onto the production keyword: the truth plant's meter
+reads ``ThermalModel._step_emitter_kwh`` and the ``house`` arms pass it as
+``simulate_step(house_heat_kw=...)`` (``valve_store.metered_step``). The
+prototype's ``house_flat`` arm (the losing alternative) has no production
+path and is dropped. A tree without the keyword prints ``NO-KEYWORD`` for the
+house arms, so the base reads the ``hp`` arm alone.
+
+    PYTHONPATH=tests/hastub:custom_components:tests \\
+        python3 dev/audit/harnesses/r11_owner_flow_meter_house.py [--passes N]
+
+Synthetic installs only; no private data. 
+
+A replay of the house heat-loss fold (``fabric_learning.fold_house_heat_loss``
+on ``ThermalModel.simulate_step``), shaped as the coordinator runs it: each
+15-minute interval the learner's model is replayed from the observed state
+(room, upper and lower floors, buffer and wood tank are probes; the slab is
+unsensed, so the learner carries its own replayed slab, as
+``_propagated_slab`` does), the residual is the fitted zone's observed minus
+predicted temperature (``learned_zone_temperature``), and the scale folds.
+Plant: 0 degC outdoor, the pump on for one hour and off the next, 6 kW of
+heat while on; 192 steps per pass, the scale carried across passes.
+
+The truth plant is the same model at perturbed parameters. Arms (what the
+learner's replay is given):
+
+* ``hp``    -- the heat-pump-loop meter: ``measured_heat_kw`` = the pump's heat
+  (P1's input, entering at the store).
+* ``house`` -- both meters: the pump's heat at the store, and the house meter's
+  interval heat at the emitter node (production ``house_heat_kw``).
+* ``house_only`` -- the house meter without a heat-pump-loop meter: the pump's
+  heat at the store is the model's own inference (``measured_heat_kw`` None).
+
+Rows: R2 single-zone, 200 L buffer behind a manual valve (no secondary
+source); R3 two-zone, 200 L buffer plus a 500 L wood tank behind a 4-way
+valve (the owner's topology). A direct plant without buffer or valve is not
+a row: both meters read the same water there, nothing enters between them.
+
+Perturbations of the truth plant: P0 none (null control), PC true scale 1.3
+(positive control), U02/U10 0.2 / 1.0 kW of water-borne heat into the store
+the learner is not told of (R2: an immersion element or solar coil in the
+buffer; R3: the wood fire into the wood tank), SLAB slab transfer x1.2, EDT
+emitter design flow-to-zone difference x1.3.
+
+Printed per row, perturbation and arm: ``RESULT row pert arm scale=<s>
+bias=<%>``, bias the converged scale (the last pass's mean) against the true
+scale, in percent. At a tree with the keyword the run is void unless P0 reads 0.00 and PC +30.00 (as
+scale 1.30) on the ``house`` arm of every row; exit 2 then.
+"""
+from __future__ import annotations
+
+import argparse
+import inspect
+import sys
+
+import numpy as np
+
+from heatpump_optimizer import thermal_model as tm
+from heatpump_optimizer.fabric_learning import fold_house_heat_loss, learned_zone_temperature
+from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
+from profiles import house
+
+DT = 0.25
+STEPS = 192
+OUTDOOR = 0.0
+PUMP_HEAT_KW = 6.0
+PUMP_ELEC_KW = 2.0
+
+ROWS = {
+    "R2": dict(two_zone=False, over=dict(
+        buffer_tank_volume=200.0, mixing_valve_mode="manual")),
+    "R3": dict(two_zone=True, over=dict(
+        buffer_tank_volume=200.0, mixing_valve_mode="manual",
+        wood_furnace_enabled=True, wood_tank_volume=500.0,
+        topology_layout="two_tank_4way")),
+}
+PERTS = {
+    "P0": {}, "PC": {"scale": 1.3}, "U02": {"unseen": 0.2}, "U10": {"unseen": 1.0},
+    "SLAB": {"slab": 1.2}, "EDT": {"edt": 1.3},
+}
+
+HAS_KEYWORD = "house_heat_kw" in inspect.signature(ThermalModel.simulate_step).parameters
+
+
+def _params(row: dict, pert: dict, truth: bool) -> ThermalParameters:
+    cfg = house(two_zone=row["two_zone"], dhw=False, **row["over"])
+    p = ThermalParameters.from_config(cfg)
+    p.dhw_enabled = False
+    if truth:
+        p.house_heat_loss_scale = pert.get("scale", 1.0)
+        p.slab_heat_transfer *= pert.get("slab", 1.0)
+        p.emitter_design_delta_t *= pert.get("edt", 1.0)
+    return p
+
+
+def run(row_key: str, pert_key: str, arm: str, passes: int) -> float:
+    row, pert = ROWS[row_key], PERTS[pert_key]
+    pt = _params(row, pert, truth=True)
+    pl = _params(row, pert, truth=False)
+    truth, learner = ThermalModel(pt), ThermalModel(pl)
+    two_tank = pt.two_tank_modelled
+    state = ThermalState(
+        room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=OUTDOOR,
+        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
+        buffer_tank_temperature=40.0, dhw_charge_under_way=False,
+        wood_tank_temperature=50.0 if two_tank else None)
+    est_slab = state.slab_temperature
+    scale, last = 1.0, []
+    for n in range(passes):
+        for i in range(STEPS):
+            on = (i // 4) % 2 == 0
+            q_hp = PUMP_HEAT_KW if on else 0.0
+            elec = PUMP_ELEC_KW if on else 0.0
+            nxt = truth.simulate_step(
+                state, elec, OUTDOOR, dt_hours=DT, measured_heat_kw=q_hp,
+                external_heat_kw=pert.get("unseen", 0.0))
+            pl.house_heat_loss_scale = scale
+            observed = tm._copy_state_with(state, slab_temperature=est_slab)
+            q_in = None if arm == "house_only" else q_hp
+            house_kw = {} if arm == "hp" else {"house_heat_kw": truth._step_emitter_kwh / DT}
+            pred = learner.simulate_step(
+                observed, elec, OUTDOOR, dt_hours=DT, measured_heat_kw=q_in, **house_kw)
+            est_slab = float(pred.slab_temperature)
+            residual = learned_zone_temperature(nxt, pl) - learned_zone_temperature(pred, pl)
+            delta_t = learned_zone_temperature(state, pl) - OUTDOOR
+            step = fold_house_heat_loss(scale, pl, residual, delta_t, DT)
+            if step is not None:
+                scale = float(np.clip(step[1], 0.1, 5.0))
+            if n == passes - 1:
+                last.append(scale)
+            state = nxt
+    return float(np.mean(last))
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--passes", type=int, default=10)
+    args = ap.parse_args()
+    void = False
+    for row_key in ROWS:
+        for pert_key, pert in PERTS.items():
+            truth_scale = pert.get("scale", 1.0)
+            for arm in ("hp", "house", "house_only"):
+                if arm != "hp" and not HAS_KEYWORD:
+                    print(f"RESULT {row_key} {pert_key} {arm} NO-KEYWORD")
+                    continue
+                s = run(row_key, pert_key, arm, args.passes)
+                bias = (s / truth_scale - 1.0) * 100.0
+                print(f"RESULT {row_key} {pert_key} {arm} scale={s:.4f} bias={bias:+.2f}")
+                if HAS_KEYWORD and arm == "house" and pert_key in ("P0", "PC") and abs(bias) >= 0.005:
+                    void = True
+    if void:
+        print("VOID: a control on the house arm did not read exact", file=sys.stderr)
+        return 2
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/harnesses/r11_sysid_measured_heat.py b/dev/audit/harnesses/r11_sysid_measured_heat.py
new file mode 100644
index 0000000000..2c0d182789
--- /dev/null
+++ b/dev/audit/harnesses/r11_sysid_measured_heat.py
@@ -0,0 +1,112 @@
+#!/usr/bin/env python3
+"""Carry G4 (R11-OWNER-FLOW-METER-HEAT-P2, item g): sysid's UA when the heat
+it books is the COP model's estimate against when it is the pump's measured heat.
+
+The truth plant and protocol are ``truth_series`` of
+dev/audit/rounds/round11/D2/s3/m5_sysid.py (the production fit's own
+candidate class rolled by ``sysid._valve_drive``; 1 h settle, 2 h step at
+hold + 3 kW, 2 h relax, 10-min cadence, noise-free), copied here so the file
+runs alone. ``r`` is the true COP over the modelled one: the estimate books
+``q / r`` where the plant received ``q``.
+
+Arms (the samples ``SystemIdentification.identify_slab`` fits):
+  booked   -- every sample's ``power_kw`` is the estimate ``q / r`` (today);
+  measured -- each settle and step sample is booked by the production
+              ``SystemIdentification.book_measured(q, start, end)`` before the next one;
+  mixed    -- as measured, but every third sample's source reads ``None``,
+              so it keeps the estimate.
+Grid: s_true {0.8, 1.0, 1.25} x capacity {0.7, 1.4}; r {1.00, 0.85, 1.15}.
+Printed per arm and r: ``RESULT <arm> r=<r> lo=<min bias %> hi=<max bias %>``,
+bias = UA_fit / UA_true - 1 over the grid. A tree without ``book_measured``
+prints ``NO-METHOD`` for the measured and mixed arms.
+
+Exits 2 unless r = 1 reads 0.00 on every arm run (the null control), the
+booked arm moves at least 1 % at r = 1.15, and the mixed arm's worst |bias|
+lies between the measured and booked arms'.
+
+    PYTHONPATH=tests/hastub:custom_components:tests \
+        python3 dev/audit/harnesses/r11_sysid_measured_heat.py
+"""
+from __future__ import annotations
+
+import sys
+from datetime import datetime, timedelta, timezone
+
+import numpy as np
+
+import harness  # noqa: F401
+from heatpump_optimizer import sysid
+from heatpump_optimizer.thermal_model import ThermalParameters
+
+_SID_ON = {"enabled": True} if "enabled" in sysid.SysIdConfig.__dataclass_fields__ else {}
+declared = ThermalParameters()
+UA0 = declared.heat_loss_coefficient * declared.house_heat_loss_scale
+CR0 = declared.room_thermal_mass
+CS, KS = declared.slab_thermal_mass, declared.slab_heat_transfer
+OUT = 0.0
+CAD = 10.0 / 60.0
+T0 = datetime(2026, 1, 20, 23, 0, tzinfo=timezone.utc)
+HAS_METHOD = hasattr(sysid.SystemIdentification, "book_measured")
+
+
+def truth_series(s_true: float, cr_mult: float, gains: float = 0.3):
+    ua, cr = UA0 * s_true, CR0 * cr_mult
+    model = sysid._candidate_model(ua, cr, gains, CS, KS, None)
+    state = sysid._held_state(model, 21.0, OUT)
+    hold = max(ua * (21.0 - OUT) - gains, 0.0)
+    plan = [(sysid.PHASE_SETTLING, hold, 6), (sysid.PHASE_STEP, hold + 3.0, 12), (sysid.PHASE_RELAX, 0.0, 12)]
+    rows, t = [], 0.0
+    for phase, q, n in plan:
+        for _ in range(n):
+            rows.append((t, state.room_temperature, q, phase))
+            sub = int(np.ceil(CAD / sysid.SYSID_ROLLOUT_STEP_HOURS - 1e-9))
+            for _ in range(sub):
+                state = sysid._valve_drive(model, state, q, OUT, CAD / sub)
+            t += CAD
+    rows.append((t, state.room_temperature, 0.0, sysid.PHASE_RELAX))
+    return rows, ua
+
+
+def fit(rows, arm: str, r: float) -> float | None:
+    si = sysid.SystemIdentification(sysid.SysIdConfig(**_SID_ON))
+    si._slab_pair = (CS, KS)
+    si._slab_prior = (UA0, CR0)
+    si.config.gains_prior_kw = 0.3
+    for i, (t, room, q, phase) in enumerate(rows):
+        si.samples.append(sysid.SysIdSample(T0 + timedelta(hours=t), float(room), OUT, q / r, phase))
+        if arm == "measured" or (arm == "mixed" and i % 3 != 2):
+            si.book_measured(q, T0 + timedelta(hours=t), T0 + timedelta(hours=t + CAD))  # the interval this sample began
+    res = si.identify_slab()
+    return res.heat_loss_kw_per_c if res.completed else None
+
+
+def main() -> int:
+    worst: dict[tuple[str, float], float] = {}
+    ok = True
+    for arm in ("booked", "measured", "mixed"):
+        for r in (1.0, 0.85, 1.15):
+            if arm != "booked" and not HAS_METHOD:
+                print(f"RESULT {arm} r={r:.2f} NO-METHOD")
+                continue
+            biases = []
+            for s_true in (0.8, 1.0, 1.25):
+                for cap in (0.7, 1.4):
+                    rows, ua = truth_series(s_true, cap)
+                    got = fit(rows, arm, r)
+                    biases.append(float("nan") if got is None else (got / ua - 1.0) * 100.0)
+            lo, hi = min(biases), max(biases)
+            print(f"RESULT {arm} r={r:.2f} lo={lo:+.2f} hi={hi:+.2f}")
+            worst[(arm, r)] = max(abs(lo), abs(hi))
+            if r == 1.0 and not worst[(arm, r)] < 0.005:
+                ok = False
+    ok = ok and worst[("booked", 1.15)] >= 1.0
+    if HAS_METHOD:
+        ok = ok and worst[("measured", 1.15)] <= worst[("mixed", 1.15)] <= worst[("booked", 1.15)]
+    if not ok:
+        print("VOID: a control did not hold", file=sys.stderr)
+        return 2
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/rca/instrument-selftest-main-red.md b/dev/audit/rca/instrument-selftest-main-red.md
new file mode 100644
index 0000000000..5f5017d44f
--- /dev/null
+++ b/dev/audit/rca/instrument-selftest-main-red.md
@@ -0,0 +1,242 @@
+# instrument-selftest-main-red: a ledger cap summed over the tree, asserted on every pull request
+
+Root-cause analysis (`dev/governance/roles/root-cause.md`) of the `governance /
+instrument-self-tests` red on `main` and on every open pull request from 2026-12-09T20:54Z.
+Measured at `origin/main` `84b68dc994`. The owner's order of 2026-12-09 asks for a permanent
+process countermeasure, elimination before an earlier detector.
+
+## 1. Reproduction
+
+At `84b68dc994`, `python3 -I tools/audit/check_scopes.py --repo .` exits 1 with one refusal:
+
+    FAIL D5 mode=cells seats=10 universe=1033 [... s10:445f/0loc/4564u]
+       over ledger.max_units 4500: s10 holds 4564 units
+
+`check_scopes.py --self-test --repo .` fails on four arms, all of them live-tree null
+controls: `null control: the live D5 and D6 pass the cap and the line`, `the verdict's plant in
+.claude/workflows/ is a D5 unit`, `the default verdict passes the live scopes` and `the default
+invocation exits 0 on the live scopes`. `dev/audit/harnesses/owner_only_channel.py` fails `SCOPES
+null`, because it runs the default invocation over the committed table with its fixture dimension
+added. CI shows the same four arms and the same harness arm (#4201, job 148695864973).
+
+The "D1 owned twice" and "D2 unowned" lines in the failing log are not the failure. They are
+the self-test's own perturbations printing what they refuse, and they print on a green run too.
+`accepted: owned twice False, unowned False` means both perturbations were refused, as intended.
+
+## 2. Where it came from: a semantic merge race
+
+D5 `s10` holds 4500 units at most (`dev/audit/config/scopes.json`, `D5.ledger`). Its units at
+each first-parent commit (counted with `text_ledger.units_of` over the seat's files at that
+commit; the script is in section 8):
+
+| commit | what merged | s10 units | check |
+|---|---|---|---|
+| `f56bf59fe1` | #4198 | 4490 | ok |
+| `9a08a4a37f` | #4146 (+10, `tools/plan/`) | 4500 | ok |
+| `13f1e3326b` (built: `f56bf59fe1` + #4197's head) | #4197 alone (+6, `dev/audit/harnesses/r11_d0_solver_basins.py`) | 4496 | ok |
+| `037b184326` | #4197 on top of #4146 | **4506** | **refused** |
+| `84b68dc994` | #4172 (+58, `tools/plan/`) | 4564 | refused |
+
+The `governance / instrument-self-tests` job passed on #4146 (job 148408729749), #4197
+(148327910002) and #4172 (148558025838). The steps ran on each and were selected, because both
+steps' entries in `tools/ci/selftest_closures.json` set `objects: true`. Each pull request's run
+was correct for the tree it measured. The cap is a sum over all the files of a seat, so two
+diffs that each fit the headroom overflow it together. No diff owns the red, and no per-pull-request
+run can see it. `merge_train.py`'s classifier then reads the red as introduced by each later
+head, because the merge base was green, so it sent C8 fixers to #4206, #4202, #4130 and #4195 on
+2026-12-09 (seat ledger lines 44103, 44221, 44372 and 44398).
+
+## 3. Named cause
+
+`check_scopes.py --self-test` and `owner_only_channel.py`'s `SCOPES` arm use the **live tree
+measured against a committed cap** as a null control. The cap (`D5`/`D6` `ledger.max_units`)
+bounds a sum that every pull request touching a comment in a seat's files moves. A per-pull-request
+gate cannot hold an additive invariant across concurrent merges, so the gate turns a
+round-start finishability property into a red that lands on a random later merge. The
+property is the cap's `_rule`: "a seat that grows past it is re-cut here".
+
+## 4. Process state: (c)
+
+The process existed and was followed: every pull request ran the steps, and they passed. It did
+not produce the intended result, a green `main`, because a per-head unit cannot measure an
+invariant over the merge of two heads. This is not (b): no seat skipped anything. It is not (d)
+either: the precondition, that no two pull requests' runs overlap, never held. The batch
+`--overlap` trains ruled on 2026-12-06 raised the race's rate, and both `main` instances
+followed that ruling (2026-12-07 and 2026-12-09). Since this is (c), a firmer instruction would
+change nothing. The countermeasure changes the unit.
+
+## 5. Instances
+
+**This class: a D5 cap breach reddening instrument-self-tests.** Each instance is one
+`scopes.json` re-cut or cap move (`git log -- dev/audit/config/scopes.json`):
+
+| date | commit / PR | how | reached main |
+|---|---|---|---|
+| 2026-11-26 | `7df39f349a` | race: #3869 and #3883 each added `tests/features.py` comments, so s7 went to 4520 and 4508 | no |
+| 2026-11-22..12-01 | #3872 | the cap was raised 4500 -> 4513 instead of a re-cut (`dev/audit/rca/r11-rca-metric-gamed.md`) | no |
+| 2026-11-30 | `d65faa1998` | the branch's own diff (s7 4517) | no |
+| 2026-12-01 | `d9a364219b` | the branch's own diff (s8 4519) | no |
+| 2026-12-01 | `a20ca56b80` | the branch's own diff (s8 4502) | no |
+| 2026-12-06 | `7d28869eee` | race: a main merge into a branch, branch +16 and main +8 (s6 4507) | no |
+| 2026-12-07 | #4117 then hotfix #4182 (`2c22955e7d`) | race on merge (s6 4504 at `9cd3b1e4`) | **yes**: about 9 h, 07:00Z to 15:59Z |
+| 2026-12-09 | #4146 x #4197, then #4172 | race on merge (s10 4506, then 4564) | **yes**: open from 20:54Z |
+
+That is eight instances in 14 days, four of them races and two on `main`.
+
+**Other `main` reds on instrument-self-tests in the seat ledger**
+(`grep -n 'main.red.*instrument-self-tests' seat-ledger.md`):
+
+- 2026-11-01: a policy_lint fixture was vacuous.
+- 2026-11-09: a selftest_scope hang.
+- 2026-11-10 through 11-22: the selftest-table drift family, 17 hotfix pull requests. Its own
+  RCA is `R11-RCA-SELFTEST-TABLE-DRIFT`, and the class is barriered (`R11-SELFTEST-TABLE-ADDITIONS`).
+- 2026-12-03: table drift again (#4065).
+- 2026-12-04: a release.yml pin (#4058).
+- 2026-12-09 12:04Z: a 120-minute job timeout, cancelled rather than failed
+  (R11-CI-SELFTEST-TIMEOUT).
+
+Counting this class's two, that is 7 distinct causes over 39 days. The cap race is the only one
+whose red no single diff introduces.
+
+## 6. How far the class reaches
+
+The shape is a sum over the tree held under a committed number, checked per pull request.
+
+- **Ledger caps (D5, D6).** Built here. D6's cap has the same shape and is lifted by the same
+  change.
+- **`tests/structure_budgets.json`.** The same race is possible: two diffs each inside a
+  metric's headroom can overflow it together. #4206 ("re-record structure budgets for the
+  combined head") is that race's repair. It is not changed here, because budgets are policy
+  (`CLAUDE.md` rule 2, `ratchet-budgets.md`). It is recorded for the owner, and `main`'s full
+  run is its detector.
+- **`tools/ci/selftest_closures.json`.** A set that merges add to rather than a sum. Barriered
+  already by `selftest_absorb.py`.
+- **Coverage, classification and disjointness in `check_scopes.py`.** These are per-file. A
+  diff that adds an unclassified file fails its own run, and a race needs two diffs editing
+  `scopes.json`, which git shows as a conflict. They stay live.
+- **The Darwin self-test beat** (about 15 instruments red since 2026-12-08T17:10Z, from
+  `digest/state/darwin-selftest.json` at `53a7d0b2c4`). This is **not the same cause**. None
+  of the 14 reds reads a cross-pull-request sum. They read the host:
+  - `offline_spy.py`: `OSError [Errno 66] Directory not empty` on `/var/folders` cleanup.
+  - `bus.sh`: names that differ only by case, on a case-insensitive filesystem.
+  - `cloud_dispatch.py`, `heartbeat.sh`, `open_pr.sh`, `pr_args.sh` and `update_pr.sh`: test
+    pushes to scratch origins that fail under load.
+  - `prepr.sh`: the 3000 s timeout.
+  - `gh_calls.py`: fails `gh api dot segments resolving to #201 is refused` both under the
+    seat's environment and under `env -i` with a fresh `HOME` and `TMPDIR`, measured here. So
+    that one is platform path handling, not leaked environment.
+
+  The arms that the Linux CI job prints at `26e96ab1` (`round_metrics`' `unexamined`,
+  `owner_only`'s `host null`) pass there. The two families share only the upper class, a
+  self-test whose outcome depends on state outside its fixture. The countermeasures differ:
+  this one removes a tree-wide sum from a per-head gate, and the Darwin one needs host
+  hermeticity (a private `TMPDIR`, a case-sensitive fixture, retried scratch pushes). That stays
+  with the `P-R11-DARWIN-SELFTEST-*` proposals at round-end triage. Folding it in here would
+  widen this change past its bound.
+
+## 7. Cost test
+
+The unit is wall-clock per occurrence, as `defect-root-cause.md` sets it. The frequency is this
+class's measured rate: 8 instances in 14 days (0.57/day), 2 of them on `main` (0.14/day).
+
+**cost(defect).**
+
+- A `main` instance holds `main` red. The 2026-12-07 instance lasted about 9 h. The 2026-12-09
+  instance has lasted 3 h+ so far.
+- A main instance reds every open pull request's job. The classifier misattributes the red, so
+  each pull request draws a C8 fixer: 4 opus fixers fired on 2026-12-09, each about 30 to 60 min
+  of seat time and a 35 min CI job.
+- It also draws a dispatch-seat diagnosis (about 1 h, inconclusive on 2026-12-09), a hotfix (a
+  re-cut plus review plus a train slot, about 2 to 7 h wall-clock) and this RCA.
+- A conservative sum for one main instance: about 6 h of fixer seat time and 7 h of red `main`.
+- An in-branch instance costs one re-cut commit (about 30 min of fixer time) plus one CI rerun
+  of the job (about 35 min).
+
+Expected cost per day without a countermeasure:
+0.14 x (6 h + 7 h) + 0.43 x 1.1 h, which is about **2.3 h/day**.
+
+**cost(countermeasure, recurring), measured.** `hermetic_caps` reuses the per-file unit cache
+the live arms already fill. The added work is one `ledger_units` pass per ledger dimension and
+two D5 `check` calls (the boundary arms). Measured on the local Darwin box at
+`84b68dc994`: 3.2 s per `--self-test` run (0.5 s for `hermetic_caps` on a warm cache, 2.7 s for
+the two boundary arms). The cold unit pass, 209 s here, is the one the live arms already paid. `owner_only_channel.py` adds a loop over about 20 dictionary entries, with no
+measurable time. No pins or generated artifacts are staled. The induced work is one re-cut per
+round, at the round's Prepare step, where `audit-find.js` already runs the default invocation
+and the cap's `_rule` places it. That is about 30 min per round, against about 8 re-cuts per 14
+days now.
+
+    countermeasure ~ (30 min / round) + seconds per run  <  2.3 h/day x P = 1 (measured)
+
+## 8. Countermeasures, ranked
+
+1. **Built: elimination.** The cap leaves every per-pull-request gate.
+   - `tools/audit/check_scopes.py`: `--self-test` replaces `scopes` with `hermetic_caps(...)`.
+     That is a copy whose every `ledger.max_units` is its dimension's largest seat at this tree
+     plus one; the plus one is the `.claude/workflows/` plant's unit. Every arm reads that copy,
+     so no merge can spend headroom the self-test depends on.
+   - Two boundary arms replace what the live cap arm used to check. A D5 seat exactly at its cap
+     passes. A D5 cap one under its largest seat refuses that seat by name.
+   - A third arm holds the copy equal to the committed table except in `max_units`, so the copy
+     cannot hide any other change.
+   - `dev/audit/harnesses/owner_only_channel.py`: the `SCOPES` arm lifts every ledger cap in its
+     copy of the table. The arm is about the owner-only dimension's shape.
+   - The default invocation is unchanged. It still refuses an over-cap seat, at the round's
+     baseline (`audit-find.js` Prepare), where the re-cut belongs.
+
+   This ranks first because it removes the race rather than detecting it sooner. It costs
+   seconds per run, and its one induced re-cut per round replaces about 8 per 14 days.
+2. **Recorded, not built: derive the ledger seats from the tree.** Prepare would pack D5/D6
+   files into seats under the cap at the baseline, so there would be no hand-kept seat table to
+   breach and no re-cut at all. It would delete the remaining 30 min per round. It touches
+   `audit-find.js`, `finder_overlap.py`, `text_ledger.py --seat` and every seat id a round's
+   evidence records. That is an L group whose standing benefit, once (1) lands, is about 30 min
+   per round, so it fails the cost test today. It is recorded for the next round's planner.
+3. **Rejected: an earlier detector.** The merge train would re-measure the cap at the combined
+   head before each merge. That finds the race but keeps every re-cut, about 8 per 14 days. It
+   adds a check_scopes run of about 3 min to every batch, and it is a new refusal, the last
+   rung. The race would still cost its repair each time.
+4. **Rejected: a headroom margin**, keeping seats under 90% of the cap. That lowers the rate
+   without removing the class, and the next race spends the margin.
+
+## 9. Demonstrations
+
+The two-branch merge, A = `9a08a4a37f`, B = `13f1e3326b` and their merge M = `037b184326`. Old =
+`origin/main`'s arms; new = this branch's.
+
+Run in process by `dev/audit/rca/instrument-selftest-main-red/race_demo.py`: the tree, `scopes.json` and every ledger
+seat's units at each commit, the checks each shape runs, no subprocess timeout. `race_demo.out` beside it is this run:
+
+| commit | `--self-test` live arm, old | new | `SCOPES null`, old | new | refusal |
+|---|---|---|---|---|---|
+| A `9a08a4a37f` | pass | pass | pass | pass | |
+| B `13f1e3326b` | pass | pass | pass | pass | |
+| M `037b184326` (A + B) | **FAIL** | pass | **FAIL** | pass | `over ledger.max_units 4500: s10 holds 4506 units` |
+| `84b68dc994` (main) | **FAIL** | pass | **FAIL** | pass | `s10 holds 4564 units` |
+| `c1a4f2e18e` (the hotfix re-cut) | pass | pass | pass | pass | |
+
+The harness itself (`owner_only_channel.py --only SCOPES`) agreed at A (old and new pass) and,
+on `main`, old failed `SCOPES null` as in CI. Its other runs on this loaded Darwin box ended in
+its own 300 s subprocess timeout, so the in-process table above is the demonstration.
+
+The full `check_scopes.py --self-test --repo .` at `84b68dc994` (s10 at 4564):
+
+- old: `SELF-TEST FAILED`, on the four live arms of section 1.
+- new: `SELF-TEST passed (every perturbed scope refused)`, rc 0. It prints `ledger arms: live True,
+  ...; D5 at its cap True, one under refuses s10 True` and `default invocation: live rc=0`.
+
+Null control: the boundary arm `a D5 cap one under its largest seat refuses that seat by name`
+refuses `s10` at `84b68dc994` (in the new run above; measured separately, cap 4564 passes and 4563 refuses). The default invocation, the round-start gate, still exits 1 at M and at
+`84b68dc994`, naming `over ledger.max_units 4500: s10`. So the cap is still read; it is read
+where its repair belongs.
+
+Unit counts in section 2 come from a script that resolves each seat's files at a commit with
+`check_scopes.resolver`, reads them with `git cat-file --batch` and sums
+`text_ledger.units_of(f, text, "D5")`, the arithmetic `ledger_units` does:
+`dev/audit/rca/instrument-selftest-main-red/d5units.py`.
+
+## 10. The immediate repair
+
+`main` is repaired separately by a re-cut, the cap's own `_rule`: `dev/audit/harnesses/**` (404
+files) moves from D5 `s10` to `s2`. At that commit s10 goes 4564 -> 2472 and s2 goes
+79 -> 2171, and every other seat is unchanged. It is a separate handoff, so it can land before
+this one is reviewed.
diff --git a/dev/audit/rca/instrument-selftest-main-red/d5units.py b/dev/audit/rca/instrument-selftest-main-red/d5units.py
new file mode 100644
index 0000000000..9a8b1be896
--- /dev/null
+++ b/dev/audit/rca/instrument-selftest-main-red/d5units.py
@@ -0,0 +1,26 @@
+import sys, json, subprocess, importlib.util
+repo, refs = sys.argv[1], sys.argv[2:]
+spec = importlib.util.spec_from_file_location("cs", f"{repo}/tools/audit/check_scopes.py")
+cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
+tl = cs.text_ledger
+cache = {}
+for ref in refs:
+    ls = subprocess.check_output(["git","-C",repo,"ls-tree","-r",ref],text=True).splitlines()
+    blob = {l.split("\t",1)[1]: l.split()[2] for l in ls}
+    tree = set(blob)
+    sc = json.loads(subprocess.check_output(["git","-C",repo,"show",f"{ref}:dev/audit/config/scopes.json"],text=True))
+    d = sc["D5"]; _, fo = cs.resolver(d, tree)
+    need = {b for f in tree for b in [blob[f]] if (f, b) not in cache}
+    files = set().union(*[fo(b) for bl in d["seats"].values() for b in bl if d["ledger"]["step"] in b["steps"]])
+    todo = [f for f in files if (f, blob[f]) not in cache]
+    if todo:
+        p = subprocess.run(["git","-C",repo,"cat-file","--batch"], input="".join(blob[f]+"\n" for f in todo).encode(), capture_output=True).stdout
+        i = 0
+        for f in todo:
+            nl = p.index(b"\n", i); size = int(p[i:nl].split()[2]); body = p[nl+1:nl+1+size]; i = nl+1+size+1
+            try: t = body.decode("utf-8")
+            except UnicodeDecodeError: t = ""
+            cache[f, blob[f]] = len(tl.units_of(f, t, "D5"))
+    per = cs.ledger_units("D5", d, fo, lambda dim, f: cache[f, blob[f]])
+    mx = d["ledger"]["max_units"]
+    print(ref[:10], mx, "OVER" if max(per.values())>mx else "ok", " ".join(f"{s}:{n}" for s,n in per.items()), flush=True)
diff --git a/dev/audit/rca/instrument-selftest-main-red/race_demo.out b/dev/audit/rca/instrument-selftest-main-red/race_demo.out
new file mode 100644
index 0000000000..0dbe146673
--- /dev/null
+++ b/dev/audit/rca/instrument-selftest-main-red/race_demo.out
@@ -0,0 +1,5 @@
+9a08a4a37f  self-test live arm OLD=pass NEW=pass  SCOPES null OLD=pass NEW=pass  []
+13f1e3326b  self-test live arm OLD=pass NEW=pass  SCOPES null OLD=pass NEW=pass  []
+037b184326  self-test live arm OLD=FAIL NEW=pass  SCOPES null OLD=FAIL NEW=pass  ['over ledger.max_units 4500: s10 holds 4506 units']
+84b68dc994  self-test live arm OLD=FAIL NEW=pass  SCOPES null OLD=FAIL NEW=pass  ['over ledger.max_units 4500: s10 holds 4564 units']
+c1a4f2e18e  self-test live arm OLD=pass NEW=pass  SCOPES null OLD=pass NEW=pass  []
diff --git a/dev/audit/rca/instrument-selftest-main-red/race_demo.py b/dev/audit/rca/instrument-selftest-main-red/race_demo.py
new file mode 100644
index 0000000000..90eb5ec642
--- /dev/null
+++ b/dev/audit/rca/instrument-selftest-main-red/race_demo.py
@@ -0,0 +1,61 @@
+"""Old shape vs new shape over a two-branch merge, in process (no 300 s harness timeout).
+
+For each commit: the tree and scopes.json at that commit, text_ledger units of every ledger-seat
+file at that commit. OLD = the checks the shipped self-test and harness run (committed caps);
+NEW = this branch's (hermetic_caps in --self-test, caps lifted in owner_only_channel's SCOPES arm).
+"""
+import sys, json, subprocess, importlib.util, io, contextlib, copy
+repo, refs = sys.argv[1], sys.argv[2:]
+spec = importlib.util.spec_from_file_location("cs", f"{repo}/tools/audit/check_scopes.py")
+cs = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs)
+cache = {}
+DIM = "D242"
+src = ["S1", "S2", "S3", "S4", "S5"]; steps = ["M1", "M2", "M3", "M4"]
+good = {"s1": [{"files": ["**"], "steps": ["M1", "M2"], "axis": ["S1"]}], "s2": [{"files": ["**"], "steps": ["M3", "M4"], "axis": ["S1"]}],
+        "s3": [{"files": ["**"], "steps": steps, "axis": ["S2"]}], "s4": [{"files": ["**"], "steps": steps, "axis": ["S3"]}],
+        "s5": [{"files": ["**"], "steps": steps, "axis": ["S4", "S5"]}]}
+
+def quiet(fn, *a):
+    o = io.StringIO()
+    with contextlib.redirect_stdout(o):
+        r = fn(*a)
+    return r, o.getvalue()
+
+for ref in refs:
+    ls = subprocess.check_output(["git", "-C", repo, "ls-tree", "-r", ref], text=True).splitlines()
+    blob = {l.split("\t", 1)[1]: l.split()[2] for l in ls}
+    tree = set(blob)
+    sc = json.loads(subprocess.check_output(["git", "-C", repo, "show", f"{ref}:dev/audit/config/scopes.json"], text=True))
+    files = set()
+    for dim, d in sc.items():
+        if not dim.startswith("_") and "ledger" in d:
+            fo = cs.resolver(d, tree)[1]
+            files |= set().union(*[fo(b) for bl in d["seats"].values() for b in bl])
+    todo = [f for f in files if (f, blob[f]) not in cache]
+    if todo:
+        p = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input="".join(blob[f] + "\n" for f in todo).encode(), capture_output=True).stdout
+        i = 0
+        for f in todo:
+            nl = p.index(b"\n", i); size = int(p[i:nl].split()[2]); body = p[nl + 1:nl + 1 + size]; i = nl + 1 + size + 1
+            try: t = body.decode("utf-8")
+            except UnicodeDecodeError: t = ""
+            cache[f, blob[f]] = {d: len(cs.text_ledger.units_of(f, t, d)) for d in ("D5", "D6")}
+    units = lambda dim, f: cache[f, blob[f]][dim]
+    ledger = {k: v for k, v in sc.items() if isinstance(v, dict) and "ledger" in v}
+    # check_scopes --self-test's live-scope arm (`null control: the live D5 and D6 pass the cap and the line`)
+    old_st, out_st = quiet(cs.check, ledger, tree, {}, units)
+    herm = cs.hermetic_caps(sc, tree, units)
+    new_st, _ = quiet(cs.check, {k: herm[k] for k in ledger}, tree, {}, units)
+    # owner_only_channel SCOPES null: every dimension of the table plus the planned fixture dimension
+    planned = {DIM: {"mode": "cells", "universe": [], "axis": {"source": src}, "steps": steps, "seats": good, "owner_only": True}}
+    old_tab = {**sc, **planned}
+    lifted = copy.deepcopy(sc)
+    for d in lifted.values():
+        if isinstance(d, dict) and "ledger" in d:
+            d["ledger"]["max_units"] = sys.maxsize
+    new_tab = {**lifted, **planned}
+    old_h, out_h = quiet(cs.check, old_tab, tree, {}, units)
+    new_h, _ = quiet(cs.check, new_tab, tree, {}, units)
+    over = [l.strip() for l in (out_st + out_h).splitlines() if "over ledger.max_units" in l]
+    print(f"{ref[:10]}  self-test live arm OLD={'pass' if old_st else 'FAIL'} NEW={'pass' if new_st else 'FAIL'}  "
+          f"SCOPES null OLD={'pass' if old_h else 'FAIL'} NEW={'pass' if new_h else 'FAIL'}  {sorted(set(over))}", flush=True)
diff --git a/dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py b/dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py
new file mode 100644
index 0000000000..1500be21f9
--- /dev/null
+++ b/dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py
@@ -0,0 +1,131 @@
+#!/usr/bin/env python3
+"""D12-p3: the two-zone lower-floor loss learner on an install with NO indoor sensor.
+
+Metric (one line): lower_floor_loss_ratio (and _lower_floor_loss_samples = accepted Newton updates) after N
+learner cycles, each one real HeatPumpOptimizerCoordinator._update_current_state() -- which runs
+_async_learn_interval -> _close_fabric_interval -> _async_learn_lower_floor_loss (coordinator.py:5740) -- on a
+plant whose TRUE lower-floor ratio is 1.0 (the model's own; every sensor reads a truth trajectory stepped by a
+frozen copy of the coordinator's own ThermalModel, so a perfectly informed learner owes ratio == 1.000).
+Count key: coord._lower_floor_loss_ratio / coord._lower_floor_loss_samples (production's own fields; the ratio is
+published as data["lower_floor_loss_ratio"], coordinator.py:7751) and the replay's start upper temperature,
+spied on coordinator._replay_step (unmodified, args recorded).
+Slab: the replay's start slab is set to the truth's (an oracle slab sensor, all arms alike); not the axis.
+Arms (two-zone, lower-floor sensor, outdoor -3, P kW commanded, plant at its steady state under P, 0.5 h cycles,
+night, no wind/sun):
+  indoor            indoor sensor reads the true upper floor          -> null control: ratio stays 1.000
+  no_indoor         CONF_INDOOR_TEMP_ENTITY unset                     -> replay starts from upper=21.0 stand-in
+  no_indoor_rooms   no indoor, CONF_ROOM_TEMPERATURE_ENTITIES reading the true upper floor (room-list axis)
+  no_lower_sensor   no indoor, no CONF_LOWER_FLOOR_TEMP_ENTITY        -> config gate (coordinator.py:5768)
+  indoor_no_lower   indoor sensor, no lower sensor                     -> config gate
+Perturbation: --power P sets the true upper floor (1.15 kW -> ~19.0 C; 1.29 -> ~21.0; 1.43 -> ~23.0). The no_indoor
+ratio moves away from 1.0 with the sign of 21.0 - true upper; at ~21.0 the stand-in happens to be right and
+no_indoor matches the null; the indoor null stays at 1.000 throughout.
+Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/lower_floor_no_indoor.py [--power 1.15] [--cycles 96] [--solve]
+--solve: reach -- the published ratio and one real solve's planned kWh at the learned ratio vs ratio 1.0."""
+import asyncio, copy, importlib.util, logging, os, sys
+from dataclasses import replace
+from datetime import timedelta
+for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
+    os.environ.setdefault(k, "1")
+sys.path[:0] = ["tests", "custom_components"]
+argv = sys.argv[1:]
+def opt(n, d):
+    return float(argv[argv.index(n) + 1]) if n in argv else d
+P, N, SOLVE = opt("--power", 1.15), int(opt("--cycles", 96)), "--solve" in argv
+sys.argv = sys.argv[:1]
+spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
+S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
+from harness import FakeState
+from homeassistant.util import dt as dt_util
+from heatpump_optimizer import const as c, coordinator as C
+from heatpump_optimizer.thermal_model import ThermalState
+logging.disable(logging.CRITICAL)
+
+seen = []
+_orig_step = C._replay_step
+def spy(model, state, *a, **k):
+    seen.append((state.upper_floor_temperature, state.room_temperature))
+    return _orig_step(model, state, *a, **k)
+C._replay_step = spy
+
+OUT, DT = -3.0, 0.5
+def arm(name, indoor, lower, rooms):
+    cfg = {**S.GEN_BASE, "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
+    cfg.pop(c.CONF_DHW_TANK_VOLUME); cfg.pop(c.CONF_DHW_TEMP_ENTITY)
+    states = {"sensor.outdoor": S.T(OUT)}
+    if not indoor:
+        cfg.pop(c.CONF_INDOOR_TEMP_ENTITY)
+    if lower:
+        cfg[c.CONF_LOWER_FLOOR_TEMP_ENTITY] = "sensor.lower"
+    if rooms:
+        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
+    hass, coord = S.build(cfg, states, entry_id=f"lfni_{name}")
+    assert coord._ctx._thermal_params.two_zone_enabled
+    truth_model = copy.deepcopy(coord._thermal_model)
+    # The truth sits at the plant's own steady state under P (stationary: every interval is the same sample).
+    truth = ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
+                         slab_temperature=24.0, outdoor_temperature=OUT)
+    for _ in range(3000):
+        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=0.0, precipitation=0.0, solar_radiation=0.0,
+                                          dt_hours=DT, hour_of_day=1.0)
+    truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+    up0 = truth.upper_floor_temperature
+    t = dt_util.now().replace(hour=1, minute=0, second=0, microsecond=0)
+    seen.clear()
+    prev = None
+    for i in range(N):
+        hass.states.set("sensor.outdoor", S.T(OUT))
+        if indoor:
+            hass.states.set("sensor.indoor", S.T(round(truth.upper_floor_temperature, 3)))
+        if lower:
+            hass.states.set("sensor.lower", S.T(round(truth.lower_floor_temperature, 3)))
+        if rooms:
+            for r, d in (("climate.r1", -0.1), ("climate.r2", 0.1)):
+                hass.states.set(r, FakeState("heat", attributes={"current_temperature": round(truth.upper_floor_temperature + d, 3),
+                                                                 "temperature": 21.0, "hvac_action": "heating"}))
+        dt_util.freeze(t)
+        # Oracle slab (every arm alike): the interval's start state carries the TRUE slab, as a slab sensor
+        # would; the slab is not the axis, and without this the null control replays a seeded slab.
+        if coord._last_house_sample is not None and prev is not None:
+            coord._last_house_sample = replace(coord._last_house_sample, slab_temperature=prev.slab_temperature)
+        coord._current_action = {"power": P}
+        asyncio.run(coord._update_current_state())
+        # truth advances one interval under the same commanded power, at the learner's own hour/weather
+        prev = truth
+        w = coord._current_weather()
+        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=w[0], precipitation=w[1],
+                                          solar_radiation=0.0, dt_hours=DT, hour_of_day=t.hour + t.minute / 60.0)
+        truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+        t += timedelta(hours=DT)
+    ratio, samples = coord._lower_floor_loss_ratio, coord._lower_floor_loss_samples
+    model_u = coord._thermal_model._zone_loss(0.0, 0.0)[1]  # the lower-floor U the solve's model integrates with
+    solve = ""
+    if SOLVE and samples:
+        # Reach: one real _async_update_data at the learned ratio, then again with the ratio at its default (1.0);
+        # the clock is held, so no interval closes and no learner runs between the two.
+        def plan():
+            data = asyncio.run(coord._async_update_data())
+            res = coord._optimization_result
+            return (data or {}).get("lower_floor_loss_ratio"), round(sum(res.power_schedule) * coord._ctx._opt_config.dt_hours, 3)
+        pub_l, kwh_l = plan()
+        coord._apply_lower_floor_loss_ratio(1.0)
+        pub_d, kwh_d = plan()
+        coord._apply_lower_floor_loss_ratio(ratio)
+        solve = f"\tpublished_ratio={pub_l}\tplan_kwh@learned={kwh_l}\tplan_kwh@ratio1={kwh_d} (published {pub_d})"
+    dt_util.freeze(None)
+    starts = sorted({round(u, 2) for u, _ in seen})
+    print(f"CELL {name}\tratio={ratio:.4f}\tupdates={samples}\treplays={len(seen)}"
+          f"\treplay_upper_start={starts[:3]}{'...' if len(starts) > 3 else ''}"
+          f"\tmodel_room={coord._ctx._current_state.room_temperature:.2f}\ttrue_upper={up0:.2f}->{truth.upper_floor_temperature:.2f}\ttrue_lower={truth.lower_floor_temperature:.2f}"
+          f"\thouse_scale={coord._house_heat_loss_scale:.4f}\tmodel_lower_U={model_u:.4f}{solve}")
+    return ratio, samples, up0
+
+res = {}
+for name, ind, low, rooms in (("indoor", True, True, False), ("no_indoor", False, True, False),
+                              ("no_indoor_rooms", False, True, True), ("no_lower_sensor", False, False, False),
+                              ("indoor_no_lower", True, False, False)):
+    res[name] = arm(name, ind, low, rooms)
+for name, (r, s, up) in res.items():
+    print(f"RESULT {name}_ratio={r:.4f} count (power={P} true_upper={up:.2f} cycles={N})")
+    print(f"RESULT {name}_updates={s} count")
+print(f"RESULT no_indoor_ratio_error_vs_null={res['no_indoor'][0] - res['indoor'][0]:+.4f} count")
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index e3b85e79e2..439b795f5b 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.2.6' measured='10.2.6'",
+  "result": "documented='10.3.0' measured='10.3.0'",
   "verdict": "true",
   "truth": ""
  },
@@ -760,7 +760,7 @@
   "source": "docs/dashboard-card.md",
   "claim": "series keys: price, dhw_slots, space_slots, outdoor, dhw_temp, house_temp, solar",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=['actioned', 'dhw_slots', 'dhw_temp', 'house_temp', 'outdoor', 'price', 'quiet_off', 'quiet_silent', 'solar', 'space_slots'] measured=['actioned', 'dhw_slots', 'dhw_temp', 'house_temp', 'outdoor', 'price', 'quiet_off', 'quiet_silent', 'solar', 'space_slots']",
+  "result": "documented=['actioned', 'dhw_slots', 'dhw_temp', 'heat_dhw', 'heat_space', 'house_temp', 'outdoor', 'price', 'quiet_off', 'quiet_silent', 'solar', 'space_slots'] measured=['actioned', 'dhw_slots', 'dhw_temp', 'heat_dhw', 'heat_space', 'house_temp', 'outdoor', 'price', 'quiet_off', 'quiet_silent', 'solar', 'space_slots']",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 20fb39af13..b748ee2c51 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.6' measured='10.2.6' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.3.0' measured='10.3.0' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.6.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.6.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.6.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
@@ -88,7 +88,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C82 | `README.md:Removal` | every entry keeps its learners and ledgers in twelve files under .storage/, named | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['accuracy', 'away', 'boost', 'dhw_draws', 'dhw_legionella', 'dhw_profile', 'energy', 'ledger', 'manual_plan', 'price_model', 'snapshots', 'thermal_learning'] measured=['accuracy', 'away', 'boost', 'dhw_draws', 'dhw_legionella', 'dhw_profile', 'energy', 'ledger', 'manual_plan', 'price_model', 'snapshots', 'thermal_learning'] | **true** |  |
 | C83 | `README.md:Removal` | the count in that sentence is twelve | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=12 measured=12 | **true** |  |
 | C84 | `README.md:Removal` | the registered Lovelace resource is /heatpump_optimizer_static/heatpump-optimizer-card.js | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='/heatpump_optimizer_static/heatpump-optimizer-card.js' measured='/heatpump_optimizer_static/heatpump-optimizer-card.js' | **true** |  |
-| C85 | `docs/dashboard-card.md` | series keys: price, dhw_slots, space_slots, outdoor, dhw_temp, house_temp, solar | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['actioned', 'dhw_slots', 'dhw_temp', 'house_temp', 'outdoor', 'price', 'quiet_off', 'quiet_silent', 'solar', 'space_slots'] measured=['actioned', 'dhw_slots', 'dhw_temp', 'house_temp', 'outdoor', 'price', 'quiet_off', 'quiet_silent', 'solar', 'space_slots'] | **true** |  |
+| C85 | `docs/dashboard-card.md` | series keys: price, dhw_slots, space_slots, outdoor, dhw_temp, house_temp, solar | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['actioned', 'dhw_slots', 'dhw_temp', 'heat_dhw', 'heat_space', 'house_temp', 'outdoor', 'price', 'quiet_off', 'quiet_silent', 'solar', 'space_slots'] measured=['actioned', 'dhw_slots', 'dhw_temp', 'heat_dhw', 'heat_space', 'house_temp', 'outdoor', 'price', 'quiet_off', 'quiet_silent', 'solar', 'space_slots'] | **true** |  |
 | C86 | `docs/dashboard-card.md` | hours defaults to 24, must be >0 and at most 168 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=(True, True, True) measured=(True, True, True) | **true** |  |
 | C87 | `docs/dashboard-card.md` | what_if and show_stats default true | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=(True, True) measured=(True, True) | **true** |  |
 | C88 | `README.md + dashboard-card.md` | the card is custom:heatpump-optimizer-card | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=True measured=True | **true** |  |
diff --git a/dev/governance/roles/fix-review.md b/dev/governance/roles/fix-review.md
index ec82af47f3..a0a9361822 100644
--- a/dev/governance/roles/fix-review.md
+++ b/dev/governance/roles/fix-review.md
@@ -1,11 +1,11 @@
 # The fix reviewer's contract
 
 You review one fix PR adversarially, fresh, from a worktree at
-its head SHA. You check that the numbers are real, not that the code looks right.
+its head SHA.
 **This copy is frozen with the tree, so can be old**; start from the dispatch's `review-packet:`, whose check digest is as rendered: re-read live checks before a verdict.
 Before step 1: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`; empty is current.
 Before the handoff freezes the branch (`fixer.md`), prepare against the merge base only: steps 2, 12 govern after. Publish with `bus.sh push-verdict <pr> <verdict file> <evidence dir>` (a file there names the head) and report its output to be confirmed; a cloud seat, with no `push-verdict`, commits `cloud_relay.sh`'s verdict file and `ev/` in one commit, subject `verdict <pr> <head40>`, to a fresh repository and pushes `probe/rev-<pr>-<nonce first 8>`. Evidence names differ beyond case. First line: `Fix review: merge <head40>` or `Fix review: blocked <head40> <class>: <reason>`, class `[a-z-]+`, then your brief's `bus-nonce: <nonce>`.
-**Block only on code, tests and harness** (C5): paperwork (a stale body, a carry route, a figure, a root-cause answer) is a `Note: <class>: <text>` line under `merge`; one on `custom_components/` blocks. `bus.sh post` refuses `merge` at a red (C8). It posts as `hpo-approver` (0013), never the author App (#1233) or the owner's review.
+**Block only on code, tests and harness** (C5): paperwork (a stale body, a carry route, a figure, a root-cause answer) is a `Note: <class>: <text>` line under `merge`; one on `custom_components/` blocks. `bus.sh post` refuses `merge` at a red (C8).
 Long jobs, CI waits and rotation through refs follow `fixer.md`'s preamble: between rounds, never mid-review, by ~150 k tokens.
 
 1. Re-run the mutation proof: delete the production line(s) the PR names,
@@ -60,6 +60,8 @@ Long jobs, CI waits and rotation through refs follow `fixer.md`'s preamble: betw
     `blocked <sha> root-cause-detectable: <check>` is routed. `UNDER-SCOPED` and
     `INHERITED CLAIMS` are answered by naming them (`ci-autofix.md`). You check that the trigger was answered, not the answer (`root-cause.md`'s).
     The rule's `instrument-self-tests` block is `classify --pr`'s INTRODUCED.
+    Each line the head's scoped prepr prints from the D12 matrix check or a
+    changed instrument's bare self-test is answered in the body (`fixer.md` 5).
 
     **The head's runs are not the range's** (#1144). The body check prints
     `record`/`skip red-history` for the range; `skip`: every earlier head UNCHECKED.
diff --git a/dev/governance/roles/fixer.md b/dev/governance/roles/fixer.md
index 3e0df9781c..3536dff514 100644
--- a/dev/governance/roles/fixer.md
+++ b/dev/governance/roles/fixer.md
@@ -54,15 +54,14 @@ fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L,
    needs no person.
 4. **Goldens that move are claimed by whoever measured the drift**, in
    `tests/golden/claimed_drift.txt` or `card_claimed_drift.txt`, with the
-   expected direction per fixture. `claims-for:` stays at the live `VERSION`.
+   expected direction per fixture.
 5. **Measure the gate's scope, then run what it names.** Derive it:
 
        D=$(mktemp -d); python3 tests/closure.py select \
          --diff $(git merge-base origin/main HEAD) --workdir "$D"
        cat "$D/scope.txt"; cat "$D/scope.run"
 
-   Key on the **mode line**, never the count (`CLAUDE.md` rule 1). Run what
-   `scope.run` and `tests/run.sh`'s `run_always` lines name, with
+   Run what `scope.run` and `tests/run.sh`'s `run_always` lines name, with
    `PYTHONPATH=tests/hastub`, leaving the rest to CI (`tests/README.md`, "The
    scoped gate"): `MODE: FULL` is a diff the gate cannot scope (a gate file,
    a doc, a scratch file: keep the body out), not CI to reproduce.
@@ -72,7 +71,9 @@ fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L,
    **Running locally does not discharge CI.** What `scope.run` names is green,
    every red `prepr.sh` step 6d predicts is repaired before the handoff
    (a red `UNDER-SCOPED` or `INHERITED CLAIMS` is answered by naming it), and
-   the body passes `tools/pr/prepr.sh`, run on a committed tree. **Prepr runs scoped** (tvofi, 2026-11-15):
+   the body passes `tools/pr/prepr.sh`, run on a committed tree, and answers each
+   line it prints from the D12 matrix check or a changed instrument's bare
+   self-test. **Prepr runs scoped** (tvofi, 2026-11-15):
    `PREPR_SKIP_CLOSURES=1`, plus `PREPR_SKIP_CODE=1` for a text-only delta
    since the last clean run; a full run only where the change reaches what
    only it measures, the reason in the body.
@@ -279,8 +280,7 @@ several; `CoordinatorContext` additions), moves none of the first group.
 `python3 tests/structure.py` name what moved at your merge base. Outside the
 coordinator class a split moves the maxima *down*; re-record them.
 
-A raise is the owner's, confirmed before the push (`CLAUDE.md` rule 2); zero
-headroom is no veto on new functionality or the better fix (#398). **The ask and the PR body list every
+Zero headroom is no veto on new functionality or the better fix (#398). **The ask and the PR body list every
 payment you considered and why each was not taken**, measured where possible,
 never a bare assertion; the reviewer judges them (`fix-review.md` step 14).
 
diff --git a/dev/programme/delivery/4067.md b/dev/programme/delivery/4067.md
index 8682e3a371..e07d8d68d7 100644
--- a/dev/programme/delivery/4067.md
+++ b/dev/programme/delivery/4067.md
@@ -1 +1 @@
-- [#4067](https://github.com/tvofi/heatpump_optimizer/pull/4067) — **open**, R11-OWNER-WOOD-COST-SAVING: r11 owner wood cost saving (R11-OWNER-WOOD-COST-SAVING)
+- [#4067](https://github.com/tvofi/heatpump_optimizer/pull/4067) — **merged `6ece58f`**, R11-OWNER-WOOD-COST-SAVING: r11 owner wood cost saving.
diff --git a/dev/programme/delivery/4120.md b/dev/programme/delivery/4120.md
index 6a223e556a..82401124c9 100644
--- a/dev/programme/delivery/4120.md
+++ b/dev/programme/delivery/4120.md
@@ -1 +1 @@
-- [#4120](https://github.com/tvofi/heatpump_optimizer/pull/4120) — **open**, R11-D12-no-indoor-house: no fresh indoor reading no longer leaves the state's room reading stale (D12 survey pass 2 gap P2-G1) (R11-D12-no-indoor-house)
+- [#4120](https://github.com/tvofi/heatpump_optimizer/pull/4120) — **merged `99a6e04`**, R11-D12-no-indoor-house: no fresh indoor reading no longer seeds the state's room temperature with the 21.0 default (D12 survey pass 2 gap P2-G1).
diff --git a/dev/programme/delivery/4130.md b/dev/programme/delivery/4130.md
new file mode 100644
index 0000000000..9c120b381a
--- /dev/null
+++ b/dev/programme/delivery/4130.md
@@ -0,0 +1 @@
+- [#4130](https://github.com/tvofi/heatpump_optimizer/pull/4130) — **open**, R11-MUTATION-SURVIVOR-ROUTING: route every mutation survivor to a classification (R11-MUTATION-SURVIVOR-ROUTING)
diff --git a/dev/programme/delivery/4138.md b/dev/programme/delivery/4138.md
index 9ba436c0d3..38dec45600 100644
--- a/dev/programme/delivery/4138.md
+++ b/dev/programme/delivery/4138.md
@@ -1 +1 @@
-- [#4138](https://github.com/tvofi/heatpump_optimizer/pull/4138) — **open**, R11-CI-MUTATION-BUDGET: plan the nightly mutation drain once and gate nightly lanes on moved inputs (R11-CI-MUTATION-BUDGET)
+- [#4138](https://github.com/tvofi/heatpump_optimizer/pull/4138) — **merged `12c3eaa`**, R11-CI-MUTATION-BUDGET: plan the nightly mutation drain once and gate nightly lanes on moved inputs.
diff --git a/dev/programme/delivery/4152.md b/dev/programme/delivery/4152.md
new file mode 100644
index 0000000000..f154d8ee9c
--- /dev/null
+++ b/dev/programme/delivery/4152.md
@@ -0,0 +1 @@
+- [#4152](https://github.com/tvofi/heatpump_optimizer/pull/4152) — **open**, R11-MUTPIN-repairs: pin the repairs.py mutation survivor (R11-MUTPIN-repairs)
diff --git a/dev/programme/delivery/4153.md b/dev/programme/delivery/4153.md
new file mode 100644
index 0000000000..524e13c885
--- /dev/null
+++ b/dev/programme/delivery/4153.md
@@ -0,0 +1 @@
+- [#4153](https://github.com/tvofi/heatpump_optimizer/pull/4153) — **merged `cb20723`**, R11-MUTPIN-coordinator: pin the coordinator mutation survivors.
diff --git a/dev/programme/delivery/4163.md b/dev/programme/delivery/4163.md
new file mode 100644
index 0000000000..9f09ae7b69
--- /dev/null
+++ b/dev/programme/delivery/4163.md
@@ -0,0 +1 @@
+- [#4163](https://github.com/tvofi/heatpump_optimizer/pull/4163) — **merged `f4452b3`**, R11-REINTAKE-test-barriers: the test-barriers reintake.
diff --git a/dev/programme/delivery/4193.md b/dev/programme/delivery/4193.md
index 637baafd12..f01d041c4f 100644
--- a/dev/programme/delivery/4193.md
+++ b/dev/programme/delivery/4193.md
@@ -1 +1 @@
-- [#4193](https://github.com/tvofi/heatpump_optimizer/pull/4193) — **open**, R11-DX0-MIRROR-CURRENT: r11 dx0 mirror current (R11-DX0-MIRROR-CURRENT)
+- [#4193](https://github.com/tvofi/heatpump_optimizer/pull/4193) — **merged `8203fea`**, R11-DX0-MIRROR-CURRENT: r11 dx0 mirror current.
diff --git a/dev/programme/delivery/4195.md b/dev/programme/delivery/4195.md
index 89551caa65..8875103802 100644
--- a/dev/programme/delivery/4195.md
+++ b/dev/programme/delivery/4195.md
@@ -1 +1 @@
-- [#4195](https://github.com/tvofi/heatpump_optimizer/pull/4195) — **open**, R11-D12-idle-floor: r11 d12 idle floor (R11-D12-idle-floor)
+- [#4195](https://github.com/tvofi/heatpump_optimizer/pull/4195) — **merged `a70a1db`**, R11-D12-idle-floor: r11 d12 idle floor.
diff --git a/dev/programme/delivery/4200.md b/dev/programme/delivery/4200.md
new file mode 100644
index 0000000000..a094bb0187
--- /dev/null
+++ b/dev/programme/delivery/4200.md
@@ -0,0 +1 @@
+- [#4200](https://github.com/tvofi/heatpump_optimizer/pull/4200) — **merged `0487054`**, R11-OWNER-FLOW-METER-HEAT-P2: r11 owner flow meter heat p2.
diff --git a/dev/programme/delivery/4201.md b/dev/programme/delivery/4201.md
new file mode 100644
index 0000000000..cc9dcef775
--- /dev/null
+++ b/dev/programme/delivery/4201.md
@@ -0,0 +1 @@
+- [#4201](https://github.com/tvofi/heatpump_optimizer/pull/4201) — **open**, R11-OUTSIDE-THERMAL-PRICE: r11 outside thermal price (R11-OUTSIDE-THERMAL-PRICE)
diff --git a/dev/programme/delivery/4205.md b/dev/programme/delivery/4205.md
index 7d4ef4596d..3564a4d8a2 100644
--- a/dev/programme/delivery/4205.md
+++ b/dev/programme/delivery/4205.md
@@ -1 +1 @@
-- [#4205](https://github.com/tvofi/heatpump_optimizer/pull/4205) — **open**, R11-OUTSIDE-RUNS-RESIDUE carry 3: hot-water short-charge approach series and run length (d3, d6) (R11-OUTSIDE-RUNS-RESIDUE)
+- [#4205](https://github.com/tvofi/heatpump_optimizer/pull/4205) — **merged `025e123`**, R11-OUTSIDE-RUNS-RESIDUE carry 3: hot-water short-charge approach series and run length (d3, d6).
diff --git a/dev/programme/delivery/4209.md b/dev/programme/delivery/4209.md
index cca0b7a607..eb067bf97d 100644
--- a/dev/programme/delivery/4209.md
+++ b/dev/programme/delivery/4209.md
@@ -1 +1 @@
-- [#4209](https://github.com/tvofi/heatpump_optimizer/pull/4209) — **open**, R11-HOTFIX-D5-S10-RECUT: dev/audit/harnesses moves from scope s10 to s2 (s10 held 4564 units over the 4500 max) (R11-HOTFIX-D5-S10-RECUT)
+- [#4209](https://github.com/tvofi/heatpump_optimizer/pull/4209) — **merged `d30c3c1`**, R11-HOTFIX-D5-S10-RECUT: dev/audit/harnesses moves from scope s10 to s2 (s10 held 4564 units over the 4500 max).
diff --git a/dev/programme/delivery/4210.md b/dev/programme/delivery/4210.md
index 8183b2369d..7d66c7baa4 100644
--- a/dev/programme/delivery/4210.md
+++ b/dev/programme/delivery/4210.md
@@ -1 +1 @@
-- [#4210](https://github.com/tvofi/heatpump_optimizer/pull/4210) — **open**, R11-HOTFIX-GUARDPINS-BUFFER-HEADING: guard_pins reads the System water heading for a non-store buffer (R11-HOTFIX-GUARDPINS-BUFFER-HEADING)
+- [#4210](https://github.com/tvofi/heatpump_optimizer/pull/4210) — **merged `1664b55`**, R11-HOTFIX-GUARDPINS-BUFFER-HEADING: guard_pins reads the System water heading for a non-store buffer.
diff --git a/dev/programme/delivery/4212.md b/dev/programme/delivery/4212.md
new file mode 100644
index 0000000000..eae063d891
--- /dev/null
+++ b/dev/programme/delivery/4212.md
@@ -0,0 +1 @@
+- [#4212](https://github.com/tvofi/heatpump_optimizer/pull/4212) — **open**, R11-RCA-INSTRUMENT-SELFTEST-HERMETIC-CAPS: instrument self-tests read their own caps, not the live ledger (R11-RCA-INSTRUMENT-SELFTEST-HERMETIC-CAPS)
diff --git a/dev/programme/delivery/4213.md b/dev/programme/delivery/4213.md
new file mode 100644
index 0000000000..42df637578
--- /dev/null
+++ b/dev/programme/delivery/4213.md
@@ -0,0 +1 @@
+- [#4213](https://github.com/tvofi/heatpump_optimizer/pull/4213) — **merged `d191021`**, R11-TRIAGE-FOLD-IN-RECORD: record the round-11 fold-in triage (P796 to P800).
diff --git a/dev/programme/delivery/4214.md b/dev/programme/delivery/4214.md
new file mode 100644
index 0000000000..e8b112c160
--- /dev/null
+++ b/dev/programme/delivery/4214.md
@@ -0,0 +1 @@
+- [#4214](https://github.com/tvofi/heatpump_optimizer/pull/4214) — **merged `567768a`**, ci: absorb main's measured self-test reads.
diff --git a/dev/programme/delivery/4215.md b/dev/programme/delivery/4215.md
new file mode 100644
index 0000000000..2c22a2ff86
--- /dev/null
+++ b/dev/programme/delivery/4215.md
@@ -0,0 +1 @@
+- [#4215](https://github.com/tvofi/heatpump_optimizer/pull/4215) — **merged `c32e25b`**, R11-HOTFIX-BEATD-KILLPG-EPERM: beatd kill_group survives a PermissionError from killpg.
diff --git a/dev/programme/delivery/4216.md b/dev/programme/delivery/4216.md
new file mode 100644
index 0000000000..bcde6b683c
--- /dev/null
+++ b/dev/programme/delivery/4216.md
@@ -0,0 +1 @@
+- [#4216](https://github.com/tvofi/heatpump_optimizer/pull/4216) — **open**, R11-D12-NO-INDOOR-LOWER-FLOOR: lower floor without an indoor sensor (R11-D12-NO-INDOOR-LOWER-FLOOR)
diff --git a/dev/programme/delivery/4217.md b/dev/programme/delivery/4217.md
new file mode 100644
index 0000000000..bc0de20787
--- /dev/null
+++ b/dev/programme/delivery/4217.md
@@ -0,0 +1 @@
+- [#4217](https://github.com/tvofi/heatpump_optimizer/pull/4217) — **merged `d7892d1`**, R11-P797-POLICY-HALF: fixer and fix-review read the prehandoff check lines.
diff --git a/dev/programme/delivery/4218.md b/dev/programme/delivery/4218.md
new file mode 100644
index 0000000000..afad113087
--- /dev/null
+++ b/dev/programme/delivery/4218.md
@@ -0,0 +1 @@
+- [#4218](https://github.com/tvofi/heatpump_optimizer/pull/4218) — **merged `c704635`**, R11-MUTATION-TABLE-BASELINE: r11 mutation table baseline.
diff --git a/dev/programme/delivery/4220.md b/dev/programme/delivery/4220.md
new file mode 100644
index 0000000000..708e5cc3c1
--- /dev/null
+++ b/dev/programme/delivery/4220.md
@@ -0,0 +1 @@
+- [#4220](https://github.com/tvofi/heatpump_optimizer/pull/4220) — **merged `2ebc53e`**, R11-PLAN-PAGE-TWO-TAB: Gantt accepts lapse after their slip; plan beat and page read liveness.
diff --git a/dev/programme/delivery/4225.md b/dev/programme/delivery/4225.md
new file mode 100644
index 0000000000..564137b248
--- /dev/null
+++ b/dev/programme/delivery/4225.md
@@ -0,0 +1 @@
+- [#4225](https://github.com/tvofi/heatpump_optimizer/pull/4225) — **open**, record: delivery rows (autofix)
diff --git a/dev/programme/delivery/4228.md b/dev/programme/delivery/4228.md
new file mode 100644
index 0000000000..6407ef3d13
--- /dev/null
+++ b/dev/programme/delivery/4228.md
@@ -0,0 +1 @@
+- [#4228](https://github.com/tvofi/heatpump_optimizer/pull/4228) — **open**, record: delivery rows (autofix)
diff --git a/dev/programme/triage/r11-fold-in.md b/dev/programme/triage/r11-fold-in.md
new file mode 100644
index 0000000000..df2d929ede
--- /dev/null
+++ b/dev/programme/triage/r11-fold-in.md
@@ -0,0 +1,159 @@
+# Proposal triage, round 11, the fold-in batch (P796 to P800)
+
+Ordered by tvofi on 2026-12-09: a triage before round end over the local overlays, the held
+instrument groups and the filed proposals, folding the best combination into round 11 as
+low-priority parallel work that delays no product or critical-path group. It is the last triage
+that folds groups into round 11.
+
+Sources:
+- Roster `handoff/audit-r11-roster` at a9e2a4f415, 2026-12-09T23:30Z.
+- origin/main 44bcd60824.
+- The orchestrator's seat ledger, its WORKAROUND lines from 2026-12-03 on: 123 uses, 1451 recorded
+  minutes (one line's "4 holds" read as 4 minutes, not 4 hours).
+- The review refs' history: `git log --since=2026-12-03 --glob='refs/remotes/origin/review/*'`.
+- The proposals of the orchestrator's state folder: 435 ids, 204 not ruled on 2026-12-02 by exact id.
+- `python3 tools/audit/machinery_ratchet.py --measure` at 44bcd60824: nonproduction_merges 450,
+  target 454, band 5, 163 merges past the anchor, the target falling 48 at 290.
+- `git log --first-parent --merges origin/main`, 2026-12-03 to 2026-12-09: 158 merges, 17 to 23 a day.
+
+## P796: the roster write gate lints what a write changed, and the drain keeps no dead state
+
+Verdict: ACCEPT, as the new group R11-INSTR-ROSTER-GATE, size M, low priority, no after-edge.
+By instrument (card L5): simplify, for `roster_edit.py` (6 changes this round) and
+`roster_queue.py` (3).
+
+Source: the orchestrator's proposals LINT-CHANGED-GROUPS, DRAIN-LINT-CLONE, DRAIN-SELF-REFUSED,
+ROSTER-BATCH-UNPUSHED, ROSTER-PASS-STALE, ROSTER-LINT-CLONE-SILENT-NOOP,
+ROSTER-QUEUE-SPLIT-APOSTROPHE, QUEUE-INLINE-QUOTE, CARRY-FOLD-RACE, postmerge-roster-sync-slow,
+roster-batch-poison, and the lint-checkout part of TMP-LEAK-PREPR; two local prototypes.
+
+Instances:
+- 467 of 1451 recorded workaround minutes since 2026-12-03 (32.2%): one orphaned drain head 390,
+  whole-roster lint 63, one lint hang 14 (seat ledger lines 41642, 36403, 41580). 390 of the 467
+  is one event.
+- No roster op applied for about 4 h on 2026-12-06 and 6.5 h on 2026-12-09.
+- 14 of the last 202 drain passes timed out (the beat journal's roster-drain rows).
+- `git log --first-parent --since=2026-11-15 -- tools/audit/seat/roster_edit.py | wc -l`: 6.
+- Prototype: a two-group write gates in 7 to 11 s; a 17-group batch still took 1033 s.
+- 6 keys refused at the drain on 2026-12-06 19:52Z after enqueue accepted them.
+
+Cost: one M group, opus fixer and reviewer on a cloud seat; one non-production merge; no capped
+file (neither file is in a `*_budgets.json`); 0.22 expected hotfixes per machinery merge
+(`r10-round-end.md` P742). A defect here stalls every dispatch: priced at 0.22 x 6.5 h = 1.4 h
+expected, against 10.5 h of stalls in the window. Standing cost falls: the gate does less.
+
+Binding: the group's brief. The whole-lint switch stays; the overlays retire after 20 clean
+drain passes on the merged code; the checkout the beat daemon runs from is refreshed first.
+Merged behind every verdicted pull request that counts against nonproduction_merges.
+Headroom: 4 merges under the target, and this batch creates 4: this file's pull request, P797's
+policy half, and the two groups, in that order after the open hotfix and record pull requests.
+
+## P797: a fixer's scoped prepr prints the D12 matrix check and runs a changed instrument's bare self-test
+
+Verdict: ACCEPT, as the new group R11-INSTR-PREHANDOFF-CHECKS, size M, low priority, no
+after-edge. A root-cause countermeasure on its own route (`defect-root-cause.md`); the bar is
+not applied. By instrument: `prepr.sh` has 18 changes this round and its ruling at round end is
+simplify; these two steps are the countermeasures, advisory, and change no existing step.
+
+Source: the root-cause record for class-open on the D12 matrix (root-cause seat, 2026-12-06) and
+its prototype checker; the D12-AXIS-PRECHECK proposal (2026-12-09); the root-cause entry
+SCOPED-PREPR-SKIPS-INSTRUMENT-SELFTEST (2026-12-06).
+
+Instances:
+- Fix-review blocks reading class-open, axis d12 unenumerated, by day from the review refs'
+  history: 12-05 5 (#4106 #3907 #4067 #4112 #4097), 12-07 1 (#4132), 12-09 4 (#4155 #4192 #4195
+  #4201); 10 in five days. Three design-review revises on D12 groups in the same days are not
+  counted: a fixer's prepr step cannot catch them. On 2026-12-09 class-open was 12 of 27 blocks.
+- The record's cost per block: median 4.3 h to the next verdict; 34.8 h over its 7 blocks.
+- The record's cost test: about 0.25 h a day for the check against about 14 h a day.
+  Re-priced here at the five-day rate, crediting 2 blocks in 5 as the record does:
+  2.0 a day x 0.4 x 4.3 h = 3.4 h a day of production lead time, 24.1 h a week.
+- `python3 -I d12_matrix_check.py --self-test` on the prototype, 2026-12-10: passed, 0.11 s.
+- The self-test entry: 2 uses, one on a critical-path pull request (#4132).
+- `git grep -n "Row rule" origin/main -- dev/governance tools`: nothing; the countermeasure is not on main.
+
+Cost: one M group, opus fixer and reviewer; one non-production merge; one new tracked file, which
+the INERT prefix for `tools/audit/` in `tests/closure.py` already classifies, so no file an open
+pull request edits is touched. No capped file in this pull request. The policy half, one sentence each in
+`fixer.md` and `fix-review.md`, is a separate owner-approved pull request whose author prints the
+`--budgets` row for both. 0.22 expected hotfixes; the steps cannot change prepr's exit status,
+so a defect costs fixers a wrong line, priced at 2 h; the checker step runs under a hard timeout.
+
+Binding: the group's brief. Until it merges the orchestrator publishes the prototype on a ref and
+names it in the round note every fire carries.
+
+## P798: mutation-table and nightly proposals ride on existing groups
+
+Verdict: ACCEPT, as carries, no new group.
+
+Source: NULL-CONTROL-PROSE and MUTDRAIN-NULL-DOCCLAIMS (one defect), MUTPIN-CHUNKED-DRAIN,
+MUTPIN-DRAIN-MODULE; NIGHTLY-HA-TYPED-ARM; SURVIVOR-ROUTING.
+
+Instances: not measured separately; each rides on a group that exists.
+
+Cost: none beyond the host group's; no extra merge; no capped file.
+
+Binding: three carries on R11-MUTATION-TABLE-BASELINE, sequenced behind pull requests 4138 and
+4130; one on R11-CI-NIGHTLY-HA-TYPED; SURVIVOR-ROUTING is pull request 4130 itself.
+
+## P799: every other overlay, proposal and held group
+
+Verdict: DEFER, to the round-end triage for round 12. The refusals are P800.
+
+Source: the 139 proposals, 67 overlays and 9 held groups deferred; 18 further ids restate
+entries ruled on 2026-12-02.
+
+Instances: tick and orphans 320 min (22.1%; `ledger.py`'s content arm 250 of it, 17.2%);
+dispatch 208 (14.3%); train 106 (7.3%); GitHub budget 67 (4.6%); the rest under 6% each.
+
+Cost: nothing built. Each family is under the 20% bar, or its instrument is past its third
+change and owes a redesign (`merge_train.py` 20, `orchestrator_tick.py` 15, `bus.sh` 13,
+`cloud_dispatch.py` 12), or it is unmeasured.
+
+Binding: every deferred overlay stays, beatd-killpg among them: `kill_group` in `beatd.py` still
+catches only ProcessLookupError on main. The eight governance-cron friction issues
+are re-read: three are under the threshold since pull request 4081 and close at closeout; five
+recur and go to round 12 with their figures.
+
+## P800: the refusals
+
+Verdict: REJECT
+
+Source: 23 proposals, 17 overlays whose registry check reads landed or expired, and 3 held
+groups, each with its evidence below. Checked at origin/main 44bcd60824.
+
+Instances:
+- P-R11-ROSTER-QUEUE-READBACK: one read-back FAILED line in the whole ledger, none since 12-02 (grep on the seat ledger)
+- P-R11-PREPR-ANCESTRY-TTL0: main compares ages in seconds (file_age_s); filed 11-22
+- P-R11-UPDPR-FIGBASE: the figure-block base mismatch was ruled fixed on 12-02 under P-R11-98; overlay updpr-figbase is OBSOLETE
+- P-R11-PREPR-TTL0-FIND: at origin/main 44bcd60824: `git grep -n 'file_age_s()' origin/main -- tools/pr/prepr.sh` -> line 1506; ages compared in seconds
+- P-R11-CARRY-GROUP-TOKEN-CASE: carry_audit GROUP_TOK admits lowercase on main
+- P-R11-ROSTER-READBACK-FALSE-FAIL: one read-back FAILED line in the whole ledger, none since 12-02 (grep on the seat ledger)
+- P-R11-CARRY-LOWERCASE-GROUP: at origin/main 44bcd60824: same line as P-R11-GROUP-TOK-CASE (carry_audit.py:188)
+- P-R11-REPLAN-ABSORBED-RE-LOWERCASE: ABSORBED_RE reads roster_lib.GROUP_NAME since pull request 4062 (b1dd81c958)
+- P-mutation-admission: at origin/main 44bcd60824: `git grep -n 'never reserved at the mutant' origin/main -- tests/mutation_table.py` -> line 3028: the exclusive tail is no longer charged at admission
+- P-predict-residue: points at a held group ruled in table 3
+- P-carry-toolchain-held: points at a held group ruled in table 3
+- P-R11-CHURN-GUARD: at origin/main 44bcd60824: `git ls-tree origin/main -- tools/audit/seat/churn_guard.py` -> present, with its instrument page
+- P-R11-CASE-CLOSURES-HAND-PRUNE: at origin/main 44bcd60824: re-index and range check landed (b69a103c05), confirmed by the review; the prune op itself is not built and is not needed
+- P-R11-CP-EARLY-MINT: no early-mint path on main and none is built: the owner's approval on 12-05 was for that one time, the one-shot overlay has expired, and the 12-05 critical-path ruling routes such gaps to overlay plus proposal
+- P-R11-GQL-READS: overlay gql-reads stays until each wired caller (churn guard, tick loop, beat rows) is confirmed on the tracked reader, then retires; 50 min recorded in the window
+- P-R11-PLAN-CAPACITY: at origin/main 44bcd60824: `git grep -c 'def apply_capacity' origin/main -- tools/plan/replan.py` -> 1 (pull request 4172)
+- P-R11-GH-BUDGET: at origin/main 44bcd60824: `git grep -n -i 'RATE-BUDGET' origin/main -- tools/audit/seat` -> the fire pacer in cloud_dispatch.py:881 and gh_read.refusal_wait
+- P-R11-PLANTED-AUDIT-BACKLOG: no use recorded since 12-03
+- P-R11-51: the figure-block base mismatch was ruled fixed on 12-02 under P-R11-98; overlay updpr-figbase is OBSOLETE
+- P-R11-60: the figure-block base mismatch was ruled fixed on 12-02 under P-R11-98; overlay updpr-figbase is OBSOLETE
+- P-R11-GROUP-TOK-CASE: at origin/main 44bcd60824: `git grep -n 'GROUP_TOK *=' origin/main -- tools/audit/carry_audit.py` -> line 188 reads roster_lib.GROUP_NAME
+- P-R11-DRIVEPOOL-ADMISSION: at origin/main 44bcd60824: same line as P-mutation-admission (one defect, drive_pool's admission charge)
+- proto:plan-render-regress: at origin/main 44bcd60824: `git grep -c stamp_label_rows origin/main -- tools/audit/seat/plan_page.py` -> 2, and apply_capacity -> 1
+- R11-CARRY-PREDICT-P3: single instances, no ledger minutes since 2026-12-03.
+- R11-INSTR-RESIDUE-P2: pagination needs over 100 check-runs a head, measured 56; its temp-path
+  item is a new gate.
+- R11-REPO-LISTING-GROWTH: the tracked listing is 1.38 MB against a 16 MiB trigger (LOG).
+- Overlays: ci-card-trials, plan-r11-roster, flow-r11-roster, ci-supersede, round-generic, prepr-receipt, prepr-ttl0-find, roster-edit-wip-fetch, ci-rerun, updpr-figbase, botmerge-row, rca-open-axis, cp-hot-hold, churn-guard, early-mint-3907, plan-capacity, plan-render-regress. Each is retired only after its registry row's own
+  landed check is re-run and reads landed or expired; a row whose fix is not on main stays.
+
+Cost: nothing built.
+
+Binding: a refused proposal is not re-filed without a new instance. The three groups stay
+deferred on the roster with this entry named in their resume.
diff --git a/docs/architecture.md b/docs/architecture.md
index 57b538b379..515da943ab 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -155,6 +155,7 @@ custom_components/heatpump_optimizer/
 │                         #   flow, the apply_schedule service and the thermostat
 │
 │   # Prices, tariffs and money
+├── heat_price.py         # Each plan step's price per kWh of heat: price over the planned COP
 ├── price_model.py        # Learned diurnal price shape for the unpublished tail
 ├── price_tiles.py        # The what-if price tiles: a degree held, over 30 days
 ├── driving_grade.py      # The Driving grade's daily fold and the drivers that move it
diff --git a/docs/configuration.md b/docs/configuration.md
index a6848348ef..7791b0243d 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -658,6 +658,9 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 | Compressor frequency entity | none | a `number` entity | Typically from Modbus or ESPHome. With it the optimizer learns a kW-per-Hz map and recommends a frequency. |
 | Actual frequency sensor | none | a `frequency` sensor | Many number entities are setpoint registers that echo the last written value. Read from an echo, the watchdog can never see divergence. Leave empty only if the number entity genuinely tracks the machine. Without a number entity, this sensor alone is enough to observe. |
 | Water flow sensor | none | a `sensor` in L/min, L/s, m³/h or kg/s | The water flow in the heat pump's own loop: the same water as the heat pump's supply and return temperature sensors, upstream of any mixing valve, buffer-to-house circuit or wood tank. Both of those sensors are required; saving the flow sensor without them is refused. With a hot-water diverter valve there are two valid places: after the valve on the space-heating side (recommended; it never sees hot water, and *Heat reading (meter or flow sensor) covers hot water* stays off), or on the common leg before the valve, with *Heat reading (meter or flow sensor) covers hot water* on. It gives the measured heat the pump delivers (flow × the water's heat capacity × the drop), published as `measured_heat_output_kw` on the Recommended Power sensor, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it. While the compressor is stopped the reading is 0 kW at any circulation; while it runs on a duty the sensor sees, a flow under 1.2 L/min (0.02 kg/s) is reported on the Health tab as *no flow while the compressor runs* (pump off, air lock or a dead sensor) and the reading is skipped; a hot-water run past a space-side sensor is skipped without a report. An unavailable, negative or unknown-unit reading is ignored. It is the heat the two interval learners replay the elapsed period with — the house heat-loss scale and the lower-floor ratio — for an interval the plan gave to space heating alone; a hot-water interval carries no usable space figure, so that replay falls back to the commanded draw. |
+| House circuit flow sensor | none | a `sensor` in L/min, L/s, L/h, m³/h, m³/s, kg/s, kg/min or kg/h | The water flow in the house circuit: on the radiators' or floor's own water, after any mixing valve or buffer tank. It needs both house circuit temperature sensors below; saving it without them is refused, and so is saving it where the floor takes tank water past the valve (only the radiators' water would pass it). With both, it gives the heat the emitters received (flow × the water's heat capacity × the drop). The house heat-loss and lower-floor learners replay each elapsed interval with that heat delivered to the radiators or floor, in place of the delivery the model works out from the valve; the pump's own heat reading, if any, still charges the tank. It is never read as the pump's output, so it does not make COP measurable. A flow under 1.2 L/min (0.02 kg/s) reads 0 kW (the circuit pump is off); a drop of zero or less, a cooling mode, an unavailable, stale or unknown-unit reading is ignored. Without a valve the pump's heat already reaches the emitters, so it changes nothing there. |
+| House circuit supply temperature | none | a `sensor` entity | The water going out to the radiators or floor, after any valve. Pre-filled from a sensor already on that water: behind a valve the valve outlet; with a probed buffer and no valve, the buffer sensor; otherwise the heat pump's own supply sensor. The pre-fill is only a suggestion: nothing is stored unless the house circuit flow sensor is set. A heat pump loop sensor here while a valve or buffer separates the two loops is logged as a warning. |
+| House circuit return temperature | none | a `sensor` entity | The water coming back from the radiators or floor. Pre-filled, behind a valve on one zone, from the floor return sensor; on a direct plant from the heat pump's own return sensor; otherwise left empty. Stored, and warned about, as the supply temperature is. |
 | Frequency mode | Observe | Observe / Control | Observe learns and recommends but never writes. Switch to Control only after validating the entity against your hardware: writes go through `number.set_value`, at most one per five minutes, clamped to the entity's own range, and three ticks of divergence stand the controller back down to Observe. Control needs the number entity; with only the sensor the page refuses it. |
 | Lowest compressor frequency | 20 Hz | 1–250, 1 steps | The bottom of the compressor's frequency range, used when only the sensor is configured or when the number entity does not publish its own minimum. The learned map is divided across this range. |
 | Highest compressor frequency | 120 Hz | 1–250, 1 steps | The top of that range. A number entity's own maximum always wins over this. |
diff --git a/docs/dashboard-card.md b/docs/dashboard-card.md
index b0b34bbeb5..ebe295ab01 100644
--- a/docs/dashboard-card.md
+++ b/docs/dashboard-card.md
@@ -132,6 +132,24 @@ page: the dashboard tile shows the chart without them, drawn with the series
 you last left switched on there. Open the enlarged view to change which
 series are shown.
 
+### Heat price
+
+Two series start hidden: **Heat price, heating** and **Heat price, hot
+water** (keys `heat_space` and `heat_dhw`). Each is the electricity price the
+plan priced a step at divided by the COP the plan expects for that step, so it
+reads in your currency per kWh of heat, on the same axis as the electricity
+price. Turn one on with its chip, or with `series` in the config. The COP is
+the one the plan itself prices with, whichever COP source you configured (the
+nameplate curve, a performance map, the learned scale), at the start of the
+step: behind a mixing valve it reads the planned tank temperature as the flow.
+It leaves out part-load losses. Space heating and hot water get a series each
+because they run at different COPs in the same hour; a step the pump is not
+planned to run still has a value, what heat would cost there.
+
+The hot-water chip is absent on an install with no hot-water channel and on a
+combi store, whose hot water is priced with the space heating. While the
+pump's mode reads cooling, neither series has a value and neither chip shows.
+
 ## Reading the chart
 
 ![The plan chart with every series, the now marker, the editable slot lanes and the time axis numbered, and a key naming each one](img/card/chart-anatomy.svg)
@@ -1089,8 +1107,9 @@ Field labels follow the frontend language, like the rest of the card.
 What it writes back is deliberately the leanest config that means what you
 chose. The form shows every default filled in, so a toggle reads as its
 effective value; but any key whose value merely restates its default is dropped
-before saving, as are emptied fields, and only series you turned *off* are
-stored. Switch to the YAML view afterwards and you see what you actually
+before saving, as are emptied fields, and only series choices that differ from
+the default are stored: a series you turned *off*, or a heat price series you
+turned *on*. Switch to the YAML view afterwards and you see what you actually
 changed, not a transcript of every default. The one exception is `title`: an
 empty title is a legitimate setting (it renders no header text), so an
 explicitly configured empty title survives edits to other fields.
@@ -1121,21 +1140,23 @@ series:                                  # optional, initial per-series visibili
   dhw_temp: true
   house_temp: true
   solar: true
+  heat_space: false
+  heat_dhw: false
 ```
 
 | Option         | Type    | Default                        | Description |
 |----------------|---------|--------------------------------|-------------|
 | `type`         | string  | —                              | Must be `custom:heatpump-optimizer-card`. |
 | `title`        | string  | localized                      | Card header text. Left out, it is the built-in default for the frontend language (`Heat pump plan`, `Värmepumpsplan`, `Wärmepumpenplan`). An explicit empty string renders no header text. |
-| `space_entity` | string  | `sensor.heat_pump_optimizer_plan_space_heating`, else auto-detected | Entity id of the space-heating plan sensor (its `forecast` attribute supplies `price`, `outdoor`, `space_power`, `room`, `upper`, `lower`). |
-| `dhw_entity`   | string  | `sensor.heat_pump_optimizer_plan_dhw_heating`, else auto-detected | Entity id of the DHW plan sensor (its `forecast` attribute supplies `dhw_power`, `dhw_temp`, the `dhw_temp_lo`/`dhw_temp_hi` expected-error band, and `price`/`outdoor` fallbacks). |
+| `space_entity` | string  | `sensor.heat_pump_optimizer_plan_space_heating`, else auto-detected | Entity id of the space-heating plan sensor (its `forecast` attribute supplies `price`, `outdoor`, `space_power`, `room`, `upper`, `lower`, `heat_price`). |
+| `dhw_entity`   | string  | `sensor.heat_pump_optimizer_plan_dhw_heating`, else auto-detected | Entity id of the DHW plan sensor (its `forecast` attribute supplies `dhw_power`, `dhw_temp`, the `dhw_temp_lo`/`dhw_temp_hi` expected-error band, its own `heat_price`, and `price`/`outdoor` fallbacks). |
 | `solar_entity` | string  | `sensor.heat_pump_optimizer_solar_irradiance`, else auto-detected | Entity id of the solar irradiance sensor (its `forecast` attribute supplies `ghi`). |
 | `hours`        | number  | `24`                           | How many hours forward to plot. Must be from `1` to `168`: the visual editor's box steps whole hours from that same floor, and a YAML value below or above the range is refused rather than plotted. |
 | `what_if`      | boolean | `true`                         | Show the slot lanes and schedule editor in the enlarged view. Editing is local to the card; only the Simulate, Save and Apply buttons reach Home Assistant. |
 | `currency`     | string  | plan sensor's, else HA's, else `SEK` | Unit shown on the price axis and cost figures. The card first uses the currency the integration publishes on the plan sensors, then Home Assistant's configured currency, then `SEK`. Only override this if your price feed disagrees with all of them. It relabels rather than converts, and it does not relabel a savings figure: the headline and the savings page keep the unit their own sensor declares. |
 | `show_stats`   | boolean | `true`                         | Show the headline row (projected savings, optimization score, plan narrative) under the card header. It hides itself, entirely, when the backend publishes none of those sensors. |
 | `show_boost`   | boolean | `true`                         | Show the boost row under the tiles and on the Plan page. It is drawn only for the boost switches of this card's heat pump. |
-| `series`       | map     | all `true`                     | Initial visibility per series key. Keys: `price`, `dhw_slots`, `space_slots`, `actioned`, `quiet_silent`, `quiet_off`, `outdoor`, `dhw_temp`, `house_temp`, `solar`. |
+| `series`       | map     | all `true` but `heat_space` and `heat_dhw` | Initial visibility per series key. Keys: `price`, `dhw_slots`, `space_slots`, `actioned`, `quiet_silent`, `quiet_off`, `outdoor`, `dhw_temp`, `house_temp`, `solar`, `heat_space`, `heat_dhw`. The two heat price series start hidden. |
 
 ### Entity discovery
 
diff --git a/docs/img/card/pages.json b/docs/img/card/pages.json
index 8a1ba3bc4a..e3ea4afbaf 100644
--- a/docs/img/card/pages.json
+++ b/docs/img/card/pages.json
@@ -9,12 +9,12 @@
     "plan-light.png": {
       "width": 1056,
       "height": 792,
-      "structure": "b63a120078610a64"
+      "structure": "beba38c443f3c49a"
     },
     "plan-why-light.png": {
       "width": 1056,
       "height": 792,
-      "structure": "20d409d2706e0094"
+      "structure": "3fdaa80599373e68"
     },
     "setup-light.png": {
       "width": 1056,
@@ -44,12 +44,12 @@
     "plan-dark.png": {
       "width": 1056,
       "height": 792,
-      "structure": "b63a120078610a64"
+      "structure": "beba38c443f3c49a"
     },
     "plan-why-dark.png": {
       "width": 1056,
       "height": 792,
-      "structure": "20d409d2706e0094"
+      "structure": "3fdaa80599373e68"
     },
     "setup-dark.png": {
       "width": 1056,
diff --git a/docs/img/card/plan-dark.png b/docs/img/card/plan-dark.png
index b9f472dede..951d81f2a0 100644
Binary files a/docs/img/card/plan-dark.png and b/docs/img/card/plan-dark.png differ
diff --git a/docs/img/card/plan-light.png b/docs/img/card/plan-light.png
index 9078b5ff4a..5c2e86294b 100644
Binary files a/docs/img/card/plan-light.png and b/docs/img/card/plan-light.png differ
diff --git a/docs/img/card/plan-why-dark.png b/docs/img/card/plan-why-dark.png
index df59e139e7..0cc1c22ffd 100644
Binary files a/docs/img/card/plan-why-dark.png and b/docs/img/card/plan-why-dark.png differ
diff --git a/docs/img/card/plan-why-light.png b/docs/img/card/plan-why-light.png
index 8f94634f3a..f205454e30 100644
Binary files a/docs/img/card/plan-why-light.png and b/docs/img/card/plan-why-light.png differ
diff --git a/tests/card.mjs b/tests/card.mjs
index d6fe840608..6239d5a97d 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -8712,9 +8712,10 @@ const slotHit = (card, key) => {
     zlegend);
   // Every other series keeps exactly one chip too, so the count above is not
   // passing because the legend lost entries wholesale. Eight since the
-  // history pan added the actioned-power series its own chip.
+  // history pan added the actioned-power series its own chip; ten since the
+  // heat price added one per channel (#4167), both carried by the fixture plan.
   check("the legend still carries one chip per series",
-    (zlegend.match(/<button[^>]*data-key=/g) || []).length === 8, zlegend);
+    (zlegend.match(/<button[^>]*data-key=/g) || []).length === 10, zlegend);
   check("the one chip still says what else rides on its line",
     /also drawn: Upper floor, Lower floor/.test(zlegend), zlegend);
 
@@ -11664,7 +11665,7 @@ const STOCK_THEMES = {
   check("the actioned series has a legend chip",
     /data-key="actioned"/.test(actionDump));
   check("the legend offers exactly one chip per series",
-    (actionDump.match(/class="chip/g) || []).length === 8);
+    (actionDump.match(/class="chip/g) || []).length === 10);
 
   // Laziness: only the chunks the visible window entered are fetched, one
   // call pair each (the lean numeric set; the attribute-carrying action).
@@ -15472,5 +15473,137 @@ check("without an indoor reading the corner now label is absent",
   }
 }
 
+// --- the heat price series (#4167, requested by rasenschachmatt) ------------
+// Price over the COP the plan priced each step's heat at, one series per
+// channel, published per forecast row as `heat_price`; hidden until asked for.
+{
+  const clearStore = () => { for (const k of Object.keys(store)) delete store[k]; };
+  const defs = vm.runInContext("SERIES_DEFS", ctx);
+  const hp = defs.filter((d) => d.key === "heat_space" || d.key === "heat_dhw");
+  check("heat price: two price-panel series read heat_price from the space and the hot-water rows, hidden by default (#4167)",
+    hp.length === 2 && hp.every((d) => d.axis === "price" && d.panel === "price" && d.field === "heat_price"
+      && d.hiddenByDefault === true && d.chipNeedsData === true)
+    && hp[0].sensor === "space" && hp[1].sensor === "dhw"
+    && defs.filter((d) => d.hiddenByDefault || d.chipNeedsData).length === 2,
+    JSON.stringify(hp));
+  check("heat price: the fixture plan carries a heat price on both channels",
+    plan.space_plan.forecast.some((r) => typeof r.heat_price === "number")
+    && plan.dhw_plan.forecast.some((r) => typeof r.heat_price === "number"));
+
+  // Rows as the base published them: no heat_price key at all.
+  const strip = (rows, keep) => rows.map((r) => {
+    const o = { ...r };
+    if (keep === undefined) delete o.heat_price; else o.heat_price = keep(o.heat_price);
+    return o;
+  });
+  const statesWith = (space, dhw) => {
+    const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
+    st[DEFAULT_SPACE] = { ...st[DEFAULT_SPACE], attributes: { ...st[DEFAULT_SPACE].attributes, forecast: space } };
+    st[DEFAULT_DHW] = { ...st[DEFAULT_DHW], attributes: { ...st[DEFAULT_DHW].attributes, forecast: dhw } };
+    return st;
+  };
+  const vis = (c) => Object.fromEntries((c._series || []).map((x) => [x.key, x.visible]));
+  const has = (c) => Object.fromEntries((c._series || []).map((x) => [x.key, x.hasData]));
+
+  clearStore();
+  const plainStates = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
+  const dflt = build(plainStates);
+  check("heat price: with no series config both series load hidden and every other series visible",
+    vis(dflt).heat_space === false && vis(dflt).heat_dhw === false && has(dflt).heat_space === true
+    && defs.filter((d) => !d.hiddenByDefault).every((d) => vis(dflt)[d.key] === true),
+    JSON.stringify(vis(dflt)));
+
+  // NULL CONTROL: hidden (the default), the card renders byte-identically to a
+  // plan whose rows carry no heat price at all -- the fork's payload.
+  clearStore();
+  const base = build(statesWith(strip(plan.space_plan.forecast), strip(plan.dhw_plan.forecast)));
+  clearStore();
+  const head = build(plainStates);
+  const baseDump = collect(base.shadowRoot).join("\n");
+  const headDump = collect(head.shadowRoot).join("\n");
+  check("heat price null control: hidden, the card renders byte-identically to rows without a heat price",
+    baseDump === headDump && !/data-key="heat_/.test(headDump), `${baseDump.length} vs ${headDump.length}`);
+  const baseLegend = expandedDump(base), headLegend = expandedDump(head);
+  const chipKeys = (d) => [...d.matchAll(/<button[^>]*class="(chip[^"]*)"[^>]*data-key="([^"]+)"/g)].map((m) => `${m[2]}:${m[1]}`);
+  check("heat price: the legend gains exactly the two off chips, every existing chip unchanged",
+    JSON.stringify(chipKeys(headLegend)) === JSON.stringify(chipKeys(baseLegend).concat(["heat_space:chip off", "heat_dhw:chip off"])),
+    `${chipKeys(baseLegend)} | ${chipKeys(headLegend)}`);
+  check("heat price: the chip names the unit per kWh of heat and what the figure leaves out",
+    /title="Heat price, heating \(SEK\/kWh heat\) – Electricity price ÷ planned COP at the start of the step, before part-load losses\."/.test(headLegend),
+    (headLegend.match(/title="Heat price[^"]*"/) || [""])[0]);
+
+  clearStore();
+  const on = build(plainStates, { series: { heat_space: true } });
+  const onSvg = collect(on.shadowRoot).join("\n");
+  const spacePaths = onSvg.match(/<path class="series" data-key="heat_space"[^>]*>/g) || [];
+  check("heat price: series.heat_space true draws the space line alone, a stroke with no area fill",
+    vis(on).heat_space === true && vis(on).heat_dhw === false && spacePaths.length > 0
+    && spacePaths.every((p) => /fill="none"/.test(p) && /stroke="var\(--hpo-series-heat_space/.test(p))
+    && !/data-key="heat_dhw"/.test(onSvg),
+    spacePaths.slice(0, 2).join(" "));
+  clearStore();
+  const both = build(plainStates, { series: { heat_space: true, heat_dhw: true } });
+  const dhwPaths = collect(both.shadowRoot).join("\n").match(/<path class="series" data-key="heat_dhw"[^>]*>/g) || [];
+  check("heat price: the hot-water line is dashed 2 2",
+    dhwPaths.length > 0 && dhwPaths.every((p) => /stroke-dasharray="2 2"/.test(p)), dhwPaths.slice(0, 1).join(""));
+  clearStore();
+  const off = build(plainStates, { series: { heat_space: false, price: false } });
+  check("heat price: series false keeps it hidden; an existing key's false still hides that key",
+    vis(off).heat_space === false && vis(off).price === false && vis(off).heat_dhw === false && vis(off).solar === true,
+    JSON.stringify(vis(off)));
+  clearStore();
+  const stored = build(plainStates, { series: { heat_space: true } });
+  stored.legend.onChipClick({ currentTarget: { getAttribute: (k) => (k === "data-key" ? "heat_space" : null) } });
+  const reloaded = build(plainStates, { series: { heat_space: true } });
+  check("heat price: a chip click is stored and wins over the config on reload",
+    vis(stored).heat_space === false && vis(reloaded).heat_space === false, JSON.stringify(vis(reloaded)));
+  clearStore();
+
+  // Chip absent where the install has no such price: no hot-water channel or
+  // a combi store (DHW rows all null), and cooling (every row null).
+  const noDhw = build(statesWith(plan.space_plan.forecast, strip(plan.dhw_plan.forecast, () => null)));
+  const noDhwLegend = expandedDump(noDhw);
+  check("heat price: no hot-water price drops the hot-water chip and keeps the space chip",
+    !/data-key="heat_dhw"/.test(noDhwLegend) && /data-key="heat_space"/.test(noDhwLegend)
+    && /data-key="dhw_temp"/.test(noDhwLegend));
+  clearStore();
+  const cooling = build(statesWith(strip(plan.space_plan.forecast, () => null), strip(plan.dhw_plan.forecast, () => null)),
+    { series: { heat_space: true, heat_dhw: true } });
+  const coolingDump = expandedDump(cooling) + collect(cooling.shadowRoot).join("\n");
+  check("heat price: with no heat price on any row (cooling) neither chip nor line is drawn, even when asked for",
+    !/data-key="heat_/.test(coolingDump) && has(cooling).heat_space === false, JSON.stringify(has(cooling)));
+  clearStore();
+
+  check("heat price: the unit is the price's currency per kWh of heat",
+    dflt.plan.seriesUnit(hp[0]) === "SEK/kWh heat" && dflt.plan.seriesUnit(defs.find((d) => d.key === "price")) === "SEK/kWh",
+    dflt.plan.seriesUnit(hp[0]));
+  const tables = vm.runInContext("STRINGS", ctx);
+  const hpKeys = ["series.heat_space", "series.heat_dhw", "series.heat_note", "series.heat_unit"];
+  check("heat price: every language the card carries names both series, the note and the unit",
+    Object.keys(tables).length >= 3 && Object.values(tables).every((t) => hpKeys.every((k) => typeof t[k] === "string" && t[k].length > 0)),
+    Object.keys(tables).join(","));
+
+  // The editor: both toggles start off; turning one on stores `true`, leaving
+  // them off stores nothing, and the base's "only false" rule holds for the rest.
+  const ed2 = new (ctx.customElements.get("heatpump-optimizer-card-editor"))();
+  ed2.hass = { states: {}, language: "en" };
+  ed2.setConfig(Card.getStubConfig());
+  const form2 = ed2.querySelector("ha-form");
+  let fired2 = null;
+  ed2.addEventListener("config-changed", (ev) => { fired2 = ev.detail.config; });
+  const startOff = form2.data.series.heat_space === false && form2.data.series.heat_dhw === false && form2.data.series.price === true;
+  form2.dispatchEvent(new ctx.CustomEvent("value-changed", { detail: { value: {
+    ...form2.data, series: { ...form2.data.series, heat_space: true, solar: false } } } }));
+  const onSaved = fired2 && fired2.series;
+  ed2.setConfig(fired2);
+  const roundTrip = form2.data && ed2.querySelector("ha-form").data.series.heat_space === true;
+  form2.dispatchEvent(new ctx.CustomEvent("value-changed", { detail: { value: {
+    ...ed2.querySelector("ha-form").data, series: { ...ed2.querySelector("ha-form").data.series, heat_space: false, solar: true } } } }));
+  check("heat price editor: toggles start off, on stores true and survives a round trip, off stores nothing",
+    startOff && onSaved && onSaved.heat_space === true && onSaved.solar === false && !("heat_dhw" in onSaved)
+    && !("price" in onSaved) && roundTrip && fired2 && fired2.series === undefined,
+    JSON.stringify({ onSaved, after: fired2 && fired2.series }));
+}
+
 console.log(fails ? `\n${fails} CARD CHECK(S) FAILED` : "\nALL CARD CHECKS PASSED");
 process.exit(fails?1:0);
diff --git a/tests/case_select.py b/tests/case_select.py
index cb4f4a6027..c7a01118e1 100644
--- a/tests/case_select.py
+++ b/tests/case_select.py
@@ -66,7 +66,7 @@ VERSION = 1
 SCRIPTS = ("tests/features.py", "tests/entities.py", "tests/features_plan.py",
            "tests/features_surface.py", "tests/features_inputs.py",
            "tests/features_model.py",
-           "tests/features_actuation.py")
+           "tests/features_actuation.py", "tests/features_cycle.py")
 _TOOL_ID = 4  # a sys.monitoring tool slot no debugger, profiler or coverage tool claims
 
 # In-place methods that change their receiver (design 25fa1f76, section 3).
diff --git a/tests/ci_budgets.json b/tests/ci_budgets.json
index 5bc868b91c..0302de0bc0 100644
--- a/tests/ci_budgets.json
+++ b/tests/ci_budgets.json
@@ -25,8 +25,8 @@
  "archscore.untyped_payload_keys": 0,
  "archscore.unused_boundary_imports": 0,
  "critical_path_minutes": 23.574,
- "reason": "script_runs_per_push 66 -> 68 and script_runs_full_case_pr 78 -> 80 (R11-SEAM-combi-split, merge of origin/main 37086c73d8 under the owner's scope-all mandate 6893738184): main recorded 64 -> 66 and 76 -> 78 for tests/features_model.py (R11-OUTSIDE-COP-SOURCE); the branch recorded the same +2 for tests/features_inputs.py, the inputs seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 (R11-OUTSIDE-COP-SOURCE, #4002 by Markus8510, merge of origin/main 7c9ffb609d after R11-OWNER-COOLING-AUTORETURN): main recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py; the branch adds tests/features_model.py, the model seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 62 -> 64 and script_runs_full_case_pr 74 -> 76 (R11-OWNER-COOLING-AUTORETURN, merged over origin/main 6aee1e5b92, which recorded 60 -> 62 and 72 -> 74 for tests/boost_duration.py): tests/features_actuation.py, the actuation seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names actuation for the cooling-return span, which the freeze refuses in features.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
+ "reason": "script_runs_per_push 68 -> 70 and script_runs_full_case_pr 80 -> 82 (R11-REINTAKE-test-barriers, D1-s1-02, under the owner's scope-all mandate 6893738184): tests/features_cycle.py, the cycle seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names cycle for the harness on_unload-order span, which the freeze refuses in features.py by its line cap), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; no other row re-recorded. Previous reason: script_runs_per_push 66 -> 68 and script_runs_full_case_pr 78 -> 80 (R11-SEAM-combi-split, merge of origin/main 37086c73d8 under the owner's scope-all mandate 6893738184): main recorded 64 -> 66 and 76 -> 78 for tests/features_model.py (R11-OUTSIDE-COP-SOURCE); the branch recorded the same +2 for tests/features_inputs.py, the inputs seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 (R11-OUTSIDE-COP-SOURCE, #4002 by Markus8510, merge of origin/main 7c9ffb609d after R11-OWNER-COOLING-AUTORETURN): main recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py; the branch adds tests/features_model.py, the model seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 62 -> 64 and script_runs_full_case_pr 74 -> 76 (R11-OWNER-COOLING-AUTORETURN, merged over origin/main 6aee1e5b92, which recorded 60 -> 62 and 72 -> 74 for tests/boost_duration.py): tests/features_actuation.py, the actuation seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names actuation for the cooling-return span, which the freeze refuses in features.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
  "recorded_at": "42d4b33cf33334bf79fdf5f6e1486221d948430e",
- "script_runs_full_case_pr": 80,
- "script_runs_per_push": 68
+ "script_runs_full_case_pr": 82,
+ "script_runs_per_push": 70
 }
diff --git a/tests/closure.py b/tests/closure.py
index 5c0efc5bfa..e1e29af702 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -292,7 +292,8 @@ INERT = (
     # `drain_pool`, in the nightly `mutation-ledger` lane, reads it, and
     # `mutation-ledger-push` rewrites it on main. No gate script reads it; the
     # functions that read and write it are pinned in tests/entities.py on
-    # temporary files. An unreadable record draws as no record.
+    # temporary files. An unreadable record draws as no record. INERT_EXCEPT
+    # overrides this entry: tests/entities.py grades the record's routing.
     "tests/mutation_survivors.json",
     # The private-advisory pointer (#801). GitHub renders it; no gate script
     # reads it. Same class as LICENSE / DISCLAIMER.md: an unclassified root
@@ -1138,6 +1139,16 @@ INERT_EXCEPT = (
     # and runs its `tree_refusals` over tests/features.py, so an edit to the
     # seam rule or the refusals selects it.
     "dev/audit/harnesses/features_freeze.py",
+    # R11-MUTATION-SURVIVOR-ROUTING: tests/entities.py now reads the committed
+    # survivor register and, through the routing grade, these two tools/audit/
+    # scripts. Closures job 145952155874 was INERT READS UNDER-APPROXIMATED on
+    # all three, and
+    # closures-autofix ended skip-merge-failed. Same route as
+    # orchestrator_tick.py: the prefixes stay INERT, the files join the
+    # recorded closure, so an edit to any of them selects tests/entities.py.
+    "tests/mutation_survivors.json",
+    "tools/audit/check_scopes.py",
+    "tools/audit/enumerate.py",
 )
 
 
diff --git a/tests/closures.json b/tests/closures.json
index 48c64444ea..f10c26a52f 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -7,6 +7,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/seam_map.json",
    "tests/structure.py",
@@ -234,6 +235,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/icon.png",
    "custom_components/heatpump_optimizer/icons.json",
    "custom_components/heatpump_optimizer/inputs.py",
@@ -308,6 +310,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/structure.py",
    "tools/audit/archscore/__init__.py",
@@ -351,6 +354,7 @@
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
@@ -373,6 +377,7 @@
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/config_validation.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
@@ -439,6 +444,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -578,6 +584,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -707,6 +714,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -844,6 +852,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -987,6 +996,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -1134,6 +1144,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/icons.json",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
@@ -1291,6 +1302,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -1420,6 +1432,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -1572,6 +1585,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/icon.png",
    "custom_components/heatpump_optimizer/icons.json",
    "custom_components/heatpump_optimizer/inputs.py",
@@ -1735,6 +1749,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/icons.json",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
@@ -1883,6 +1898,7 @@
    "tests/env_drift.py",
    "tests/features.py",
    "tests/features_actuation.py",
+   "tests/features_cycle.py",
    "tests/features_inputs.py",
    "tests/features_model.py",
    "tests/features_plan.py",
@@ -2016,6 +2032,7 @@
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
@@ -2166,6 +2183,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/icon.png",
    "custom_components/heatpump_optimizer/icons.json",
    "custom_components/heatpump_optimizer/inputs.py",
@@ -2340,6 +2358,7 @@
    "tests/env_drift.py",
    "tests/features.py",
    "tests/features_actuation.py",
+   "tests/features_cycle.py",
    "tests/features_frozen_budgets.json",
    "tests/features_inputs.py",
    "tests/features_model.py",
@@ -2403,6 +2422,7 @@
    "tests/manual_plan.py",
    "tests/mutation_budgets.json",
    "tests/mutation_ledger/",
+   "tests/mutation_survivors.json",
    "tests/mutation_table.py",
    "tests/nightly_ha.py",
    "tests/nightly_status.py",
@@ -2586,6 +2606,7 @@
    "tools/audit/archscore/score.py",
    "tools/audit/archscore/vector.py",
    "tools/audit/carry_audit.py",
+   "tools/audit/check_scopes.py",
    "tools/audit/enumerate.py",
    "tools/audit/judge_batch.py",
    "tools/audit/machinery_ratchet.py",
@@ -2751,6 +2772,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/icon.png",
    "custom_components/heatpump_optimizer/icons.json",
    "custom_components/heatpump_optimizer/inputs.py",
@@ -2974,6 +2996,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -3152,6 +3175,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -3242,6 +3266,129 @@
    "tests/plants.py",
    "tests/profiles.py"
   ],
+  "tests/features_cycle.py": [
+   "custom_components/heatpump_optimizer/__init__.py",
+   "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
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
+   "custom_components/heatpump_optimizer/cop_law.py",
+   "custom_components/heatpump_optimizer/currency.py",
+   "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_charges.py",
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
+   "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
+   "custom_components/heatpump_optimizer/flow_anchor.py",
+   "custom_components/heatpump_optimizer/flow_lift.py",
+   "custom_components/heatpump_optimizer/flow_limit.py",
+   "custom_components/heatpump_optimizer/flow_meter.py",
+   "custom_components/heatpump_optimizer/freq_control.py",
+   "custom_components/heatpump_optimizer/frost_hold.py",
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
+   "custom_components/heatpump_optimizer/valve_store.py",
+   "custom_components/heatpump_optimizer/wear.py",
+   "custom_components/heatpump_optimizer/whatif.py",
+   "custom_components/heatpump_optimizer/wood_fuel.py",
+   "tests/features_cycle.py",
+   "tests/golden.py",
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
+   "tests/hastub/homeassistant/helpers/dispatcher.py",
+   "tests/hastub/homeassistant/helpers/entity.py",
+   "tests/hastub/homeassistant/helpers/entity_registry.py",
+   "tests/hastub/homeassistant/helpers/event.py",
+   "tests/hastub/homeassistant/helpers/issue_registry.py",
+   "tests/hastub/homeassistant/helpers/storage.py",
+   "tests/hastub/homeassistant/helpers/update_coordinator.py",
+   "tests/hastub/homeassistant/loader.py",
+   "tests/hastub/homeassistant/util/__init__.py",
+   "tests/hastub/homeassistant/util/dt.py",
+   "tests/plants.py",
+   "tests/profiles.py"
+  ],
   "tests/features_inputs.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
@@ -3290,6 +3437,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -3425,6 +3573,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -3566,6 +3715,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -3624,6 +3774,7 @@
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
+   "dev/audit/config/supported_installs.json",
    "tests/features_plan.py",
    "tests/golden.py",
    "tests/harness.py",
@@ -3715,6 +3866,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -3789,6 +3941,7 @@
    "tests/hastub/homeassistant/components/mqtt.py",
    "tests/hastub/homeassistant/components/recorder/__init__.py",
    "tests/hastub/homeassistant/components/recorder/history.py",
+   "tests/hastub/homeassistant/components/repairs.py",
    "tests/hastub/homeassistant/components/sensor.py",
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
@@ -3875,6 +4028,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -4044,6 +4198,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/icon.png",
    "custom_components/heatpump_optimizer/icons.json",
    "custom_components/heatpump_optimizer/inputs.py",
@@ -4258,6 +4413,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -4457,6 +4613,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/icons.json",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
@@ -4545,6 +4702,7 @@
    "dev/audit/rounds/round10/D14/sweep_n_no_expiry.py",
    "dev/audit/rounds/round10/D6/flow_claims.py",
    "dev/audit/rounds/round10/D8/verify_indep_active_now.py",
+   "dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py",
    "dev/audit/rounds/round3/D0/arms_decomposition.py",
    "dev/audit/rounds/round3/D0/budget_slack.py",
    "dev/audit/rounds/round3/D0/coopt_gate.py",
@@ -4879,6 +5037,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -5011,6 +5170,7 @@
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
@@ -5032,6 +5192,7 @@
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/config_validation.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
@@ -5090,6 +5251,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -5219,6 +5381,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -5317,6 +5480,7 @@
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
@@ -5341,6 +5505,7 @@
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/config_validation.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
@@ -5410,6 +5575,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -5531,6 +5697,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -5616,6 +5783,7 @@
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
@@ -5695,6 +5863,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -5873,6 +6042,7 @@
    "tools/audit/seat/topic_grammar.py",
    "tools/audit/seat/unread.py",
    "tools/audit/seat/verdict_audit.py",
+   "tools/audit/seat/verify_eight.py",
    "tools/policy/budget_raise_gate.py",
    "tools/policy/figure_lint.mjs",
    "tools/policy/fixtures/policy-rot/prepr/raise/bare-payments.md",
@@ -6222,6 +6392,7 @@
    "dev/audit/harnesses/r11_fast_shards_mutants.py",
    "dev/audit/harnesses/r11_fast_shards_random.sh",
    "dev/audit/harnesses/r11_fast_shards_readers.py",
+   "dev/audit/harnesses/r11_flow_meter_house_nsub.py",
    "dev/audit/harnesses/r11_fold_refusal_domain.sh",
    "dev/audit/harnesses/r11_friction_items_census.py",
    "dev/audit/harnesses/r11_full_draw_lift.py",
@@ -6245,6 +6416,7 @@
    "dev/audit/harnesses/r11_owner_fault_hold_mutants.py",
    "dev/audit/harnesses/r11_owner_fault_latch.py",
    "dev/audit/harnesses/r11_owner_fault_text.py",
+   "dev/audit/harnesses/r11_owner_flow_meter_house.py",
    "dev/audit/harnesses/r11_owner_step_kick.py",
    "dev/audit/harnesses/r11_owner_wood_cost_saving.py",
    "dev/audit/harnesses/r11_plan_page_inventory.py",
@@ -6256,6 +6428,7 @@
    "dev/audit/harnesses/r11_shared_files_p2_mutants.sh",
    "dev/audit/harnesses/r11_slot_floor_null.mjs",
    "dev/audit/harnesses/r11_solve_cost_sweep.py",
+   "dev/audit/harnesses/r11_sysid_measured_heat.py",
    "dev/audit/harnesses/r11_toolchain_mutants.py",
    "dev/audit/harnesses/r11_two_zone_slab.py",
    "dev/audit/harnesses/r11_wallclock_dst.py",
@@ -7596,7 +7769,7 @@
   },
   "tests/backtest.py": {
    "rc": 0,
-   "seconds": 88.5
+   "seconds": 201.1
   },
   "tests/block_duty.py": {
    "rc": 0,
@@ -7608,7 +7781,7 @@
   },
   "tests/boost_duration.py": {
    "rc": 0,
-   "seconds": 1.4
+   "seconds": 2.0
   },
   "tests/card.mjs": {
    "rc": 0,
@@ -7628,7 +7801,7 @@
   },
   "tests/debug_collect.py": {
    "rc": 0,
-   "seconds": 1.5
+   "seconds": 3.2
   },
   "tests/deployment_shape.py": {
    "rc": 0,
@@ -7636,7 +7809,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 212.3
+   "seconds": 228.1
   },
   "tests/dst_checks.py": {
    "rc": 0,
@@ -7656,11 +7829,15 @@
   },
   "tests/features.py": {
    "rc": 0,
-   "seconds": 2235.0
+   "seconds": 923.3
   },
   "tests/features_actuation.py": {
    "rc": 0,
-   "seconds": 5.6
+   "seconds": 6.4
+  },
+  "tests/features_cycle.py": {
+   "rc": 0,
+   "seconds": 1.5
   },
   "tests/features_inputs.py": {
    "rc": 0,
@@ -7668,7 +7845,7 @@
   },
   "tests/features_model.py": {
    "rc": 0,
-   "seconds": 6.1
+   "seconds": 2.3
   },
   "tests/features_plan.py": {
    "rc": 0,
@@ -7692,7 +7869,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 24.0
+   "seconds": 29.9
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7700,15 +7877,15 @@
   },
   "tests/harness_headers.py": {
    "rc": 0,
-   "seconds": 221.2
+   "seconds": 444.8
   },
   "tests/layout.py": {
    "rc": 0,
-   "seconds": 8.9
+   "seconds": 22.7
   },
   "tests/manual_plan.py": {
    "rc": 0,
-   "seconds": 15.5
+   "seconds": 6.5
   },
   "tests/md_tables.mjs": {
    "rc": 0,
@@ -7720,11 +7897,11 @@
   },
   "tests/optimality.py": {
    "rc": 0,
-   "seconds": 387.4
+   "seconds": 136.2
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 2.1
+   "seconds": 2.3
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7732,19 +7909,19 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 1540.0
+   "seconds": 1843.7
   },
   "tests/structure.py": {
    "rc": 0,
-   "seconds": 66.5
+   "seconds": 22.7
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 0.7
+   "seconds": 30.1
   },
   "tests/validate.py": {
    "rc": 0,
-   "seconds": 70.0
+   "seconds": 22.2
   },
   "tests/wood_advisor.py": {
    "rc": 0,
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index a435d5f26d..4798c5d7b2 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -3161,6 +3161,7 @@ async def entity_clear_survives_the_flow_manager():
     )
 
     not_presented: dict[str, list[str]] = {}
+    _HOUSE_PROBES = (const.CONF_HOUSE_SUPPLY_TEMP_ENTITY, const.CONF_HOUSE_RETURN_TEMP_ENTITY)
     for step in pages:
         keys = [row.key for row in rows if row.step == step]
         seed = {row.key: _stored_seed(row, row.key) for row in rows if row.step == step}
@@ -3192,6 +3193,39 @@ async def entity_clear_survives_the_flow_manager():
                 f"{entry.options.get(key)!r}",
             )
 
+            if key in _HOUSE_PROBES:
+                # R11-OWNER-FLOW-METER-HEAT-P2: a house probe cleared while the
+                # seed keeps the house flow sensor is the save rule's refusal
+                # (flow_meter.house_meter_refusal), so the stored probe stays;
+                # clearing the flow sensor with it saves the clear.
+                flow, entry, _ = fresh_options(pre_options=seed)
+                shown = await getattr(flow, f"async_step_{step}")(None)
+                schema = shown["data_schema"]
+                refused = await getattr(flow, f"async_step_{step}")(schema(_nested_drop(_untouched_post(schema), key)))
+                check(
+                    f"opt_{step}",
+                    "error",
+                    f"clearing {key} while the house flow sensor stays set is refused and keeps it",
+                    (refused.get("errors") or {}).get("base") == "house_flow_meter_needs_probes"
+                    and entry.options.get(key) == seed[key],
+                    f"errors={refused.get('errors')} stored {entry.options.get(key)!r}",
+                )
+                both = _nested_drop(_nested_drop(_untouched_post(schema), key), const.CONF_HOUSE_FLOW_METER_ENTITY)
+                await recover(flow, step, {**both, **SAVE_CLOSE})
+                flow, entry, _ = fresh_options(pre_options=seed)
+                shown = await getattr(flow, f"async_step_{step}")(None)
+                schema = shown["data_schema"]
+                await getattr(flow, f"async_step_{step}")(schema(
+                    _nested_drop(_nested_drop(_untouched_post(schema), key), const.CONF_HOUSE_FLOW_METER_ENTITY)))
+                check(
+                    f"opt_{step}",
+                    "happy",
+                    f"clearing {key} with the house flow sensor clears both",
+                    entry.options.get(key) is None and entry.options.get(const.CONF_HOUSE_FLOW_METER_ENTITY) is None,
+                    f"stored {entry.options.get(key)!r} flow {entry.options.get(const.CONF_HOUSE_FLOW_METER_ENTITY)!r}",
+                )
+                continue
+
             # The browser's post for the same form with THIS picker cleared,
             # then the manager's own validation of it.
             flow, entry, _ = fresh_options(pre_options=seed)
@@ -4336,6 +4370,23 @@ async def residual_statement_branches():
         f"errors={refused.get('errors')} refused={refused_options!r} saved={str(saved)[:200]}",
     )
     await recover(refused_flow, "entities_metering", dict(SAVE_CLOSE))
+    # R11-OWNER-FLOW-METER-HEAT-P2 (f): behind a valve the house probes pre-fill
+    # from the valve outlet and the floor return; the browser posts the pre-fill
+    # back untouched, and without a house flow sensor neither is stored.
+    _hs, _hr = const.CONF_HOUSE_SUPPLY_TEMP_ENTITY, const.CONF_HOUSE_RETURN_TEMP_ENTITY
+    flow, entry, _ = fresh_options({const.CONF_MIXING_VALVE_MODE: "manual",
+                                    const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vout",
+                                    const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.fret"})
+    shown = await flow.async_step_entities_metering(None)
+    pre = (suggested_value(shown, _hs), suggested_value(shown, _hr))
+    await flow.async_step_entities_metering(shown["data_schema"](_untouched_post(shown["data_schema"])))
+    check(
+        "opt_entities_metering",
+        "happy",
+        "the house probes pre-fill from the valve outlet and floor return; an untouched save stores neither",
+        pre == ("sensor.vout", "sensor.fret") and _hs not in entry.options and _hr not in entry.options,
+        f"pre={pre} stored={entry.options.get(_hs)!r}/{entry.options.get(_hr)!r}",
+    )
     flow, entry, _ = fresh_options()
     await flow.async_step_entities_metering(None)
     result = await submit(
@@ -6004,6 +6055,19 @@ _NOOP_CONTEXT = {
         const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hp_supply",
         const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_return",
     },
+    # The house circuit's meter is read only with all three of its keys.
+    const.CONF_HOUSE_FLOW_METER_ENTITY: {
+        const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.house_supply",
+        const.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.house_return",
+    },
+    const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: {
+        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.house_flow",
+        const.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.house_return",
+    },
+    const.CONF_HOUSE_RETURN_TEMP_ENTITY: {
+        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.house_flow",
+        const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.house_supply",
+    },
     const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: {
         const.CONF_MIXING_VALVE_MODE: "smart_write",
         const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve",
diff --git a/tests/entities.py b/tests/entities.py
index 2c93e75338..0f0511bdf6 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -37631,6 +37631,101 @@ _MUTN_JOB = _workflow_job(_NIGHTLY_YML, "mutation-nightly")
 # request's suite, and a grader after that in the same job is not the base's.
 _COV_JOB = _workflow_job(_TESTS_YML, "coverage-ratchet")
 
+# A worker tree's cached bytecode (R11-MUTATION-TABLE-BASELINE): a same-width
+# mutant written within the second its tree last ran keeps the source's size
+# and whole-second mtime, so CPython validates the stale `.pyc`. The check
+# drives a synthetic tree with every write pinned to one mtime, as on a fast
+# host. It takes both orders the drive takes. An eager baseline then a mutant:
+# a stale original reads the mutant as survived. A lazy baseline after a
+# mutant's restore: a stale mutant reads the baseline red, CI's shard 1. The
+# control writes the same sequences with a bare `write_text` and must read
+# stale, or the check would pass on a host that never caches.
+_PYC_DRIVER = ("import sys\nsys.path.insert(0, '.')\nimport fx\n"
+               "sys.exit(0 if fx.X == 1 else 1)\n")
+
+
+def _pyc_sequence(swap, eager: bool) -> tuple[int, ...]:
+    """Exit codes of (baseline,) mutant, restored baseline on one tree."""
+    def _same_second(_f: Path) -> None:
+        os.utime(_f, (1_700_000_000, 1_700_000_000))
+
+    with tempfile.TemporaryDirectory() as _d:
+        _t = Path(_d)
+        _fx = _t / "fx.py"
+        (_t / "driver.py").write_text(_PYC_DRIVER)
+        _fx.write_text("X = 1\n")
+        _same_second(_fx)
+        _rcs = [_mut.run_script("driver.py", _t, 60).rc] if eager else []
+        with swap(_fx, "X = 2\n"):
+            _same_second(_fx)
+            _rcs.append(_mut.run_script("driver.py", _t, 60).rc)
+        _same_second(_fx)
+        _rcs.append(_mut.run_script("driver.py", _t, 60).rc)
+        return tuple(_rcs)
+
+
+@_contextlib.contextmanager
+def _pyc_bare_swap(path: Path, text: str):
+    original = path.read_text()
+    path.write_text(text)
+    try:
+        yield path
+    finally:
+        path.write_text(original)
+
+
+def _pyc_null_swap(path: Path, text: str):
+    return _mut.null_edit(path.parent, {"file": path.name, "line": 1,
+                                        "new": text.rstrip("\n")})
+
+
+_PYC_GOT = {_o: _pyc_sequence(_mut.source_swapped, _o == "eager")
+            for _o in ("eager", "lazy")}
+_PYC_GOT["null"] = _pyc_sequence(_pyc_null_swap, False)
+# The drive is a closure inside main(), unreachable without a tree and a
+# driver, so its wiring is read from the source. It is the `drive` calling
+# run_script; the pin selftest's fake shares the name. Its mutant write is a
+# `source_swapped` context. Its one other write restores a hidden ledger row
+# (`p`), never a source. verify_eight.py's `worker` mutates early_cutoff.py in
+# reused worktrees that tests/features.py imports from, so it swaps through
+# the same context and writes nothing bare.
+def _pyc_wiring(_f: ast.AST) -> tuple[bool, list[str]]:
+    return (any(isinstance(_c, ast.Call) and "source_swapped" in (
+                    getattr(_c.func, "id", ""), getattr(_c.func, "attr", ""))
+                for _w in ast.walk(_f) if isinstance(_w, ast.With)
+                for _i in _w.items for _c in [_i.context_expr]),
+            sorted(ast.unparse(_c.func) for _c in ast.walk(_f)
+                   if isinstance(_c, ast.Call)
+                   and isinstance(_c.func, ast.Attribute)
+                   and _c.func.attr in ("write_text", "write_bytes")))
+
+
+def _pyc_fns(_src: Path, _name: str, _calls: str) -> list[ast.FunctionDef]:
+    return [_n for _n in ast.walk(ast.parse(_src.read_text()))
+            if isinstance(_n, ast.FunctionDef) and _n.name == _name
+            and any(_calls in (getattr(_c, "id", ""), getattr(_c, "attr", ""))
+                    for _c in ast.walk(_n))]
+
+
+_PYC_WIRING = [_pyc_wiring(_f) for _f in
+               _pyc_fns(Path(_mut.__file__), "drive", "run_script")]
+_PYC_SEAT = [_pyc_wiring(_f) for _f in _pyc_fns(
+    Path("tools/audit/seat/verify_eight.py"), "worker", "run")]
+_PYC_CONTROL = {_o: _pyc_sequence(_pyc_bare_swap, _o == "eager")
+                for _o in ("eager", "lazy")}
+R.check(
+    "a mutant swapped into a worker tree within one mtime second runs as the "
+    "mutant, and the baseline after its restore runs green, in both orders and "
+    "through null_edit, the drive and verify_eight.py's worker swapping "
+    "through it; a bare write of the same sequences reads the cached bytecode",
+    _PYC_GOT == {"eager": (0, 1, 0), "lazy": (1, 0), "null": (1, 0)}
+    and _PYC_CONTROL == {"eager": (0, 0, 0), "lazy": (1, 1)}
+    and _PYC_WIRING == [(True, ["p.write_text"])]
+    and _PYC_SEAT == [(True, [])],
+    f"swapped={_PYC_GOT} bare={_PYC_CONTROL} drive={_PYC_WIRING} "
+    f"seat={_PYC_SEAT}",
+)
+
 # The reach skip (#1930 fold (e)): a mutant x driver pair is not driven when
 # the driver's traced baseline never executed the mutated line. One wrong
 # skip loses a real killer, so what is pinned is every way a row is REFUSED,
@@ -40429,10 +40524,11 @@ try:
                                         "edited": {"old": "o-was", "run": "0", "head": "h0"}}))
         (_sv_td / "m" / "survived.json").write_text(json.dumps({"a": "o-a", "b": "o-b-was"}))
         _sv_unp = [{"anchor": a, "old": f"o-{a}"} for a in ("a", "b", "kept", "edited")]
-        _sv_first = _mut.record_survivors(str(_sv_td / "m"), "77", _sv_unp, _sv_file)
+        _sv_first = _mut.record_survivors(str(_sv_td / "m"), "77", "2026-12-01", _sv_unp, _sv_file)
         _sv_text = _sv_file.read_text()
-        _sv_second = _mut.record_survivors(str(_sv_td / "m"), "78", _sv_unp, _sv_file)
-        _sv_none = _mut.record_survivors(str(_sv_td / "nothing"), "79", _sv_unp, _sv_td / "absent.json")
+        _sv_second = _mut.record_survivors(str(_sv_td / "m"), "78", "2026-12-02", _sv_unp, _sv_file)
+        _sv_none = _mut.record_survivors(str(_sv_td / "nothing"), "79", "2026-12-03", _sv_unp,
+                                         _sv_td / "absent.json")
     _SVW_GOT = [_sv_drained, _sv_merged, _sv_first, json.loads(_sv_text),
                 _sv_text == _mut.survivors_text(json.loads(_sv_text)), _sv_second, _sv_none,
                 _mut.load_survivors(_sv_td / "absent.json")]
@@ -40441,7 +40537,7 @@ except Exception as _svw_exc:  # noqa: BLE001 -- one red check, never a partial
 R.check(
     "a night's survivors are recorded by anchor and line text, and leave once pinned or edited",
     _SVW_GOT == [{"live": "o-live"}, {"a": "o-a", "b": "o-b"}, True,
-                 {"a": {"head": "h1", "old": "o-a", "run": "77"},
+                 {"a": {"head": "h1", "old": "o-a", "run": "77", "since": "2026-12-01"},
                   "kept": {"head": "h0", "old": "o-kept", "run": "0"}},
                  True, False, False, {}],
     "(drained, shard union, changed, record, canonical, re-apply, no measurement, "
@@ -40489,12 +40585,238 @@ _sv_main_src = _inspect.getsource(_mut.main)
 R.check(
     "the nightly drain reads the survivor record and the ledger push writes it",
     _sv_main_src.count("survived=survived") == 2 and "load_survivors()" in _sv_main_src
-    and "m.record_survivors(pins, os.environ[\"GITHUB_RUN_ID\"]" in _ml_push
+    and "m.record_survivors(pins, os.environ[\"GITHUB_RUN_ID\"], os.environ[\"RUN_DAY\"]," in _ml_push
+    and 'export RUN_DAY="$(date -u +%F)"' in _ml_push
     and "git add tests/mutation_ledger/killed_by/ tests/mutation_survivors.json" in _ml_push
     and _ml_push.find("m.record_survivors(") < _ml_push.find("m.drain_write_set_problems(st)"),
     "main passes the record; the push step records with its run id before the write-set check",
 )
 
+# Survivor routing (R11-MUTATION-SURVIVOR-ROUTING; owner ruling 2026-12-05: the
+# target is every site classified, an accepted gap carrying an owner and a
+# date). A register row and a gap row are owned -- a roster group's bare ID,
+# issue:<N> or debt:D3-s<k> for the D3 seat covering the module -- a gap row
+# is dated by `due`, and a register row by `since`. Offline (every lane): an
+# unowned or undated gap, a malformed owner or date, a routing key on an
+# equivalent row. On a date (Nightly, --routing): a register row unowned past
+# ROUTING_AGE_DAYS, a gap past due. Against the live roster: a group owner no
+# live group holds, and an empty live list. Null control: the routed tree's
+# own ledger and record pass offline, and `main()` refuses with them.
+_RT_CLIMATE = "custom_components/heatpump_optimizer/climate.py:C.f CMP_BOUND 0123abcd"
+_RT_ARB = "custom_components/heatpump_optimizer/pump_arbiter.py:hold CMP_BOUND 7549b59b"
+_rt_gap = lambda **kw: {"verdict": "gap", "old": "x", "reason": "r", **kw}  # noqa: E731
+_rt_day = lambda s: datetime.strptime(s, "%Y-%m-%d").date()  # noqa: E731
+_RT_T = _rt_day("2026-12-10")
+_rt_named = lambda probs, key: any(p.startswith(key + ":") for p in probs)  # noqa: E731
+try:
+    _rt_ok = {_RT_CLIMATE: _rt_gap(owner="debt:D3-s2", due="2026-12-10")}
+    _RT_GOT = [
+        # (i) a gap row with no owner is refused by its anchor, on the PR lane too
+        _mut.routing_problems({_RT_CLIMATE: _rt_gap(due="2026-12-11")}, {}),
+        _mut.routing_problems(_rt_ok, {}),
+        # (ii) an unowned register row: 4 days old refused, 0 and 3 not, none offline
+        [len(_mut.routing_problems({}, {_RT_ARB: {"old": "x", "since": d}}, _RT_T))
+         for d in ("2026-12-06", "2026-12-07", "2026-12-10")],
+        _mut.routing_problems({}, {_RT_ARB: {"old": "x", "since": "2026-11-01"}}),
+        _rt_named(_mut.routing_problems({}, {_RT_ARB: {"old": "x"}}, _RT_T), _RT_ARB),
+        _rt_named(_mut.routing_problems({}, {_RT_ARB: {"old": "x", "since": "2026-12-11"}}, _RT_T),
+                  _RT_ARB),
+        # (iii) a debt seat must cover the module: climate.py is s2's, not s1's
+        _rt_named(_mut.routing_problems({_RT_CLIMATE: _rt_gap(owner="debt:D3-s1", due="2026-12-11")}, {}),
+                  _RT_CLIMATE),
+        [_mut.debt_seat_covers(k, "custom_components/heatpump_optimizer/climate.py") for k in ("s1", "s2", "s3")],
+        [_mut.debt_seat_covers(k, "custom_components/heatpump_optimizer/pump_arbiter.py") for k in ("s1", "s2", "s3")],
+        # (v) the offline grammar takes a lower-case group ID; liveness refuses an absent one
+        [_mut.owner_problem(o, "custom_components/heatpump_optimizer/climate.py") is None
+         for o in ("R11-MUTPIN-binary-sensor", "issue:42", "issue:0", "group:R11-X", "debt:D3-s9", "r11-x")],
+        # a valid prefix with trailing text is refused for each form: all three are anchored
+        [_mut.owner_problem(o, "custom_components/heatpump_optimizer/climate.py") is None
+         for o in ("R11-X junk", "issue:42abc", "debt:D3-s2x")],
+        # a non-string owner is named as one, never a TypeError from the grammar
+        _mut.owner_problem(5, "custom_components/heatpump_optimizer/climate.py"),
+        _rt_named(_mut.routing_problems({}, {_RT_ARB: {"old": "x", "owner": "R11-MUTPIN-pump-arbiter"}},
+                                        _RT_T, {"R11-OTHER": []}), _RT_ARB),
+        _mut.routing_problems({}, {_RT_ARB: {"old": "x", "owner": "R11-MUTPIN-pump-arbiter"}},
+                              _RT_T, {"R11-MUTPIN-pump-arbiter": []}),
+        len(_mut.routing_problems({}, {}, _RT_T, {})),
+        [_rt_named(_mut.routing_problems({_RT_CLIMATE: _rt_gap(owner="R11-MUTPIN-climate", due="2026-12-11")},
+                                         {}, _RT_T, live), _RT_CLIMATE)
+         for live in ({"R11-OTHER": []}, {"R11-MUTPIN-climate": []})],
+        # (vi) due: missing and malformed refused offline; one day past refused on a date only
+        [_rt_named(_mut.routing_problems({_RT_CLIMATE: _rt_gap(owner="debt:D3-s2", **kw)}, {}), _RT_CLIMATE)
+         for kw in ({}, {"due": "2026-13-01"}, {"due": "2026-12-9"}, {"due": "20261209"}, {"due": "2026-W50-1"}, {"due": "2026"})],
+        [_rt_named(_mut.routing_problems({_RT_CLIMATE: _rt_gap(owner="debt:D3-s2", due=d)}, {}, _RT_T),
+                   _RT_CLIMATE) for d in ("2026-12-09", "2026-12-10")],
+        # item 2: no routing key on an equivalent row; a register owner or since must parse
+        _rt_named(_mut.routing_problems({_RT_CLIMATE: {"verdict": "equivalent", "old": "x", "reason": "r",
+                                                       "owner": "debt:D3-s2"}}, {}), _RT_CLIMATE),
+        [_rt_named(_mut.routing_problems({}, {_RT_ARB: {"old": "x", **kw}}), _RT_ARB)
+         for kw in ({"owner": "nobody"}, {"owner": "debt:D3-s3", "since": "yesterday"})],
+    ]
+    # The routed tree itself passes the offline half, and main() runs exactly it.
+    # A non-dict triage row is triage_problems' refusal; routing skips it, never raises.
+    _RT_GOT.append(_mut.routing_problems({_RT_CLIMATE: "junk"}, {}))
+    _RT_GOT.append(_mut.routing_problems(_mut.load_budgets().get("survivor_triage", {}), _mut.load_survivors()))
+    _RT_GOT.append("+ routing_problems(triage,\n" in _inspect.getsource(_mut.main)
+                   and "load_survivors())\n    if problems:" in _inspect.getsource(_mut.main))
+except Exception as _rt_exc:  # noqa: BLE001 -- one red check, never a partial run
+    _RT_GOT = [f"{type(_rt_exc).__name__}: {_rt_exc}"]
+R.check(
+    "every accepted gap and survivor row is owned and dated, graded offline on every lane and by date nightly",
+    _RT_GOT == [[f"{_RT_CLIMATE}: gap verdict: no owner -- an accepted gap names who owes its killing check"],
+                [], [1, 0, 0], [], True, True, True, [False, True, False], [False, False, True],
+                [True, True, False, False, False, False], [False, False, False], "owner 5 is not a string",
+                True, [], 1, [True, False],
+                [True, True, True, True, True, True], [True, False],
+                True, [True, True], [], [], True],
+    "(gap unowned, routed gap, age 4/3/0, offline age, no since, future since, wrong seat, climate "
+    "seats, arbiter seats, grammar, trailing text, non-string owner, not live, live, empty live, "
+    "gap owner not live/live, due missing/bad/short/basic/week/stub, due past/today, "
+    f"equivalent owned, bad owner/since, non-dict triage row, routed tree, main wired) -> {_RT_GOT}",
+)
+
+# (iv) The writer keeps a re-recorded row whole -- its owner and since -- and
+# stamps `since` on a new row only, with no owner; a pinned row leaves with its owner.
+try:
+    with tempfile.TemporaryDirectory() as _rw_td:
+        _rw_td = Path(_rw_td)
+        (_rw_td / "m").mkdir()
+        (_rw_td / "m" / "head").write_text("h2\n")
+        (_rw_td / "m" / "survived.json").write_text(json.dumps({"kept": "o-kept", "new": "o-new"}))
+        _rw_file = _rw_td / "rec.json"
+        _rw_file.write_text(json.dumps({
+            "kept": {"old": "o-kept", "run": "1", "head": "h1", "since": "2026-11-01", "owner": "issue:7"},
+            "gone": {"old": "o-gone", "run": "1", "head": "h1", "since": "2026-11-01", "owner": "issue:8"}}))
+        _rw_changed = _mut.record_survivors(str(_rw_td / "m"), "9", "2026-12-05",
+                                            [{"anchor": a, "old": f"o-{a}"} for a in ("kept", "new")], _rw_file)
+        _RW_GOT = [_rw_changed, json.loads(_rw_file.read_text())]
+except Exception as _rw_exc:  # noqa: BLE001 -- one red check, never a partial run
+    _RW_GOT = [f"{type(_rw_exc).__name__}: {_rw_exc}"]
+R.check(
+    "the nightly writer keeps a routed row's owner and since, and dates a new row unowned",
+    _RW_GOT == [True, {"kept": {"old": "o-kept", "run": "1", "head": "h1", "since": "2026-11-01", "owner": "issue:7"},
+                       "new": {"old": "o-new", "run": "9", "head": "h2", "since": "2026-12-05"}}],
+    f"(changed, record) -> {_RW_GOT}",
+)
+
+# (vii) The Nightly's live list: the highest handoff/audit-r<N>-roster on the
+# remote, its newest roster's carry_receivable groups. No such ref, and a
+# roster with no live group, each exit red with the cause; never a pass.
+_LG_DIR = Path(tempfile.mkdtemp(prefix="hpo-live-groups-"))
+try:
+    _lg_env = throwaway_git_init(_LG_DIR / "origin", "-q", "-b", "main")
+    _lg_git = lambda *a, cwd=_LG_DIR / "origin": subprocess.run(  # noqa: E731
+        ["git", *a], cwd=cwd, env=_lg_env, check=True, capture_output=True, text=True).stdout
+    (_LG_DIR / "origin" / "f").write_text("x\n")
+    _lg_git("add", "f")
+    _lg_git("commit", "-q", "-m", "base")
+    throwaway_git_clone(_LG_DIR / "origin", _LG_DIR / "here", "-q")
+
+    def _lg_roster(n, groups):
+        _lg_git("checkout", "-q", "-B", f"handoff/audit-r{n}-roster", "main")
+        d = _LG_DIR / "origin" / "dev/programme/rosters"
+        d.mkdir(parents=True, exist_ok=True)
+        (d / f"wave-r{n}-groups.json").write_text(json.dumps({"groups": groups}))
+        _lg_git("add", "-A")
+        _lg_git("commit", "-q", "-m", f"roster r{n}")
+        _lg_git("checkout", "-q", "main")
+
+    def _lg_run(register=None):
+        out = _io.StringIO()
+        with _contextlib.redirect_stdout(out):
+            rc = _mut.nightly_routing("2026-12-10", _LG_DIR / "here", triage={}, register=register or {})
+        return rc, out.getvalue().split(":", 1)[0]
+
+    _LG_GOT = [_lg_run()]
+    _lg_roster(9, [{"group": "R9-OLD", "files": ["a.py"], "resume": {"stage": "in-progress"}}])
+    _lg_roster(10, [{"group": "R10-DONE", "files": ["a.py"], "resume": {"stage": "done"}}])
+    _LG_GOT.append(_lg_run())
+    _lg_roster(11, [{"group": "R11-LIVE", "files": ["a.py"], "resume": {"stage": "not-started"},
+                     "brief": f"rows: {_RT_ARB}."},
+                    {"group": "R11-DONE", "files": ["b.py"], "resume": {"stage": "done"}}])
+    _LG_GOT.append(_lg_run())
+    _LG_GOT.append(_mut.live_groups(_LG_DIR / "here"))
+    _LG_GOT.append(_lg_run({_RT_ARB: {"old": "x", "owner": "R11-DONE"}}))
+    _LG_GOT.append(_lg_run({_RT_ARB: {"old": "x", "owner": "R11-LIVE"}}))
+    # A fetch that fails is named as the fetch: a ref under the tracking name
+    # makes the fetch's ref update refuse (a directory/file conflict).
+    _lg_here = lambda *a: _lg_git(*a, cwd=_LG_DIR / "here")  # noqa: E731
+    _lg_here("update-ref", "-d", "refs/remotes/origin/handoff/audit-r11-roster")
+    _lg_here("update-ref", "refs/remotes/origin/handoff/audit-r11-roster/blocker", "HEAD")
+    try:
+        _mut.live_groups(_LG_DIR / "here")
+        _LG_GOT.append("no ValueError")
+    except ValueError as _lg_fetch:
+        _LG_GOT.append(str(_lg_fetch).split(" failed:", 1)[0])
+except Exception as _lg_exc:  # noqa: BLE001 -- one red check, never a partial run
+    _LG_GOT = [f"{type(_lg_exc).__name__}: {_lg_exc}"]
+finally:
+    _mut_shutil.rmtree(_LG_DIR, ignore_errors=True)
+R.check(
+    "the nightly routing step's live roster list is the newest round's live groups, red when unreadable or empty",
+    _LG_GOT == [(1, "LIVE GROUPS UNREADABLE"), (1, "LIVE GROUPS EMPTY"), (0, "LIVE GROUPS"),
+                {"R11-LIVE": ["a.py", _RT_ARB]}, (1, "LIVE GROUPS"), (0, "LIVE GROUPS"),
+                "fetching refs/heads/handoff/audit-r11-roster from origin"],
+    f"(no ref, r10 newest and closed, r11 live, the list, owner closed, owner live, fetch fails) -> {_LG_GOT}",
+)
+
+# The board read: `--routing --today D` runs over a ledger and record of its
+# own. It prints the summary line and one UNROUTED line per unowned row. A row
+# whose module a live group names is proposed to that group, any other to its
+# D3 seat. It prints an EXPIRED gap, then exits 1 on the refusals. A bad
+# --today exits 2.
+_BR_DIR = Path(tempfile.mkdtemp(prefix="hpo-routing-board-"))
+_BR_SAVED = (_mut.BUDGETS, _mut.SURVIVORS)
+try:
+    (_BR_DIR / "ledger.json").write_text(json.dumps({"survivor_triage": {
+        _RT_CLIMATE: _rt_gap(owner="debt:D3-s2", due="2026-12-09")}}))
+    (_BR_DIR / "survivors.json").write_text(json.dumps({
+        _RT_ARB: {"old": "x", "since": "2026-12-01"},
+        _RT_CLIMATE: {"old": "x", "since": "2026-12-09"},
+        "custom_components/heatpump_optimizer/drift.py:Cusum.update CMP_BOUND 6f85c405":
+            {"old": "x", "since": "2026-11-01", "owner": "R11-LIVE"}}))
+    (_BR_DIR / "live.json").write_text(json.dumps({"R11-LIVE": ["custom_components/heatpump_optimizer/pump_arbiter.py"]}))
+    _mut.BUDGETS, _mut.SURVIVORS = _BR_DIR / "ledger.json", _BR_DIR / "survivors.json"
+
+    def _br_main(today):
+        # main() line-buffers stdout with reconfigure(), which a StringIO lacks
+        out = _io.TextIOWrapper(_io.BytesIO(), encoding="utf-8")
+        with _contextlib.redirect_stdout(out):
+            rc = _mut.main(["--routing", "--today", today, "--live-groups", str(_BR_DIR / "live.json")])
+        out.flush()
+        return rc, out.buffer.getvalue().decode().splitlines()
+
+    _br_rc, _br_lines = _br_main("2026-12-10")
+    _BR_GOT = [_br_rc, _br_lines[:4], sum(ln.startswith("    - ") for ln in _br_lines), _br_main("2026-13-01")]
+except Exception as _br_exc:  # noqa: BLE001 -- one red check, never a partial run
+    _BR_GOT = [f"{type(_br_exc).__name__}: {_br_exc}"]
+finally:
+    _mut.BUDGETS, _mut.SURVIVORS = _BR_SAVED
+    _mut_shutil.rmtree(_BR_DIR, ignore_errors=True)
+R.check(
+    "the --routing board read prints the summary, proposals and expiries, and exits 1 on a refusal and 2 on a bad date",
+    _BR_GOT == [1, ["MUTATION ROUTING @2026-12-10: 3 open, 1 routed, 2 unrouted (1 past 3 d), 1 gap, "
+                    "0 gap unowned, 1 gap past due",
+                    f"  UNROUTED {_RT_CLIMATE} since 2026-12-09 -> debt:D3-s2",
+                    f"  UNROUTED {_RT_ARB} since 2026-12-01 -> R11-LIVE",
+                    f"  EXPIRED {_RT_CLIMATE} due 2026-12-09 owner debt:D3-s2"],
+                2, (2, ["--today '2026-13-01' is not a YYYY-MM-DD date"])],
+    f"(rc, summary/unrouted/unrouted/expired, refusals, bad --today) -> {_BR_GOT}",
+)
+
+# Wired: the push job grades routing on a fresh main after the report, from
+# the live list, on the run's date, and not when the run was cancelled.
+_rt_step = _ml_push[_ml_push.find("- name: Grade the survivor routing on main"):]
+R.check(
+    "the nightly ledger push grades survivor routing on main after its report",
+    _ml_push.find("- name: Report whether the slice reached main") < _ml_push.find(
+        "- name: Grade the survivor routing on main")
+    and "sys.exit(m.nightly_routing(sys.argv[1]))" in _rt_step
+    and '"$(date -u +%F)"' in _rt_step
+    and "set -euo pipefail" in _rt_step and "git reset -q --hard origin/main" in _rt_step,
+    "report, then nightly_routing on the run date, fail-fast",
+)
+
 # The token never reaches a log unmasked (#1848 B3): the mint step masks the
 # installation token before it writes it to the step output, and the push
 # step masks the header built from it before any git call uses it.
@@ -44343,9 +44665,9 @@ R.check(
 )
 
 # P10 (#1658): the replayed day's model kernels, counted by the route they ran
-# on, in three arms (the tree, the process route made unusable, a sysid night
-# armed through its fit). Red at 3dfebc16: the sensor-advisor re-simulated on
-# the loop in every arm and the fit ran there in the third.
+# on, in each arm ``tests/replay.py``'s ``KERNEL_ARMS`` names. Red at 3dfebc16:
+# the sensor-advisor re-simulated on the loop in every arm and the fit ran
+# there in the sysid one.
 for _rp_name, _rp_ok, _rp_detail in _replay.kernel_checks():
     R.check(_rp_name, _rp_ok, _rp_detail)
 
@@ -45959,6 +46281,8 @@ _R10_LOG_ALLOWED_BY_REASON = {
         ("price_model.py", "_in_domain"): 1, ("snapshots.py", "from_dict"): 1,
         ("snapshots.py", "best_restore"): 1, ("store.py", "_bound_instants"): 1,
         ("store.py", "_surface_version"): 1, ("tariff.py", "from_dict"): 1,
+        # R11-OWNER-FLOW-METER-HEAT-P2: an options-flow save's pump-probe warning.
+        ("flow_meter.py", "house_meter_page"): 1,
         ("thermal_model.py", "from_config"): 1, ("grid_fee.py", "from_config"): 1,
         ("grid_fee.py", "apply_catalog"): 2, ("frontend.py", "_register_lovelace_resource"): 2,
         ("frontend.py", "_register_static_path"): 2, ("dhw_schedule.py", "parse_day_overrides"): 1,
diff --git a/tests/features.py b/tests/features.py
index d9a044a019..3adc4b5299 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -24990,17 +24990,13 @@ _r10st_same = {
     "outdoor_temp_entity": "moves within the bound",
     # Stale is the safe direction: a pump signal demotes to silence, a wood-side
     # probe or flue reads as no free heat, solar falls back to Open-Meteo; a stale pushed pump flag is no Input Problem (D14-s2-01).
-    "heat_pump_fault_entity": "fails safe",
-    "heat_pump_defrost_entity": "fails safe",
-    "heat_pump_online_entity": "fails safe",
-    "heat_pump_backup_heater_entity": "fails safe",
-    "heat_pump_dhw_booster_entity": "fails safe",
-    "heat_pump_capacity_limited_entity": "fails safe",
-    "valve_outlet_temp_entity": "fails safe",
-    "wood_tank_top_entity": "fails safe",
-    "wood_tank_bottom_entity": "fails safe",
-    "external_heat_entity": "fails safe",
-    "solar_radiation_entity": "fails safe",
+    # A stale duty role reads as no duty, and a leg kept from it holds to its age (#3529).
+    **dict.fromkeys((
+        "heat_pump_fault_entity", "heat_pump_defrost_entity", "heat_pump_online_entity",
+        "heat_pump_backup_heater_entity", "heat_pump_dhw_booster_entity", "heat_pump_capacity_limited_entity",
+        "heat_pump_duty_entity", "valve_outlet_temp_entity", "wood_tank_top_entity", "wood_tank_bottom_entity",
+        "external_heat_entity", "solar_radiation_entity",
+    ), "fails safe"),
     # A silent meter leaves step 0 on the PV forecast (D1-s2-02): fails safe.
     "pv_production_entity": "fails safe",
 }
@@ -39338,9 +39334,8 @@ class _SysIdHost:
         self._input_health = None
         self._vent_cusum = type("_Vent", (), {"tripped": False})()
         self._away_state = away_mode.AwayState()
-        self._sysid = _SysIdModule.SystemIdentification(
-            _SysIdModule.SysIdConfig()
-        )
+        self._flow_bias = flow_lift.FlowCurveBias()  # the pump's measured heat sysid books: none here
+        self._sysid = _SysIdModule.SystemIdentification(_SysIdModule.SysIdConfig())
         self._sysid.arm(datetime(2026, 1, 5, 2, 0, tzinfo=UTC))
         self._current_action = {"power": 0.0, "heat_pump_on": False}
         self._current_state = ThermalState(
@@ -54044,17 +54039,6 @@ R.check(
     "passes getattr(ctx, '_config', None), and a host modelling only the "
     "fields it reads must not be frozen",
 )
-_t2_lo_no_indoor = _t2_house(
-    two_zone=True, lower=19.9, indoor_temp_entity=None,
-)
-_t2_drive(_t2_lo_no_indoor, "_async_learn_lower_floor_loss")
-R.check(
-    "#2508 guard: the lower-floor learner still learns with no indoor entity "
-    "(its observable is the lower zone's own sensor)",
-    _t2_lo_no_indoor._lower_floor_loss_samples == 1,
-    f"samples {_t2_lo_no_indoor._lower_floor_loss_samples} reason "
-    f"{_t2_lo_no_indoor._learner_freezes.last!r}",
-)
 
 # #2508's other room readers: #16's lead-time accuracy and #2's curve-comfort
 # margin also read ``room_temperature`` behind a ``_learning_frozen`` that
@@ -71155,6 +71139,8 @@ _P6_READ_ONLY = {
     # writes no room thermostat.
     hp_const.CONF_ROOM_TEMPERATURE_ENTITIES: "room thermostats inputs.read_room reads",
     hp_const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: "the pump's fault text fault_log's listener reads",
+    # #3529: a select or input_select may carry the pump's operating state; it is read, never set.
+    hp_const.CONF_HEAT_PUMP_DUTY_ENTITY: "the duty under way pump_signals.read_duty reads",
 }
 
 
@@ -95185,7 +95171,8 @@ _rp2_plan = _PaNS(
     timestamps=[_PA_T0], power_schedule=[3.0], dhw_power_schedule=[2.0],
     optimal_setpoints=[21.0],
 )
-_rp2_inp = _PaNS(mode=_PA_AUTO, disinfecting=False, plan=_rp2_plan, config=_ML_OFF)
+_rp2_inp = _PaNS(mode=_PA_AUTO, disinfecting=False, plan=_rp2_plan, config=_ML_OFF, hass=FakeHass({}),
+                 params=_PaNS(dhw_enabled=False))  # as ArbiterInputs carries them: _share reads the duty role (#3529)
 
 
 def _rp2_share(minutes_in):
@@ -98102,7 +98089,8 @@ def _dsp_served(space, dhw, minute, floor):
         optimal_setpoints=[21.0], duty_floor_kw=floor,
     )
     now = _DSP_T0 + timedelta(minutes=minute)
-    inp = _DspNS(mode=_DSP_AUTO, disinfecting=False, plan=plan, config=_ML_OFF)
+    inp = _DspNS(mode=_DSP_AUTO, disinfecting=False, plan=plan, config=_ML_OFF, hass=FakeHass({}),
+                 params=_DspNS(dhw_enabled=False))  # as ArbiterInputs carries them (#3529)
     return _dsp_pa._share(_dsp_coord, inp, _dsp_pa.step_duty(plan, now), now)
 
 
@@ -100738,7 +100726,8 @@ R.check(
     "the what-if solve takes the reading and the charge flag the live plan was "
     "solved with, not fresh ones: the two start counts the card compares share r[-1]",
     "**duty_switch.solved_fields(duty_switch.record_for(self), state)" in _hsr_inspect.getsource(Coord._whatif_solve)
-    and "**duty_switch.solve_fields(duty_switch.record_for(self), state, self._pump_signals, self._current_action)"
+    and "**duty_switch.solve_fields(duty_switch.record_for(self), state, self._pump_signals, self._current_action, "
+    "pump_signals.observed_duty(self._pump_signals.duty, self._pump_signals.duty_since, params.dhw_enabled))"
     in _hsr_inspect.getsource(Coord._solve_record),
 )
 # The same reading tells the planner whether a hot-water charge runs now
diff --git a/tests/features_cycle.py b/tests/features_cycle.py
new file mode 100644
index 0000000000..36495bd11d
--- /dev/null
+++ b/tests/features_cycle.py
@@ -0,0 +1,104 @@
+"""Feature checks of the cycle seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).
+
+    PYTHONPATH=tests/hastub python tests/features_cycle.py
+
+The frozen feature script takes no new span and no new line
+(dev/audit/harnesses/features_freeze.py). A span naming no production module
+outside ``const``, ``coordinator`` and the package ``__init__`` has the cycle
+seam as its home, and runs here, in its own process.
+
+The first span is D1-s1-02 (R11-REINTAKE-test-barriers): the harness's entry
+lifecycle (``harness.ha_setup_entry``, ``harness.ha_unload_entry``) runs the
+``async_on_unload`` callbacks in Home Assistant's order.
+"""
+from __future__ import annotations
+
+import asyncio as _asyncio
+import sys
+from types import SimpleNamespace
+
+from homeassistant.config_entries import ConfigEntryState as _OU_State
+from homeassistant.exceptions import (
+    ConfigEntryAuthFailed as _OU_AuthFailed,
+    ConfigEntryNotReady as _OU_NotReady,
+)
+
+from harness import FakeEntry, FakeHass, Results
+from harness import ha_setup_entry as _ha_setup_entry, ha_unload_entry as _ha_unload_entry
+from plants import _LC_DATA
+
+from heatpump_optimizer.const import DOMAIN as _DOMAIN
+
+R = Results("Feature modules: the cycle seam")
+
+R.section("D1-s1-02: the harness runs on_unload callbacks in Home Assistant's order")
+
+# Home Assistant's order (``ConfigEntry._async_process_on_unload``): last
+# registered first, a returned coroutine awaited -- the coordinator's own
+# shutdown is one such coroutine -- and after a ConfigEntryNotReady or
+# ConfigEntryAuthFailed setup as well as after an unload. A FIFO,
+# fire-and-forget harness ran the shutdown once where Home Assistant runs it
+# twice, and leaked a failed attempt's registrations into the next one.
+
+
+def _ou_integration(order, fail=None):
+    async def _awaited(tag):
+        # Eagerly started: runs to its first suspension before the next
+        # callback is popped, and the unload waits for its end. A timer, not
+        # ``sleep(0)``: a step already queued would still run before
+        # ``asyncio.run`` stops, so an unload that did not wait would pass.
+        order.append(f"{tag} started")
+        await _asyncio.sleep(0.01)
+        order.append(f"{tag} done")
+
+    async def setup_entry(hass, entry):
+        for tag in ("first", "second", "third"):
+            entry.async_on_unload(lambda tag=tag: order.append(tag))
+        entry.async_on_unload(lambda: _awaited("coroutine"))
+        if fail is not None:
+            raise fail
+        return True
+
+    async def unload_entry(hass, entry):
+        return True
+
+    return SimpleNamespace(DOMAIN=_DOMAIN, async_setup_entry=setup_entry,
+                           async_unload_entry=unload_entry)
+
+
+#: upstream's order over the four registrations above
+_OU_HA_ORDER = ["coroutine started", "third", "second", "first", "coroutine done"]
+_ou_order: list = []
+_ou_entry = FakeEntry(data=_LC_DATA)
+_ou_hass = FakeHass()
+_ou_integ = _ou_integration(_ou_order)
+_asyncio.run(_ha_setup_entry(_ou_integ, _ou_hass, _ou_entry))
+_asyncio.run(_ha_unload_entry(_ou_integ, _ou_hass, _ou_entry))
+R.check(
+    "the harness's unload runs on_unload callbacks last-registered first and "
+    "awaits a returned coroutine, as Home Assistant does (D1-s1-02)",
+    _ou_order == _OU_HA_ORDER
+    and _ou_entry._on_unload == [],
+    f"ran {_ou_order}, left {len(_ou_entry._on_unload)}",
+)
+for _ou_err, _ou_state in ((_OU_NotReady("not yet"), _OU_State.SETUP_RETRY),
+                           (_OU_AuthFailed("token"), _OU_State.SETUP_ERROR)):
+    _ou_order = []
+    _ou_entry = FakeEntry(data=_LC_DATA)
+    _ou_raised = None
+    try:
+        _asyncio.run(_ha_setup_entry(_ou_integration(_ou_order, _ou_err), FakeHass(), _ou_entry))
+    except type(_ou_err) as _err:
+        _ou_raised = _err
+    R.check(
+        f"a setup raising {type(_ou_err).__name__} through the harness runs the "
+        "attempt's on_unload callbacks, re-raises and leaves the entry "
+        f"{_ou_state.name}, as Home Assistant does (D1-s1-02)",
+        _ou_raised is _ou_err
+        and _ou_order == _OU_HA_ORDER
+        and _ou_entry._on_unload == [] and _ou_entry.state == _ou_state,
+        f"raised {_ou_raised!r}, ran {_ou_order}, left {len(_ou_entry._on_unload)}, "
+        f"state {_ou_entry.state}",
+    )
+
+sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
diff --git a/tests/features_frozen_budgets.json b/tests/features_frozen_budgets.json
index 4e77f67126..0e5aaee0ed 100644
--- a/tests/features_frozen_budgets.json
+++ b/tests/features_frozen_budgets.json
@@ -1,5 +1,5 @@
 {
- "lines": 106383,
+ "lines": 106372,
  "seam_pins": {},
  "spans": [
   "Input staleness watchdog (item 12)",
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index 1d5f3950c0..acb70e388c 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -867,7 +867,7 @@ from heatpump_optimizer.thermal_model import InstallCapability as _InCap  # noqa
 
 
 class _InBias:
-    def observe_temps(self, supply, heat_output_kw=None):
+    def observe_temps(self, supply, heat_output_kw=None, house_heat_kw=None):
         self.seen = (supply, heat_output_kw)
 
 
diff --git a/tests/features_model.py b/tests/features_model.py
index d40b09bc6c..9b725ec2d0 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -15,6 +15,10 @@ the law moves.
 The second span is R11-OUTSIDE-HYBRID-SOURCE part 1 (outside request #4001 by
 Markus8510): a priced second heat source lifting the valve's flow in series,
 through thermal_model's step, trajectories and batch.
+
+The third and fourth are R11-OWNER-FLOW-METER-HEAT-P2: the house circuit's
+meter at the replay's emitter node, its options-flow slots, sysid's measured
+heat, and the coordinator's wiring of each.
 """
 from __future__ import annotations
 
@@ -586,6 +590,45 @@ R.check(
 )
 
 
+# R11-D12-no-indoor-lower-floor (P3-G1, 66fcb7282b64): the lower-floor learner's replay
+# couples the lower zone to an upper one started at the house state, the 21.0 stand-in
+# with no indoor entity, so it takes the house learner's freeze, a room list or not.
+def _nl_lower(**row):
+    c = _nl_coord(**row)
+    interval = _nl_at(c, c._close_fabric_interval)
+    clean = _nl_at(c, lambda: _nl_aio.run(c._async_learn_lower_floor_loss(interval)))
+    return c._lower_floor_loss_samples, c._learner_freezes.last, clean
+
+
+_NL_LOWER_ROWS = {  # indoor x lower-floor sensor x list x zones
+    "two-zone, indoor, no list": dict(opening=None, now=None, indoor=True, two_zone=True),
+    "two-zone, indoor, list whole": dict(opening=_NL_20, now=_NL_20, indoor=True, two_zone=True),
+    "two-zone, no indoor, no list": dict(opening=None, now=None, two_zone=True),
+    "two-zone, no indoor, list whole": dict(opening=_NL_20, now=_NL_20, two_zone=True),
+    "two-zone, indoor, no lower sensor": dict(opening=None, now=None, indoor=True, two_zone=True,
+                                              lower_floor_temp_entity=None),
+    "two-zone, no indoor, list whole, no lower sensor": dict(opening=_NL_20, now=_NL_20, two_zone=True,
+                                                             lower_floor_temp_entity=None),
+    "one zone, indoor": dict(opening=None, now=None, indoor=True, lower_floor_temp_entity="sensor.lower"),
+    "one zone, no indoor, list whole": dict(opening=_NL_20, now=_NL_20, lower_floor_temp_entity="sensor.lower"),
+}
+_nl_lower_rows = {k: _nl_lower(**v) for k, v in _NL_LOWER_ROWS.items()}
+_NL_LOWER_OFF = (0, None, False)  # the learner's own config gate: not run, nothing recorded
+R.check(
+    "R11-D12-no-indoor-lower-floor: two zones and a lower-floor sensor learn the ratio with an "
+    "indoor entity, a list or not, and freeze not_configured without one, a whole list or not; "
+    "no lower-floor sensor, or one zone, never runs it",
+    _nl_lower_rows == {
+        "two-zone, indoor, no list": (1, None, True), "two-zone, indoor, list whole": (1, None, True),
+        "two-zone, no indoor, no list": (0, _NL_UNCONF, False),
+        "two-zone, no indoor, list whole": (0, _NL_UNCONF, False),
+        "two-zone, indoor, no lower sensor": _NL_LOWER_OFF,
+        "two-zone, no indoor, list whole, no lower sensor": _NL_LOWER_OFF,
+        "one zone, indoor": _NL_LOWER_OFF, "one zone, no indoor, list whole": _NL_LOWER_OFF,
+    },
+    "\n".join(f"{k}: {v}" for k, v in _nl_lower_rows.items()),
+)
+
 # F1: the list's bit advances with the fabric baseline, in ``_close_fabric_interval``,
 # and nowhere else: a refresh that reads the list between two closes moves neither.
 def _nl_f1():
@@ -1763,4 +1806,573 @@ R.check(
     f"{_dg_rows}",
 )
 
+
+# ===========================================================================
+R.section("R11-OWNER-FLOW-METER-HEAT-P2: the house circuit's meter at the emitter node")
+# Item (d): simulate_step's house_heat_kw drives the valve laws' emitter factor
+# (valve_store.metered_step); item (f): the slots; item (g): sysid's heat input.
+from heatpump_optimizer import thermal_model as _hm_tm  # noqa: E402
+from heatpump_optimizer import valve_store as _hm_vs  # noqa: E402
+from heatpump_optimizer import flow_meter as _hm_fm  # noqa: E402
+from heatpump_optimizer import sysid as _hm_sysid  # noqa: E402
+from heatpump_optimizer import const as _hm_c  # noqa: E402
+from heatpump_optimizer.inputs import InputReader as _hm_Reader  # noqa: E402
+from heatpump_optimizer.coordinator import _replay_step as _hm_replay  # noqa: E402
+from harness import FakeState, minutes_ago  # noqa: E402
+
+_HM_DT = 0.25
+_HM_NOW = datetime(2026, 1, 15, 3, 0, tzinfo=UTC)
+
+
+def _hm_model(vol=300.0, **kw):
+    p = _hm_tm.ThermalParameters(mixing_valve_mode=kw.pop("mode", "manual"), buffer_tank_volume=vol, **kw)
+    s = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                            buffer_tank_temperature=45.0, upper_floor_temperature=20.0)
+    return _hm_tm.ThermalModel(p), s
+
+
+def _hm_metered(vol, f, cap=None, **kw):
+    """(n_sub, rel. error of the published mean, passes, unconverged, shortfall, mean, house, state)."""
+    m, s = _hm_model(vol, **kw)
+    n = m._substeps_and_loss(0.0, 0.0, _HM_DT)[0]
+    m.simulate_step(s, 1.0, 0.0)
+    house = m._step_emitter_kwh / _HM_DT * f
+    saved = _hm_vs.METERED_CORRECTIONS
+    _hm_vs.METERED_CORRECTIONS = saved if cap is None else cap
+    try:
+        out = m.simulate_step(s, 1.0, 0.0, house_heat_kw=house)
+    finally:
+        _hm_vs.METERED_CORRECTIONS = saved
+    mean = m._step_emitter_kwh / _HM_DT
+    return (n, mean / house - 1, m._step_house.passes, m._step_house.unconverged,
+            m._step_house.shortfall_kw, mean, house, out)
+
+
+# dr-nsub: the amended note's measured table, buffer L -> per k {0.5, 0.8, 1.2, 1.5}.
+_HM_TABLE = {10: (0.0, 0.0019, -0.1581, -0.3325), 35: (0.0, 0.0, -0.1455, -0.3279),
+             100: (0.0, 0.0, 0.0, 0.0), 300: (0.0, 0.0, 0.0, 0.0)}
+_HM_BOUND = {(10, 1.2), (10, 1.5), (35, 1.2), (35, 1.5)}
+_hm_rows = {}
+for _vol, _errs in _HM_TABLE.items():
+    for _f, _want in zip((0.5, 0.8, 1.2, 1.5), _errs):
+        _hm_rows[(_vol, _f)] = _r = _hm_metered(_vol, _f)
+        _n, _e, _passes, _unc, _short, _mean, _house, _st = _r
+        _ok = abs(_e - _want) <= 5e-4 and _passes <= 5
+        if (_vol, _f) in _HM_BOUND:
+            _ok = (_ok and _unc and _e < -0.10 and _short == _house - _mean
+                   and _st.buffer_tank_temperature >= _st.slab_temperature)
+        elif (_vol, _f) == (10, 0.8):
+            _ok = _ok and _unc and _passes == 5
+        else:
+            _ok = _ok and not _unc and abs(_e) <= 1e-4
+        R.check(f"dr-nsub: a {_vol} L buffer metered at {_f} x modelled reads the note's error {_want:+.4f}",
+                _ok, f"n_sub={_n} err={_e:+.6f} passes={_passes} unconverged={_unc} shortfall={_short:+.5f}")
+_hm_null = [_hm_rows[(300, _f)] for _f in (0.5, 0.8, 1.2, 1.5)]
+R.check(
+    "dr-nsub null control: at n_sub 1 (300 L) two passes deliver the metered kW exactly",
+    all(r[0] == 1 and r[2] == 2 and r[5] == r[6] for r in _hm_null),
+    str([(r[0], r[2], r[5] - r[6]) for r in _hm_null]),
+)
+_hm_single = _hm_metered(10, 0.5, cap=0)
+R.check(
+    "dr-nsub: without the corrections (cap 0) a 10 L step over-delivers +0.7563, so the iteration is what closes it",
+    abs(_hm_single[1] - 0.7563) <= 5e-4 and _hm_single[2] == 2,
+    f"err={_hm_single[1]:+.6f} passes={_hm_single[2]}",
+)
+_hm_m, _hm_s = _hm_model(300.0)
+R.check(
+    "a house meter reading 0 kW (circuit pump off) gives the emitters nothing",
+    _hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=0.0) is not None and _hm_m._step_emitter_kwh == 0.0
+    and not _hm_m._step_house.unconverged,
+    f"{_hm_m._step_emitter_kwh}",
+)
+
+# Unvalved and direct-slab layouts: the keyword is accepted and not read.
+for _mode_label, _kw in (("no valve", {"mode": "none"}),):
+    _hm_m, _hm_s = _hm_model(300.0, **_kw)
+    _a = _hm_m.simulate_step(_hm_s, 1.0, 0.0)
+    _b = _hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=7.0)
+    R.check(f"{_mode_label}: the house meter is not read (the pump's heat is the emitters')",
+            _a == _b and _hm_m._step_house == _hm_vs.MeteredStep(), str(_hm_m._step_house))
+# Modelled zero with heat metered: unforced, flagged, nothing fabricated.
+_hm_m, _hm_s = _hm_model(300.0)
+_hm_cold = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=30.0, outdoor_temperature=0.0,
+                               buffer_tank_temperature=25.0, upper_floor_temperature=20.0)
+_a = _hm_m.simulate_step(_hm_cold, 0.0, 0.0)
+_b = _hm_m.simulate_step(_hm_cold, 0.0, 0.0, house_heat_kw=3.0)
+R.check(
+    "a step the model gives the emitters nothing while the meter reads heat is left unforced and flagged",
+    _a == _b and _hm_m._step_house.unforced and _hm_m._step_house.shortfall_kw == 3.0,
+    f"{_hm_m._step_house}",
+)
+# Factor composition (note dr-double): k on the law once, never k^2.
+_hm_p = _hm_tm.ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=300.0)
+_q1 = _hm_vs.single_valve_rates(_hm_p, 45.0, 24.0, 3.0, 0.0, 0.2, None, 0.25)[0]
+_q2 = _hm_vs.single_valve_rates(_hm_p, 45.0, 24.0, 3.0, 0.0, 0.2, None, 0.25, emitter_factor=0.7)[0]
+R.check("the single-zone law with factor k delivers k x its factor-1 kW while unbound", abs(_q2 - 0.7 * _q1) < 1e-12,
+        f"{_q1} {_q2}")
+R.check(
+    "lift_delivery's no-source branch returns the store law's (already scaled) delivery as given",
+    _hm_vs.lift_delivery(_hm_p, _hm_s, (1.5, 2.5), 3.0, 0.1, 45.0, 0.25, None, emitter_factor=3.0) == (1.5, 2.5, 0.0, 0.0),
+)
+# Emitter axis: two zones at radiator_power_fraction 0, 0.4 and 1; single zone floor and radiators.
+for _frac in (0.0, 0.4, 1.0):
+    _r = _hm_metered(300.0, 0.7, two_zone_enabled=True, radiator_power_fraction=_frac)
+    R.check(f"two zones at radiator_power_fraction {_frac}: the emitters' mean equals the metered kW",
+            abs(_r[1]) <= 1e-9 and not _r[3], f"err={_r[1]} passes={_r[2]}")
+for _label, _mass in (("floor", 8.0), ("radiators", 0.5)):
+    _r = _hm_metered(300.0, 0.7, slab_thermal_mass=_mass)
+    R.check(f"single zone, {_label} emitter store: the emitters' mean equals the metered kW",
+            abs(_r[1]) <= 1e-9, f"err={_r[1]}")
+# External heat into the step: k unchanged while the bound does not bind.
+_hm_m, _hm_s = _hm_model(300.0)
+_hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=2.0)
+_e0 = _hm_m._step_emitter_kwh
+_hm_m.simulate_step(_hm_s, 1.0, 0.0, external_heat_kw=1.5, house_heat_kw=2.0)
+R.check("external heat into the step leaves the metered emitter delivery unchanged on a large store",
+        abs(_e0 - _hm_m._step_emitter_kwh) < 1e-9, f"{_e0} {_hm_m._step_emitter_kwh}")
+# The replay passes the house meter's value and computes nothing.
+_hm_m, _hm_s = _hm_model(300.0)
+_direct = _hm_m.simulate_step(_hm_s, 1.0, 0.0, wind_speed=0.0, precipitation=0.0,
+                              solar_radiation=_hm_s.solar_radiation, dt_hours=_HM_DT, hour_of_day=3.0,
+                              house_heat_kw=2.0)
+R.check(
+    "the interval replay hands the house meter's kW to the step as given",
+    _hm_replay(_hm_m, _hm_s, 1.0, 0.0, (0.0, 0.0), _HM_DT, 3.0, None, 2.0) == _direct
+    and _hm_replay(_hm_m, _hm_s, 1.0, 0.0, (0.0, 0.0), _HM_DT, 3.0, None) != _direct,
+)
+
+
+# The reader (flow_meter.read_house_heat_kw).
+def _hm_reader(cfg=None, flow="15.0", unit="L/min", sup="35.0", ret="30.0", age=1, drop=()):
+    states = {
+        "sensor.hflow": FakeState(flow, last_updated=minutes_ago(age + 3, _HM_NOW), last_reported=minutes_ago(age, _HM_NOW), unit=unit),
+        "sensor.hsup": FakeState(sup, last_updated=minutes_ago(age + 3, _HM_NOW), last_reported=minutes_ago(age, _HM_NOW), unit="°C"),
+        "sensor.hret": FakeState(ret, last_updated=minutes_ago(age + 3, _HM_NOW), last_reported=minutes_ago(age, _HM_NOW), unit="°C"),
+    }
+    full = {_hm_c.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.hflow", _hm_c.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.hsup",
+            _hm_c.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.hret", **(cfg or {})}
+    for k in drop:
+        full.pop(k)
+    return _hm_Reader(FakeHass(states), full, now=lambda: _HM_NOW), full
+
+
+_hm_kw = _hm_fm.read_house_heat_kw(*_hm_reader())
+R.check("the house reader: 15 L/min over a 5 K drop is the pump reader's 5.22 kW", abs(_hm_kw - 5.22) < 1e-9, f"{_hm_kw}")
+_hm_units = {u: _hm_fm.read_house_heat_kw(*_hm_reader(flow=repr(0.25 / f), unit=u))
+             for u, f in _hm_c.FLOW_UNIT_TO_KG_S.items()}
+R.check(
+    "every listed flow unit gives the same kW for the same 0.25 kg/s (all eight), an unlisted unit none",
+    len(_hm_units) == 8 and all(abs(v - _hm_fm.thermal_output_kw(0.25, 35.0, 30.0)) < 1e-9 for v in _hm_units.values())
+    and _hm_fm.read_house_heat_kw(*_hm_reader(unit="gal/min")) is None,
+    str(_hm_units),
+)
+R.check(
+    "the house reader is None with any of its three keys unset (null control: no keys, no reading)",
+    all(_hm_fm.read_house_heat_kw(*_hm_reader(drop=(k,))) is None for k in _hm_fm.HOUSE_HEAT_KEYS)
+    and _hm_fm.read_house_heat_kw(*_hm_reader(drop=_hm_fm.HOUSE_HEAT_KEYS)) is None,
+)
+R.check("a stale house probe or flow is no reading", _hm_fm.read_house_heat_kw(*_hm_reader(age=45)) is None)
+R.check("a circuit flow under the run floor is 0 kW: the emitters receive nothing",
+        _hm_fm.read_house_heat_kw(*_hm_reader(flow="0.5")) == 0.0)
+R.check("a drop of zero or less with water moving is None (a cooling circuit or swapped probes)",
+        _hm_fm.read_house_heat_kw(*_hm_reader(sup="30.0", ret="30.0")) is None
+        and _hm_fm.read_house_heat_kw(*_hm_reader(sup="28.0", ret="30.0")) is None)
+R.check("a cooling mode is None", _hm_fm.read_house_heat_kw(*_hm_reader(), cooling=True) is None)
+R.check(
+    "the house meter never reaches the pump's heat: read_heat_output_kw and measured_heat ignore its keys",
+    _hm_fm.read_heat_output_kw(*_hm_reader()) is None
+    and not _hm_tm.probe_install(_hm_reader()[1]).measured_heat,
+)
+
+# Item (f): the slots.
+_HM_V = {_hm_c.CONF_MIXING_VALVE_MODE: "manual", _hm_c.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vout",
+         _hm_c.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.fret", _hm_c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf",
+         _hm_c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hps", _hm_c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hpr"}
+_HS, _HR = _hm_c.CONF_HOUSE_SUPPLY_TEMP_ENTITY, _hm_c.CONF_HOUSE_RETURN_TEMP_ENTITY
+_HF = _hm_c.CONF_HOUSE_FLOW_METER_ENTITY
+_hm_two = {**_HM_V, _hm_c.CONF_TWO_ZONE_MODE: "on"}
+_hm_nov = {k: v for k, v in _HM_V.items() if k != _hm_c.CONF_MIXING_VALVE_MODE}
+_hm_dir = {k: v for k, v in _hm_nov.items() if k != _hm_c.CONF_BUFFER_TANK_TEMP_ENTITY}
+R.check(
+    "the pre-fill rows: valve (outlet + floor return on one zone, outlet only on two), buffer, direct, none",
+    _hm_fm.house_probe_suggestions(_HM_V) == {_HS: "sensor.vout", _HR: "sensor.fret"}
+    and _hm_fm.house_probe_suggestions(_hm_two)[_HR] is None
+    and _hm_fm.house_probe_suggestions(_hm_nov) == {_HS: "sensor.buf", _HR: None}
+    and _hm_fm.house_probe_suggestions(_hm_dir) == {_HS: "sensor.hps", _HR: "sensor.hpr"}
+    and _hm_fm.house_probe_suggestions({}) == {_HS: None, _HR: None},
+    str([_hm_fm.house_probe_suggestions(c) for c in (_HM_V, _hm_two, _hm_nov, _hm_dir)]),
+)
+R.check(
+    "a kept pre-fill is never stored without a house flow sensor; with one, shared, partly shared and separate probes are kept",
+    _hm_fm.house_meter_page({_HS: "sensor.vout", _HR: "sensor.fret", "x": 1}, _HM_V) == {"x": 1}
+    and _hm_fm.house_meter_page({_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.fret"}, _HM_V)
+    == {_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.fret"}
+    and _hm_fm.house_meter_page({_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.new"}, _HM_V)[_HR] == "sensor.new"
+    and _hm_fm.house_meter_page({_HF: "sensor.f", _HS: "sensor.a", _HR: "sensor.b"}, _HM_V)[_HS] == "sensor.a",
+)
+R.check(
+    "null control: a page without the house keys saves exactly what was submitted",
+    _hm_fm.house_meter_page({"a": 1, "b": None}, {}) == {"a": 1, "b": None},
+)
+_hm_slab = {**_hm_two, _hm_c.CONF_TOPOLOGY_LAYOUT: _hm_c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}
+R.check(
+    "the save refusals: a house flow sensor without both probes; on the direct-slab layout; none otherwise",
+    _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "sensor.a"}, _HM_V) == {"base": "house_flow_meter_needs_probes"}
+    and _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _hm_slab)
+    == {"base": "house_flow_meter_direct_slab"}
+    and _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _HM_V) == {}
+    and _hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _hm_two) == {}
+    and _hm_fm.house_meter_refusal({"x": 1}, {_HF: "sensor.f"}) == {},
+    str(_hm_fm.house_meter_refusal({_HF: "sensor.f", _HS: "a", _HR: "b"}, _hm_slab)),
+)
+
+# Item (g): sysid's heat input.
+_hm_si = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
+_hm_si.arm(_HM_NOW)
+_hm_si.phase, _hm_si.phase_started, _hm_si._baseline_temp = _hm_sysid.PHASE_SETTLING, _HM_NOW, 20.0
+_hm_t = [_HM_NOW + timedelta(minutes=15 * i) for i in range(4)]
+_hm_cheap = np.full(96, 0.5)
+for _i, (_t, _meas) in enumerate(zip(_hm_t, (None, 4.0, None, 2.5))):
+    vars(_hm_si).update(_hm_sysid.step_detached(_hm_si, dict(
+        now=_t, room_temp=20.0, outdoor_temp=0.0, price=0.5, price_horizon=_hm_cheap, learner_samples=0,
+        max_power_kw=6.0, cop=3.0, plan_power_kw=1.0, measured_heat_kw=_meas,
+        interval_start=_hm_t[_i - 1] if _i else None))[0])
+_hm_s3 = _hm_si.samples
+R.check(
+    "sysid books the interval's measured heat on the sample it began at, flagged, and keeps the estimate on None",
+    [(s.power_kw, s.measured) for s in _hm_s3] == [(4.0, True), (3.0, False), (2.5, True), (3.0, False)],
+    str([(s.when.minute, s.power_kw, s.measured) for s in _hm_s3]),
+)
+_hm_relax = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
+_hm_relax.samples = [_hm_sysid.SysIdSample(_HM_NOW, 20.0, 0.0, 0.0, _hm_sysid.PHASE_RELAX)]
+_hm_relax.book_measured(1.5, _HM_NOW, _HM_NOW + timedelta(minutes=30))
+R.check("a relax sample keeps its estimate: only settle and step samples are booked",
+        (_hm_relax.samples[0].power_kw, _hm_relax.samples[0].measured) == (0.0, False))
+R.check(
+    "the overwritten sample is the one the fit pairs with that interval's rate (previous of the pair ending now)",
+    _hm_s3[0].when == _hm_t[0] and _hm_s3[1].when == _hm_t[1],
+)
+# The pairing guard (orchestrator ruling on the (g) pairing): the last sample
+# is booked only within half a cycle of the interval's start, here a 30 min
+# interval. A skipped step leaves it a cycle off, so nothing is written; so do
+# an interval with no start, no end, or an end not past its start. The
+# half-cycle edge itself is booked.
+_hm_half = timedelta(minutes=15)
+
+
+def _hm_guard(start, end=...):
+    si = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
+    si.samples = [_hm_sysid.SysIdSample(_HM_NOW, 20.0, 0.0, 3.0, _hm_sysid.PHASE_STEP)]
+    si.book_measured(4.0, start, (start and start + 2 * _hm_half) if end is ... else end)
+    return si.samples[0].power_kw, si.samples[0].measured
+
+
+_hm_gd = {k: _hm_guard(v) for k, v in (
+    ("same", _HM_NOW), ("edge", _HM_NOW - _hm_half), ("edge+", _HM_NOW + _hm_half),
+    ("skipped", _HM_NOW - 2 * _hm_half), ("past edge", _HM_NOW + _hm_half + timedelta(seconds=1)),
+    ("no start", None))}
+_hm_gd["no end"] = _hm_guard(_HM_NOW, None)
+_hm_gd["end at start"] = _hm_guard(_HM_NOW, _HM_NOW)
+_hm_gd["no start, an end"] = _hm_guard(None, _HM_NOW)  # the meter's first cycle: cycle[0] unread
+R.check("sysid books the measured heat only onto a last sample within half a cycle of the interval's start; "
+        "a skipped step's sample, one past the edge and no start keep the estimate",
+        _hm_gd == {"same": (4.0, True), "edge": (4.0, True), "edge+": (4.0, True), "skipped": (3.0, False),
+                   "past edge": (3.0, False), "no start": (3.0, False), "no end": (3.0, False),
+                   "end at start": (3.0, False), "no start, an end": (3.0, False)}, str(_hm_gd))
+# The window is the cycle in force (verdict/4200 on b046055a): step_detached reads it as
+# the step's ``now`` less ``interval_start``, never the fixed CYCLE_HOURS. Over every
+# optimization_interval the options flow offers (10 to 120 min in 5s) and 5 min: a skipped
+# step's sample, one cycle before the start, keeps its estimate, and a taken step's is booked.
+def _hm_axis(minutes, skipped):
+    si = _hm_sysid.SystemIdentification(_hm_sysid.SysIdConfig())
+    si.arm(_HM_NOW)
+    si.phase, si.phase_started, si._baseline_temp = _hm_sysid.PHASE_SETTLING, _HM_NOW, 20.0
+    si.samples = [_hm_sysid.SysIdSample(_HM_NOW, 20.0, 0.0, 3.0, _hm_sysid.PHASE_SETTLING)]
+    start = _HM_NOW + timedelta(minutes=minutes if skipped else 0)
+    vars(si).update(_hm_sysid.step_detached(si, dict(
+        now=start + timedelta(minutes=minutes), room_temp=20.0, outdoor_temp=0.0, price=0.5,
+        price_horizon=_hm_cheap, learner_samples=0, max_power_kw=6.0, cop=3.0, plan_power_kw=1.0,
+        measured_heat_kw=4.0, interval_start=start))[0])
+    return si.samples[0].power_kw, si.samples[0].measured
+
+
+_hm_ax = {(m, s): _hm_axis(m, s) for m in range(5, 125, 5) for s in (False, True)}
+R.check("sysid's pairing window is half the cycle in force: at every interval a skipped step's sample keeps "
+        "its estimate and a taken step's is booked",
+        len(_hm_ax) == 48 and all(v == ((3.0, False) if s else (4.0, True)) for (_m, s), v in _hm_ax.items()),
+        str({k: v for k, v in _hm_ax.items() if v != ((3.0, False) if k[1] else (4.0, True))}))
+_hm_vm = _hm_sysid._candidate_model(0.2, 3.0, 0.3, 8.0, 1.0, _hm_tm.ThermalParameters(mixing_valve_mode="manual"))
+_hm_vs0 = _hm_sysid._held_state(_hm_vm, 20.0, 0.0)
+# A COP that pays the lift: 3.0 at the outdoor reading, 2.0 at the tank's flow.
+# The default law reads no flow here, where the flag changes nothing.
+_hm_vm.compute_cop = lambda outdoor, humidity=None, flow_temp=None: 3.0 if flow_temp is None else 2.0
+_d_est = _hm_sysid._valve_drive(_hm_vm, _hm_vs0, 3.0, 0.0, 0.25)
+_d_meas = _hm_sysid._valve_drive(_hm_vm, _hm_vs0, 3.0, 0.0, 0.25, True)
+_d_ref = _hm_vm.simulate_step(_hm_vs0, electrical_power=3.0 / _hm_vm.compute_cop(0.0), outdoor_temp=0.0,
+                              dt_hours=0.25, measured_heat_kw=3.0)
+R.check(
+    "a flagged sample charges the throttled tank with its metered heat; an unflagged one keeps today's COP division",
+    _d_meas == _d_ref and _d_est == _hm_sysid._valve_drive(_hm_vm, _hm_vs0, 3.0, 0.0, 0.25)
+    and _d_meas.buffer_tank_temperature > _d_est.buffer_tank_temperature,
+    f"{_d_meas.buffer_tank_temperature} {_d_est.buffer_tank_temperature}",
+)
+
+# Carry 3: the house meter does not widen measured_heat, so the COP learner's
+# readers stay where P1 left them. MeasuredCop._admits at this head: the house
+# meter's install is admitted (True, as at the base), P1's flow-heat install
+# is not (False at both ends), the one-probe twin is (True at both ends).
+from heatpump_optimizer import accuracy as _hm_acc  # noqa: E402
+_HM_PW = {_hm_c.CONF_POWER_ENTITY: "sensor.p"}
+_hm_house_cfg = {**_HM_PW, _HF: "sensor.hf", _HS: "sensor.hs", _HR: "sensor.hr"}
+_hm_flow_cfg = {**_HM_PW, _hm_c.CONF_FLOW_METER_ENTITY: "sensor.f", _hm_c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.s",
+                _hm_c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.r"}
+_hm_one = {k: v for k, v in _hm_flow_cfg.items() if k != _hm_c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY}
+_hm_admits = [_hm_acc.MeasuredCop._admits(_hm_acc.ASK_UNOBTAINABLE, object(), _hm_tm.probe_install(c).measured_heat)
+              for c in (_hm_house_cfg, _hm_flow_cfg, _hm_one)]
+R.check("carry 3: _admits reads the house meter's install True, P1's flow-heat install False, the one-probe twin True",
+        _hm_admits == [True, False, True], str(_hm_admits))
+# The stored latch (check B, ruling 38f909719a: keep today's ScaleProbe.reset).
+# A stored does_not_follow loads with the restore due. On a measured-heat
+# install the cycle's reset(True) drops it: no scale is owed, and the stored
+# COP scale stays until heat folds walk it. The estimate twin keeps it.
+_hm_latch = _hm_acc.ScaleProbe.from_dict({"scale_response": "does_not_follow"})
+_hm_due = _hm_latch.restore_due
+_hm_latch.reset(_hm_tm.probe_install(_hm_flow_cfg).measured_heat)
+_hm_twin = _hm_acc.ScaleProbe.from_dict({"scale_response": "does_not_follow"})
+_hm_twin.reset(_hm_tm.probe_install(_hm_one).measured_heat)
+R.check(
+    "carry 3: a stored does_not_follow on a measured-heat install owes no scale after the reset (the stored scale "
+    "stands); on the estimate twin the configured scale is restored",
+    _hm_due and _hm_latch.owed_scale(lambda: 1.0, _HM_NOW) is None and _hm_latch.owed is None
+    and _hm_twin.owed_scale(lambda: 1.0, _HM_NOW) == 1.0,
+)
+
+# D12 rows on the reached axes the grid above leaves. A hybrid source in
+# series: store share plus source sum to the metered mean, the source booked
+# and moving down with it (below the return it also warms the store). The R3
+# two-tank 4-way plant with a wood tank. The DHW wood coil, applied in the
+# trajectory loop and never in simulate_step: the metered step is identical
+# with the coil on and off.
+_hm_src = _hm_vs.SourceStep(capacity_kw=float("inf"), hold_temp_c=None, design_spread_k=5.0)
+for _label, _kw in (("one zone", {}), ("two zones", {"two_zone_enabled": True})):
+    _hm_m, _hm_s = _hm_model(300.0, **_kw)
+    _hm_cool = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                                   buffer_tank_temperature=26.0, upper_floor_temperature=20.0)
+    _hm_m.simulate_step(_hm_cool, 1.0, 0.0, source=_hm_src)
+    _m0, _src0 = _hm_m._step_emitter_kwh / _HM_DT, _hm_m._step_source_kw
+    # The store's share per sub-step, read where the valve law returns it
+    # (lift_delivery). The _step_emitter_kwh ledger is what metered_step
+    # converges on. A ledger dropping the source's kW would converge the
+    # store alone onto the metered kW, over-delivering by the source's.
+    _hm_lifts = []
+    _hm_lift0 = _hm_tm.lift_delivery
+
+    def _hm_lift(*a, **k):
+        out = _hm_lift0(*a, **k)
+        _hm_lifts.append(out[0] + out[1])
+        return out
+
+    _hm_tm.lift_delivery = _hm_lift
+    try:
+        _hm_m.simulate_step(_hm_cool, 1.0, 0.0, source=_hm_src, house_heat_kw=0.6 * _m0)
+    finally:
+        _hm_tm.lift_delivery = _hm_lift0
+    _m1, _src1 = _hm_m._step_emitter_kwh / _HM_DT, _hm_m._step_source_kw
+    _hm_n = _hm_m._substeps_and_loss(0.0, 0.0, _HM_DT)[0]
+    _hm_store1 = sum(_hm_lifts[-_hm_n:]) / _hm_n
+    R.check(f"hybrid source on, {_label}: the store's and the source's heat sum to the metered mean, the source booked",
+            _src0 > 0.0 and abs(_m1 / (0.6 * _m0) - 1.0) <= 1e-4 and 0.0 < _src1 < _src0,
+            f"m0={_m0:.4f} src0={_src0:.4f} m1={_m1:.4f} src1={_src1:.4f} {_hm_m._step_house}")
+    if _kw:  # lift_delivery is the two-zone valve law's; the single-zone step books its ledger apart
+        R.check("hybrid source on, two zones: the forced pass's store delivery (lift_delivery) plus "
+                "_step_source_kw equals house_heat_kw, read apart from the emitter ledger",
+                len(_hm_lifts) % _hm_n == 0 and len(_hm_lifts) >= 2 * _hm_n
+                and abs((_hm_store1 + _src1) / (0.6 * _m0) - 1.0) <= 1e-4,
+                f"n={_hm_n} calls={len(_hm_lifts)} store1={_hm_store1:.4f} src1={_src1:.4f} house={0.6 * _m0:.4f}")
+# The cycle's cooling argument (coordinator._update_current_state's
+# observe_water call): a pump in a cooling mode refuses the house meter's
+# reading, which read_house_heat_kw does only when the coordinator passes the
+# arbiter's cooling mode. Driven through the real cycle, the mode select at
+# cool and, as the null control, at heat.
+import asyncio as _hm_aio  # noqa: E402
+
+from harness import FakeEntry as _HmEntry, FakeHass as _HmHass  # noqa: E402
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _HmCoord  # noqa: E402
+
+
+def _hm_cycle_house_kw(mode):
+    hass = _HmHass({"sensor.indoor": FakeState("21.4"), "sensor.outdoor": FakeState("-3.0"),
+                    "select.mode": FakeState(mode), "sensor.hflow": FakeState("15.0", unit="L/min"),
+                    "sensor.hsup": FakeState("35.0", unit="°C"), "sensor.hret": FakeState("30.0", unit="°C")})
+    coord = _HmCoord(hass, _HmEntry(data={
+        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
+        "heat_pump_mode_entity": "select.mode", _HF: "sensor.hflow", _HS: "sensor.hsup", _HR: "sensor.hret"}))
+    _hm_aio.run(coord._update_current_state())
+    return coord._flow_bias.house_heat_kw
+
+
+_hm_cyc = {m: _hm_cycle_house_kw(m) for m in ("heat", "cool")}
+R.check("the cycle refuses the house meter's heat while the pump reads a cooling mode "
+        "(null control: in heat the same sensors fold 15 L/min over 5 K)",
+        _hm_cyc["cool"] is None and _hm_cyc["heat"] is not None and abs(_hm_cyc["heat"] - 5.22) < 0.01,
+        f"{_hm_cyc}")
+_hm_r3 = dict(two_zone_enabled=True, wood_tank_configured=True, topology_layout_override="two_tank_4way",
+              wood_tank_volume=500.0)
+_hm_m, _ = _hm_model(200.0, **_hm_r3)
+_hm_s3w = _hm_tm.ThermalState(room_temperature=20.0, slab_temperature=24.0, outdoor_temperature=0.0,
+                              buffer_tank_temperature=45.0, upper_floor_temperature=20.0, wood_tank_temperature=60.0)
+_hm_m.simulate_step(_hm_s3w, 1.0, 0.0)
+_m0 = _hm_m._step_emitter_kwh / _HM_DT
+_hm_out3 = _hm_m.simulate_step(_hm_s3w, 1.0, 0.0, house_heat_kw=0.8 * _m0)
+R.check("R3, two tanks behind a 4-way valve: the emitters' mean equals the metered kW, each tank above its zone",
+        _hm_m.params.two_tank_modelled and abs(_hm_m._step_emitter_kwh / _HM_DT / (0.8 * _m0) - 1.0) <= 1e-4
+        and _hm_out3.buffer_tank_temperature >= _hm_out3.slab_temperature,
+        f"{_hm_m._step_house} two_tank={_hm_m.params.two_tank_modelled}")
+_hm_coil = []
+for _on in (False, True):
+    _hm_m, _ = _hm_model(200.0, dhw_wood_coil_enabled=_on, **_hm_r3)
+    _hm_coil.append((_hm_m.simulate_step(_hm_s3w, 1.0, 0.0, house_heat_kw=2.0), _hm_m._step_house))
+R.check("the DHW wood coil is unreached by the replay: the metered R3 step is identical with it on and off",
+        _hm_coil[0] == _hm_coil[1])
+
+# The throttled rollout the fit reads (sysid._path_error -> _simulate_slab_path
+# -> _valve_drive) carries each sample's flag: under a COP that pays the lift,
+# the same series flagged measured rolls out differently from the estimate.
+_hm_tz = _hm_tm.ThermalParameters(mixing_valve_mode="manual")
+_hm_series = (np.array([20.0, 20.1, 20.3, 20.4, 20.5, 20.6, 20.6]), np.zeros(7), np.array([1.0, 3.0, 3.0, 3.0, 3.0, 0.0, 0.0]),
+              np.full(6, 0.25))
+_hm_real_cop = _hm_tm.ThermalModel.compute_cop
+_hm_tm.ThermalModel.compute_cop = lambda self, outdoor, humidity=None, flow_temp=None: 3.0 if flow_temp is None else 2.0
+try:
+    _hm_x = np.array([np.log(0.2), np.log(3.0), 0.3])
+    _hm_err = [_hm_sysid._path_error(*_hm_series, np.full(7, flag), (8.0, 1.0), _hm_tz)(_hm_x) for flag in (False, True)]
+finally:
+    _hm_tm.ThermalModel.compute_cop = _hm_real_cop
+R.check("the fit's throttled rollout charges a flagged sample's metered heat: its path differs from the estimate's",
+        not np.array_equal(_hm_err[0], _hm_err[1]), f"{_hm_err[0][-1]} {_hm_err[1][-1]}")
+
+# The direct-slab layout: only the radiators' water passes a house meter, so the
+# keyword is not read there (and the options flow refuses the key).
+_hm_m, _hm_s = _hm_model(300.0, two_zone_enabled=True, topology_layout_override="valve_upper_direct_slab")
+_a = _hm_m.simulate_step(_hm_s, 1.0, 0.0)
+_b = _hm_m.simulate_step(_hm_s, 1.0, 0.0, house_heat_kw=7.0)
+R.check("valve upper, direct slab: the house meter is not read",
+        _hm_m.params.slab_fed_direct and _a == _b and _hm_m._step_house == _hm_vs.MeteredStep(), str(_hm_m._step_house))
+# The pump-loop probe warning: logged where a valve or a probed buffer separates
+# the loops, silent on a direct plant and for probes of the house's own water.
+import logging as _hm_logging  # noqa: E402
+
+
+class _HmLog(_hm_logging.Handler):
+    def __init__(self):
+        super().__init__()
+        self.seen = []
+
+    def emit(self, record):
+        self.seen.append(record.getMessage())
+
+
+def _hm_warned(page, current):
+    h = _HmLog()
+    log = _hm_logging.getLogger(_hm_fm.__name__)
+    log.addHandler(h)
+    try:
+        _hm_fm.house_meter_page(page, current)
+    finally:
+        log.removeHandler(h)
+    return any("heat pump loop probe" in m for m in h.seen)
+
+
+_hm_pump_in = {_HF: "sensor.f", _HS: "sensor.hps", _HR: "sensor.x"}
+R.check(
+    "a pump-loop probe in a house slot is warned about behind a valve or probed buffer, never on a direct plant or for "
+    "the house's own probes",
+    _hm_warned(_hm_pump_in, _HM_V) and _hm_warned(_hm_pump_in, _hm_nov) and not _hm_warned(_hm_pump_in, _hm_dir)
+    and not _hm_warned({_HF: "sensor.f", _HS: "sensor.vout", _HR: "sensor.x"}, _HM_V),
+)
+
+# Boundaries: a flow exactly at the run floor is water moving; a modelled zero
+# with nothing metered is not "unforced" (no heat was fabricated or refused);
+# the rollout's series carries each sample's flag as its fifth column.
+R.check("a house flow exactly at MIN_RUN_FLOW_KG_S reads heat, not the circuit-off 0 kW",
+        (_hm_fm.read_house_heat_kw(*_hm_reader(flow=repr(_hm_fm.MIN_RUN_FLOW_KG_S), unit="kg/s")) or 0.0) > 0.0)
+_hm_m, _hm_s = _hm_model(300.0)
+_hm_m.simulate_step(_hm_cold, 0.0, 0.0, house_heat_kw=0.0)
+R.check("a modelled zero with 0 kW metered leaves nothing unforced", _hm_m._step_house == _hm_vs.MeteredStep(0.0, False),
+        str(_hm_m._step_house))
+_hm_ser = _hm_sysid._slab_series([_hm_sysid.SysIdSample(_HM_NOW + timedelta(minutes=10 * i), 20.0, 0.0, 1.0,
+                                                         _hm_sysid.PHASE_STEP, i % 2 == 0) for i in range(7)])
+R.check("the rollout's series carries each sample's measured flag",
+        _hm_ser is not None and list(_hm_ser[4]) == [True, False, True, False, True, False, True])
+
+R.section("R11-OWNER-FLOW-METER-HEAT-P2: the coordinator passes the house meter and the measured heat")
+# The coordinator computes nothing: the flow-bias holder's house kW reaches
+# _replay_step through the one interval replay (_replay_interval reads it on
+# the loop) for both fabric learners and the slab propagation, and the
+# pump's measured heat reaches sysid's booking (step_detached).
+from heatpump_optimizer import coordinator as _hw_cm  # noqa: E402
+from plants import _t2_coord as _hw_coord  # noqa: E402
+
+_hw_calls = []
+_hw_real = (_hw_cm._replay_step, _hw_cm._replay_interval, _hw_cm.draw_range.space_draw_kw)
+
+
+def _hw_step(*args):
+    _hw_calls.append(("step", args[-1]))
+    return _hw_real[0](*args)
+
+
+async def _hw_interval(coord, *args):
+    _hw_calls.append((args[5], "replay"))
+    return await _hw_real[1](coord, *args)
+
+
+_hw_c = _hw_coord()
+_hw_c._flow_bias.house_heat_kw = 2.5
+_hw_t0 = _hw_cm.dt_util.now()
+_hw_cm._replay_step, _hw_cm._replay_interval = _hw_step, _hw_interval
+_hw_cm.draw_range.space_draw_kw = lambda *a, **k: 2.0
+try:
+    asyncio.run(_hw_cm._replay_fabric(_hw_c, _hw_cm.FabricInterval(
+        _hw_c._current_state, _hw_t0 - timedelta(minutes=15), _hw_t0, 0.25, 1.0), None, "House heat loss"))
+    _hw_fabric = list(_hw_calls)
+    _hw_calls.clear()
+    asyncio.run(_hw_cm._propagated_slab(_hw_c, _hw_c._current_state, _hw_t0 - timedelta(minutes=15)))
+    _hw_slab = list(_hw_calls)
+finally:
+    _hw_cm._replay_step, _hw_cm._replay_interval, _hw_cm.draw_range.space_draw_kw = _hw_real
+R.check("the house meter's kW reaches a fabric learner's replay step as given",
+        ("House heat loss", "replay") in _hw_fabric and ("step", 2.5) in _hw_fabric, str(_hw_fabric))
+R.check("and the unsensed slab's propagation, which replays the same interval",
+        ("Slab estimate", "replay") in _hw_slab and ("step", 2.5) in _hw_slab, str(_hw_slab))
+
+
+async def _hw_no_process(hass, fn, *args):
+    raise _hw_cm.ProcessWorkerUnavailable("features_model: executor route")
+
+
+_hw_host = _hw_coord()
+_hw_sid = _hw_host._sysid
+_hw_sid.arm(_hw_t0)
+_hw_sid.phase, _hw_sid.phase_started = _tr_sysid.PHASE_SETTLING, _hw_t0
+_hw_sid._baseline_temp = _hw_host._current_state.room_temperature
+_hw_sid.samples = [_tr_sysid.SysIdSample(_hw_t0, _hw_host._current_state.room_temperature, 0.0, 1.0,
+                                         _tr_sysid.PHASE_SETTLING)]
+_hw_saved = (_hw_cm._await_process, _hw_cm._interval_measured_heat_kw, _tr_sysid.hold_reason,
+             _tr_sysid.sweep_hold_reason)
+_hw_cm._await_process, _hw_cm._interval_measured_heat_kw = _hw_no_process, lambda c: 4.2
+_tr_sysid.hold_reason = _tr_sysid.sweep_hold_reason = lambda *a, **k: None
+try:
+    # The heat-energy meter's cycle is the interval the measured heat is
+    # attributed over; its start is the time sysid's last sample began.
+    _hw_cm.heat_energy.meter_of(_hw_host).cycle = (_hw_t0, _hw_t0 + timedelta(minutes=30))
+    asyncio.run(_hw_host._run_system_identification(np.array([1.0])))
+finally:
+    (_hw_cm._await_process, _hw_cm._interval_measured_heat_kw, _tr_sysid.hold_reason,
+     _tr_sysid.sweep_hold_reason) = _hw_saved
+_hw_first = _hw_host._sysid.samples[0]
+R.check("the interval's measured heat reaches sysid's booking: the sample it began at reads it, flagged",
+        _hw_first.power_kw == 4.2 and _hw_first.measured, f"{_hw_host._sysid.samples[:2]} phase={_hw_host._sysid.phase}")
+
 sys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 50ca6150ee..1a121f954c 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -4232,12 +4232,16 @@ _rc_m3 = {
     "long hot water": _rc_served(_rc_rec(), "11:45:00", ("space", _rc_t("11:40:00")), duty="dhw", plan=_rc_short),
     "short hot water": _rc_served(_rc_rec(), "11:52:00", ("space", _rc_t("11:40:00")), duty="dhw", plan=_rc_short),
     "future start": _rc_served(_rc_rec(), "11:54:13", ("dhw", _rc_t("11:58:00"))),
+    # Unguarded, heating from 11:58 would keep the 8-min rest of hot water out, as "short hot water" does.
+    "future start, short hot water": _rc_served(_rc_rec(), "11:52:00", ("space", _rc_t("11:58:00")), duty="dhw",
+                                                plan=_rc_short),
     "m8 dhw_min 0": _rc_served(_rc_rec(), "11:54:13", _RC_CHARGE, cfg={**_ML_ON, "mode_leg_dhw_min_minutes": 0}),
 }
 R.check(
     "#3529 m3/m8: observed heating has no mode before it and keeps 0 min, so a 15-min hot-water step is entered "
     "and an 8-min rest is not; a start ahead of now, or dhw_min 0, keeps nothing",
-    _rc_m3 == {"long hot water": "dhw", "short hot water": "space", "future start": "space", "m8 dhw_min 0": "space"},
+    _rc_m3 == {"long hot water": "dhw", "short hot water": "space", "future start": "space",
+               "future start, short hot water": "dhw", "m8 dhw_min 0": "space"},
     str(_rc_m3),
 )
 # s1: a planned hot-water step the pump is already serving is the plan's own leg: not backdated, not bound.
@@ -4409,4 +4413,344 @@ R.check(
     str(_rc_shares),
 )
 
+# --- heat price per plan step (#4167, requested by rasenschachmatt) -----------
+R.section("the plan publishes each step's heat price: its price over the COP it planned (#4167)")
+
+from plants import (  # noqa: E402
+    _HP_MAP, _HP_STEPS, _HP_T0, _HpDhwPlanner, _HpTM, _HpTP, _hp, _hp_coord, _hp_learned_derate, _hp_mode,
+    _hp_replace, _hp_sim_cops, _hp_solve, _hp_weather,
+)
+
+
+_hp_hum = np.full(96, 92.0)
+_hp_cases = {
+    "nameplate law": _hp_solve(),
+    "performance map": _hp_solve(_HpTP.from_config({"heat_pump_cop_map": _HP_MAP})),
+    "learned scale 0.8": _hp_solve(cop_scale=0.8),
+    "valve, flow-priced COP": _hp_solve(mixing_valve_mode="manual", cop_flow_carnot=True),
+    "two zones": _hp_solve(two_zone_enabled=True),
+    "humidity forecast": _hp_solve(humidity=_hp_hum, ambient_humidity=None),
+    "humidity forecast, learned defrost derate": _hp_solve(
+        humidity=_hp_hum, ambient_humidity=None, defrost_derate=_hp_learned_derate()),
+}
+_hp_mismatch = {}
+for _hp_name, (_hp_m, _hp_r, _hp_w) in _hp_cases.items():
+    _hp_h = _hp_hum if _hp_name.startswith("humidity forecast") else None
+    for _hp_i in _HP_STEPS:
+        _hp_flow, _hp_seen = _hp_sim_cops(_hp_m, _hp_r, _hp_w, _hp_i, _hp_h)
+        if not _hp_seen or (_hp_flow, _hp_r.space_cop[_hp_i]) != _hp_seen[0]:
+            _hp_mismatch[(_hp_name, _hp_i)] = (_hp_r.space_cop[_hp_i], _hp_seen[:1])
+R.check(
+    "each published space COP is the first COP the simulator prices that step at, under every COP source,"
+    " a valve, two zones and a humidity forecast (#4167)",
+    not _hp_mismatch and all(len(r.space_cop) == 96 for _m, r, _w in _hp_cases.values()),
+    str(_hp_mismatch),
+)
+_hp_np = _hp_cases["nameplate law"][1].space_cop
+R.check(
+    "a humidity forecast moves the published space COP only through a learned defrost derate: with one it"
+    " differs from the nameplate law, without one it equals it (#4201 verdict 56ec2387; null control)",
+    _hp_cases["humidity forecast, learned defrost derate"][1].space_cop != _hp_np
+    and _hp_cases["humidity forecast"][1].space_cop == _hp_np,
+    str({k: _hp_cases[k][1].space_cop[:2] for k in ("nameplate law", "humidity forecast",
+                                                     "humidity forecast, learned defrost derate")}),
+)
+R.check(
+    "the COP source moves the published COP: map, learned scale and flow-priced valve each differ from the"
+    " nameplate law (#4167 perturbation)",
+    all(_hp_cases[k][1].space_cop != _hp_np for k in ("performance map", "learned scale 0.8", "valve, flow-priced COP")),
+    str({k: v[1].space_cop[:2] for k, v in _hp_cases.items()}),
+)
+
+# Sub-steps: a small store behind a valve splits each step; the published
+# figure is the first sub-step's, and the residual against the step mean is
+# measured here, not asserted away.
+_hp_sm, _hp_sr, _hp_sw = _hp_solve(mixing_valve_mode="manual", cop_flow_carnot=True, buffer_tank_volume=20.0)
+_hp_nsub = _hp_sm._substeps_and_loss(float(_hp_sw[1][0]), float(_hp_sw[2][0]), 0.25)[0]
+_hp_res = []
+for _hp_i in _HP_STEPS:
+    _hp_flow, _hp_seen = _hp_sim_cops(_hp_sm, _hp_sr, _hp_sw, _hp_i)
+    _hp_cops = [c for _f, c in _hp_seen]
+    _hp_res.append(((_hp_flow, _hp_sr.space_cop[_hp_i]) == _hp_seen[0], abs(_hp_cops[0] - sum(_hp_cops) / len(_hp_cops))))
+print(f"  heat price sub-steps: n_sub={_hp_nsub}, max |first - mean| COP={max(r for _e, r in _hp_res):.4f}")
+R.check(
+    "with sub-steps the published COP is the first sub-step's (#4167)",
+    _hp_nsub > 1 and all(e for e, _r in _hp_res),
+    f"n_sub={_hp_nsub} {_hp_res}",
+)
+
+_hp_dm, _hp_dr, _hp_dw = _hp_solve(dhw_enabled=True)
+_hp_prof = _HpDhwPlanner(_hp_dm, _DspCfg(horizon_hours=24, time_step_minutes=15), None, None)._dhw_cop_profile(
+    np.asarray(_hp_dr.outdoor_temps), np.asarray(_hp_dr.dhw_temp_trajectory[:-1]), None)
+R.check(
+    "the published hot-water COP is the planner's own profile at the published tank trajectory (#4167)",
+    len(_hp_dr.dhw_cop) == 96 and _hp_dr.dhw_cop == [float(c) for c in _hp_prof],
+    f"{_hp_dr.dhw_cop[:3]} vs {list(_hp_prof[:3])}",
+)
+_hp_combi = _hp_solve(dhw_enabled=True, dhw_combi_tank_enabled=True, combi_potable_volume_l=2.0, mixing_valve_mode="manual", buffer_tank_volume=300.0)[1]
+R.check(
+    "no hot-water channel publishes no hot-water COP; a combi store publishes none either (#4167)",
+    _hp_np and _hp_cases["nameplate law"][1].dhw_cop == []
+    and _hp.dhw_cops(None, np.zeros(4), None, np.full(5, 50.0), 0.3) == []
+    and _hp.dhw_cops(None, np.zeros(4), None, None, None) == []
+    and _hp_combi.combi_dhw_fraction is not None and _hp_combi.dhw_cop == [] and len(_hp_combi.space_cop) == 96,
+    f"{_hp_cases['nameplate law'][1].dhw_cop[:2]} combi={_hp_combi.combi_dhw_fraction} {_hp_combi.dhw_cop[:2]}",
+)
+R.check(
+    "a throttled plan without a tank trajectory publishes no space COP, never a guessed flow (#4167)",
+    _hp.space_cops(_hp_cases["valve, flow-priced COP"][0], np.zeros(3), [None] * 3, None) == []
+    and len(_hp.space_cops(_hp_cases["nameplate law"][0], np.zeros(3), [None] * 3, None)) == 3,
+    "",
+)
+
+_hp_dplan = _HpDhwPlanner(_hp_dm, _DspCfg(horizon_hours=24, time_step_minutes=15), None, None)
+R.check(
+    "a tank trajectory exactly one entry per step is enough for both channels' COPs (#4167)",
+    len(_hp.space_cops(_hp_cases["valve, flow-priced COP"][0], np.zeros(4), [None] * 4, np.full(4, 40.0))) == 4
+    and len(_hp.dhw_cops(_hp_dplan, np.zeros(4), None, np.full(4, 50.0), None)) == 4,
+    "",
+)
+
+_hp_g = _hp.heat_prices([2.0, -0.5, 0.0, None, 1.0, 1.0, 1.0], [4.0, 2.0, 3.0, 3.0, float("nan"), 0.0], 8, False)
+R.check(
+    "heat price: price over COP to 3 decimals, sign kept; None on a missing price, a non-finite or"
+    " non-positive COP, and past either list (#4167)",
+    _hp_g == [0.5, -0.25, 0.0, None, None, None, None, None]
+    and _hp.heat_prices([1.0, 1.0], [3.0, 0.5], 2, False) == [0.333, 2.0],
+    str(_hp_g),
+)
+R.check(
+    "while the pump reads cooling every heat price is None (#4167)",
+    _hp.heat_prices([1.0, 2.0], [3.0, 3.0], 2, True) == [None, None],
+    "",
+)
+
+# Views: the rows carry the finished price; the coordinator divides nothing else.
+_hp_c = _hp_coord()
+_hp_v = _hp_c._build_plan_views(_hp_dr)
+_hp_rows = _hp_v["space_plan"]["forecast"], _hp_v["dhw_plan"]["forecast"]
+R.check(
+    "each space and hot-water forecast row carries price over that channel's planned COP (#4167)",
+    [r["heat_price"] for r in _hp_rows[0]] == [round(p / c, 3) for p, c in zip(_hp_dr.prices, _hp_dr.space_cop)]
+    and [r["heat_price"] for r in _hp_rows[1]] == [round(p / c, 3) for p, c in zip(_hp_dr.prices, _hp_dr.dhw_cop)],
+    str([r["heat_price"] for r in _hp_rows[0][:3]]),
+)
+_hp_nodhw = _hp_c._build_plan_views(_hp_cases["nameplate law"][1])
+_hp_short = _hp_c._build_plan_views(_hp_replace(_hp_dr, price_known=[False] * 10, pv_surplus=[1.0] * 10))
+R.check(
+    "past a short price_known or pv_surplus list a row reads known and no surplus, never an error (#4167 views fold)",
+    [r["price_known"] for r in _hp_short["space_plan"]["forecast"]] == [False] * 10 + [True] * 86
+    and [r["pv_surplus"] for r in _hp_short["space_plan"]["forecast"]] == [1.0] * 10 + [None] * 86
+    and [r["price_known"] for r in _hp_short["dhw_plan"]["forecast"]] == [False] * 10 + [True] * 86,
+    "",
+)
+R.check(
+    "without a hot-water channel the hot-water rows' heat price is None and the space rows' is valued (#4167)",
+    all(r["heat_price"] is None for r in _hp_nodhw["dhw_plan"]["forecast"])
+    and all(r["heat_price"] is not None for r in _hp_nodhw["space_plan"]["forecast"]),
+    "",
+)
+# Through the published payload, so the caller's cooling read is what is pinned.
+_hp_c._optimization_result = _hp_dr
+_hp_heat = _hp_c._build_data_dict()
+_hp_c._pump_signals = _hp_replace(_hp_c._pump_signals, mode=_hp_mode.capability("cooling"))
+_hp_cool = _hp_c._build_data_dict()
+R.check(
+    "while the pump's mode reads cooling, no published row carries a heat price; heating mode does (#4167)",
+    _hp_mode.capability("cooling").cooling
+    and all(r["heat_price"] is None for k in ("space_plan", "dhw_plan") for r in _hp_cool[k]["forecast"])
+    and all(r["heat_price"] is not None for k in ("space_plan", "dhw_plan") for r in _hp_heat[k]["forecast"]),
+    str([r["heat_price"] for r in _hp_cool["space_plan"]["forecast"][:3]]),
+)
+
+# Price source: steps priced from the learned prior are valued like any other;
+# negative prices keep their sign.
+_hp_known = [True] * 32 + [False] * 64
+_hp_pm, _hp_pr, _hp_pw = _hp_solve(price_known=_hp_known)
+_hp_pv = _hp_coord()._build_plan_views(_hp_pr)["space_plan"]["forecast"]
+R.check(
+    "a step priced from the learned prior carries a heat price, marked by its row's price_known (#4167)",
+    all(r["heat_price"] is not None for r in _hp_pv) and [r["price_known"] for r in _hp_pv] == _hp_known,
+    "",
+)
+_hp_sun = np.where(np.arange(96) % 96 >= 40, 3.0, 0.0) * (np.arange(96) < 64)
+_hp_vm, _hp_vr, _hp_vw = _hp_solve(pv_surplus=_hp_sun)
+_hp_vv = _hp_coord()._build_plan_views(_hp_vr)["space_plan"]["forecast"]
+_hp_cov = [(r, p, c) for r, p, c in zip(_hp_vv, _hp_vr.prices, _hp_vr.space_cop) if (r["pv_surplus"] or 0) > 0]
+R.check(
+    "a step PV surplus covers carries the import price over its COP, not the export price (#4167)",
+    len(_hp_cov) == 24 and all(r["heat_price"] == round(p / c, 3) for r, p, c in _hp_cov),
+    str([(r["pv_surplus"], r["heat_price"]) for r, _p, _c in _hp_cov[:3]]),
+)
+_hp_nm, _hp_nr, _hp_nw = _hp_solve(profile="summer_negative")
+_hp_nv = _hp_coord()._build_plan_views(_hp_nr)["space_plan"]["forecast"]
+R.check(
+    "a negative price gives a negative heat price (#4167)",
+    any(p < 0 for p in _hp_nr.prices)
+    and all((r["heat_price"] < 0) == (p < 0) for r, p in zip(_hp_nv, _hp_nr.prices) if p != 0),
+    str([(p, r["heat_price"]) for r, p in zip(_hp_nv, _hp_nr.prices)][:4]),
+)
+
+# The view divides the unrounded plan price, not the row's 2-decimal one: a
+# price 0.0049 off a cent moves the 3-decimal quotient on some step.
+_hp_fine = _hp_replace(_hp_dr, prices=[p + 0.0049 for p in _hp_dr.prices])
+_hp_fv = _hp_coord()._build_plan_views(_hp_fine)["space_plan"]["forecast"]
+_hp_fine_rows = list(zip(_hp_fv, _hp_fine.prices, _hp_fine.space_cop))
+R.check(
+    "a row's heat price divides the plan's unrounded price, not the row's rounded one (#4201 price_rounded_view)",
+    all(r["heat_price"] == round(p / c, 3) for r, p, c in _hp_fine_rows)
+    and any(round(p / c, 3) != round(r["price"] / c, 3) for r, p, c in _hp_fine_rows),
+    str([(r["price"], p, r["heat_price"]) for r, p, c in _hp_fine_rows[:3]]),
+)
+
+# --- D12 combination matrix of the heat price's COP inputs (#4201 verdict 56ec2387) ---
+# Rule: the installs are every combination (2^k) of the
+# dev/audit/config/supported_installs.json axes whose `present` config moves a
+# ThermalParameters field. Each is crossed with every optional COP input the
+# plan's laws read. Those inputs are the COP source (nameplate, a map declaring
+# defrost, one declaring none, a learned scale, a weather-curve lift with a
+# learned bias), the defrost derate (none, learned) and humidity (absent,
+# configured ambient, forecast). The rest reach no COP, asserted below: axes,
+# control levels and invariants moving no parameter; PV surplus, price source
+# and sign, and cooling act on the price side, pinned by the checks above.
+R.section("D12: the published COPs over every supported install crossed with each optional COP input (#4201)")
+
+import dataclasses as _hpx_dc  # noqa: E402
+import itertools as _hpx_it  # noqa: E402
+from pathlib import Path as _HpxPath  # noqa: E402
+
+from heatpump_optimizer import const as _hpx_const, mixing_valve as _hpx_mv  # noqa: E402
+
+_hpx_reg = json.loads((_HpxPath(__file__).resolve().parents[1] / "dev/audit/config/supported_installs.json").read_text())
+
+
+def _hpx_cfg(keys):
+    return {getattr(_hpx_const, k): v for k, v in keys.items()}
+
+
+_hpx_base = _HpTP.from_config({})
+_hpx_reach = [a for a in _hpx_reg["axes"] if _HpTP.from_config(_hpx_cfg(a["present"])) != _hpx_base]
+_hpx_inert = ([_hpx_cfg(a["present"]) for a in _hpx_reg["axes"] if a not in _hpx_reach]
+              + [_hpx_cfg(a.get("absent_also", {})) for a in _hpx_reg["axes"]]
+              + [_hpx_cfg(v) for v in _hpx_reg["control"]["levels"].values()]
+              + [_hpx_cfg(v) for v in _hpx_reg["invariant"]])
+R.check(
+    "census precondition: every supported-install axis, control level and invariant either moves a"
+    " ThermalParameters field and is crossed below, or moves none and so reaches no COP (#4201)",
+    {a["id"] for a in _hpx_reach} >= {"dhw", "valve", "buffer", "two_zone"}
+    and all(_HpTP.from_config(c) == _hpx_base for c in _hpx_inert),
+    str([a["id"] for a in _hpx_reach]),
+)
+
+_hpx_out, _hpx_wind, _hpx_rain, _hpx_sun = _hp_weather("winter_cold", _HP_T0)
+_hpx_n = len(_hpx_out)
+_hpx_buf = np.linspace(35.0, 45.0, _hpx_n + 1)
+_hpx_dhw_t = np.linspace(45.0, 55.0, _hpx_n + 1)
+_hpx_der = _hp_learned_derate()
+_hpx_map = _HpTP.from_config({"heat_pump_cop_map": _HP_MAP}).cop_map
+_HPX_SRC = {
+    "nameplate": ({}, {}),
+    "map, defrost declared": ({"heat_pump_cop_map": _HP_MAP}, {}),
+    "map, no defrost": ({"heat_pump_cop_map": _HP_MAP}, {"cop_map": _hpx_dc.replace(_hpx_map, includes_defrost=False)}),
+    "learned scale 0.8": ({}, {"cop_scale": 0.8}),
+    "curve lift, learned bias 15 K": ({_hpx_const.CONF_FLOW_CURVE_COP_ENABLED: True}, {"flow_curve_bias": 15.0}),
+}
+_HPX_HUM = {"absent": (None, None), "ambient": (92.0, None), "forecast": (None, np.full(_hpx_n, 92.0))}
+_HPX_DER = {"none": None, "learned": _hpx_der}
+_hpx_cells, _hpx_disagree = {}, []
+for _hpx_bits in _hpx_it.product((0, 1), repeat=len(_hpx_reach)):
+    _hpx_ic = {}
+    for _b, _a in zip(_hpx_bits, _hpx_reach):
+        if _b:
+            _hpx_ic.update(_hpx_cfg(_a["present"]))
+    for _hpx_s, (_hpx_sc, _hpx_sf) in _HPX_SRC.items():
+        _hpx_p0 = _HpTP.from_config({**_hpx_ic, **_hpx_sc})
+        for (_hpx_d, _hpx_dv), (_hpx_h, (_hpx_amb, _hpx_fc)) in _hpx_it.product(_HPX_DER.items(), _HPX_HUM.items()):
+            _hpx_m = _HpTM(_hpx_dc.replace(_hpx_p0, defrost_derate=_hpx_dv, ambient_humidity=_hpx_amb, **_hpx_sf))
+            _hpx_hs = [None if _hpx_fc is None else float(_hpx_fc[i]) for i in range(_hpx_n)]
+            _hpx_sp = _hp.space_cops(_hpx_m, _hpx_out, _hpx_hs, _hpx_buf)
+            _hpx_flow = _hpx_mv.is_throttling(_hpx_m.params.mixing_valve_mode)
+            for _i in _HP_STEPS:
+                _res = SimpleNamespace(buffer_temp_trajectory=list(_hpx_buf) if _hpx_flow else [],
+                                       room_temp_trajectory=[21.0] * _hpx_n, slab_temp_trajectory=[22.0] * _hpx_n,
+                                       power_schedule=[3.0] * _hpx_n)
+                _f, _seen = _hp_sim_cops(_hpx_m, _res, (_hpx_out, _hpx_wind, _hpx_rain, _hpx_sun), _i, _hpx_fc)
+                if not _seen or _seen[0] != (_f, _hpx_sp[_i]):
+                    _hpx_disagree.append((_hpx_bits, _hpx_s, _hpx_d, _hpx_h, _i))
+            _hpx_dh = _hp.dhw_cops(_HpDhwPlanner(_hpx_m, _DspCfg(horizon_hours=24, time_step_minutes=15), None, None),
+                                   _hpx_out, _hpx_fc, _hpx_dhw_t, None) if _hpx_m.params.dhw_enabled else []
+            _hpx_cells[(_hpx_bits, _hpx_s, _hpx_d, _hpx_h)] = (
+                _hpx_sp, _hp.space_cops(_hpx_m, _hpx_out, _hpx_hs, _hpx_buf + 5.0), _hpx_dh)
+_hpx_ax = {a["id"]: j for j, a in enumerate(_hpx_reach)}
+print(f"  D12 heat-price matrix: {len(_hpx_reach)} install axes -> {2 ** len(_hpx_reach)} installs x"
+      f" {len(_HPX_SRC)} COP sources x {len(_HPX_DER)} derates x {len(_HPX_HUM)} humidities = {len(_hpx_cells)} cells")
+R.check(
+    "in every cell each published space COP is the first COP the simulator prices that step at (#4201)",
+    len(_hpx_cells) == 2 ** len(_hpx_reach) * len(_HPX_SRC) * len(_HPX_DER) * len(_HPX_HUM) and not _hpx_disagree,
+    str(_hpx_disagree[:4]),
+)
+
+
+def _hpx_flip(kind, flips, expect):
+    """Per cell, the cells ``flips(cell)`` names (one input flipped); the count whose space COP (``kind`` 0)
+    or hot-water COP (``kind`` 2) moved, and the pairs where moving disagrees with ``expect(cell, other)``."""
+    bad, moved = [], 0
+    for key, cell in _hpx_cells.items():
+        for other in flips(key):
+            got = cell[kind] != _hpx_cells[other][kind]
+            moved += got
+            if got != expect(key, other):
+                bad.append((key, other))
+    return moved, bad
+
+
+def _hpx_reads_derate(key):
+    return key[2] == "learned" and key[1] != "map, defrost declared"
+
+
+_hpx_rows = []
+for _name, _kind, _flips, _expect in (
+    ("humidity (ambient or forecast, against absent) moves the space COP iff a learned derate is read"
+     " (not under a map declaring defrost)", 0,
+     lambda k: [(k[0], k[1], k[2], h) for h in ("ambient", "forecast")] if k[3] == "absent" else [],
+     lambda k, o: _hpx_reads_derate(k)),
+    ("a learned derate moves the space COP iff humidity is present and the law reads it", 0,
+     lambda k: [(k[0], k[1], "learned", k[3])] if k[2] == "none" else [],
+     lambda k, o: o[3] != "absent" and o[1] != "map, defrost declared"),
+    ("each COP source moves the space COP from the nameplate law; the curve lift only off a valve, whose tank"
+     " is the flow", 0,
+     lambda k: [(k[0], s, k[2], k[3]) for s in _HPX_SRC if s != "nameplate"] if k[1] == "nameplate" else [],
+     lambda k, o: not (o[1].startswith("curve") and k[0][_hpx_ax["valve"]])),
+    ("a throttling valve moves the space COP", 0,
+     lambda k: [(tuple(1 if j == _hpx_ax["valve"] else b for j, b in enumerate(k[0])),) + k[1:]]
+     if not k[0][_hpx_ax["valve"]] else [],
+     lambda k, o: True),
+    ("humidity moves the hot-water COP iff a learned derate is read", 2,
+     lambda k: [(k[0], k[1], k[2], h) for h in ("ambient", "forecast")]
+     if k[3] == "absent" and k[0][_hpx_ax["dhw"]] else [],
+     lambda k, o: _hpx_reads_derate(k)),
+    ("a map or scale moves the hot-water COP; the curve lift does not, the tank is its flow", 2,
+     lambda k: [(k[0], s, k[2], k[3]) for s in _HPX_SRC if s != "nameplate"]
+     if k[1] == "nameplate" and k[0][_hpx_ax["dhw"]] else [],
+     lambda k, o: not o[1].startswith("curve")),
+    ("null control: a buffer tank, wood, two zones or a hot-water tank never moves the space COP", 0,
+     lambda k: [(tuple(1 if j == _hpx_ax[a] else b for j, b in enumerate(k[0])),) + k[1:]
+                for a in ("buffer", "wood", "two_zone", "dhw") if a in _hpx_ax and not k[0][_hpx_ax[a]]],
+     lambda k, o: False),
+):
+    _moved, _bad = _hpx_flip(_kind, _flips, _expect)
+    _hpx_rows.append((_name, _moved, _bad))
+    R.check(f"D12 row: {_name} (#4201)", not _bad, f"moved {_moved}; mismatches {_bad[:3]}")
+_hpx_bt = [(k, c[0] != c[1]) for k, c in _hpx_cells.items()]
+R.check(
+    "D12 row: the planned tank temperature moves the space COP iff a throttling valve makes it the flow (#4201)",
+    all(m == bool(k[0][_hpx_ax["valve"]]) for k, m in _hpx_bt),
+    f"moved {sum(m for _k, m in _hpx_bt)} of {len(_hpx_bt)}",
+)
+R.check(
+    "D12 row: a hot-water tank publishes a hot-water COP on every install with one, none without (#4201)",
+    all((len(c[2]) == _hpx_n) == bool(k[0][_hpx_ax["dhw"]]) for k, c in _hpx_cells.items()),
+    "",
+)
+
 sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/features_surface.py b/tests/features_surface.py
index 62f37973a4..6297e58e24 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -3476,6 +3476,43 @@ R.check(
 )
 
 
+R.section("R11-MUTPIN-repairs: the DHW set-point Fix with no value to write")
+# `DhwSetpointRepairFlow.async_step_confirm` writes only when the notice names
+# its entity AND carries a value (or the degC target an older notice holds).
+# A notice naming its entity with neither, or both None, writes nothing and
+# still closes the flow, rather than raising on `float(None)` with the notice
+# left open. The writing row is the check's null control: the same entity
+# with a value is written once, so an empty call list is the guard's reading.
+import asyncio as _rp_aio  # noqa: E402
+
+from heatpump_optimizer import repairs as _rp_repairs  # noqa: E402
+
+
+def _rp_confirm(data):
+    """(service calls, flow result or the exception it raised) for one notice."""
+    flow = _rp_repairs.DhwSetpointRepairFlow()
+    flow.hass = FakeHass({"number.dhw_sp": FakeState("50", unit="\u00b0C")})
+    flow.data = data
+    try:
+        result = _rp_aio.run(flow.async_step_confirm({}))
+    except Exception as exc:  # noqa: BLE001 -- the failure is the reading
+        result = f"{type(exc).__name__}: {exc}"
+    return flow.hass.services.calls, result
+
+
+_rp_novalue = [_rp_confirm({"entity_id": "number.dhw_sp"}),
+               _rp_confirm({"entity_id": "number.dhw_sp", "target": None, "value": None})]
+_rp_written = _rp_confirm({"entity_id": "number.dhw_sp", "target": 55.0, "value": 55.0})
+R.check(
+    "a DHW set-point Fix naming its entity but no value writes nothing and still closes the flow",
+    all(calls == [] and isinstance(res, dict) and res.get("type") == "create_entry"
+        for calls, res in _rp_novalue)
+    and _rp_written[0] == [("number", "set_value", {"entity_id": "number.dhw_sp", "value": 55})]
+    and _rp_written[1].get("type") == "create_entry",
+    f"no value: {_rp_novalue!r}; with a value: {_rp_written!r}",
+)
+
+
 # ---------------------------------------------------------------------------
 # R11-SEAM-product-text: the layout catalog's emitter names, and the buffer
 # named by its modelled role. Two layouts name a floor by an emitter (the
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index 768223f7a3..9f42162c60 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,12 +19,18 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.2.6
+# claims-for: 10.3.0
 #
-# v10.2.6: set_thermal_parameters hot-water refusal and entry_id, install-specific text, plan page capacity. The stamp empties the list; the
+# v10.3.0: Heat price per plan step, house-circuit flow meter, wood cost in the saving. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
+# R11-OUTSIDE-THERMAL-PRICE (#4167, requested by rasenschachmatt): the heat price
+# series heat_space and heat_dhw. Every state's <style> gains their two colour
+# tokens (--hpo-series-heat_space, --hpo-series-heat_dhw); the chart is unchanged,
+# both series being hidden by default. A state showing the expanded legend adds
+# their two chips, off; editor_schema adds their two toggles, off.
+
 # R11-OWNER-BOOST-DURATION: the boost row. New states, so the base card renders
 # them with no row and only the row (and its own <style>, emitted with it) is
 # the diff; every state without a boost switch is identical. editor_schema
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 4b1922b373..67b04705ba 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,12 +62,11 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.2.6
+# claims-for: 10.3.0
 #
-# v10.2.6: set_thermal_parameters hot-water refusal and entry_id, install-specific text, plan page capacity. The stamp empties the list; the
+# v10.3.0: Heat price per plan step, house-circuit flow meter, wood cost in the saving. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
-coord_all_features # R11-OWNER-WOOD-COST-SAVING (owner ruling 2026-12-02): the fixture configures wood with no firewood price, so wood_fuel.saving_wood_cost reads "not_counted": the monthly_savings sensor gains saving_wood_cost "not_counted" and the payload gains wood_fuel_sek_per_kwh null. Both leaves are new, ADDED at this head, float-free, and inserted by hand into the committed file (a --record here rewrites solver value leaves this host computes differently, so none is re-recorded); no existing value moves and savings_months stays empty. No other fixture configures wood on the coordinator, so every other fixture is byte-identical to the merge base.
 config_flow # R11-OUTSIDE-DHW-RESTART-HEATING-CUT (#3529, Bankaifan): the entities_pump page gains the optional heat_pump_duty_entity picker (an EntitySelector over sensor, select and input_select), so the seed and the seeded and plain renders each gain that field; every moved leaf (3) is present on one side only, ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture stores the key, so every other fixture is byte-identical to the merge base (env_drift.py), which is the null.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
diff --git a/tests/golden/config_flow.json b/tests/golden/config_flow.json
index db9ea46c44..33ed189485 100644
--- a/tests/golden/config_flow.json
+++ b/tests/golden/config_flow.json
@@ -1092,7 +1092,10 @@
   "heat_pump_switch_entity": "sensor.seed_heat_pump_switch_entity",
   "heat_pump_thermal_power_entity": "sensor.seed_heat_pump_thermal_power_entity",
   "holiday_calendar_entity": "sensor.seed_holiday_calendar_entity",
+  "house_flow_meter_entity": "sensor.seed_house_flow_meter_entity",
   "house_power_entity": "sensor.seed_house_power_entity",
+  "house_return_temp_entity": "sensor.seed_house_return_temp_entity",
+  "house_supply_temp_entity": "sensor.seed_house_supply_temp_entity",
   "immersion_feedback_enabled": true,
   "indoor_humidity_entity": "sensor.seed_indoor_humidity_entity",
   "indoor_temp_entity": "sensor.seed_indoor_temp_entity",
@@ -2240,6 +2243,30 @@
       "default": "'observe'",
       "required": "Optional",
       "selector": "SelectSelector"
+     },
+     "house_flow_meter_entity": {
+      "config": {
+       "filter": "[{'domain': ['sensor']}]"
+      },
+      "default": "'sensor.seed_house_flow_meter_entity'",
+      "required": "Optional",
+      "selector": "EntitySelector"
+     },
+     "house_return_temp_entity": {
+      "config": {
+       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      },
+      "default": "'sensor.seed_house_return_temp_entity'",
+      "required": "Optional",
+      "selector": "EntitySelector"
+     },
+     "house_supply_temp_entity": {
+      "config": {
+       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      },
+      "default": "'sensor.seed_house_supply_temp_entity'",
+      "required": "Optional",
+      "selector": "EntitySelector"
      }
     },
     "required": "str",
@@ -5085,6 +5112,30 @@
      "default": "'observe'",
      "required": "Optional",
      "selector": "SelectSelector"
+    },
+    "house_flow_meter_entity": {
+     "config": {
+      "filter": "[{'domain': ['sensor']}]"
+     },
+     "default": null,
+     "required": "Optional",
+     "selector": "EntitySelector"
+    },
+    "house_return_temp_entity": {
+     "config": {
+      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+     },
+     "default": null,
+     "required": "Optional",
+     "selector": "EntitySelector"
+    },
+    "house_supply_temp_entity": {
+     "config": {
+      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+     },
+     "default": null,
+     "required": "Optional",
+     "selector": "EntitySelector"
     }
    },
    "required": "str",
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 7ef51d5669..f85c8ba2ae 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -1228,7 +1228,7 @@ def _valve_batch_params_pins() -> dict[str, bool]:
                          buffer_tank_temperature=T_buf, wood_tank_temperature=30.0)
         try:
             return tmod._valve_two_zone_delivery(
-                p, s, 0.0, 0.0, loss, None, 5.0, (0.2, 0.2), dt, two)
+                p, s, 0.0, 0.0, loss, tmod.two_zone_flow_set(p, None, 5.0, (0.2, 0.2)), dt, two)
         except ZeroDivisionError:
             return (float("nan"),) * 5
 
@@ -3056,7 +3056,7 @@ def _sidD_sid(prior=None, n_settle=2, n_step=8, n_relax=12, dt=0.5, dts=None,
     powers = np.array([0.5] * n_settle + [4.0] * n_step + [0.0] * n_relax, float)
     dt_arr = np.full(n - 1, dt) if dts is None else np.asarray(dts, float)
     outd = np.zeros(n)
-    rooms = np.asarray(sysid_mod._simulate_slab_path(ua0, cr0, g, ms, ks, 20.0, outd[:-1],
+    rooms = np.asarray(sysid_mod._simulate_slab_path(ua0, cr0, g, (ms, ks), 20.0, outd[:-1],
                                                  powers[:-1], dt_arr, None), float)
     phases = ([sysid_mod.PHASE_SETTLING] * n_settle + [sysid_mod.PHASE_STEP] * n_step
               + [sysid_mod.PHASE_RELAX] * n_relax)
@@ -6089,8 +6089,9 @@ def _msv_valve_delivery(q_buf_loss, ext):
     import heatpump_optimizer.thermal_model as tm
     state = tm.ThermalState(upper_floor_temperature=20.5, slab_temperature=20.0,
                             buffer_tank_temperature=30.0, wood_tank_temperature=20.0)
-    out = tm._valve_two_zone_delivery(tm.ThermalParameters(), state, 0.0, ext, q_buf_loss, None, 0.0,
-                                      (1.0, 1.0), 0.25, True)
+    p = tm.ThermalParameters()
+    out = tm._valve_two_zone_delivery(p, state, 0.0, ext, q_buf_loss, tm.two_zone_flow_set(p, None, 0.0, (1.0, 1.0)),
+                                      0.25, True)
     return out[0], out[1]
 
 
@@ -6384,6 +6385,487 @@ def _sidE_pins() -> dict[str, bool]:
     return {name: _sidD_safe(fn) for name, fn in table}
 
 
+# >>> R11-MUTPIN-coordinator
+# Killing checks for coordinator.py's unpinned mutation sites (R11-MUTPIN-coordinator; design at
+# 3184a6fdc8). Each pin names the ledger anchor's hash it kills and holds a null arm off the boundary.
+# It drives the coordinator method: a live coordinator, or the unbound method on a host carrying only
+# what that method reads. tests/mutation_ledger/killed_by/ holds each row; a line carrying two
+# mutants shares one anchor, and its pin kills both.
+_MPC = coordinator_mod.HeatPumpOptimizerCoordinator
+_MPC_T0 = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
+
+
+def _mpc_coord(states=None, **extra):
+    return _lrn_coord({**_LRN_ROOMS, **(states or {})}, **extra)
+
+
+def _mpc_mixed(inlet, flow=8.0):
+    """_dhw_mixed_water for a 55 C separate tank refilled at ``inlet`` C, the shower at ``flow`` L/min."""
+    host = SimpleNamespace(_thermal_params=ThermalParameters(dhw_enabled=True, dhw_inlet_current=inlet),
+                           _current_state=SimpleNamespace(dhw_temperature=55.0),
+                           _config=SimpleNamespace(shower_flow_lpm=flow))
+    return _MPC._dhw_mixed_water(host)
+
+
+def _pin_mpc_5e696d34():
+    """_dhw_mixed_water: an inlet exactly 1 K under the 40 C mix still answers in litres; 0.5 K under is refused (5e696d34)."""
+    return _mpc_mixed(39.0).get("litres_40c", 0.0) > 0.0 and _mpc_mixed(39.5) == {}
+
+
+def _pin_mpc_8c38caee():
+    """_dhw_mixed_water: no shower flow configured gives litres and no shower minutes; 8 L/min gives both (8c38caee)."""
+    none, some = _mpc_mixed(10.0, 0.0), _mpc_mixed(10.0, 8.0)
+    return ("shower_minutes" not in none and none["litres_40c"] == some["litres_40c"]
+            and some["shower_minutes"] > 0.0)
+
+
+def _mpc_space_tick(step_minutes):
+    """One _async_drive_pumps tick 1.25 h into a plan heating every step but its last, the optimisation
+    step ``step_minutes``; the space-pump service calls it made."""
+    states = {"switch.space": FakeState("off"), "sensor.indoor": FakeState("21.4"), "sensor.outdoor": FakeState("5.0")}
+    coord = _crp_coord(states, space_circulation_pump_entity="switch.space")
+    coord._plan_is_stale = lambda: False
+    coord._ctx.publish_config(coord, time_step_minutes=step_minutes)
+    try:
+        dt_util.freeze(_MPC_T0)
+        coord._optimization_result = SimpleNamespace(
+            timestamps=[dt_util.now()], power_schedule=[2.0] * 7 + [0.0], dhw_power_schedule=[])
+        dt_util.freeze(_MPC_T0 + timedelta(hours=1.25))
+        coord._current_state = replace(coord._current_state, room_temperature=21.4, outdoor_temperature=5.0)
+        asyncio.run(coord._async_drive_pumps())
+    finally:
+        dt_util.freeze(None)
+    return _act_calls(coord)
+
+
+def _pin_mpc_ac0a742d():
+    """_async_drive_pumps: a zero-length optimisation step walks the plan at the 1e-6 h floor, onto its idle
+    last step, and commands the pump off; a 15-minute step walks to heated step 5 and on (ac0a742d)."""
+    return _mpc_space_tick(0.0) == [("turn_off", "switch.space")] and _mpc_space_tick(15.0) == [("turn_on", "switch.space")]
+
+
+def _mpc_rise(cop, tank, capacity=0.5):
+    """_max_pump_rise for a 2 kW pump whose model COP reads ``cop``, into a ``tank`` of ``capacity`` kWh/K."""
+    params = SimpleNamespace(max_electrical_power=2.0, buffer_tank_thermal_mass=capacity,
+                             dhw_store=SimpleNamespace(capacity_kwh_per_c=capacity))
+    host = SimpleNamespace(_thermal_params=params, _current_state=SimpleNamespace(outdoor_temperature=0.0),
+                           _thermal_model=SimpleNamespace(compute_cop=lambda outdoor: cop))
+    return _MPC._max_pump_rise(host, tank)
+
+
+def _pin_mpc_d7363c5c():
+    """_max_pump_rise: a model COP under 1 rises as fast as COP 1, never slower; COP 2 rises twice as fast (d7363c5c)."""
+    return all(_mpc_rise(0.5, t) == _mpc_rise(1.0, t) and _mpc_rise(2.0, t) == 2.0 * _mpc_rise(1.0, t)
+               for t in ("dhw", "buffer"))
+
+
+def _pin_mpc_9f0fd699():
+    """_max_pump_rise: a tank of exactly 1e-6 kWh/K has no rise; 2e-6 has one, DHW tank and buffer alike (9f0fd699)."""
+    return all(_mpc_rise(3.0, t, 1e-6) is None and _mpc_rise(3.0, t, 2e-6) is not None for t in ("dhw", "buffer"))
+
+
+def _mpc_extheat_forecast(values):
+    c = _mpc_coord()
+    c._external_heat = SimpleNamespace(forecast_free_heat=lambda n, dt_h, tank_modelled: list(values)[:n])
+    with mock.patch.object(coordinator_mod.extheat, "blocking", lambda *a, **k: True):
+        out = c._external_heat_forecast(4)
+    return None if out is None else [float(v) for v in out]
+
+
+def _pin_mpc_e55af298():
+    """_external_heat_forecast: an all-zero free-heat forecast is no forecast; one 1.5 kW step is passed whole (e55af298)."""
+    return _mpc_extheat_forecast([0.0] * 4) is None and _mpc_extheat_forecast([0.0, 1.5, 0.0, 0.0]) == [0.0, 1.5, 0.0, 0.0]
+
+
+def _mpc_cop_fold(modelled_cop):
+    return _mpc_coord()._fold_cop_evidence(3.0, 1.0, None, (modelled_cop, False, None))
+
+
+def _pin_mpc_6deb0603():
+    """_fold_cop_evidence: a modelled COP of exactly 0.1, or 0.05, is refused as modelled; 0.11 is judged on (6deb0603)."""
+    refused = coordinator_mod.COP_REFUSED_MODELLED
+    return _mpc_cop_fold(0.1) == refused and _mpc_cop_fold(0.05) == refused and _mpc_cop_fold(0.11) != refused
+
+
+def _mpc_house_fed(room1):
+    """_async_learn_house_heat_loss over a 30-minute interval ending at ``room1``; the residuals the
+    open-window detector was fed."""
+    c, fed = _mpc_coord(), []
+    c._vent_cusum = SimpleNamespace(update=lambda now, r, ex: fed.append(r) and False, tripped=False, stat=0.0,
+                                    release_if_starved=lambda *a: False)
+    base = ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
+                        slab_temperature=27.0, outdoor_temperature=-5.0, solar_radiation=0.0)
+    c._last_house_sample = base
+    c._last_house_sample_time = dt_util.now() - timedelta(hours=0.5)
+    c._current_state = replace(base, room_temperature=room1, upper_floor_temperature=room1)
+    c._current_action = {"power": 2.0}
+    asyncio.run(c._async_learn_house_heat_loss(c._close_fabric_interval()))
+    return fed
+
+
+def _pin_mpc_16fff8db_house():
+    """_async_learn_house_heat_loss: a NaN residual is never fed to the open-window detector; a finite one is (16fff8db)."""
+    finite = _mpc_house_fed(20.6)
+    return _mpc_house_fed(float("nan")) == [] and len(finite) == 1 and math.isfinite(finite[0])
+
+
+def _mpc_lower_logged(lower1):
+    """_async_learn_lower_floor_loss on a two-zone house over a 30-minute interval ending with the lower
+    floor at ``lower1``; the levels of its "too large to be a heat loss error" records."""
+    c = _mpc_coord({"sensor.lower": FakeState("20.0", unit="°C")}, upper_floor_thermal_mass=3.0,
+                   lower_floor_thermal_mass=8.0, lower_floor_temp_entity="sensor.lower")
+    base = ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
+                        slab_temperature=27.0, outdoor_temperature=-5.0, solar_radiation=0.0)
+    c._last_house_sample = base
+    c._last_house_sample_time = dt_util.now() - timedelta(hours=0.5)
+    c._current_state = replace(base, lower_floor_temperature=lower1)
+    c._current_action = {"power": 2.0}
+    interval = c._close_fabric_interval()
+    return _lrn_logged("too large to be a heat loss error",
+                       lambda: asyncio.run(c._async_learn_lower_floor_loss(interval)))
+
+
+def _pin_mpc_16fff8db_lower():
+    """_async_learn_lower_floor_loss: a NaN residual is dropped silently, never reported as an oversized one;
+    a 10 K residual is reported (16fff8db)."""
+    return _mpc_lower_logged(float("nan")) == [] and _mpc_lower_logged(11.0) == ["DEBUG"]
+
+
+def _mpc_forecast_humidity(rh):
+    """_forecast_arrays' humidity with Open-Meteo reporting ``rh`` % for every step."""
+    c = _mpc_coord()
+    c._price_series = lambda n, midnight, offset: (np.full(n, 1.0), np.ones(n, dtype=bool), np.zeros(n))
+    c._weather_series = lambda n, midnight, offset: ([0.0] * n, [0.0] * n, [0.0] * n, [0.0] * n, [80.0] * n)
+    c._apply_open_meteo = lambda solar, n, midnight, offset: solar
+    c._open_meteo = SimpleNamespace(available=True, humidity_for=lambda start, step: rh,
+                                    snowfall_for=lambda start, step: None)
+    return c._forecast_arrays(_MPC_T0).humidity
+
+
+def _pin_mpc_12b3aee4():
+    """_forecast_arrays: an Open-Meteo humidity of 120 % lands as 100 %; 90 % lands as itself (12b3aee4)."""
+    return bool(np.all(_mpc_forecast_humidity(120.0) == 100.0)) and bool(np.all(_mpc_forecast_humidity(90.0) == 90.0))
+
+
+def _mpc_ecl110_published(displace):
+    """async_publish_ecl110_command(``displace``): the displace it publishes and the one it records."""
+    c, sent = _mpc_coord(), []
+
+    async def publish(hass, entry, config, displace_int, legacy, **kw):
+        sent.append(displace_int)
+        return True
+
+    with mock.patch.object(coordinator_mod.heat_curve, "publish", publish):
+        asyncio.run(c.async_publish_ecl110_command(displace, True))
+    return sent, c._ecl110_current_displace, (c._ecl110_displace_min, c._ecl110_displace_max)
+
+
+def _pin_mpc_f237d800():
+    """async_publish_ecl110_command: a displace past the configured bounds publishes the bound; one inside is
+    published as asked (f237d800)."""
+    sent_hi, held_hi, (lo, hi) = _mpc_ecl110_published(1000.0)
+    sent_lo, _, _ = _mpc_ecl110_published(-1000.0)
+    sent_in, _, _ = _mpc_ecl110_published(float(int(lo + hi) // 2))
+    return (sent_hi == [int(round(hi))] and held_hi == float(int(round(hi))) and sent_lo == [int(round(lo))]
+            and sent_in == [int(lo + hi) // 2])
+
+
+class _MpcUpstreamStates:
+    """``hass.states`` keeping Home Assistant's ``StateMachine.get``: a miss retries ``entity_id.lower()``, so
+    ``get(None)`` raises (tests/ha_contract.py "StateMachine.get(None) raises"), where FakeStates returns None."""
+
+    def __init__(self, states):
+        self._states = states
+
+    def get(self, entity_id):
+        return self._states.get(entity_id) or self._states.get(entity_id.lower())
+
+
+def _mpc_valve_calls(write_entity):
+    """_command_valve_target in smart_write mode with ``write_entity`` as the valve's write entity, over
+    upstream-shaped states; the service calls it made."""
+    extra = {"mixing_valve_mode": "smart_write", "mixing_valve_target": 30.0}
+    states = {}
+    if write_entity:
+        extra["mixing_valve_write_entity"] = write_entity
+        states[write_entity] = FakeState("25.0")
+    c = _mpc_coord(states, **extra)
+    c._mode = coordinator_mod.MODE_AUTO
+    c.hass.states = _MpcUpstreamStates(c.hass.states._states)
+    asyncio.run(c._command_valve_target())
+    return list(c.hass.services.calls)
+
+
+def _pin_mpc_84888766_valve():
+    """_command_valve_target: smart_write with no valve write entity reads no state and calls no service; with one it
+    writes (84888766)."""
+    return _mpc_valve_calls(None) == [] and len(_mpc_valve_calls("number.valve_target")) == 1
+
+
+def _pin_mpc_dd098db5():
+    """month_channel_totals: an empty month is no figure, never (0, 0); a booked one reads its kWh and cost (dd098db5)."""
+    def totals(entry):
+        host = SimpleNamespace(_ledger=SimpleNamespace(line=lambda month, line: entry))
+        return _MPC.month_channel_totals(host, "space")
+    return totals({}) is None and totals(None) is None and totals({"kwh": 2.0, "sek": 3.5}) == (2.0, 3.5)
+
+
+def _mpc_power_folds(spacing_s):
+    """_on_power_event with a capacity tariff on and the previous fold ``spacing_s`` seconds back; the
+    dt_hours the peak tracker was handed."""
+    c, folds = _mpc_coord(), []
+    c._capacity_tariff = lambda: SimpleNamespace(enabled=True, window_minutes=60)
+    c._fuse_kw = lambda: None
+    c._peak_guard = SimpleNamespace(throttled=lambda now: False, update=lambda *a, **k: False, suppressing=False)
+    c._peak_tracker = SimpleNamespace(
+        observe=lambda now, kw, tariff, dt_hours=None: folds.append(dt_hours),
+        window_snapshot=lambda now, tariff: ("2026-01-15T12", 1.0, 10.0, 1.0), threshold_kw=lambda tariff: 5.0)
+    try:
+        dt_util.freeze(_MPC_T0)
+        c._guard_last_fold = _MPC_T0 - timedelta(seconds=spacing_s)
+        c._on_power_event(SimpleNamespace(data={"new_state": FakeState("2.0", unit="kW")}))
+    finally:
+        dt_util.freeze(None)
+    return folds
+
+
+def _pin_mpc_ff55e496():
+    """_on_power_event: two samples at one instant fold with no spacing, two exactly 15 minutes apart fold
+    0.25 h, one beyond folds none, 10 minutes folds its own spacing (ff55e496)."""
+    return (_mpc_power_folds(0.0) == [None] and _mpc_power_folds(900.0) == [0.25]
+            and _mpc_power_folds(901.0) == [None] and _mpc_power_folds(600.0) == [600.0 / 3600.0])
+
+
+def _mpc_floor_hold(tank_c):
+    host = SimpleNamespace(
+        _thermal_params=SimpleNamespace(dhw_enabled=True, dhw_min_temp=45.0, two_zone_enabled=False),
+        _current_state=SimpleNamespace(dhw_temperature=tank_c, room_temperature=21.0),
+        _opt_config=SimpleNamespace(min_temp=19.0))
+    return _MPC._guard_floor_hold(host)
+
+
+def _pin_mpc_4b51e9f6():
+    """_guard_floor_hold: a tank exactly at the DHW minimum with warm rooms is no floor hold; 0.1 K under is (4b51e9f6)."""
+    return _mpc_floor_hold(45.0) is False and _mpc_floor_hold(44.9) is True
+
+
+def _mpc_outage_hold(seconds_left):
+    """_outage_dhw_hold ``seconds_left`` before the hold ends, a warm tank."""
+    host = SimpleNamespace(
+        _outage_dhw_until=_MPC_T0 + timedelta(seconds=seconds_left),
+        _thermal_params=SimpleNamespace(dhw_min_temp=45.0, dhw_enabled=True),
+        _current_state=SimpleNamespace(dhw_temperature=55.0))
+    return _MPC._outage_dhw_hold(host, _MPC_T0)
+
+
+def _pin_mpc_936e7a6e():
+    """_outage_dhw_hold: at the hold's end instant hot water is no longer held; 1 s before it still is (936e7a6e)."""
+    return _mpc_outage_hold(0.0) is False and _mpc_outage_hold(1.0) is True
+
+
+def _mpc_margins(step_minutes):
+    host = SimpleNamespace(_config=SimpleNamespace(confidence_margins_enabled=True),
+                           _opt_config=SimpleNamespace(time_step_minutes=step_minutes),
+                           _accuracy=SimpleNamespace(trust=lambda: 0.0, sigma=lambda lead_h: 0.1 * lead_h))
+    return [float(v) for v in _MPC._confidence_margins(host, 3)]
+
+
+def _pin_mpc_38072755_margins():
+    """_confidence_margins: a half-minute step reads the leads the 1-minute floor gives; a 2-minute step
+    reads longer ones (38072755)."""
+    return _mpc_margins(0.5) == _mpc_margins(1.0) and _mpc_margins(2.0) != _mpc_margins(1.0)
+
+
+def _mpc_aperture(capacity=1.0, dt_h=0.25, gain=2.0, seed=None, alpha=None):
+    """_fold_solar_aperture over one 500 W/m2 step; the moments it leaves."""
+    m = {"n": 0.0, "mx": 0.0, "my": 0.0, "cov": 0.0, "var": 0.0, "scale": 1.0, **(seed or {})}
+    host = SimpleNamespace(_config=SimpleNamespace(solar_aperture_learning_enabled=True), _thermal_params=None,
+                           _thermal_model=SimpleNamespace(compute_solar_gain=lambda irradiance: gain),
+                           _solar_aperture=m)
+    patches = [mock.patch.object(coordinator_mod, "_zone_capacity", lambda params: capacity)]
+    if alpha is not None:
+        patches.append(mock.patch.object(coordinator_mod, "SOLAR_APERTURE_ALPHA", alpha))
+    with contextlib.ExitStack() as stack:
+        for p in patches:
+            stack.enter_context(p)
+        _MPC._fold_solar_aperture(host, SimpleNamespace(solar_radiation=500.0), 0.3, dt_h)
+    return m
+
+
+def _pin_mpc_aba82b00():
+    """_fold_solar_aperture: a zone capacity of exactly 1e-6, or an interval of exactly 1e-6 h, folds nothing;
+    2e-6 of either folds one sample (aba82b00)."""
+    return (_mpc_aperture(capacity=1e-6)["n"] == 0.0 and _mpc_aperture(dt_h=1e-6)["n"] == 0.0
+            and _mpc_aperture(capacity=2e-6)["n"] == 1.0 and _mpc_aperture(dt_h=2e-6)["n"] == 1.0)
+
+
+def _pin_mpc_97281aaf():
+    """_fold_solar_aperture: a modelled solar gain of exactly 1e-6 kW folds nothing; 2e-6 folds one sample (97281aaf)."""
+    return _mpc_aperture(gain=1e-6)["n"] == 0.0 and _mpc_aperture(gain=2e-6)["n"] == 1.0
+
+
+def _pin_mpc_13bad77a():
+    """_fold_solar_aperture: the sample that brings the count to exactly SOLAR_APERTURE_MIN_SAMPLES moves the scale,
+    the one before does not; a variance of exactly 1e-6 moves nothing, 2e-6 does (13bad77a)."""
+    n = float(coordinator_mod.SOLAR_APERTURE_MIN_SAMPLES)
+    spread = {"var": 1.0, "cov": 0.2, "mx": 1.0, "my": 0.0}
+    at_min = _mpc_aperture(seed={"n": n - 1.0, **spread})["scale"]
+    below = _mpc_aperture(seed={"n": n - 2.0, **spread})["scale"]
+    still = {"n": n, "cov": 0.5, "mx": 2.0, "my": 0.0}
+    at_var = _mpc_aperture(seed={**still, "var": 1e-6}, alpha=0.0)["scale"]
+    over_var = _mpc_aperture(seed={**still, "var": 2e-6}, alpha=0.0)["scale"]
+    return at_min != 1.0 and below == 1.0 and at_var == 1.0 and over_var != 1.0
+
+
+def _mpc_dhw_leads(dt_h, trajectory):
+    """_file_dhw_lead_predictions with a measured tank; the (lead, temperature) promises filed."""
+    filed = []
+    host = SimpleNamespace(_dhw_probe_temperature=lambda: 50.0,
+                           _dhw_accuracy=SimpleNamespace(note_lead_prediction=lambda when, lead, v: filed.append((lead, v))))
+    _MPC._file_dhw_lead_predictions(host, SimpleNamespace(dhw_temp_trajectory=list(trajectory)), _MPC_T0, dt_h)
+    return filed
+
+
+def _pin_mpc_8a040c32_dhw():
+    """_file_dhw_lead_predictions: at 3 h steps the 1 h lead rounds to index 0 and is not filed; a trajectory of
+    exactly 6 points files no 6 h lead (8a040c32)."""
+    ramp = [50.0 + i for i in range(20)]
+    return (_mpc_dhw_leads(3.0, ramp) == [(3.0, 51.0), (6.0, 52.0), (12.0, 54.0), (24.0, 58.0)]
+            and _mpc_dhw_leads(1.0, ramp[:6]) == [(1.0, 51.0), (3.0, 53.0)]
+            and _mpc_dhw_leads(1.0, ramp[:7])[-1] == (6.0, 56.0))
+
+
+class _MpcHost(SimpleNamespace):
+    """A SimpleNamespace a WeakKeyDictionary accepts: rooms.whole_since keys its side table on the host."""
+
+    __hash__ = object.__hash__
+
+
+def _mpc_room_leads(step_minutes, trajectory, two_zone=False):
+    """_file_lead_predictions in auto mode; the (lead, temperature) promises filed and the zone flag read."""
+    filed, zones = [], []
+
+    def sensor_trajectory(flag):
+        zones.append(flag)
+        return list(trajectory)
+
+    host = _MpcHost(
+        _mode=coordinator_mod.MODE_AUTO, _sysid=SimpleNamespace(active=False),
+        # A configured indoor sensor: learner_room_unread answers None, so no partial-room freeze withholds a lead.
+        _config={coordinator_mod.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"},
+        _opt_config=SimpleNamespace(time_step_minutes=step_minutes),
+        _thermal_params=SimpleNamespace(two_zone_enabled=two_zone),
+        _file_dhw_lead_predictions=lambda result, when, dt_h: None,
+        _accuracy=SimpleNamespace(draw=None, note_promise=lambda *a: None,
+                                  note_lead_prediction=lambda when, lead, v: filed.append((lead, v))))
+    result = SimpleNamespace(sensor_trajectory=sensor_trajectory, power_schedule=[], dhw_power_schedule=[], prices=[])
+    _MPC._file_lead_predictions(host, result, _MPC_T0)
+    return filed, zones
+
+
+def _pin_mpc_8a040c32_room():
+    """_file_lead_predictions: at a 180-minute step the 1 h lead rounds to index 0 and is not filed; a 6-point
+    trajectory files no 6 h lead; one- and two-zone alike (8a040c32)."""
+    ramp = [20.0 + 0.1 * i for i in range(20)]
+    ok = True
+    for two_zone in (False, True):
+        wide, zones = _mpc_room_leads(180.0, ramp, two_zone)
+        short, _ = _mpc_room_leads(60.0, ramp[:6], two_zone)
+        ok = ok and zones == [two_zone] and [lead for lead, _ in wide] == [3.0, 6.0, 12.0, 24.0] and (
+            [lead for lead, _ in short] == [1.0, 3.0])
+    return ok and [lead for lead, _ in _mpc_room_leads(60.0, ramp[:7])[0]] == [1.0, 3.0, 6.0]
+
+
+def _mpc_next_room(step_minutes, interval_minutes, trajectory):
+    """_predicted_next_room_temp in auto mode on a plan whose room trajectory is ``trajectory``."""
+    result = SimpleNamespace(room_temp_trajectory=list(trajectory), sensor_trajectory=lambda two_zone: list(trajectory))
+    host = SimpleNamespace(_mode=coordinator_mod.MODE_AUTO, _optimization_result=result,
+                           _config=SimpleNamespace(optimization_interval=interval_minutes),
+                           _opt_config=SimpleNamespace(time_step_minutes=step_minutes),
+                           _thermal_params=SimpleNamespace(two_zone_enabled=False))
+    with mock.patch.object(coordinator_mod.boost, "space_boost_active", lambda coord: False):
+        return _MPC._predicted_next_room_temp(host)
+
+
+def _pin_mpc_278a1cc1():
+    """_predicted_next_room_temp: a half-minute step reads the index the 1-minute floor gives; a 2-minute step
+    reads an earlier one (278a1cc1)."""
+    ramp = [20.0, 21.0, 22.0, 23.0, 24.0, 25.0]
+    return _mpc_next_room(0.5, 2.0, ramp) == _mpc_next_room(1.0, 2.0, ramp) == 22.0 and _mpc_next_room(2.0, 2.0, ramp) == 21.0
+
+
+def _pin_mpc_30397d3b():
+    """_predicted_next_room_temp: a trajectory shorter than the interval reads its last point; a longer one reads
+    the interval's (30397d3b)."""
+    return _mpc_next_room(15.0, 30.0, [20.0, 21.0]) == 21.0 and _mpc_next_room(15.0, 30.0, [20.0, 21.0, 22.0]) == 22.0
+
+
+def _mpc_contract(fixed_price):
+    """_contract_comparison over a 100 kWh month at 120 SEK spot, no mean spot recorded."""
+    c = _mpc_coord(contract_fixed_price=fixed_price)
+    c._ledger = SimpleNamespace(metered_energy=lambda month: {"kwh": 100.0, "sek": 120.0},
+                                line=lambda month, line: {"kwh": 0.0, "sek": 0.0},
+                                meta_mean=lambda month, key: None)
+    return c._contract_comparison("2026-01")
+
+
+def _pin_mpc_contract_cheapest():
+    """_contract_comparison: with hourly spot the only contract priced nothing is named cheapest; a fixed price
+    beside it names the cheaper (the line's CMP_BOUND site)."""
+    return "cheapest" not in _mpc_contract(0.0) and _mpc_contract(1.0)["cheapest"] == "fixed" and (
+        _mpc_contract(2.0)["cheapest"] == "hourly_spot")
+
+
+def _mpc_roll_saves(months, when):
+    host = SimpleNamespace(_capacity_tariff=lambda: SimpleNamespace(enabled=False),
+                           _ledger=SimpleNamespace(months=dict(months)), _month_reports={},
+                           _freeze_month_report=lambda month: {"month": month})
+    saves = []
+    host._schedule_ledger_save = lambda: saves.append(1)
+    _MPC._roll_month(host, when)
+    return len(saves), sorted(host._month_reports)
+
+
+def _pin_mpc_1e0eb2cb():
+    """_roll_month: a roll that closes no month schedules no ledger save; one that freezes January saves once (1e0eb2cb)."""
+    jan = {"2026-01": {}}
+    return (_mpc_roll_saves(jan, datetime(2026, 1, 20, tzinfo=timezone.utc)) == (0, [])
+            and _mpc_roll_saves(jan, datetime(2026, 2, 2, tzinfo=timezone.utc)) == (1, ["2026-01"]))
+
+
+def _mpc_pins() -> dict[str, bool]:
+    table = [
+        ("5e696d34 an inlet 1 K under the mix still answers", _pin_mpc_5e696d34),
+        ("8c38caee no shower flow gives no shower minutes", _pin_mpc_8c38caee),
+        ("ac0a742d a zero-length step walks the plan at the floor", _pin_mpc_ac0a742d),
+        ("d7363c5c a COP under 1 rises as COP 1", _pin_mpc_d7363c5c),
+        ("9f0fd699 a 1e-6 kWh/K tank has no rise", _pin_mpc_9f0fd699),
+        ("e55af298 an all-zero free-heat forecast is none", _pin_mpc_e55af298),
+        ("6deb0603 a modelled COP at or under 0.1 is refused", _pin_mpc_6deb0603),
+        ("16fff8db a NaN house residual feeds no detector", _pin_mpc_16fff8db_house),
+        ("16fff8db a NaN lower-floor residual is not oversized", _pin_mpc_16fff8db_lower),
+        ("12b3aee4 Open-Meteo humidity is clipped to 100 %", _pin_mpc_12b3aee4),
+        ("f237d800 the ECL110 displace is clamped to its bounds", _pin_mpc_f237d800),
+        ("84888766 smart_write without a write entity writes nothing", _pin_mpc_84888766_valve),
+        ("dd098db5 an empty month has no channel totals", _pin_mpc_dd098db5),
+        ("ff55e496 the power fold's spacing bounds", _pin_mpc_ff55e496),
+        ("4b51e9f6 a tank at the DHW minimum is no floor hold", _pin_mpc_4b51e9f6),
+        ("936e7a6e the outage hold ends at its end instant", _pin_mpc_936e7a6e),
+        ("38072755 the confidence margins floor the step at 1 min", _pin_mpc_38072755_margins),
+        ("aba82b00 a 1e-6 capacity or interval folds no aperture", _pin_mpc_aba82b00),
+        ("97281aaf a 1e-6 kW solar gain folds no aperture", _pin_mpc_97281aaf),
+        ("13bad77a the aperture step's sample and variance bounds", _pin_mpc_13bad77a),
+        ("8a040c32 the DHW lead index bounds", _pin_mpc_8a040c32_dhw),
+        ("8a040c32 the room lead index bounds", _pin_mpc_8a040c32_room),
+        ("278a1cc1 the next-room read floors the step at 1 min", _pin_mpc_278a1cc1),
+        ("30397d3b a short trajectory reads its last point", _pin_mpc_30397d3b),
+        ("contract one priced contract names no cheapest", _pin_mpc_contract_cheapest),
+        ("1e0eb2cb a roll closing nothing saves nothing", _pin_mpc_1e0eb2cb),
+    ]
+    return {name: _sidD_safe(fn) for name, fn in table}
+# <<< R11-MUTPIN-coordinator
+
+
 def _summary_sections(text: str) -> dict[str, list[str]]:
     """``render_text_summary``'s fenced body, one heading -> its slot labels."""
     body = text.removeprefix("```\n").removesuffix("\n```")
@@ -7548,6 +8030,8 @@ def main() -> int:
         R.check(f"R11-D3-mutant-survivors {name}", ok)
     for name, ok in _sidE_pins().items():
         R.check(f"R11-RECUT-sysid {name}", ok)
+    for name, ok in _mpc_pins().items():
+        R.check(f"R11-MUTPIN-coordinator {name}", ok)
     for name, ok in _sidM_pins().items():
         R.check(f"R11-MUTPIN-sysid {name}", ok)
     for name, ok in _lgm_pins().items():
diff --git a/tests/harness.py b/tests/harness.py
index 396b822a86..52a39f0266 100644
--- a/tests/harness.py
+++ b/tests/harness.py
@@ -12,6 +12,8 @@ runners in one directory would be worse than a small amount of duplication.
 """
 from __future__ import annotations
 
+import asyncio
+import inspect
 import os
 import sys
 from datetime import datetime, timedelta, timezone
@@ -27,6 +29,7 @@ sys.path.insert(0, os.path.join(_ROOT, "tests"))
 sys.path.insert(0, os.path.join(_ROOT, "custom_components"))
 
 from homeassistant.config_entries import ConfigEntryState
+from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
 
 UTC = timezone.utc
 
@@ -630,25 +633,56 @@ async def ha_setup_entry(integration, hass, entry) -> bool:
     if entry not in hass.config_entries.entries:
         hass.config_entries.entries.append(entry)
     entry.state = ConfigEntryState.SETUP_IN_PROGRESS
-    ok = await integration.async_setup_entry(hass, entry)
+    try:
+        ok = await integration.async_setup_entry(hass, entry)
+    except (ConfigEntryNotReady, ConfigEntryAuthFailed) as err:
+        # ``ConfigEntry.async_setup`` catches both, sets the state and runs
+        # ``_async_process_on_unload`` before the retry or the reauth flow, so
+        # a failed attempt's registrations never reach the next one (D1-s1-02).
+        # Re-raised: the manager's retry is not modelled, and a test asserts
+        # on the exception.
+        entry.state = (ConfigEntryState.SETUP_RETRY
+                       if isinstance(err, ConfigEntryNotReady)
+                       else ConfigEntryState.SETUP_ERROR)
+        await _process_on_unload(entry)
+        raise
     entry.state = ConfigEntryState.LOADED if ok else ConfigEntryState.SETUP_ERROR
     return ok
 
 
+async def _process_on_unload(entry) -> None:
+    """``ConfigEntry._async_process_on_unload``: pop each ``async_on_unload``
+    callback LIFO, schedule an awaitable it returns as an eager task, and await
+    those tasks before returning. Upstream bounds the wait at 10 s and logs a
+    failure; this raises it, which no passing upstream unload can trip."""
+    on_unload = getattr(entry, "_on_unload", None)
+    loop = asyncio.get_running_loop()
+    tasks = []
+    while on_unload:
+        job = on_unload.pop()()
+        if job is not None and inspect.isawaitable(job):
+            # ``loop=`` as ``homeassistant.util.async_.create_eager_task``
+            # passes it: on 3.13 an eager ``Task`` built without one reads
+            # ``None.is_running()`` and raises (the coverage lane's floor).
+            tasks.append(asyncio.Task(job, loop=loop, eager_start=True)
+                         if inspect.iscoroutine(job) else asyncio.ensure_future(job))
+    if tasks:
+        await asyncio.gather(*tasks)
+
+
 async def ha_unload_entry(integration, hass, entry) -> bool:
     """Unload an entry the way ``ConfigEntry.async_unload`` does (2024.6+).
 
-    On success the manager runs the ``async_on_unload`` callbacks, deletes
-    ``runtime_data`` and sets the state back to NOT_LOADED -- so a test that
-    reads ``entry.runtime_data`` after an unload gets the AttributeError a
-    stale reader would get in Home Assistant, not yesterday's coordinator.
+    On success the manager runs the ``async_on_unload`` callbacks in its order
+    (``_process_on_unload``: last registered first, a returned coroutine
+    awaited). It then deletes ``runtime_data`` and sets the state back to
+    NOT_LOADED. A test that reads ``entry.runtime_data`` after an unload so gets
+    the AttributeError a stale reader would get in Home Assistant, not
+    yesterday's coordinator.
     """
     ok = await integration.async_unload_entry(hass, entry)
     if ok:
-        for callback in list(getattr(entry, "_on_unload", ())):
-            callback()
-        if hasattr(entry, "_on_unload"):
-            entry._on_unload.clear()
+        await _process_on_unload(entry)
         if hasattr(entry, "runtime_data"):
             delattr(entry, "runtime_data")
         entry.state = ConfigEntryState.NOT_LOADED
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.106299a9.json b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.106299a9.json
new file mode 100644
index 0000000000..d8d7894cd8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.106299a9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_field_marker GUARD_OFF 106299a9",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if suggestion:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.4a4c5683.json b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.4a4c5683.json
deleted file mode 100644
index 8f06881d1b..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.4a4c5683.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_field_marker GUARD_OFF 4a4c5683",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        if row.key == CONF_HOUSE_POWER_ENTITY:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.e08f5b3c.json b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.e08f5b3c.json
deleted file mode 100644
index e71151a9f5..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.GUARD_OFF.e08f5b3c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_field_marker GUARD_OFF e08f5b3c",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            if suggestion:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._accumulate_energy.CMP_BOUND.8a2d264d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._accumulate_energy.CMP_BOUND.8a2d264d.json
new file mode 100644
index 0000000000..9c13def697
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._accumulate_energy.CMP_BOUND.8a2d264d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._accumulate_energy CMP_BOUND 8a2d264d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if energy <= 0:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if energy < 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CLAMP_DROP.ac0a742d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CLAMP_DROP.ac0a742d.json
new file mode 100644
index 0000000000..bbfaa4e525
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CLAMP_DROP.ac0a742d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_drive_pumps CLAMP_DROP ac0a742d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                dt_hours = max(ctx._opt_config.dt_hours, 1e-6)",
+  "reason": "CLAMP_DROP (`dt_hours = (ctx._opt_config.dt_hours)`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator ac0a742d a zero-length step walks the plan at the floor' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.GUARD_OFF.16fff8db.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.GUARD_OFF.16fff8db.json
new file mode 100644
index 0000000000..438b8eb4d3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_house_heat_loss.GUARD_OFF.16fff8db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_learn_house_heat_loss GUARD_OFF 16fff8db",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not np.isfinite(residual):",
+  "reason": "GUARD_OFF (`if False:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 16fff8db a NaN house residual feeds no detector' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_lower_floor_loss.GUARD_OFF.16fff8db.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_lower_floor_loss.GUARD_OFF.16fff8db.json
new file mode 100644
index 0000000000..f5da1ea4fa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_learn_lower_floor_loss.GUARD_OFF.16fff8db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_learn_lower_floor_loss GUARD_OFF 16fff8db",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not np.isfinite(residual):",
+  "reason": "GUARD_OFF (`if False:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 16fff8db a NaN lower-floor residual is not oversized' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.BOOLOP.36d3769d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.BOOLOP.36d3769d.json
new file mode 100644
index 0000000000..3d2ce059fe
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.BOOLOP.36d3769d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.at BOOLOP 36d3769d",
+  "killed_by": "tests/features.py",
+  "old": "            return values[index] if values and index < len(values) else fill",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return values[index] if values or index < len(values) else fill`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.CMP_BOUND.36d3769d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.CMP_BOUND.36d3769d.json
new file mode 100644
index 0000000000..42ed72c9ef
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.CMP_BOUND.36d3769d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.at CMP_BOUND 36d3769d",
+  "killed_by": "tests/features.py",
+  "old": "            return values[index] if values and index < len(values) else fill",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return values[index] if values and index <= len(values) else fill`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.price_known_at.CMP_BOUND.c3e4b79c.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.price_known_at.CMP_BOUND.c3e4b79c.json
deleted file mode 100644
index 68162672da..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.price_known_at.CMP_BOUND.c3e4b79c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.price_known_at CMP_BOUND c3e4b79c",
-  "killed_by": "tests/features.py",
-  "old": "            return bool(known[index]) if index < len(known) else True",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`return bool(known[index]) if index <= len(known) else True`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.BOOLOP.51d5f34e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.BOOLOP.51d5f34e.json
deleted file mode 100644
index f41d1d9399..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.BOOLOP.51d5f34e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.reason_at BOOLOP 51d5f34e",
-  "killed_by": "tests/features.py",
-  "old": "            return codes[index] if codes and index < len(codes) else None",
-  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`return codes[index] if codes or index < len(codes) else None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.CMP_BOUND.51d5f34e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.CMP_BOUND.51d5f34e.json
deleted file mode 100644
index e1c39d27cb..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.CMP_BOUND.51d5f34e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.reason_at CMP_BOUND 51d5f34e",
-  "killed_by": "tests/features.py",
-  "old": "            return codes[index] if codes and index < len(codes) else None",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`return codes[index] if codes and index <= len(codes) else None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.surplus_at.CMP_BOUND.08741441.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.surplus_at.CMP_BOUND.08741441.json
deleted file mode 100644
index 7d0cd1f913..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.surplus_at.CMP_BOUND.08741441.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.surplus_at CMP_BOUND 08741441",
-  "killed_by": "tests/features.py",
-  "old": "            return surplus[index] if index < len(surplus) else None",
-  "reason": "Recorded by `mutation_table.py --drain` against e30b24bbc45afd1174f64f7051d05021e31b6a89: CMP_BOUND (`return surplus[index] if index <= len(surplus) else None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._capacity_caps.GUARD_OFF.3fea1a1d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._capacity_caps.GUARD_OFF.3fea1a1d.json
new file mode 100644
index 0000000000..3911f22e43
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._capacity_caps.GUARD_OFF.3fea1a1d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._capacity_caps GUARD_OFF 3fea1a1d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if p_max <= 0.1:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.GUARD_OFF.84888766.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.GUARD_OFF.84888766.json
new file mode 100644
index 0000000000..b78a169c7e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.GUARD_OFF.84888766.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_valve_target GUARD_OFF 84888766",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not entity_id:",
+  "reason": "GUARD_OFF (`if False:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 84888766 smart_write without a write entity writes nothing' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CLAMP_DROP.38072755.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CLAMP_DROP.38072755.json
new file mode 100644
index 0000000000..1e160c9ff9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CLAMP_DROP.38072755.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins CLAMP_DROP 38072755",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        dt_h = max(ctx._opt_config.time_step_minutes, 1.0) / 60.0",
+  "reason": "CLAMP_DROP (`dt_h = (ctx._opt_config.time_step_minutes) / 60.0`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 38072755 the confidence margins floor the step at 1 min' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.BOOLOP.8635e542.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.BOOLOP.8635e542.json
deleted file mode 100644
index 35f26a2898..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.BOOLOP.8635e542.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._contract_comparison BOOLOP 8635e542",
-  "killed_by": "tests/features.py",
-  "old": "        if kwh > 0 and len(costs) > 1:",
-  "reason": "Recorded by `mutation_table.py --drain` against 816547efe270a08e18e3b92f52185fe8c1fee2ef: BOOLOP (`if kwh > 0 or len(costs) > 1:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.CMP_BOUND.608c280e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.CMP_BOUND.608c280e.json
new file mode 100644
index 0000000000..5a70a4c309
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.CMP_BOUND.608c280e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._contract_comparison CMP_BOUND 608c280e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(costs) > 1:",
+  "reason": "CMP_BOUND (`if len(costs) >= 1:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator contract one priced contract names no cheapest' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.608c280e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.608c280e.json
new file mode 100644
index 0000000000..0a1f974f62
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.608c280e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._contract_comparison GUARD_OFF 608c280e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(costs) > 1:",
+  "reason": "GUARD_OFF (`if False:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator contract one priced contract names no cheapest' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.8635e542.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.8635e542.json
deleted file mode 100644
index ed9aa3bb59..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._contract_comparison.GUARD_OFF.8635e542.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._contract_comparison GUARD_OFF 8635e542",
-  "killed_by": "tests/features.py",
-  "old": "        if kwh > 0 and len(costs) > 1:",
-  "reason": "Recorded by `mutation_table.py --drain` against aca6ea4567034a05e64edcfd8355d42a8079427d: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_mixed_water.CMP_BOUND.5e696d34.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_mixed_water.CMP_BOUND.5e696d34.json
new file mode 100644
index 0000000000..b709df2ca1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_mixed_water.CMP_BOUND.5e696d34.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_mixed_water CMP_BOUND 5e696d34",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if 40.0 - inlet < 1.0:",
+  "reason": "CMP_BOUND (`if 40.0 - inlet <= 1.0:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 5e696d34 an inlet 1 K under the mix still answers' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_mixed_water.CMP_BOUND.8c38caee.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_mixed_water.CMP_BOUND.8c38caee.json
new file mode 100644
index 0000000000..33908c6dcf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_mixed_water.CMP_BOUND.8c38caee.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_mixed_water CMP_BOUND 8c38caee",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if flow > 0:",
+  "reason": "CMP_BOUND (`if flow >= 0:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 8c38caee no shower flow gives no shower minutes' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_mixed_water.GUARD_OFF.5e696d34.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_mixed_water.GUARD_OFF.5e696d34.json
new file mode 100644
index 0000000000..64fe75af21
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_mixed_water.GUARD_OFF.5e696d34.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_mixed_water GUARD_OFF 5e696d34",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if 40.0 - inlet < 1.0:",
+  "reason": "GUARD_OFF (`if False:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 5e696d34 an inlet 1 K under the mix still answers' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_forecast.CMP_BOUND.e55af298.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_forecast.CMP_BOUND.e55af298.json
new file mode 100644
index 0000000000..6a153bca64
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_forecast.CMP_BOUND.e55af298.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_forecast CMP_BOUND e55af298",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return arr if bool(np.any(arr > 0.0)) else None",
+  "reason": "CMP_BOUND (`return arr if bool(np.any(arr >= 0.0)) else None`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator e55af298 an all-zero free-heat forecast is none' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._file_dhw_lead_predictions.CMP_BOUND.8a040c32.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._file_dhw_lead_predictions.CMP_BOUND.8a040c32.json
new file mode 100644
index 0000000000..25ddd866e1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._file_dhw_lead_predictions.CMP_BOUND.8a040c32.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._file_dhw_lead_predictions CMP_BOUND 8a040c32",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if 0 < idx < len(trajectory):",
+  "reason": "CMP_BOUND (`if 0 <= idx < len(trajectory):`, `if 0 < idx <= len(trajectory):`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 8a040c32 the DHW lead index bounds' fails under each mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._file_lead_predictions.CMP_BOUND.8a040c32.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._file_lead_predictions.CMP_BOUND.8a040c32.json
new file mode 100644
index 0000000000..3d99afbd69
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._file_lead_predictions.CMP_BOUND.8a040c32.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._file_lead_predictions CMP_BOUND 8a040c32",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if 0 < idx < len(trajectory):",
+  "reason": "CMP_BOUND (`if 0 <= idx < len(trajectory):`, `if 0 < idx <= len(trajectory):`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 8a040c32 the room lead index bounds' fails under each mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.CMP_BOUND.6deb0603.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.CMP_BOUND.6deb0603.json
new file mode 100644
index 0000000000..612763ed41
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.CMP_BOUND.6deb0603.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence CMP_BOUND 6deb0603",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if modelled_cop <= 0.1:",
+  "reason": "CMP_BOUND (`if modelled_cop < 0.1:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 6deb0603 a modelled COP at or under 0.1 is refused' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.6deb0603.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.6deb0603.json
new file mode 100644
index 0000000000..59db7f5a21
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.6deb0603.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence GUARD_OFF 6deb0603",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if modelled_cop <= 0.1:",
+  "reason": "GUARD_OFF (`if False:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 6deb0603 a modelled COP at or under 0.1 is refused' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.13bad77a.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.13bad77a.json
new file mode 100644
index 0000000000..d171d35735
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.13bad77a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture CMP_BOUND 13bad77a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:",
+  "reason": "CMP_BOUND (`if m[\"n\"] > SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:`, `if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] >= 1e-6:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 13bad77a the aperture step's sample and variance bounds' fails under each mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.97281aaf.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.97281aaf.json
new file mode 100644
index 0000000000..5ce3af1c16
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.97281aaf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture CMP_BOUND 97281aaf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if x <= 1e-6 or not np.isfinite(y):",
+  "reason": "CMP_BOUND (`if x < 1e-6 or not np.isfinite(y):`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 97281aaf a 1e-6 kW solar gain folds no aperture' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.aba82b00.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.aba82b00.json
new file mode 100644
index 0000000000..dab7556c98
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_solar_aperture.CMP_BOUND.aba82b00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture CMP_BOUND aba82b00",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if capacity <= 1e-6 or dt_h <= 1e-6:",
+  "reason": "CMP_BOUND (`if capacity < 1e-6 or dt_h <= 1e-6:`, `if capacity <= 1e-6 or dt_h < 1e-6:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator aba82b00 a 1e-6 capacity or interval folds no aperture' fails under each mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._forecast_arrays.CLAMP_DROP.12b3aee4.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._forecast_arrays.CLAMP_DROP.12b3aee4.json
new file mode 100644
index 0000000000..25b60c4899
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._forecast_arrays.CLAMP_DROP.12b3aee4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._forecast_arrays CLAMP_DROP 12b3aee4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    humidity[i] = float(np.clip(rh, 0.0, 100.0))",
+  "reason": "CLAMP_DROP (`humidity[i] = float((rh))`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 12b3aee4 Open-Meteo humidity is clipped to 100 %' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.CMP_BOUND.4b51e9f6.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.CMP_BOUND.4b51e9f6.json
new file mode 100644
index 0000000000..83e5c6abce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._guard_floor_hold.CMP_BOUND.4b51e9f6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold CMP_BOUND 4b51e9f6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if params.dhw_enabled and state.dhw_temperature < params.dhw_min_temp:",
+  "reason": "CMP_BOUND (`if params.dhw_enabled and state.dhw_temperature <= params.dhw_min_temp:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 4b51e9f6 a tank at the DHW minimum is no floor hold' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.CLAMP_DROP.d7363c5c.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.CLAMP_DROP.d7363c5c.json
new file mode 100644
index 0000000000..507013c1a7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.CLAMP_DROP.d7363c5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._max_pump_rise CLAMP_DROP d7363c5c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        thermal_kw = params.max_electrical_power * max(cop, 1.0)",
+  "reason": "CLAMP_DROP (`thermal_kw = params.max_electrical_power * (cop)`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator d7363c5c a COP under 1 rises as COP 1' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.CMP_BOUND.9f0fd699.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.CMP_BOUND.9f0fd699.json
new file mode 100644
index 0000000000..6c1bdb6b7a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._max_pump_rise.CMP_BOUND.9f0fd699.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._max_pump_rise CMP_BOUND 9f0fd699",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if capacity <= 1e-6:",
+  "reason": "CMP_BOUND (`if capacity < 1e-6:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 9f0fd699 a 1e-6 kWh/K tank has no rise' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.BOOLOP.bbe3b0ca.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.BOOLOP.bbe3b0ca.json
new file mode 100644
index 0000000000..7f22b333b9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.BOOLOP.bbe3b0ca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._on_power_event BOOLOP bbe3b0ca",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if tariff.enabled and factor > 0.0:",
+  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if tariff.enabled or factor > 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.CMP_BOUND.ff55e496.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.CMP_BOUND.ff55e496.json
new file mode 100644
index 0000000000..5c4d0fee96
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.CMP_BOUND.ff55e496.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._on_power_event CMP_BOUND ff55e496",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if 0.0 < spacing <= 0.25:",
+  "reason": "CMP_BOUND (`if 0.0 <= spacing <= 0.25:`, `if 0.0 < spacing < 0.25:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator ff55e496 the power fold's spacing bounds' fails under each mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._outage_dhw_hold.CMP_BOUND.936e7a6e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._outage_dhw_hold.CMP_BOUND.936e7a6e.json
new file mode 100644
index 0000000000..90901cf91c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._outage_dhw_hold.CMP_BOUND.936e7a6e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._outage_dhw_hold CMP_BOUND 936e7a6e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if self._outage_dhw_until is None or utc_elapsed_seconds(self._outage_dhw_until, now) <= 0:",
+  "reason": "CMP_BOUND (`if self._outage_dhw_until is None or utc_elapsed_seconds(self._outage_dhw_until, now) < 0:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 936e7a6e the outage hold ends at its end instant' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._predicted_next_room_temp.CLAMP_DROP.278a1cc1.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._predicted_next_room_temp.CLAMP_DROP.278a1cc1.json
new file mode 100644
index 0000000000..776a721d7b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._predicted_next_room_temp.CLAMP_DROP.278a1cc1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._predicted_next_room_temp CLAMP_DROP 278a1cc1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    / max(ctx._opt_config.time_step_minutes, 1.0)",
+  "reason": "CLAMP_DROP (`/ (ctx._opt_config.time_step_minutes)`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 278a1cc1 the next-room read floors the step at 1 min' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._predicted_next_room_temp.CLAMP_DROP.30397d3b.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._predicted_next_room_temp.CLAMP_DROP.30397d3b.json
new file mode 100644
index 0000000000..9664d47a26
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._predicted_next_room_temp.CLAMP_DROP.30397d3b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._predicted_next_room_temp CLAMP_DROP 30397d3b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        idx = min(steps, len(trajectory) - 1)",
+  "reason": "CLAMP_DROP (`idx = (steps)`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 30397d3b a short trajectory reads its last point' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_measured_production.GUARD_OFF.84888766.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_measured_production.GUARD_OFF.84888766.json
new file mode 100644
index 0000000000..2b1c89812e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_measured_production.GUARD_OFF.84888766.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_measured_production GUARD_OFF 84888766",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        if not entity_id:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._roll_month.GUARD_OFF.1e0eb2cb.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._roll_month.GUARD_OFF.1e0eb2cb.json
new file mode 100644
index 0000000000..e9ef3542f9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._roll_month.GUARD_OFF.1e0eb2cb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._roll_month GUARD_OFF 1e0eb2cb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if closed:",
+  "reason": "GUARD_OFF (`if False:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator 1e0eb2cb a roll closing nothing saves nothing' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.CLAMP_DROP.f237d800.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.CLAMP_DROP.f237d800.json
new file mode 100644
index 0000000000..5c6f065c54
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_ecl110_command.CLAMP_DROP.f237d800.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_ecl110_command CLAMP_DROP f237d800",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            np.clip(displace_value, self._ecl110_displace_min, self._ecl110_displace_max)",
+  "reason": "CLAMP_DROP (`(displace_value)`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator f237d800 the ECL110 displace is clamped to its bounds' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_run_optimization.CMP_BOUND.a306f8ef.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_run_optimization.CMP_BOUND.a306f8ef.json
new file mode 100644
index 0000000000..bbe34ae32c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_run_optimization.CMP_BOUND.a306f8ef.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_run_optimization CMP_BOUND a306f8ef",
+  "killed_by": "tests/entities.py",
+  "old": "            if len(prices) < 4:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if len(prices) <= 4:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.month_channel_totals.GUARD_OFF.dd098db5.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.month_channel_totals.GUARD_OFF.dd098db5.json
new file mode 100644
index 0000000000..81e23b751c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.month_channel_totals.GUARD_OFF.dd098db5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.month_channel_totals GUARD_OFF dd098db5",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not entry:",
+  "reason": "GUARD_OFF (`if False:`): tests/guard_pins.py's check 'R11-MUTPIN-coordinator dd098db5 an empty month has no channel totals' fails under the mutant and passes on the unmutated tree; tools/audit/seat/mutant_run.py --spec, NULL mutant SURVIVED (R11-MUTPIN-coordinator)."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.72d0a180.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.72d0a180.json
new file mode 100644
index 0000000000..78a4e52fbc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.72d0a180.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg BOOLOP 72d0a180",
+  "killed_by": "tests/features_plan.py",
+  "old": "        released = rec.leg_observed and duty not in (current, \"defrost\", None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`released = rec.leg_observed or duty not in (current, \"defrost\", None)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.76222989.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.76222989.json
new file mode 100644
index 0000000000..77d258fe02
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.BOOLOP.76222989.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg BOOLOP 76222989",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if leg is not None and current is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if leg is not None or current is not None:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.CMP_BOUND.f0fae033.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.CMP_BOUND.f0fae033.json
new file mode 100644
index 0000000000..6faac40a4d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.CMP_BOUND.f0fae033.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg CMP_BOUND f0fae033",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if duty not in (\"space\", \"dhw\") or since is None or utc_elapsed_seconds(now, since) < 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if duty not in (\"space\", \"dhw\") or since is None or utc_elapsed_seconds(now, since) <= 0.0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.76222989.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.76222989.json
new file mode 100644
index 0000000000..0106df9318
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.76222989.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg GUARD_OFF 76222989",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if leg is not None and current is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.f0fae033.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.f0fae033.json
new file mode 100644
index 0000000000..7d72a5cb91
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.GUARD_OFF.f0fae033.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg GUARD_OFF f0fae033",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if duty not in (\"space\", \"dhw\") or since is None or utc_elapsed_seconds(now, since) < 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.7a0e1eff.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.7a0e1eff.json
new file mode 100644
index 0000000000..8b15658959
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.7a0e1eff.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg RETURN_DEL 7a0e1eff",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return None if released else (current, leg[1], leg[2], False)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.832d459e.json b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.832d459e.json
new file mode 100644
index 0000000000..4d3c983049
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_current_leg.RETURN_DEL.832d459e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_current_leg RETURN_DEL 832d459e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return duty, since, None, True",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.a072cfb2.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.a072cfb2.json
new file mode 100644
index 0000000000..a4ac2be813
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.a072cfb2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg GUARD_OFF a072cfb2",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if leg is None or wanted not in (\"space\", \"dhw\") or leg[0] == wanted:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.536695c7.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.536695c7.json
new file mode 100644
index 0000000000..3288a7cf52
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.536695c7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg RETURN_DEL 536695c7",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return current",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=17."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.c367d247.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.c367d247.json
new file mode 100644
index 0000000000..feeddac66a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.c367d247.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg RETURN_DEL c367d247",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return _kept_leg(rec, duty, now, rule, legs[i:], start, observed)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.BOOLOP.860be674.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.BOOLOP.860be674.json
new file mode 100644
index 0000000000..6cc5c4b998
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.BOOLOP.860be674.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_page BOOLOP 860be674",
+  "killed_by": "tests/features_model.py",
+  "old": "    if _separated(saved) and pump & {saved.get(k) for k in probes}:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if _separated(saved) or pump & {saved.get(k) for k in probes}:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.2eb00696.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.2eb00696.json
new file mode 100644
index 0000000000..cfbad4f4b9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.2eb00696.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_page GUARD_OFF 2eb00696",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not saved.get(flow):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.860be674.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.860be674.json
new file mode 100644
index 0000000000..df241fa7f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.GUARD_OFF.860be674.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_page GUARD_OFF 860be674",
+  "killed_by": "tests/features_model.py",
+  "old": "    if _separated(saved) and pump & {saved.get(k) for k in probes}:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.RETURN_DEL.40cfd3f7.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.RETURN_DEL.40cfd3f7.json
new file mode 100644
index 0000000000..ab9f3102fc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_page.RETURN_DEL.40cfd3f7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_page RETURN_DEL 40cfd3f7",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return page",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.49fce280.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.49fce280.json
new file mode 100644
index 0000000000..cf04745ca0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.49fce280.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_refusal BOOLOP 49fce280",
+  "killed_by": "tests/features_model.py",
+  "old": "    return {\"base\": \"house_flow_meter_direct_slab\"} if params.two_zone_enabled and params.slab_fed_direct else {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return {\"base\": \"house_flow_meter_direct_slab\"} if params.two_zone_enabled or params.slab_fed_direct else {}`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.b27b7d00.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.b27b7d00.json
new file mode 100644
index 0000000000..3996c440d8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.BOOLOP.b27b7d00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_refusal BOOLOP b27b7d00",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not any(k in page and page[k] != current.get(k) for k in HOUSE_HEAT_KEYS) or not saved.get(flow):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not any(k in page or page[k] != current.get(k) for k in HOUSE_HEAT_KEYS) or not saved.get(flow):`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b0a6659c.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b0a6659c.json
new file mode 100644
index 0000000000..9e9b5ac1f3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b0a6659c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_refusal GUARD_OFF b0a6659c",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not all(map(saved.get, probes)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b27b7d00.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b27b7d00.json
new file mode 100644
index 0000000000..edf3aa4e1d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.GUARD_OFF.b27b7d00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_refusal GUARD_OFF b27b7d00",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not any(k in page and page[k] != current.get(k) for k in HOUSE_HEAT_KEYS) or not saved.get(flow):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=223."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.RETURN_DEL.49fce280.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.RETURN_DEL.49fce280.json
new file mode 100644
index 0000000000..74c3cc9215
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_meter_refusal.RETURN_DEL.49fce280.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_meter_refusal RETURN_DEL 49fce280",
+  "killed_by": "tests/features_model.py",
+  "old": "    return {\"base\": \"house_flow_meter_direct_slab\"} if params.two_zone_enabled and params.slab_fed_direct else {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.10006d13.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.10006d13.json
new file mode 100644
index 0000000000..ca48085f13
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.10006d13.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_probe_suggestions GUARD_OFF 10006d13",
+  "killed_by": "tests/features_model.py",
+  "old": "    if cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.80e8a794.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.80e8a794.json
new file mode 100644
index 0000000000..359f04c653
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.GUARD_OFF.80e8a794.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_probe_suggestions GUARD_OFF 80e8a794",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if mixing_valve.is_throttling(cfg.get(const.CONF_MIXING_VALVE_MODE)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.RETURN_DEL.929316b9.json b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.RETURN_DEL.929316b9.json
new file mode 100644
index 0000000000..baa45bab67
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/house_probe_suggestions.RETURN_DEL.929316b9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:house_probe_suggestions RETURN_DEL 929316b9",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return {supply: cfg.get(const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY), ret: cfg.get(const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.CMP_BOUND.fb40cfc4.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.CMP_BOUND.fb40cfc4.json
new file mode 100644
index 0000000000..8806b3ef8e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.CMP_BOUND.fb40cfc4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_house_heat_kw CMP_BOUND fb40cfc4",
+  "killed_by": "tests/features_model.py",
+  "old": "    if flow.value < MIN_RUN_FLOW_KG_S:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if flow.value <= MIN_RUN_FLOW_KG_S:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.63d18fab.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.63d18fab.json
new file mode 100644
index 0000000000..aca6f097d5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.63d18fab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_house_heat_kw GUARD_OFF 63d18fab",
+  "killed_by": "tests/features_model.py",
+  "old": "    if cooling or not all(cfg.get(k) for k in HOUSE_HEAT_KEYS):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.c7df9da5.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.c7df9da5.json
new file mode 100644
index 0000000000..7da7cedc35
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.c7df9da5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_house_heat_kw GUARD_OFF c7df9da5",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not (flow.ok and supply.ok and returned.ok):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.fb40cfc4.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.fb40cfc4.json
new file mode 100644
index 0000000000..757868072f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.GUARD_OFF.fb40cfc4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_house_heat_kw GUARD_OFF fb40cfc4",
+  "killed_by": "tests/features_model.py",
+  "old": "    if flow.value < MIN_RUN_FLOW_KG_S:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.RETURN_DEL.3a4c761e.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.RETURN_DEL.3a4c761e.json
new file mode 100644
index 0000000000..774c71592b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_house_heat_kw.RETURN_DEL.3a4c761e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_house_heat_kw RETURN_DEL 3a4c761e",
+  "killed_by": "tests/features_model.py",
+  "old": "    return thermal_output_kw(flow.value, supply.value, returned.value)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/@module.CONST.36a67d48.json b/tests/mutation_ledger/killed_by/heat_price.py/@module.CONST.36a67d48.json
new file mode 100644
index 0000000000..2a55bcb2aa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/@module.CONST.36a67d48.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:<module> CONST 36a67d48",
+  "killed_by": "tests/features_plan.py",
+  "old": "HEAT_PRICE_DECIMALS = 3",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`HEAT_PRICE_DECIMALS = 6`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.CMP_BOUND.49115b76.json b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.CMP_BOUND.49115b76.json
new file mode 100644
index 0000000000..f2e047154a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.CMP_BOUND.49115b76.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:dhw_cops CMP_BOUND 49115b76",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if combi_dhw_fraction is not None or dhw_temps is None or len(dhw_temps) < n:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if combi_dhw_fraction is not None or dhw_temps is None or len(dhw_temps) <= n:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.GUARD_OFF.49115b76.json b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.GUARD_OFF.49115b76.json
new file mode 100644
index 0000000000..d0aeb6dfb9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.GUARD_OFF.49115b76.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:dhw_cops GUARD_OFF 49115b76",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if combi_dhw_fraction is not None or dhw_temps is None or len(dhw_temps) < n:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.RETURN_DEL.d7d8451d.json b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.RETURN_DEL.d7d8451d.json
new file mode 100644
index 0000000000..9ee8b38384
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.RETURN_DEL.d7d8451d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:dhw_cops RETURN_DEL d7d8451d",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return [float(c) for c in planner._dhw_cop_profile(outdoor_temps, dhw_temps[:n], humidity)]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.02f90347.json b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.02f90347.json
new file mode 100644
index 0000000000..051ebd8359
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.02f90347.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:heat_prices CMP_BOUND 02f90347",
+  "killed_by": "tests/features_plan.py",
+  "old": "        price = prices[i] if i < len(prices) else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`price = prices[i] if i <= len(prices) else None`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.590cbb01.json b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.590cbb01.json
new file mode 100644
index 0000000000..416fda766a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.590cbb01.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:heat_prices CMP_BOUND 590cbb01",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if cooling or price is None or cop is None or not math.isfinite(cop) or cop <= 0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if cooling or price is None or cop is None or not math.isfinite(cop) or cop < 0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.dc9df288.json b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.dc9df288.json
new file mode 100644
index 0000000000..09296a04f4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.dc9df288.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:heat_prices CMP_BOUND dc9df288",
+  "killed_by": "tests/plan_view.py",
+  "old": "        cop = cops[i] if i < len(cops) else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`cop = cops[i] if i <= len(cops) else None`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.GUARD_OFF.590cbb01.json b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.GUARD_OFF.590cbb01.json
new file mode 100644
index 0000000000..7944917f29
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.GUARD_OFF.590cbb01.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:heat_prices GUARD_OFF 590cbb01",
+  "killed_by": "tests/plan_view.py",
+  "old": "        if cooling or price is None or cop is None or not math.isfinite(cop) or cop <= 0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..2f9b493efe
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:heat_prices RETURN_DEL a8227ccf",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/space_cops.CMP_BOUND.00a5c8dd.json b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.CMP_BOUND.00a5c8dd.json
new file mode 100644
index 0000000000..3770017832
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.CMP_BOUND.00a5c8dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:space_cops CMP_BOUND 00a5c8dd",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if buffer_temps is None or len(buffer_temps) < n:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if buffer_temps is None or len(buffer_temps) <= n:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.00a5c8dd.json b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.00a5c8dd.json
new file mode 100644
index 0000000000..9b0eb700c1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.00a5c8dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:space_cops GUARD_OFF 00a5c8dd",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if buffer_temps is None or len(buffer_temps) < n:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.323b210c.json b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.323b210c.json
new file mode 100644
index 0000000000..22d41fe8b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.323b210c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:space_cops GUARD_OFF 323b210c",
+  "killed_by": "tests/structure.py",
+  "old": "    if mixing_valve.is_throttling(model.params.mixing_valve_mode):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_float_list.BOOLOP.ce59168f.json b/tests/mutation_ledger/killed_by/optimizer.py/_float_list.BOOLOP.ce59168f.json
new file mode 100644
index 0000000000..2b912b308d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_float_list.BOOLOP.ce59168f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_float_list BOOLOP ce59168f",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return [float(v) for v in values] if values is not None and keep else []",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return [float(v) for v in values] if values is not None or keep else []`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_float_list.RETURN_DEL.ce59168f.json b/tests/mutation_ledger/killed_by/optimizer.py/_float_list.RETURN_DEL.ce59168f.json
new file mode 100644
index 0000000000..978d420411
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_float_list.RETURN_DEL.ce59168f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_float_list RETURN_DEL ce59168f",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return [float(v) for v in values] if values is not None and keep else []",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_mode.py/served_duty.RETURN_DEL.5d2f1fc7.json b/tests/mutation_ledger/killed_by/pump_mode.py/served_duty.RETURN_DEL.5d2f1fc7.json
new file mode 100644
index 0000000000..a134a1d85a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_mode.py/served_duty.RETURN_DEL.5d2f1fc7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_mode.py:served_duty RETURN_DEL 5d2f1fc7",
+  "killed_by": "tests/structure.py",
+  "old": "    return None if raw is None else _DUTY_WORDS.get(_fold(raw))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.BOOLOP.dfca782e.json b/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.BOOLOP.dfca782e.json
new file mode 100644
index 0000000000..f6b1caf442
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.BOOLOP.dfca782e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:observed_duty BOOLOP dfca782e",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return (duty, since) if dhw_enabled and duty is not None else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return (duty, since) if dhw_enabled or duty is not None else None`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.RETURN_DEL.dfca782e.json b/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.RETURN_DEL.dfca782e.json
new file mode 100644
index 0000000000..2148fcdfc4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/observed_duty.RETURN_DEL.dfca782e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:observed_duty RETURN_DEL dfca782e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return (duty, since) if dhw_enabled and duty is not None else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.BOOLOP.8b9ca8de.json b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.BOOLOP.8b9ca8de.json
new file mode 100644
index 0000000000..a7e78fcc17
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.BOOLOP.8b9ca8de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:read_duty BOOLOP 8b9ca8de",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not (reading.ok and reading.text):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not (reading.ok or reading.text):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.GUARD_OFF.8b9ca8de.json b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.GUARD_OFF.8b9ca8de.json
new file mode 100644
index 0000000000..311597a62e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.GUARD_OFF.8b9ca8de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:read_duty GUARD_OFF 8b9ca8de",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if not (reading.ok and reading.text):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.RETURN_DEL.59a560a8.json b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.RETURN_DEL.59a560a8.json
new file mode 100644
index 0000000000..e58704b02b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/read_duty.RETURN_DEL.59a560a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:read_duty RETURN_DEL 59a560a8",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return pump_mode.served_duty(reading.text), getattr(state, \"last_changed\", None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_signals.py/with_dhw_under_way.GUARD_OFF.16420352.json b/tests/mutation_ledger/killed_by/pump_signals.py/with_dhw_under_way.GUARD_OFF.16420352.json
new file mode 100644
index 0000000000..5f74ce4184
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_signals.py/with_dhw_under_way.GUARD_OFF.16420352.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_signals.py:with_dhw_under_way GUARD_OFF 16420352",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if duty in (\"dhw\", \"space\", \"idle\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/repairs.py/DhwSetpointRepairFlow.async_step_confirm.BOOLOP.e2b4d39d.json b/tests/mutation_ledger/killed_by/repairs.py/DhwSetpointRepairFlow.async_step_confirm.BOOLOP.e2b4d39d.json
new file mode 100644
index 0000000000..4808691927
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/repairs.py/DhwSetpointRepairFlow.async_step_confirm.BOOLOP.e2b4d39d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/repairs.py:DhwSetpointRepairFlow.async_step_confirm BOOLOP e2b4d39d",
+  "killed_by": "tests/features_surface.py",
+  "old": "        if entity_id and value is not None:",
+  "reason": "R11-MUTPIN-repairs: BOOLOP (`if entity_id or value is not None:`) sends a notice naming its entity but no value or target to `float(None)`, which raises and leaves the flow unfinished. tests/features_surface.py's `a DHW set-point Fix naming its entity but no value writes nothing and still closes the flow` reads it: `mutant_run.py --spec`, SURVIVED NULL and SURVIVED at the merge base 0718b3c629, KILLED at the head. The nightly drain at 004f30d3f5 also recorded tests/typing_ruler.py rc=0 -> rc=1 on it."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.08744b80.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.08744b80.json
new file mode 100644
index 0000000000..57d0aec623
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.08744b80.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.book_measured CMP_BOUND 08744b80",
+  "killed_by": "tests/features_model.py",
+  "old": "        if heat_kw is not None and start is not None and end is not None and end > start and self.samples and (",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if heat_kw is not None and start is not None and end is not None and end >= start and self.samples and (`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.2bf601e8.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.2bf601e8.json
new file mode 100644
index 0000000000..0f15f30767
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.book_measured.CMP_BOUND.2bf601e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.book_measured CMP_BOUND 2bf601e8",
+  "killed_by": "tests/features_model.py",
+  "old": "                last := self.samples[-1]).phase in (PHASE_SETTLING, PHASE_STEP) and abs(last.when - start) * 2 <= end - start:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`last := self.samples[-1]).phase in (PHASE_SETTLING, PHASE_STEP) and abs(last.when - start) * 2 < end - start:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.681c2d3e.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.681c2d3e.json
new file mode 100644
index 0000000000..bf3983296c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.681c2d3e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_series RETURN_DEL 681c2d3e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return rooms, outdoors, powers, dts, measured",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.a6fd9186.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.a6fd9186.json
deleted file mode 100644
index 595196937b..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/_slab_series.RETURN_DEL.a6fd9186.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_series RETURN_DEL a6fd9186",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "    return rooms, outdoors, powers, dts",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_step.GUARD_OFF.57f53db8.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_step.GUARD_OFF.57f53db8.json
new file mode 100644
index 0000000000..441c77b54f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_step.GUARD_OFF.57f53db8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_step GUARD_OFF 57f53db8",
+  "killed_by": "tests/features_model.py",
+  "old": "        if house_heat_kw is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=29."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.76e8647a.json b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.76e8647a.json
new file mode 100644
index 0000000000..f9804ff124
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.76e8647a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:<module> CONST 76e8647a",
+  "killed_by": "tests/features_model.py",
+  "old": "METERED_CORRECTIONS = 3",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`METERED_CORRECTIONS = 6`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.c0bd9796.json b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.c0bd9796.json
new file mode 100644
index 0000000000..99641f7e89
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/@module.CONST.c0bd9796.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:<module> CONST c0bd9796",
+  "killed_by": "tests/features_model.py",
+  "old": "METERED_TOLERANCE = 1e-4",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`METERED_TOLERANCE = 0.0002e-4`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.BOOLOP.52cfcdc5.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.BOOLOP.52cfcdc5.json
new file mode 100644
index 0000000000..2eac7afb5b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.BOOLOP.52cfcdc5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step BOOLOP 52cfcdc5",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not mixing_valve.is_throttling(p.mixing_valve_mode) or (p.two_zone_enabled and p.slab_fed_direct):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not mixing_valve.is_throttling(p.mixing_valve_mode) or (p.two_zone_enabled or p.slab_fed_direct):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.40f9efc0.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.40f9efc0.json
new file mode 100644
index 0000000000..176f950d7c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.40f9efc0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step CMP_BOUND 40f9efc0",
+  "killed_by": "tests/features_model.py",
+  "old": "        model._step_house = MeteredStep(house_kw, house_kw > 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`model._step_house = MeteredStep(house_kw, house_kw >= 0.0)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.aac37f39.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.aac37f39.json
new file mode 100644
index 0000000000..60ad3b30ea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.aac37f39.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step CMP_BOUND aac37f39",
+  "killed_by": "tests/features_model.py",
+  "old": "    model._step_house = MeteredStep(shortfall, False, abs(shortfall) > METERED_TOLERANCE * house_kw, passes)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`model._step_house = MeteredStep(shortfall, False, abs(shortfall) >= METERED_TOLERANCE * house_kw, passes)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.b7a6830c.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.b7a6830c.json
new file mode 100644
index 0000000000..a3442f079e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.CMP_BOUND.b7a6830c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step CMP_BOUND b7a6830c",
+  "killed_by": "tests/features_model.py",
+  "old": "    if delivered_kw <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if delivered_kw < 0.0:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.52cfcdc5.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.52cfcdc5.json
new file mode 100644
index 0000000000..e28a5bb8a3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.52cfcdc5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step GUARD_OFF 52cfcdc5",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not mixing_valve.is_throttling(p.mixing_valve_mode) or (p.two_zone_enabled and p.slab_fed_direct):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.67af1ccd.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.67af1ccd.json
new file mode 100644
index 0000000000..125359491c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.67af1ccd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step GUARD_OFF 67af1ccd",
+  "killed_by": "tests/features_model.py",
+  "old": "            if abs(delivered_kw - house_kw) <= METERED_TOLERANCE * house_kw or delivered_kw <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.b7a6830c.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.b7a6830c.json
new file mode 100644
index 0000000000..dddcd4f47a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.GUARD_OFF.b7a6830c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step GUARD_OFF b7a6830c",
+  "killed_by": "tests/features_model.py",
+  "old": "    if delivered_kw <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.48ca4fb4.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.48ca4fb4.json
new file mode 100644
index 0000000000..5ddb9feed9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.48ca4fb4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step RETURN_DEL 48ca4fb4",
+  "killed_by": "tests/features_model.py",
+  "old": "    return result",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.c701ef27.json b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.c701ef27.json
new file mode 100644
index 0000000000..32bf4a1250
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/metered_step.RETURN_DEL.c701ef27.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step RETURN_DEL c701ef27",
+  "killed_by": "tests/features_model.py",
+  "old": "        return result",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json
deleted file mode 100644
index f065606ce2..0000000000
--- a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 4cd94517",
-  "killed_by": "tests/features.py",
-  "old": "        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`drawn = (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4. Each of the 2 sites under this anchor was killed."
-}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.805d6f10.json
similarity index 51%
rename from tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json
rename to tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.805d6f10.json
index 4aad033554..78025ea6f2 100644
--- a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.805d6f10.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 67408c0f",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 805d6f10",
   "killed_by": "tests/features_model.py",
-  "old": "            [(np.maximum(0.0, ua * (flow_set - T_slab)), T_slab)], flow_set, T_buf,",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0), T_slab)], flow_set, T_buf,`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+  "old": "            [(np.maximum(0.0, ua * (flow_set - T_slab)) * emitter_factor, T_slab)], flow_set, T_buf,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0) * emitter_factor, T_slab)], flow_set, T_buf,`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.83e4daf1.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.83e4daf1.json
new file mode 100644
index 0000000000..6955e7d506
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.83e4daf1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 83e4daf1",
+  "killed_by": "tests/features_model.py",
+  "old": "        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab)) * emitter_factor",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`drawn = (0.0) * emitter_factor`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_flow_set.RETURN_DEL.6d283db9.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_flow_set.RETURN_DEL.6d283db9.json
new file mode 100644
index 0000000000..37ae648950
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_flow_set.RETURN_DEL.6d283db9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_flow_set RETURN_DEL 6d283db9",
+  "killed_by": "tests/features_model.py",
+  "old": "    return valve_flow_set(p, valve_target, outdoor_temp, zone_loss[0], ua_rad + ua_floor, zone_loss[1])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.225a550f.json
similarity index 56%
rename from tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json
rename to tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.225a550f.json
index 3904ae430c..e739a15de3 100644
--- a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.225a550f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP a7e43078",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP 225a550f",
   "killed_by": "tests/features_model.py",
-  "old": "        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)), T_upper),",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0), T_upper),`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)) * emitter_factor, T_upper),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0) * emitter_factor, T_upper),`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.37234d30.json
similarity index 56%
rename from tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json
rename to tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.37234d30.json
index 23d9c9a5c6..cb2134ce68 100644
--- a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.37234d30.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP a1b52744",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP 37234d30",
   "killed_by": "tests/features_model.py",
-  "old": "         (np.maximum(0.0, ua_floor * (flow_set - T_slab)), T_slab)],",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`((0.0), T_slab)],`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "         (np.maximum(0.0, ua_floor * (flow_set - T_slab)) * emitter_factor, T_slab)],",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`((0.0) * emitter_factor, T_slab)],`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/survivor_triage/accuracy.py/@module.CONST.4ac79a47.json b/tests/mutation_ledger/survivor_triage/accuracy.py/@module.CONST.4ac79a47.json
index 5e6091c0b5..f5dfc49df1 100644
--- a/tests/mutation_ledger/survivor_triage/accuracy.py/@module.CONST.4ac79a47.json
+++ b/tests/mutation_ledger/survivor_triage/accuracy.py/@module.CONST.4ac79a47.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/accuracy.py:<module> CONST 4ac79a47",
+  "due": "2027-01-11",
   "old": "PROMISE_DAYS = 2",
+  "owner": "debt:D3-s2",
   "reason": "Survival measured by the CI pin chain at head 18a04ed62 (run 38090917611, shard drivers over the recorded net, ratchet base 6be88834): no driver killed it. Doubling the retention to 4 days is real behavior -- note_promise prunes sorted(promises)[:-PROMISE_DAYS] and _stored_promises keeps the newest PROMISE_DAYS -- but tests/features.py's UX-6 bound check asserts len(promises) == PROMISE_DAYS against the very constant the mutant doubles, and its fixture notes exactly 4 days of promises, so the mutated bound passes its own assertion. A check pinning the design value 2 (today plus yesterday, the U2 decision) or asserting the retained set rather than its size would kill it; none is recorded.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/accuracy.py/AccuracyTracker.note_promise.GUARD_OFF.eb1bcbd4.json b/tests/mutation_ledger/survivor_triage/accuracy.py/AccuracyTracker.note_promise.GUARD_OFF.eb1bcbd4.json
index 59cc2c1ea3..60e203245e 100644
--- a/tests/mutation_ledger/survivor_triage/accuracy.py/AccuracyTracker.note_promise.GUARD_OFF.eb1bcbd4.json
+++ b/tests/mutation_ledger/survivor_triage/accuracy.py/AccuracyTracker.note_promise.GUARD_OFF.eb1bcbd4.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.note_promise GUARD_OFF eb1bcbd4",
+  "due": "2027-01-11",
   "old": "        if promise is None:",
+  "owner": "debt:D3-s2",
   "reason": "Survival measured by the CI pin chain at head 18a04ed62 (run 38090917611, shard drivers over the recorded net, ratchet base 6be88834): no driver killed it. Guard off stores None under the day key. replay() already treats a None promise as absent and _stored_promise drops it at persistence, so the difference shows only in the `day in self.promises` clause: a first midnight-hour plan that cannot promise, followed by a second solve in the same hour that could. tests/features.py's UX-6 fixture notes a failing midnight plan never followed by a valid one in the same hour; no recorded driver builds that sequence.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/accuracy.py/_stored_promise.CMP_BOUND.892f9a17.json b/tests/mutation_ledger/survivor_triage/accuracy.py/_stored_promise.CMP_BOUND.892f9a17.json
index d2f0affa16..bdaceb9173 100644
--- a/tests/mutation_ledger/survivor_triage/accuracy.py/_stored_promise.CMP_BOUND.892f9a17.json
+++ b/tests/mutation_ledger/survivor_triage/accuracy.py/_stored_promise.CMP_BOUND.892f9a17.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/accuracy.py:_stored_promise CMP_BOUND 892f9a17",
+  "due": "2027-01-11",
   "old": "            or len(room) != len(cost) or len(room) < 2",
+  "owner": "debt:D3-s2",
   "reason": "Survival measured by the CI pin chain at head 18a04ed62 (run 38090917611, shard drivers over the recorded net, ratchet base 6be88834): no driver killed it. Moving the len(room) < 2 bound rejects a minimal valid promise of exactly 2 points (len <= 2 instead of < 2). The UX-6 bad-promise row in tests/features.py is dropped by the ragged-cost arm, not the length arm, and every valid stored promise in the fixtures is 97 points; no recorded driver stores a minimal 2-point promise.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/accuracy.py/measured_since.CMP_BOUND.2450df54.json b/tests/mutation_ledger/survivor_triage/accuracy.py/measured_since.CMP_BOUND.2450df54.json
index 3503aecd50..f396cdb913 100644
--- a/tests/mutation_ledger/survivor_triage/accuracy.py/measured_since.CMP_BOUND.2450df54.json
+++ b/tests/mutation_ledger/survivor_triage/accuracy.py/measured_since.CMP_BOUND.2450df54.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/accuracy.py:measured_since CMP_BOUND 2450df54",
+  "due": "2027-01-11",
   "old": "    span = [s for s in samples if start < s.when <= end]",
+  "owner": "debt:D3-s2",
   "reason": "Survival measured by the CI pin chain at head 18a04ed62 (run 38090917611, shard drivers over the recorded net, ratchet base 6be88834): no driver killed it. Moving either bound by one includes or excludes only a sample whose when is exactly the promise start or exactly its 24 h end. A sample settles the interval ending at its when, so the boundary case is reachable in principle; tests/features.py's UX-6 fixture records samples at 15-minute offsets from the start and its out-of-span sample at +30 h, never one exactly on a bound; no recorded driver does.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.CLAMP_DROP.1520a942.json b/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.CLAMP_DROP.1520a942.json
index 1a42fd6f9d..595e4ada0a 100644
--- a/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.CLAMP_DROP.1520a942.json
+++ b/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.CLAMP_DROP.1520a942.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/accuracy.py:plan_promise CLAMP_DROP 1520a942",
+  "due": "2027-01-11",
   "old": "    steps = min(int(round(PROMISE_SPAN_H / dt_h)), len(room) - 1, len(space), len(prices))",
+  "owner": "debt:D3-s2",
   "reason": "Survival measured by the CI pin chain at head 18a04ed62 (run 38090917611, shard drivers over the recorded net, ratchet base 6be88834): no driver killed it. Dropping the min keeps steps at the full day span; Python slicing then truncates each array to its own length, so a plan shorter than the day returns room/cost arrays of mismatched lengths where the clamp had aligned them. tests/features.py's UX-6 fixture passes arrays all exactly 96 long, where min(...) is the same value either way; no recorded driver solves a plan shorter than PROMISE_SPAN_H.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.CMP_BOUND.f4529abb.json b/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.CMP_BOUND.f4529abb.json
index c1bf48d76d..6766ca4bbb 100644
--- a/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.CMP_BOUND.f4529abb.json
+++ b/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.CMP_BOUND.f4529abb.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/accuracy.py:plan_promise CMP_BOUND f4529abb",
+  "due": "2027-01-11",
   "old": "    if steps < 1 or (dhw and len(dhw) < steps):",
+  "owner": "debt:D3-s2",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 3 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 2 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 6918cb4b213de25c5d6a560578127beef14f0e43: CMP_BOUND (`if steps <= 1 or (dhw and len(dhw) < steps):`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.GUARD_OFF.f4529abb.json b/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.GUARD_OFF.f4529abb.json
index c506d95a7b..89d2879eaf 100644
--- a/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.GUARD_OFF.f4529abb.json
+++ b/tests/mutation_ledger/survivor_triage/accuracy.py/plan_promise.GUARD_OFF.f4529abb.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/accuracy.py:plan_promise GUARD_OFF f4529abb",
+  "due": "2027-01-11",
   "old": "    if steps < 1 or (dhw and len(dhw) < steps):",
+  "owner": "debt:D3-s2",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 3 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 6918cb4b213de25c5d6a560578127beef14f0e43: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/approach.py/_levels.CLAMP_DROP.b9e48136.json b/tests/mutation_ledger/survivor_triage/approach.py/_levels.CLAMP_DROP.b9e48136.json
index bbb254d8e7..0cde98c1db 100644
--- a/tests/mutation_ledger/survivor_triage/approach.py/_levels.CLAMP_DROP.b9e48136.json
+++ b/tests/mutation_ledger/survivor_triage/approach.py/_levels.CLAMP_DROP.b9e48136.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/approach.py:_levels CLAMP_DROP b9e48136",
+  "due": "2027-01-11",
   "old": "        level = max(float(np.median(list(b))), floor_kw)",
+  "owner": "debt:D3-s3",
   "reason": "Survived every check of tests/features_plan.py's approach section (its 15 checks, including the six checks this repair to pull request 3907 added, which kill 25 of the diff's 30 unpinned sites), driven one mutant at a time with a comment-only null control surviving beside it; the clamp `max(median, floor_kw)` is read only by the next line's `level <= (1.0 + tolerance) * floor_kw`, which breaks on every median at or under the floor once tolerance >= 0 and floor_kw >= 0: past that break the level is already above the floor and the clamp is the identity. Every caller passes AGREE_TOLERANCE (0.15) and a floor that is a configured minimum electrical power or the learned floor; entry_levels and ramp_levels refuse a floor at or under 0. The two forms differ only for a negative floor with a negative median under a positive tolerance, which no caller passes: not shown equivalent for that input. Measured at 9983dab637 plus the repair's checks.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/interval_boosted.CMP_BOUND.fb708b7a.json b/tests/mutation_ledger/survivor_triage/boost.py/interval_boosted.CMP_BOUND.fb708b7a.json
index a7d446f4c8..c0af6ab252 100644
--- a/tests/mutation_ledger/survivor_triage/boost.py/interval_boosted.CMP_BOUND.fb708b7a.json
+++ b/tests/mutation_ledger/survivor_triage/boost.py/interval_boosted.CMP_BOUND.fb708b7a.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/boost.py:interval_boosted CMP_BOUND fb708b7a",
+  "due": "2027-01-11",
   "old": "    if end is None or utc_elapsed_seconds(end, now) <= 0:",
+  "owner": "debt:D3-s3",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 82d1f47f20c0557f6898f843960eaa64bb20cbfd: CMP_BOUND (`if end is None or utc_elapsed_seconds(end, now) < 0:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/space_learning_frozen.CMP_BOUND.ad026ebf.json b/tests/mutation_ledger/survivor_triage/boost.py/space_learning_frozen.CMP_BOUND.ad026ebf.json
index 777fb89a35..918ea2a753 100644
--- a/tests/mutation_ledger/survivor_triage/boost.py/space_learning_frozen.CMP_BOUND.ad026ebf.json
+++ b/tests/mutation_ledger/survivor_triage/boost.py/space_learning_frozen.CMP_BOUND.ad026ebf.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/boost.py:space_learning_frozen CMP_BOUND ad026ebf",
+  "due": "2027-01-11",
   "old": "    return tail is not None and utc_elapsed_seconds(tail, now) > 0",
+  "owner": "debt:D3-s3",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 3 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 82d1f47f20c0557f6898f843960eaa64bb20cbfd: CMP_BOUND (`return tail is not None and utc_elapsed_seconds(tail, now) >= 0`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/boost.py/space_learning_frozen.RETURN_DEL.ad026ebf.json b/tests/mutation_ledger/survivor_triage/boost.py/space_learning_frozen.RETURN_DEL.ad026ebf.json
index 3655932fe8..f0953f2222 100644
--- a/tests/mutation_ledger/survivor_triage/boost.py/space_learning_frozen.RETURN_DEL.ad026ebf.json
+++ b/tests/mutation_ledger/survivor_triage/boost.py/space_learning_frozen.RETURN_DEL.ad026ebf.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/boost.py:space_learning_frozen RETURN_DEL ad026ebf",
+  "due": "2027-01-11",
   "old": "    return tail is not None and utc_elapsed_seconds(tail, now) > 0",
+  "owner": "debt:D3-s3",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 3 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 82d1f47f20c0557f6898f843960eaa64bb20cbfd: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CMP_BOUND.8c3893c0.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CMP_BOUND.8c3893c0.json
index 5a9a55662c..dfc0fc22c4 100644
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CMP_BOUND.8c3893c0.json
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._async_drive_pumps.CMP_BOUND.8c3893c0.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_drive_pumps CMP_BOUND 8c3893c0",
+  "due": "2027-01-11",
   "old": "                abs(finite_float(action.get(\"displace_value\"), 0.0)) > 0.01",
+  "owner": "debt:D3-s1",
   "reason": "Survival measured by `python3 tests/mutation_table.py --pin-killed --base origin/main` on the R10-ARCH-SHAPES branch (#2819), and by CI's pin shards over every recorded driver at 4b513acdd (mutation-autofix: skip-nothing-killed): no driver killed it. The mutant moves `> 0.01` to `>= 0.01`, so it differs only for a curve displacement of exactly 0.01 K, where it marks the space pump curve-driven. The line predates this branch (it read `_as_float` on main, unpinned there too); #2819 changed only the coercer name, which re-keys the site. A check driving `_async_drive_pumps` with `displace_value == 0.01` and reading the pump command would kill it; none is recorded.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CMP_BOUND.789d92ca.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CMP_BOUND.789d92ca.json
new file mode 100644
index 0000000000..009fb3c579
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._confidence_margins.CMP_BOUND.789d92ca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins CMP_BOUND 789d92ca",
+  "old": "        if damp <= 1e-9:",
+  "reason": "Equivalent (CMP_BOUND, `if damp <= 1e-9:` to `<`). The arms differ only at damp == 1e-9 exactly. damp = 1.0 - self._accuracy.trust(), and trust() returns 0.5 or a value clipped to [0, 1] (accuracy.py). For trust in [0.5, 1] the subtraction is exact (Sterbenz) and damp is an integer multiple of 2**-53, the float spacing in [0.5, 1); 1e-9 is not one ((1e-9 / 2**-53).is_integer() is False). For trust below 0.5, damp exceeds 0.5. So damp never equals 1e-9 and the two comparisons agree on every reachable value. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._current_humidity.GUARD_OFF.cdf855f8.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._current_humidity.GUARD_OFF.cdf855f8.json
new file mode 100644
index 0000000000..8db1390347
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._current_humidity.GUARD_OFF.cdf855f8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_humidity GUARD_OFF cdf855f8",
+  "old": "        if not self._weather_forecast:",
+  "reason": "Equivalent (GUARD_OFF, `if not self._weather_forecast:` to `if False:`). _weather_forecast is initialised to [] and only ever assigned lists (the forecast service's rows or _fabricated_forecast's); on an empty one the mutant's loop runs no iteration, best stays None, and the tail returns None (`finite_float(best[1]) if best is not None else None`), the original's value; dt_util.now() is a read. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_plan_fields.BOOLOP.9f6bb651.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_plan_fields.BOOLOP.9f6bb651.json
index f36f694cd0..4bcfd85a73 100644
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_plan_fields.BOOLOP.9f6bb651.json
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_plan_fields.BOOLOP.9f6bb651.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_plan_fields BOOLOP 9f6bb651",
+  "due": "2027-01-11",
   "old": "                if count > 0 and p90 is not None:",
+  "owner": "debt:D3-s1",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 3 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by hand for R9-EG-B1 (#1736) on the branch worktree, 2026-10-04, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS; green on CI). The drive is mutation_table's own pool, mutant application, driver invocation and kill rule, run with the red baseline kept: a kill is a failing-check count the unmutated baseline does not already have, here against 1913f0dd736cb66b800b5eabfa6973a917459d83: BOOLOP (`if count > 0 or p90 is not None:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. The failing check is entities.py's --anchor-lane self-test (\"--anchor re-drives one site: the real pin is reproduced, a pin planted on a script that does not kill it is reported NOT REPRODUCED\"), which passes at the head and fails under this mutant -- reproduced by applying the mutant alone and running tests/entities.py in isolation; the kill is that self-test's sensitivity to the ambient coordinator edit, not a scenario the guard's own behaviour moves (the guard's conjuncts are perfectly correlated: DrawStats.quantile returns None exactly when the reservoir is empty, so no dhw_window_ready_energy state distinguishes this mutant from the head). Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_plan_fields.CMP_BOUND.9f6bb651.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_plan_fields.CMP_BOUND.9f6bb651.json
index a8ceb5f84e..3e7aa313e2 100644
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_plan_fields.CMP_BOUND.9f6bb651.json
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._dhw_plan_fields.CMP_BOUND.9f6bb651.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_plan_fields CMP_BOUND 9f6bb651",
+  "due": "2027-01-11",
   "old": "                if count > 0 and p90 is not None:",
+  "owner": "debt:D3-s1",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 3 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by hand for R9-EG-B1 (#1736) on the branch worktree, 2026-10-04, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS; green on CI). The drive is mutation_table's own pool, mutant application, driver invocation and kill rule, run with the red baseline kept: a kill is a failing-check count the unmutated baseline does not already have, here against 1913f0dd736cb66b800b5eabfa6973a917459d83: CMP_BOUND (`if count >= 0 and p90 is not None:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. The failing check is entities.py's --anchor-lane self-test (\"--anchor re-drives one site: the real pin is reproduced, a pin planted on a script that does not kill it is reported NOT REPRODUCED\"), which passes at the head and fails under this mutant -- reproduced by applying the mutant alone and running tests/entities.py in isolation; the kill is that self-test's sensitivity to the ambient coordinator edit, not a scenario the guard's own behaviour moves (the guard's conjuncts are perfectly correlated: DrawStats.quantile returns None exactly when the reservoir is empty, so no dhw_window_ready_energy state distinguishes this mutant from the head). Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._entity_state.GUARD_OFF.9ebc2cb3.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._entity_state.GUARD_OFF.9ebc2cb3.json
new file mode 100644
index 0000000000..4ede81923a
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._entity_state.GUARD_OFF.9ebc2cb3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._entity_state GUARD_OFF 9ebc2cb3",
+  "old": "        if state is None:",
+  "reason": "Equivalent (GUARD_OFF, `if state is None:` to `if False:`). When hass.states.get(entity_id) returns None the mutant runs on: getattr(None, 'attributes', None) or {} is {}, dict({}) is {}, and it returns (getattr(None, 'state', None), {}) == (None, {}), the original's return value, with nothing written. A None entity_id never reaches hass.states.get on either side: that is the guard above it (`if not entity_id`, anchor 84888766, already in killed_by), where Home Assistant's StateMachine.get(None) would raise. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.1fcdcb9f.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.1fcdcb9f.json
new file mode 100644
index 0000000000..9efb7759f2
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.GUARD_OFF.1fcdcb9f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override GUARD_OFF 1fcdcb9f",
+  "old": "        if not reading.ok or reading.text is None:",
+  "reason": "Equivalent (GUARD_OFF, `if not reading.ok or reading.text is None:` to `if False:`). The read is read_state(CONF_EXTERNAL_HEAT_ENTITY, max_age_minutes=UNBOUNDED) with no `valid`: InputReader._begin returns no state exactly when it sets a problem (not_configured, missing_entity, unavailable), and `text` then stays None; with a state, read_state sets `text` and _age_gate cannot mark it stale with no limit (both stale branches need a limit), so `ok` is False exactly when `text` is None. The mutant then returns parse_bool(None): the token 'none' is in neither BOOL_TRUE nor BOOL_FALSE and finite_float('none') is None, so it returns None, the original's value, with nothing written in between. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._file_dhw_lead_predictions.GUARD_OFF.43fd1c3a.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._file_dhw_lead_predictions.GUARD_OFF.43fd1c3a.json
new file mode 100644
index 0000000000..b347bede7a
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._file_dhw_lead_predictions.GUARD_OFF.43fd1c3a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._file_dhw_lead_predictions GUARD_OFF 43fd1c3a",
+  "old": "        if not trajectory:",
+  "reason": "Equivalent (GUARD_OFF, `if not trajectory:` to `if False:`). result.dhw_temp_trajectory is always a list (OptimizationResult, defaulting to []). On an empty one the lead loop's bound is `0 < idx < len(trajectory)`, and len([]) == 0 leaves that range empty for every idx, so nothing is filed either way and the method returns None. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._file_lead_predictions.GUARD_OFF.43fd1c3a.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._file_lead_predictions.GUARD_OFF.43fd1c3a.json
new file mode 100644
index 0000000000..b4de10521a
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._file_lead_predictions.GUARD_OFF.43fd1c3a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._file_lead_predictions GUARD_OFF 43fd1c3a",
+  "old": "        if not trajectory:",
+  "reason": "Equivalent (GUARD_OFF, `if not trajectory:` to `if False:`). sensor_trajectory returns a list. On an empty one the mutant calls self._accuracy.note_promise(..., [], ...), whose plan_promise returns None when len(room) - 1 < 1, so note_promise returns before writing self.promises; the lead loop's `0 < idx < len(trajectory)` is then empty for every idx. Nothing is filed or written either way. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.CMP_BOUND.a3cd4cc3.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.CMP_BOUND.a3cd4cc3.json
index a8c0a46a60..f9e97a170d 100644
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.CMP_BOUND.a3cd4cc3.json
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.CMP_BOUND.a3cd4cc3.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence CMP_BOUND a3cd4cc3",
+  "due": "2027-01-11",
   "old": "        if not np.isfinite(observed_cop) or observed_cop <= 0.1:",
+  "owner": "debt:D3-s1",
   "reason": "Moved unchanged by R10-HEAT-METER (#2261): the line left `_fold_measured_cop` with the fold's tail, now `_fold_cop_evidence`, which a cycle's evidence and a counter span's both reach. Was: Arrived with origin/main at df7db8215; this PR's rename of `_learn_measured_cop` to `_fold_measured_cop` made the anchor new, and the round-5 pin pass drove it and found no killing check. A real gap: the arms differ only where `observed_cop` is exactly the double 0.1 -- `modelled_cop * commanded / measured` at 0.1 -- while the interval must already have passed the tracking gate (|ratio - ewma| within 30 % of the walking ewma) and either the ask tolerance or `follows_ask`. No driver in play constructs that ratio together with a modelled COP exactly a tenth of it; the guard's neighbours are tested (the off-ask, blended, modelled-zero and frost-band refusals each have a check) but the boundary itself is not. Left as a gap rather than called equivalent: the input exists, it is just not reached. Its GUARD_OFF twin on the same line is pinned by a row this branch's own mutation-pin pass wrote at head `d1538a73b` against ratchet base `b2b6acd64` -- not by the round-5 pass, which never reached it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.a3cd4cc3.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.a3cd4cc3.json
index 8cb8b40e44..61c71c2273 100644
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.a3cd4cc3.json
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._fold_cop_evidence.GUARD_OFF.a3cd4cc3.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence GUARD_OFF a3cd4cc3",
+  "due": "2027-01-11",
   "old": "        if not np.isfinite(observed_cop) or observed_cop <= 0.1:",
+  "owner": "debt:D3-s1",
   "reason": "Moved unchanged by R10-HEAT-METER (#2261): the line left `_fold_measured_cop` with the fold's tail, now `_fold_cop_evidence`, which a cycle's evidence and a counter span's both reach. Was: R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against b2b6acd64cde652676a568e93c05f021571ebe5e: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._forecast_arrays.CMP_BOUND.d8d3b75d.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._forecast_arrays.CMP_BOUND.d8d3b75d.json
new file mode 100644
index 0000000000..64f6559e72
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._forecast_arrays.CMP_BOUND.d8d3b75d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._forecast_arrays CMP_BOUND d8d3b75d",
+  "old": "            while len(series) < n_steps:",
+  "reason": "Equivalent (CMP_BOUND, `while len(series) < n_steps:` to `<=`). The mutant pads each of the five weather series to n_steps + 1 entries, the extra one past the horizon. Every consumer in _forecast_arrays slices [:n_steps] (outdoor, wind, precipitation, solar_list, humidity) or indexes humidity[i] for i < n_steps, and the lists are built per call by _weather_series (fresh lists, or the [x] * n_steps fallback) and passed through _apply_open_meteo, never kept, so the ForecastArrays returned is identical. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._indoor_humidity_value.GUARD_OFF.84888766.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._indoor_humidity_value.GUARD_OFF.84888766.json
new file mode 100644
index 0000000000..bab93605bb
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._indoor_humidity_value.GUARD_OFF.84888766.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._indoor_humidity_value GUARD_OFF 84888766",
+  "old": "        if not entity_id:",
+  "reason": "Equivalent (GUARD_OFF, `if not entity_id:` to `if False:`), argued against the production reader. indoor_humidity_entity is an entry_config _entity_slot, parsed by _entity to None exactly when the stored value is falsy. Under the mutant InputReader._begin gets entity_id=None and falls back to config.get(CONF_INDOOR_HUMIDITY_ENTITY), the same falsy stored value (EntryConfig.__getitem__ reads raw); a non-string becomes None and '' stays '', so `if not entity_id` in _begin sets not_configured and returns before hass.states.get is reached (Home Assistant's StateMachine.get(None) raise is never hit). The reading is not ok, value is None and the method returns None, the original's value; the reader is built and dropped inside the call, so no InputHealth outlives it. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.CMP_BOUND.ddf2c5be.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.CMP_BOUND.ddf2c5be.json
new file mode 100644
index 0000000000..84d50bd197
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.CMP_BOUND.ddf2c5be.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor CMP_BOUND ddf2c5be",
+  "old": "        if breach > 0.0 and base_cold is not None and sim_cold is not None:",
+  "reason": "Equivalent (CMP_BOUND, `breach > 0.0` to `>=`). The arms differ only at breach == 0.0, where the mutant assigns max(0.0, min(0.0, d)) with d = base_cold - sim_cold: 0.0 for every finite or infinite d, and for a NaN d too (min(0.0, nan) keeps its first argument, as no comparison holds). breach is float(simulated.get('power_cap_breach_c') or 0.0), so a -0.0 is replaced by 0.0 before the guard, and the advisor dict is built from the same 0.0. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.GUARD_OFF.a184b139.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.GUARD_OFF.a184b139.json
new file mode 100644
index 0000000000..ff48e27bdf
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor.GUARD_OFF.a184b139.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor GUARD_OFF a184b139",
+  "old": "        if fuse is None:",
+  "reason": "Equivalent (GUARD_OFF, `if fuse is None:` to `if False:`). _fuse_kw() is effective_config.fuse_kw(), and effective_config is ctx._config itself; EntryConfig.fuse_kw returns None exactly when main_fuse_amperes <= 0. The mutant reads that same amps and takes max(a for a in FUSE_LADDER_A if a < amps, default=None); every ladder rating is positive (16 to 63 A), so none is below a non-positive amps, smaller is None and the method returns before any store read, advisor write or simulate call: the original's outcome. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.GUARD_OFF.38d80b68.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.GUARD_OFF.38d80b68.json
new file mode 100644
index 0000000000..c932c893e1
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._on_power_event.GUARD_OFF.38d80b68.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._on_power_event GUARD_OFF 38d80b68",
+  "old": "        if new_state is None:",
+  "reason": "Equivalent (GUARD_OFF, `if new_state is None:` to `if False:`). With no new state the mutant runs on through self._peak_guard.throttled(now) (a read: it compares against _last_event, which only update() writes), _capacity_tariff() and _fuse_kw() (values built from the config, no writes), and returns either at `not tariff.enabled and fuse is None` or at `kw is None`, because inputs.state_power_kw(None) returns None on its first line. Nothing is written before either return, so no tracker, fold time or guard changes and the method returns None, as the original does. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._solar_forecast_view.CMP_BOUND.8c7cab88.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._solar_forecast_view.CMP_BOUND.8c7cab88.json
index 1edf836402..0a03075271 100644
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._solar_forecast_view.CMP_BOUND.8c7cab88.json
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator._solar_forecast_view.CMP_BOUND.8c7cab88.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._solar_forecast_view CMP_BOUND 8c7cab88",
+  "due": "2027-01-11",
   "old": "            if t < now or t > horizon:",
+  "owner": "debt:D3-s1",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 1 of 2 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --drain` against 3976515a08228598ea3863f4f36dc4c7c4846865: CMP_BOUND (`if t <= now or t > horizon:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator.record_setpoint_override.CMP_BOUND.1b2d9dbb.json b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator.record_setpoint_override.CMP_BOUND.1b2d9dbb.json
index 122ce3b4cd..adabe09315 100644
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator.record_setpoint_override.CMP_BOUND.1b2d9dbb.json
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/HeatPumpOptimizerCoordinator.record_setpoint_override.CMP_BOUND.1b2d9dbb.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.record_setpoint_override CMP_BOUND 1b2d9dbb",
+  "due": "2027-01-11",
   "old": "        relative = spot / mean_price if spot is not None and mean_price > 1e-6 else 1.0",
+  "owner": "debt:D3-s1",
   "reason": "A real gap (CMP_BOUND, `mean_price > 1e-6` -> `mean_price >= 1e-6`): the two differ at exactly one value, `mean_price == 1e-6`, and there the original records the NEUTRAL relative 1.0 while the mutant records `spot / 1e-6` -- roughly a million times the spot price, which is exactly the shape the line's own comment refuses (`a tiny one lets a single override swamp the learner`). `mean_price` is reachable at that float: it is `float(np.mean([_as_float(p, 0.0) for p in prices]))` over this coordinator's published rows (coordinator.py:10832), so a single row of `1e-6` -- or any two rows whose mean is that bit pattern -- lands on it. No driver constructs it: measured at fba6de8de, the mutant applied to a `git archive` of HEAD and driven under `tests/features.py`'s R10-FEEDS block gives rc=0, and that block is the one that pins the line's #2229 behaviour (`a setpoint override uses a neutral relative price`); the suite has a near-zero-mean check (`the existing near-zero-mean override check`) that a CMP_BOUND flip to `>=` does not move, because it drives the guard's OTHER input (a mean below the threshold, not equal to it). What would close it is an arm on the boundary itself -- an override recorded with a price series whose mean is exactly 1e-6, asserting the neutral 1.0. Recorded as a gap rather than an equivalence: the mutant is separated on an input the tree can hold, so calling it equivalent would relax the fraction cap for a hole that is real.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/_open_loop_plan_value.CMP_BOUND.78b040fc.json b/tests/mutation_ledger/survivor_triage/coordinator.py/_open_loop_plan_value.CMP_BOUND.78b040fc.json
new file mode 100644
index 0000000000..a1cb24d0dc
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/_open_loop_plan_value.CMP_BOUND.78b040fc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_open_loop_plan_value CMP_BOUND 78b040fc",
+  "old": "    if now_s < starts[0]:",
+  "reason": "Equivalent (CMP_BOUND, `if now_s < starts[0]:` to `<=`). The arms differ only at now_s == starts[0]. The mutant takes the head branch and returns trajectory[0] (starts[0] - now_s = 0 <= 900); the original falls through to plan_step.covering_index(starts, now_s, FORECAST_STEP), whose entry 0 covers [starts[0], starts[1]) (a lone entry, [starts[0], starts[0] + lone_span)), so it returns index 0 and the same trajectory[0]. A plan's timestamps are strictly increasing, one per solver step, so no second entry starts at starts[0]. Measured: tests/guard_pins.py SURVIVED the mutant (mutant_run.py --spec, R11-MUTPIN-coordinator).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/_within_window.CMP_BOUND.ec86de5c.json b/tests/mutation_ledger/survivor_triage/coordinator.py/_within_window.CMP_BOUND.ec86de5c.json
index 848a8b589b..f3d51adb06 100644
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/_within_window.CMP_BOUND.ec86de5c.json
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/_within_window.CMP_BOUND.ec86de5c.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/coordinator.py:_within_window CMP_BOUND ec86de5c",
+  "due": "2027-01-11",
   "old": "    return value if value is None or lo <= value <= hi else None",
+  "owner": "debt:D3-s1",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 2 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --drain` against c77f89dc619c4f13704406e790d2199529105254: CMP_BOUND (`return value if value is None or lo < value <= hi else None`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/dhw_schedule.py/_offset_change.CMP_BOUND.eaeb7f67.json b/tests/mutation_ledger/survivor_triage/dhw_schedule.py/_offset_change.CMP_BOUND.eaeb7f67.json
index 933240e7e3..b22e8bced4 100644
--- a/tests/mutation_ledger/survivor_triage/dhw_schedule.py/_offset_change.CMP_BOUND.eaeb7f67.json
+++ b/tests/mutation_ledger/survivor_triage/dhw_schedule.py/_offset_change.CMP_BOUND.eaeb7f67.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_schedule.py:_offset_change CMP_BOUND eaeb7f67",
+  "due": "2027-01-11",
   "old": "    while hi - lo > timedelta(seconds=1):",
+  "owner": "debt:D3-s3",
   "reason": "Not equivalent, and no driver scores it: CMP_BOUND `>` -> `>=` makes the bisection loop forever once `hi - lo` reaches one second (`mid` is `lo + 0 s`, so neither bound moves), so the mutant run of tests/features.py, the only driver in play, hit its timeout and the table reads a timeout as neither killed nor survived (`MUTATION TABLE REFUSED -- 1 mutant(s) timed out`). A hang is a real difference in behaviour that any test calling _offset_change on a day with an offset change would meet, but --pin-killed will not record a timeout as a kill. Measured by the R11-SEAM-wallclock-dst repair seat on Darwin: `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features.py` at 352a829c6a. Recorded as a gap, not an equivalent.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/dhw_schedule.py/_split_wrapping.CMP_BOUND.ba0b8fdb.json b/tests/mutation_ledger/survivor_triage/dhw_schedule.py/_split_wrapping.CMP_BOUND.ba0b8fdb.json
index b3057df8ee..c79991ed88 100644
--- a/tests/mutation_ledger/survivor_triage/dhw_schedule.py/_split_wrapping.CMP_BOUND.ba0b8fdb.json
+++ b/tests/mutation_ledger/survivor_triage/dhw_schedule.py/_split_wrapping.CMP_BOUND.ba0b8fdb.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_schedule.py:_split_wrapping CMP_BOUND ba0b8fdb",
+  "due": "2027-01-11",
   "old": "        if end > start:",
+  "owner": "debt:D3-s3",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --drain` against 9111acceb7831fa4c16ed42a30c579cda404130f: CMP_BOUND (`if end >= start:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange._metered_range.CLAMP_DROP.2aa4786a.json b/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange._metered_range.CLAMP_DROP.2aa4786a.json
index ba8096b4b0..d73b315530 100644
--- a/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange._metered_range.CLAMP_DROP.2aa4786a.json
+++ b/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange._metered_range.CLAMP_DROP.2aa4786a.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/draw_range.py:DrawRange._metered_range CLAMP_DROP 2aa4786a",
+  "due": "2027-01-11",
   "old": "        return min(bottom, top), top",
+  "owner": "debt:D3-s3",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 47b083b03a9dcbfb1e33679dc5f7d3313a5fed49: CLAMP_DROP (`return (bottom), top`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange.from_dict.CMP_BOUND.2726f21e.json b/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange.from_dict.CMP_BOUND.2726f21e.json
index 97244dffe1..78cc6290f4 100644
--- a/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange.from_dict.CMP_BOUND.2726f21e.json
+++ b/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange.from_dict.CMP_BOUND.2726f21e.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/draw_range.py:DrawRange.from_dict CMP_BOUND 2726f21e",
+  "due": "2027-01-11",
   "old": "            isinstance(r, list) and len(r) >= 4 for r in rows",
+  "owner": "debt:D3-s3",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 52011c69ae04f8a725c82040669b7c158290f834: CMP_BOUND (`isinstance(r, list) and len(r) > 4 for r in rows`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange.from_dict.CMP_BOUND.ec8fe83f.json b/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange.from_dict.CMP_BOUND.ec8fe83f.json
index 3543bcea13..97a750ab76 100644
--- a/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange.from_dict.CMP_BOUND.ec8fe83f.json
+++ b/tests/mutation_ledger/survivor_triage/draw_range.py/DrawRange.from_dict.CMP_BOUND.ec8fe83f.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/draw_range.py:DrawRange.from_dict CMP_BOUND ec8fe83f",
+  "due": "2027-01-11",
   "old": "            if np.isfinite(drawn) and np.isfinite(asked) and drawn > RUNNING_FLOOR_KW and asked >= 0.0:",
+  "owner": "debt:D3-s3",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 2 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 47b083b03a9dcbfb1e33679dc5f7d3313a5fed49: CMP_BOUND (`if np.isfinite(drawn) and np.isfinite(asked) and drawn >= RUNNING_FLOOR_KW and asked >= 0.0:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/draw_range.py/_command_cells.BOOLOP.6111075f.json b/tests/mutation_ledger/survivor_triage/draw_range.py/_command_cells.BOOLOP.6111075f.json
index c03541ed01..af18fe9c1a 100644
--- a/tests/mutation_ledger/survivor_triage/draw_range.py/_command_cells.BOOLOP.6111075f.json
+++ b/tests/mutation_ledger/survivor_triage/draw_range.py/_command_cells.BOOLOP.6111075f.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/draw_range.py:_command_cells BOOLOP 6111075f",
+  "due": "2027-01-11",
   "old": "    return (written, ceiling) if np.isfinite(written) and np.isfinite(ceiling) else None",
+  "owner": "debt:D3-s3",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 52011c69ae04f8a725c82040669b7c158290f834: BOOLOP (`return (written, ceiling) if np.isfinite(written) or np.isfinite(ceiling) else None`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/inputs.py/setpoint_step.CMP_BOUND.901cc8a6.json b/tests/mutation_ledger/survivor_triage/inputs.py/setpoint_step.CMP_BOUND.901cc8a6.json
index 9865240f4f..eaf8e593ad 100644
--- a/tests/mutation_ledger/survivor_triage/inputs.py/setpoint_step.CMP_BOUND.901cc8a6.json
+++ b/tests/mutation_ledger/survivor_triage/inputs.py/setpoint_step.CMP_BOUND.901cc8a6.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/inputs.py:setpoint_step CMP_BOUND 901cc8a6",
+  "due": "2027-01-11",
   "old": "    return step if step is not None and step > 0.0 else DEFAULT_SETPOINT_STEP",
+  "owner": "debt:D3-s2",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 3 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 52011c69ae04f8a725c82040669b7c158290f834: CMP_BOUND (`return step if step is not None and step >= 0.0 else DEFAULT_SETPOINT_STEP`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/ledger.py/freeze_month_report.CMP_BOUND.43a70de9.json b/tests/mutation_ledger/survivor_triage/ledger.py/freeze_month_report.CMP_BOUND.43a70de9.json
index 67bcf9730d..476bdf5981 100644
--- a/tests/mutation_ledger/survivor_triage/ledger.py/freeze_month_report.CMP_BOUND.43a70de9.json
+++ b/tests/mutation_ledger/survivor_triage/ledger.py/freeze_month_report.CMP_BOUND.43a70de9.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/ledger.py:freeze_month_report CMP_BOUND 43a70de9",
+  "due": "2027-01-11",
   "old": "                and abs(reason_sek - raw_spot[\"sek\"]) <= 0.05",
+  "owner": "debt:D3-s2",
   "reason": "Survival measured by the CI pin chain at head 18a04ed62 (run 38090917611, shard drivers over the recorded net, ratchet base 6be88834): no driver killed it. The sek arm of the same published partition flag: the bound flip shows only for a month whose reason lines differ from raw spot by exactly 0.05 SEK. Same measurement gap as the kwh arm on the line above; no recorded driver builds one.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/ledger.py/freeze_month_report.CMP_BOUND.9ccdc7b1.json b/tests/mutation_ledger/survivor_triage/ledger.py/freeze_month_report.CMP_BOUND.9ccdc7b1.json
index 38e4f8ba25..e07480c307 100644
--- a/tests/mutation_ledger/survivor_triage/ledger.py/freeze_month_report.CMP_BOUND.9ccdc7b1.json
+++ b/tests/mutation_ledger/survivor_triage/ledger.py/freeze_month_report.CMP_BOUND.9ccdc7b1.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/ledger.py:freeze_month_report CMP_BOUND 9ccdc7b1",
+  "due": "2027-01-11",
   "old": "                abs(reason_kwh - raw_spot[\"kwh\"]) <= 0.05",
+  "owner": "debt:D3-s2",
   "reason": "Survival measured by the CI pin chain at head 18a04ed62 (run 38090917611, shard drivers over the recorded net, ratchet base 6be88834): no driver killed it. Moving the tolerance bound flips reasons_reconcile only for a month whose reason lines differ from the raw spot energy by exactly 0.05 kWh. The partition flag is published, not asserted, and tests/features.py's UX-6 fixtures reconcile at 0 or well inside the band; no recorded driver builds an exactly-0.05 month.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/ledger.py/roll_receipts.CLAMP_DROP.2f982717.json b/tests/mutation_ledger/survivor_triage/ledger.py/roll_receipts.CLAMP_DROP.2f982717.json
index 9638353e5c..ffe40b0e09 100644
--- a/tests/mutation_ledger/survivor_triage/ledger.py/roll_receipts.CLAMP_DROP.2f982717.json
+++ b/tests/mutation_ledger/survivor_triage/ledger.py/roll_receipts.CLAMP_DROP.2f982717.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/ledger.py:roll_receipts CLAMP_DROP 2f982717",
+  "due": "2027-01-11",
   "old": "    for old in sorted(kept)[: max(0, len(kept) - KEEP_MONTHS)]:",
+  "owner": "debt:D3-s2",
   "reason": "Survival measured by the CI pin chain at head 18a04ed62 (run 38090917611, shard drivers over the recorded net, ratchet base 6be88834): no driver killed it. Dropping the max keeps the slice at [: (0)], i.e. empty, so receipts are never pruned and retention is unbounded. It shows only with more than KEEP_MONTHS receipts held at once; the UX-6 rolling fixtures never exceed the retention window; no recorded driver rolls enough months to overflow it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/ledger.py/roll_receipts.CMP_BOUND.eabf182e.json b/tests/mutation_ledger/survivor_triage/ledger.py/roll_receipts.CMP_BOUND.eabf182e.json
index 7195ec7ac8..934ddf98ed 100644
--- a/tests/mutation_ledger/survivor_triage/ledger.py/roll_receipts.CMP_BOUND.eabf182e.json
+++ b/tests/mutation_ledger/survivor_triage/ledger.py/roll_receipts.CMP_BOUND.eabf182e.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/ledger.py:roll_receipts CMP_BOUND eabf182e",
+  "due": "2027-01-11",
   "old": "    closed = sorted(k for k in ledger.months if k < current and k not in reports)",
+  "owner": "debt:D3-s2",
   "reason": "Survival measured by the CI pin chain at head 18a04ed62 (run 38090917611, shard drivers over the recorded net, ratchet base 6be88834): no driver killed it. k < current -> k <= current freezes a ledger month whose key equals the current month -- the still-open month would be closed and frozen early. It requires ledger.months to hold the current month key while roll_receipts runs; tests/features.py's UX-6 rolling fixtures advance the clock past the month first, so every key is strictly less than current; no recorded driver rolls with the live month present.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/@module.CONST.a4245540.json b/tests/mutation_ledger/survivor_triage/optimizer.py/@module.CONST.a4245540.json
index f08d48722c..655de4576b 100644
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/@module.CONST.a4245540.json
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/@module.CONST.a4245540.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:<module> CONST a4245540",
+  "due": "2027-01-11",
   "old": "_RESOLVED_CANDIDATES = 2",
+  "owner": "debt:D3-s1",
   "reason": "Survived tests/features.py, the one driver run, under `mutation_table.py --pin-killed --scripts tests/features.py` at 3f0149a81b (R11-OUTSIDE-HONEST-STARTS-RUNS, repair round 4; pull request 3602, the build of Bankaifan's pull request 3529); the other drivers of the file's closure were not run. Re-solving four candidates instead of two can only lower the lowest score the stage ships, so every selection check still holds, and no check counts the L-BFGS-B runs a stage call makes. A killing check is in R11-OUTSIDE-HONEST-STARTS-RUNS-P2's brief (item i).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_memoized_value_and_gradient.fun.CMP_BOUND.41123ecb.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_memoized_value_and_gradient.fun.CMP_BOUND.41123ecb.json
index b2d9e2c282..021ac93df1 100644
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/_memoized_value_and_gradient.fun.CMP_BOUND.41123ecb.json
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_memoized_value_and_gradient.fun.CMP_BOUND.41123ecb.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:_memoized_value_and_gradient.fun CMP_BOUND 41123ecb",
+  "due": "2027-01-11",
   "old": "        if len(memo) > _EVAL_MEMO_MAX_ENTRIES:",
+  "owner": "debt:D3-s1",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 7311cc51318f72dc03409ed793b8e4c6772815e8: CMP_BOUND (`if len(memo) >= _EVAL_MEMO_MAX_ENTRIES:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_projection.GUARD_OFF.ab0c3e65.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_projection.GUARD_OFF.ab0c3e65.json
index 0a4a9ff55a..85796d6e72 100644
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/_projection.GUARD_OFF.ab0c3e65.json
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_projection.GUARD_OFF.ab0c3e65.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:_projection GUARD_OFF ab0c3e65",
+  "due": "2027-01-11",
   "old": "    if opt.config.clamp_planned_levels:",
+  "owner": "debt:D3-s1",
   "reason": "Survived tests/features.py, the one driver run, under `mutation_table.py --pin-killed --scripts tests/features.py` at 3f0149a81b (R11-OUTSIDE-HONEST-STARTS-RUNS, repair round 4; pull request 3602, the build of Bankaifan's pull request 3529); the other drivers of the file's closure were not run. With the clamped arm off, a clamped install's candidate (1) is built by the duty-cycle arm (each level raised to the floor against its cap). On the block's clamped fixtures the stage ships a committed candidate either way, and no check compares a clamped install's projection with `_realize_draw`'s. A check on `_projection` alone, clamped against unclamped on one relaxed plan with a sub-floor level beside hot water, would kill it; none is recorded.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_relaxed_plans.CLAMP_DROP.b076955e.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_relaxed_plans.CLAMP_DROP.b076955e.json
index 474642483b..7f43425605 100644
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/_relaxed_plans.CLAMP_DROP.b076955e.json
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_relaxed_plans.CLAMP_DROP.b076955e.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:_relaxed_plans CLAMP_DROP b076955e",
+  "due": "2027-01-11",
   "old": "            pair[0], [np.minimum(x, free_room) for x in starts], free[0], args=(dhw_plan,),",
+  "owner": "debt:D3-s1",
   "reason": "Survived tests/features.py, the one driver run, under `mutation_table.py --pin-killed --scripts tests/features.py` at 3f0149a81b (R11-OUTSIDE-HONEST-STARTS-RUNS, repair round 4; pull request 3602, the build of Bankaifan's pull request 3529); the other drivers of the file's closure were not run. The mutant hands the second descent's multi-start its starts unclipped to the bound no stop cuts. The plan it returns is clipped to that bound on the next line and L-BFGS-B projects a start into its bounds, so no shipped plan moved on the block's priced installs; not shown equivalent on a start far outside the bound. A check that reads the starts the second multi-start is handed would kill it; none is recorded.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_run_bounds.CMP_BOUND.ac17e14b.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_run_bounds.CMP_BOUND.ac17e14b.json
index a6e1648830..a4f75e07d8 100644
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/_run_bounds.CMP_BOUND.ac17e14b.json
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_run_bounds.CMP_BOUND.ac17e14b.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:_run_bounds CMP_BOUND ac17e14b",
+  "due": "2027-01-11",
   "old": "    on, off = plan >= floor - 1e-9, plan <= 0.0",
+  "owner": "debt:D3-s1",
   "reason": "Survived tests/features.py, the one driver run, under `mutation_table.py --pin-killed --scripts tests/features.py` at 3f0149a81b (R11-OUTSIDE-HONEST-STARTS-RUNS, repair round 4; pull request 3602, the build of Bankaifan's pull request 3529); the other drivers of the file's closure were not run. `_run_bounds` reads a level as on at the floor less 1e-9 and as off at zero; the variants differ only for a level exactly on either edge, and no candidate of the block's fixtures holds one (a committed step is at the floor or above, an idle one at zero or at its pin). A check that hands `_run_bounds` a plan with a level at the floor less 1e-9 would kill the first; none is recorded.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_run_plans.CMP_BOUND.eaf0d1e3.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_run_plans.CMP_BOUND.eaf0d1e3.json
index cf478b7720..422a4f1d17 100644
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/_run_plans.CMP_BOUND.eaf0d1e3.json
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_run_plans.CMP_BOUND.eaf0d1e3.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:_run_plans CMP_BOUND eaf0d1e3",
+  "due": "2027-01-11",
   "old": "    heats = (hi >= floor) & ((other <= 0.0) | (space >= floor / 2.0))",
+  "owner": "debt:D3-s1",
   "reason": "Survived tests/features.py, the one driver run, under `mutation_table.py --pin-killed --scripts tests/features.py` at 3f0149a81b (R11-OUTSIDE-HONEST-STARTS-RUNS, repair round 4; pull request 3602, the build of Bankaifan's pull request 3529); the other drivers of the file's closure were not run. The heats predicate's three boundaries: a cap exactly at the floor, hot water exactly at zero, a space level exactly at half the floor. One of the three variants is killed by tests/features.py; the fixtures hold no step on the other two equalities. A killing check is in R11-OUTSIDE-HONEST-STARTS-RUNS-P2's brief (item i).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CLAMP_DROP.60ed0d0d.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CLAMP_DROP.60ed0d0d.json
index dc1ffdba89..a7a26d380e 100644
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CLAMP_DROP.60ed0d0d.json
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CLAMP_DROP.60ed0d0d.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:_stage_box CLAMP_DROP 60ed0d0d",
+  "due": "2027-01-11",
   "old": "        hi = np.minimum(hi, np.maximum(p_max - other, 0.0))",
+  "owner": "debt:D3-s1",
   "reason": "Survived tests/features.py, the one driver run, under `mutation_table.py --pin-killed --scripts tests/features.py` at 3f0149a81b (R11-OUTSIDE-HONEST-STARTS-RUNS, repair round 4; pull request 3602, the build of Bankaifan's pull request 3529); the other drivers of the file's closure were not run. The stage box's tank room: the space cap less what the tank draws, never under zero. The block's solves beside hot water never hand the stage a cap above that room, so dropping either clamp moves no candidate. A killing check is in R11-OUTSIDE-HONEST-STARTS-RUNS-P2's brief (item i).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CLAMP_DROP.b07febdf.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CLAMP_DROP.b07febdf.json
index 5b7557a111..38e614c01c 100644
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CLAMP_DROP.b07febdf.json
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CLAMP_DROP.b07febdf.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:_stage_box CLAMP_DROP b07febdf",
+  "due": "2027-01-11",
   "old": "        lo = np.minimum(lo, hi)",
+  "owner": "debt:D3-s1",
   "reason": "Survived tests/features.py, the one driver run, under `mutation_table.py --pin-killed --scripts tests/features.py` at 3f0149a81b (R11-OUTSIDE-HONEST-STARTS-RUNS, repair round 4; pull request 3602, the build of Bankaifan's pull request 3529); the other drivers of the file's closure were not run. The lower bound held under the tank room. It binds only where a forced-on space pin sits beside a charge that leaves less than the pin's level, and no fixture of the block pins space beside hot water at the stage. A check on `_stage_box` with such a pin would kill it; none is recorded.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CMP_BOUND.ccc99b4a.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CMP_BOUND.ccc99b4a.json
index 6e46eb9c1e..ab06461dde 100644
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CMP_BOUND.ccc99b4a.json
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_stage_box.CMP_BOUND.ccc99b4a.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:_stage_box CMP_BOUND ccc99b4a",
+  "due": "2027-01-11",
   "old": "    cycled = (not opt.config.clamp_planned_levels) & (other <= 0.0) & (hi < runs.floor_kw(p_min))",
+  "owner": "debt:D3-s1",
   "reason": "Survived tests/features.py, the one driver run, under `mutation_table.py --pin-killed --scripts tests/features.py` at 3f0149a81b (R11-OUTSIDE-HONEST-STARTS-RUNS, repair round 4; pull request 3602, the build of Bankaifan's pull request 3529); the other drivers of the file's closure were not run. The `cycled` reading's two boundaries: hot water exactly at zero and a cap exactly at the floor. With `other < 0.0` no step is ever read as cycled, yet the block's capped fixture (the named mutant CYCLED_KEPT, killed) keeps its capped steps through another arm of the same candidates; with `hi <= floor` a cap exactly at the floor would cycle. A check on `_stage_box`'s fourth value at a cap under, at and above the floor would kill both; none is recorded.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/runs.py/_entry_action.GUARD_OFF.f0975153.json b/tests/mutation_ledger/survivor_triage/runs.py/_entry_action.GUARD_OFF.f0975153.json
index 602b09842d..88be3c5cc9 100644
--- a/tests/mutation_ledger/survivor_triage/runs.py/_entry_action.GUARD_OFF.f0975153.json
+++ b/tests/mutation_ledger/survivor_triage/runs.py/_entry_action.GUARD_OFF.f0975153.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:_entry_action GUARD_OFF f0975153",
+  "due": "2027-01-11",
   "old": "    if not entry_kwh > 0.0:",
+  "owner": "debt:D3-s3",
   "reason": "Survived every check of tests/features_plan.py's approach section (its 15 checks, including the six checks this repair to pull request 3907 added, which kill 25 of the diff's 30 unpinned sites), driven one mutant at a time with a comment-only null control surviving beside it; with the guard off every entry_kwh takes the lambda. At entry_kwh == 0.0 it equals _shift (see the CMP_BOUND row on this line); it differs only for a negative or NaN entry, and commit's one source of a non-default entry_kwh is runs.Approach.entry_kwh, a sum of np.maximum(entry - level, 0.0) over finite levels times a positive bin width, never negative or NaN. Not shown equivalent for a direct call with one. Measured at 9983dab637 plus the repair's checks.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CLAMP_DROP.2642504f.json b/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CLAMP_DROP.2642504f.json
index a8f34dc1f0..31ab34ee78 100644
--- a/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CLAMP_DROP.2642504f.json
+++ b/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CLAMP_DROP.2642504f.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:_mean_excess CLAMP_DROP 2642504f",
+  "due": "2027-01-11",
   "old": "    for j in range(max(int(age_h // bin_h), 0), min(levels.size, int(np.ceil((age_h + dt) / bin_h)))):",
+  "owner": "debt:D3-s3",
   "reason": "Survived every check of tests/features_plan.py's approach section (its 15 checks, including the six checks this repair to pull request 3907 added, which kill 25 of the diff's 30 unpinned sites), driven one mutant at a time with a comment-only null control surviving beside it; two clamps share this anchor. Dropping `min(levels.size, ceil(...))` to `levels.size` is equivalent on every input: a bin j past ceil((age_h + dt) / bin_h) - 1 starts at or after age_h + dt, so its overlap is <= 0 and the next line's `overlap > 0.0` skips it. Dropping `max(int(age_h // bin_h), 0)` differs only for age_h < 0, which _mean_excess's one caller (_received_row) never passes: its age starts at 0.0 or at a positive approach.age_h and grows by dt. Not shown equivalent for a negative age. Measured at 9983dab637 plus the repair's checks.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CMP_BOUND.c3a928c9.json b/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CMP_BOUND.c3a928c9.json
index 1d34a0eb9f..8b2d322549 100644
--- a/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CMP_BOUND.c3a928c9.json
+++ b/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CMP_BOUND.c3a928c9.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:_mean_excess CMP_BOUND c3a928c9",
+  "due": "2027-01-11",
   "old": "        if overlap > 0.0:",
+  "owner": "debt:D3-s3",
   "reason": "Survived every check of tests/features_plan.py's approach section (its 15 checks, including the six checks this repair to pull request 3907 added, which kill 25 of the diff's 30 unpinned sites), driven one mutant at a time with a comment-only null control surviving beside it; `overlap >= 0.0` admits only overlap == 0.0 beyond `> 0.0`, which adds max(level - shipped, 0) * 0.0: 0.0 for every finite level and shipped value. The levels are bin medians of metered draws, stored cells filtered finite (approach._stored_bins); a non-finite live sample would make the product NaN, not shown unreachable. Measured at 9983dab637 plus the repair's checks.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/runs.py/commit.CLAMP_DROP.54895a3e.json b/tests/mutation_ledger/survivor_triage/runs.py/commit.CLAMP_DROP.54895a3e.json
index 7247f523cd..bf892d8a76 100644
--- a/tests/mutation_ledger/survivor_triage/runs.py/commit.CLAMP_DROP.54895a3e.json
+++ b/tests/mutation_ledger/survivor_triage/runs.py/commit.CLAMP_DROP.54895a3e.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:commit CLAMP_DROP 54895a3e",
+  "due": "2027-01-11",
   "old": "    fine = OUT_OF_BAND * max(float(np.max(np.abs(price))), 1e-6)",
+  "owner": "debt:D3-s3",
   "reason": "Survived tests/features.py, the one driver run, under `mutation_table.py --pin-killed --scripts tests/features.py` at 3f0149a81b (R11-OUTSIDE-HONEST-STARTS-RUNS, repair round 4; pull request 3602, the build of Bankaifan's pull request 3529); the other drivers of the file's closure were not run. The floor of 1e-6 under the out-of-band price matters only where every price of the horizon is zero: there the mutant's penalty is zero and a balance outside the band is free. No fixture commits at an all-zero price with a mask that would leave its band. A leaf check like the block's late-cheap trickle at price zero and a start price would kill it; none is recorded.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/runs.py/commit.CMP_BOUND.3f04b002.json b/tests/mutation_ledger/survivor_triage/runs.py/commit.CMP_BOUND.3f04b002.json
index 75948d7be3..d542d1c0cc 100644
--- a/tests/mutation_ledger/survivor_triage/runs.py/commit.CMP_BOUND.3f04b002.json
+++ b/tests/mutation_ledger/survivor_triage/runs.py/commit.CMP_BOUND.3f04b002.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:commit CMP_BOUND 3f04b002",
+  "due": "2027-01-11",
   "old": "        np.all(np.abs(walk) <= half * quantum + _SLACK) and abs(walk[-1]) <= f * dt / 2.0 + _SLACK)",
+  "owner": "debt:D3-s3",
   "reason": "Survived tests/features.py, the one driver run, under `mutation_table.py --pin-killed --scripts tests/features.py` at 3f0149a81b (R11-OUTSIDE-HONEST-STARTS-RUNS, repair round 4; pull request 3602, the build of Bankaifan's pull request 3529); the other drivers of the file's closure were not run. The two comparisons of `tracked` against the band edge and the end balance carry the float slack, so the variants differ only for a walk exactly at an edge plus 1e-9; the leaf fixtures sit exactly on the band edge (2.0 and 6.0 floor steps), inside the slack under both forms. Equivalent for every walk not within 1e-9 of that sum; not shown for one that is.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/store.py/_sanitize.GUARD_OFF.da029f63.json b/tests/mutation_ledger/survivor_triage/store.py/_sanitize.GUARD_OFF.da029f63.json
index 3b802173ae..3645e309c0 100644
--- a/tests/mutation_ledger/survivor_triage/store.py/_sanitize.GUARD_OFF.da029f63.json
+++ b/tests/mutation_ledger/survivor_triage/store.py/_sanitize.GUARD_OFF.da029f63.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/store.py:_sanitize GUARD_OFF da029f63",
+  "due": "2027-01-11",
   "old": "    if isinstance(value, tuple):",
+  "owner": "debt:D3-s2",
   "reason": "arrived with origin/main, commit 8e5d1ace (\"Close the non-finite-into-live-state class at the store-load boundary\", #1425); a real gap: the tuple arm is untested and the payload TYPE admits it -- `_StorePayload` is bound to `Mapping | Sequence` (store.py:35), so a tuple leaf is type-admissible even though json.loads (the only value HA's Store hands back) never produces one; dropping the arm returns the tuple's children unscanned. What pins it is a unit-level assertion on `_sanitize` (a tuple carrying a non-finite leaf must come back scrubbed), which no recorded driver makes. Survival measured UNMARKED at 467d3d9c on 2026-09-23: no driver in the recorded net (13 drivers) detects the mutant behaviourally. The one driver that reddens it is tests/entities.py's #1217 mark-staleness self-check, which fires solely because THIS entry exists -- a property of the record, not of the mutant, and one it shares with the instrument's own D3-07 `equivalent` marks (pump_mode.py:242, __init__.py:340), which redden identically. It is not a behavioural kill and is not recorded under `killed_by`: moving the mark there removes the mechanism (measured -- entities.py rc=0, ALL 1707 pass).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.29f6dada.json b/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.29f6dada.json
index 068f3b5df1..5470f8cb15 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.29f6dada.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.29f6dada.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:<module> CONST 29f6dada",
+  "due": "2027-01-11",
   "old": "_Z_975 = 1.959963984540054",
+  "owner": "debt:D3-s1",
   "reason": "arrived with origin/main, commit 96374e62 (\"gate sysid adoption on the fitted UA's profile-likelihood interval\", #1410/#1437); a real gap: `_Z_975 = 1.959963984540054` -> `3.919928` doubles every Wald half-width the two-state fit publishes, and no recorded driver reads one back as a number: the estimator-act-2 check compares each half-width against the bar, and the noisy window's are already above it while the clean window's collapse to ~0, so the comparison holds under either constant. An assertion on a finite half-width's value would pin it. Survival measured UNMARKED at 467d3d9c on 2026-09-23: no driver in the recorded net (13 drivers) detects the mutant behaviourally. The one driver that reddens it is tests/entities.py's #1217 mark-staleness self-check, which fires solely because THIS entry exists -- a property of the record, not of the mutant, and one it shares with the instrument's own D3-07 `equivalent` marks (pump_mode.py:242, __init__.py:340), which redden identically. It is not a behavioural kill and is not recorded under `killed_by`: moving the mark there removes the mechanism (measured -- entities.py rc=0, ALL 1707 pass).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.4f28d695.json b/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.4f28d695.json
index 3a8c41f6d5..bc6dd47c5f 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.4f28d695.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.4f28d695.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:<module> CONST 4f28d695",
+  "due": "2027-01-11",
   "old": "TWO_ZONE_SIZING_HEADROOM_C = 0.05",
+  "owner": "debt:D3-s1",
   "reason": "R8-P5b (#1524): the two-zone sizing headroom, doubled to 0.1 K by the CONST operator, survives every driver in play (`python3 tests/mutation_table.py --pin-killed --base origin/fix/r8-p5`, at 9d6bf172, 2026-09-25): a smaller step still keeps every stress preset inside the allowance and the two adopting presets inside the bar. The LOWER side is pinned: at 0.0 the #1524 barrier in tests/features.py fails 2 checks (typical_slab two-zone aborts at 0.800 K; two-zone adopts 1 of 3 against single-zone 2), measured on the barrier block alone. Recorded as a gap, not equivalent: a larger headroom shrinks the step and widens the fitted interval, which no check bounds.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.867ffbf6.json b/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.867ffbf6.json
index 0712ca53b3..51ef386043 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.867ffbf6.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/@module.CONST.867ffbf6.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:<module> CONST 867ffbf6",
+  "due": "2027-01-11",
   "old": "_PROFILE_CHI2_95 = 3.8414588",
+  "owner": "debt:D3-s1",
   "reason": "arrived with origin/main, commit 96374e62 (\"gate sysid adoption on the fitted UA's profile-likelihood interval\", #1410/#1437); a real gap: `_PROFILE_CHI2_95 = 3.8414588` -> `7.682918` only widens the band of profiled costs that count as inside the 95 % interval, and tests/features.py's estimator-act-2 check (features.py:35344) compares each published half-width against UA_ADOPTION_HALFWIDTH_BAR rather than against the threshold -- the 0.02 C noisy window's intervals stay above the bar and the clean window's stay below it on either constant. A fit whose profiled cost at x_hat[0] +/- bar straddles the threshold would pin it; no recorded driver builds one. Survival measured UNMARKED at 467d3d9c on 2026-09-23: no driver in the recorded net (13 drivers) detects the mutant behaviourally. The one driver that reddens it is tests/entities.py's #1217 mark-staleness self-check, which fires solely because THIS entry exists -- a property of the record, not of the mutant, and one it shares with the instrument's own D3-07 `equivalent` marks (pump_mode.py:242, __init__.py:340), which redden identically. It is not a behavioural kill and is not recorded under `killed_by`: moving the mark there removes the mechanism (measured -- entities.py rc=0, ALL 1707 pass).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification._begin_step_phase.CLAMP_DROP.911c13d0.json b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification._begin_step_phase.CLAMP_DROP.911c13d0.json
index 93ef5bb3bb..66195b1b19 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification._begin_step_phase.CLAMP_DROP.911c13d0.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification._begin_step_phase.CLAMP_DROP.911c13d0.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._begin_step_phase CLAMP_DROP 911c13d0",
+  "due": "2027-01-11",
   "old": "            unadoptable = self._unadoptable(sized * max(cop, 0.1), outdoor_temp)",
+  "owner": "debt:D3-s1",
   "reason": "R9 F4.2: the floor matches _size_step_power's own `cop = max(cop, 0.1)`, so the thermal step the prediction is handed is the thermal step the sizer sized (sized = q / floored cop). It binds only for cop < 0.1. The only production caller passes ThermalModel.compute_cop, which floors every COP at the resistive bound 1.0 (thermal_model.py `return max(cop, 1.0)` and `return max(base_cop * dhw_penalty, 1.0)`), and every driver passes cop >= 1, so the drop survives. Recorded as a gap, not equivalence, because a direct caller of step() could pass cop < 0.1. Survival measured by the fix review of #1718 at e38ecc4e, 2026-09-27.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.2fd96899.json b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.2fd96899.json
index 10e5b9ecb4..beb77395b1 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.2fd96899.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.2fd96899.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power GUARD_OFF 2fd96899",
+  "due": "2027-01-11",
   "old": "                if best is not None:",
+  "owner": "debt:D3-s1",
   "reason": "R8-P5b (#1524): the break that skips the grid restart once the first bisection found a fitting step, one indent deeper since R9 F4.1 put the search inside the two-bound loop (triaged at c03bdbab before). Switched off, the restart runs anyway: it takes the largest fitting grid point and bisects up to the band's upper edge, which the first bisection had already found to the same 0.01 kW-thermal resolution, so tests/features.py passes whole (R9 F4.1 fix review, GUARD_OFF in a copy of 9b4da586: rc=1 failed=1, the same `recorded_at` #363 line the unmutated copy fails). A gap rather than equivalent: the two arms can return steps that differ inside that resolution, and the mutant costs up to 32 extra sizing rollouts.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/_declared_night_halfwidth.CLAMP_DROP.142d6089.json b/tests/mutation_ledger/survivor_triage/sysid.py/_declared_night_halfwidth.CLAMP_DROP.142d6089.json
index 561647f52a..ddc30192d8 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/_declared_night_halfwidth.CLAMP_DROP.142d6089.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/_declared_night_halfwidth.CLAMP_DROP.142d6089.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:_declared_night_halfwidth CLAMP_DROP 142d6089",
+  "due": "2027-01-11",
   "old": "    x0 = np.array([np.log(max(ua0, 1e-3)), np.log(max(cr0, 1e-2)), g])",
+  "owner": "debt:D3-s1",
   "reason": "R9 F4.2: both floors on this line (the one key covers the ua0 and the cr0 drop) mirrors SystemIdentification.identify_slab's own seed floors (`np.log(max(ua0, 1e-3))`, `np.log(max(cr0, 1e-2))`, sysid.py:2160), so the pre-step prediction evaluates the interval at the same x0 the fit starts from. ua0 and cr0 are the declared plant's UA and room mass, recorded at arm time; the arm gate (slab_mode_identifiability) refuses c_r <= 1e-9 and every derived preset declares UA and room mass orders of magnitude above the floors, so the floors bind only for a declared UA under 1e-3 kW/K or a room mass under 1e-2 kWh/K. No driver reaches that band, which is why the drop survives; recorded as a gap rather than equivalence because a hand-written plant could reach it. Survival measured by the fix review of #1718 (`mutation_table.py --pin-killed --base origin/main` at e38ecc4e), 2026-09-27.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/_lm_solve.GUARD_OFF.ad6ead99.json b/tests/mutation_ledger/survivor_triage/sysid.py/_lm_solve.GUARD_OFF.ad6ead99.json
index 444ecbe6a0..eeca36a185 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/_lm_solve.GUARD_OFF.ad6ead99.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/_lm_solve.GUARD_OFF.ad6ead99.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve GUARD_OFF ad6ead99",
+  "due": "2027-01-11",
   "old": "            if clip is not None:",
+  "owner": "debt:D3-s1",
   "reason": "arrived with origin/main, commit 96374e62 (\"gate sysid adoption on the fitted UA's profile-likelihood interval\", #1410/#1437); a real gap: `_profiled_cost` passes `clip=(1, -5.0, 10.0)` (sysid.py:721), so `if clip is not None:` -> `if False:` removes the only projection of the profiled C_r iterate, and the loops' other two projections (the `if x.size >= 3:` band) are not this band. It is distinguishable exactly when the profiled iterate leaves [-5, 10], which no driven fit's does. Survival measured UNMARKED at 467d3d9c on 2026-09-23: no driver in the recorded net (13 drivers) detects the mutant behaviourally. The one driver that reddens it is tests/entities.py's #1217 mark-staleness self-check, which fires solely because THIS entry exists -- a property of the record, not of the mutant, and one it shares with the instrument's own D3-07 `equivalent` marks (pump_mode.py:242, __init__.py:340), which redden identically. It is not a behavioural kill and is not recorded under `killed_by`: moving the mark there removes the mechanism (measured -- entities.py rc=0, ALL 1707 pass).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.a19e1b35.json b/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.a19e1b35.json
index 5fa22ca20b..67138b4f2d 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.a19e1b35.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.a19e1b35.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth CMP_BOUND a19e1b35",
+  "due": "2027-01-11",
   "old": "    if beta2 <= 1e-12:",
+  "owner": "debt:D3-s1",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --drain` against cff39dad61c4cc15dbaabd03c3a2e3746bca1fab: CMP_BOUND (`if beta2 < 1e-12:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.7e1c5191.json b/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.7e1c5191.json
index f30bf12f17..b93b1b150f 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.7e1c5191.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.7e1c5191.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth GUARD_OFF 7e1c5191",
+  "due": "2027-01-11",
   "old": "    if not np.isfinite(var_ua) or var_ua < 0.0:",
+  "owner": "debt:D3-s1",
   "reason": "arrived with origin/main, commit 96374e62 (\"gate sysid adoption on the fitted UA's profile-likelihood interval\", #1410/#1437); a real gap: the non-finite-variance guard is the only thing between a non-finite or negative delta-method variance and `np.sqrt`, which would answer nan where the original refuses by name; on every driven fit var_ua is finite and non-negative, so the arm never fires. Survival measured UNMARKED at 467d3d9c on 2026-09-23: no driver in the recorded net (13 drivers) detects the mutant behaviourally. The one driver that reddens it is tests/entities.py's #1217 mark-staleness self-check, which fires solely because THIS entry exists -- a property of the record, not of the mutant, and one it shares with the instrument's own D3-07 `equivalent` marks (pump_mode.py:242, __init__.py:340), which redden identically. It is not a behavioural kill and is not recorded under `killed_by`: moving the mark there removes the mechanism (measured -- entities.py rc=0, ALL 1707 pass).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.a19e1b35.json b/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.a19e1b35.json
index 3316bd4ed9..0f894bcd0d 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.a19e1b35.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.a19e1b35.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth GUARD_OFF a19e1b35",
+  "due": "2027-01-11",
   "old": "    if beta2 <= 1e-12:",
+  "owner": "debt:D3-s1",
   "reason": "arrived with origin/main, commit 96374e62 (\"gate sysid adoption on the fitted UA's profile-likelihood interval\", #1410/#1437); a real gap: the degenerate-capacity guard is untested. Without it a solution with beta2 <= 1e-12 falls through to `1.0 / beta2` and `-beta1 / beta2 ** 2` -- raising ZeroDivisionError at exactly 0.0 and answering a meaningless-but-finite interval just above it -- and no driven fit's fitted C is near-degenerate. Survival measured UNMARKED at 467d3d9c on 2026-09-23: no driver in the recorded net (13 drivers) detects the mutant behaviourally. The one driver that reddens it is tests/entities.py's #1217 mark-staleness self-check, which fires solely because THIS entry exists -- a property of the record, not of the mutant, and one it shares with the instrument's own D3-07 `equivalent` marks (pump_mode.py:242, __init__.py:340), which redden identically. It is not a behavioural kill and is not recorded under `killed_by`: moving the mark there removes the mechanism (measured -- entities.py rc=0, ALL 1707 pass).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.RETURN_DEL.15861625.json b/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.RETURN_DEL.15861625.json
index 3b9562d2af..bfc92431f6 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.RETURN_DEL.15861625.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/_one_state_ua_halfwidth.RETURN_DEL.15861625.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth RETURN_DEL 15861625",
+  "due": "2027-01-11",
   "old": "    return _Z_975 * float(np.sqrt(var_ua) / abs(beta1 / beta2))",
+  "owner": "debt:D3-s1",
   "reason": "arrived with origin/main, commit 96374e62 (\"gate sysid adoption on the fitted UA's profile-likelihood interval\", #1410/#1437); a real gap, and the sharp one: deleting the return makes `_one_state_ua_halfwidth` fall off the end and answer None, which the coordinator's gate reads as 'no interval' and refuses adoption (`hw is None` at coordinator.py:10455) -- while tests/features.py's own collector (features.py:35239) SKIPS a result whose ua_profile_halfwidth is None, so the mutant removes the row the driver would have judged instead of failing it. The one-state interval's value is unpinned throughout. Survival measured UNMARKED at 467d3d9c on 2026-09-23: no driver in the recorded net (13 drivers) detects the mutant behaviourally. The one driver that reddens it is tests/entities.py's #1217 mark-staleness self-check, which fires solely because THIS entry exists -- a property of the record, not of the mutant, and one it shares with the instrument's own D3-07 `equivalent` marks (pump_mode.py:242, __init__.py:340), which redden identically. It is not a behavioural kill and is not recorded under `killed_by`: moving the mark there removes the mechanism (measured -- entities.py rc=0, ALL 1707 pass).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/_predict_step_excursion_plant.CLAMP_DROP.e8d1fe1f.json b/tests/mutation_ledger/survivor_triage/sysid.py/_predict_step_excursion_plant.CLAMP_DROP.e8d1fe1f.json
index 341fcaa0ab..14169e66c5 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/_predict_step_excursion_plant.CLAMP_DROP.e8d1fe1f.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/_predict_step_excursion_plant.CLAMP_DROP.e8d1fe1f.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:_predict_step_excursion_plant CLAMP_DROP e8d1fe1f",
+  "due": "2027-01-11",
   "old": "            dt = min(dt_hours, remaining)",
+  "owner": "debt:D3-s1",
   "reason": "R8-P5c: the base's two copies of this line (the step and relax loops, merged into one here) carried no disposition either. Dropping the clamp overshoots a phase only when its length is not a multiple of the 0.25 h rollout step; SysIdConfig's step_hours and relax_hours default to 2.0 and no driver configures another, so nothing reads the overshoot. A sizer check at a 2.1 h phase would pin it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/_ridged.residual.GUARD_OFF.3e1589bf.json b/tests/mutation_ledger/survivor_triage/sysid.py/_ridged.residual.GUARD_OFF.3e1589bf.json
index 3c89c076c9..6a891a84f2 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/_ridged.residual.GUARD_OFF.3e1589bf.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/_ridged.residual.GUARD_OFF.3e1589bf.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:_ridged.residual GUARD_OFF 3e1589bf",
+  "due": "2027-01-11",
   "old": "        if not bool(np.all(np.isfinite(e))):",
+  "owner": "debt:D3-s1",
   "reason": "The round-7 D7-01 fix's shifted-prior re-solve keeps the two-state fit's own non-finite guard -- a divergent rollout reads as a large finite cost instead of poisoning the Jacobian (the R6 D7-03 shape at the fit's residual, #1396). `if not bool(np.all(np.isfinite(error))):` -> `if False:` leaves tests/features.py at rc=0 against a baseline of 0: nine further standalone scripts whose recorded closure reaches sysid.py were run on the same mutated tree: seven pass (typing_ruler, doc_claims, finite_boundary, config_flow_steps, deployment_shape, manual_plan, plan_view) and two (structure.py, entities.py) exit 1 on the UNMUTATED tree at that head too, for the coordinator comment block and the stale ledger dispositions this branch fixes -- so neither red carries signal about this mutant. The shifted re-solve starts at the converged fit and moves the intercept prior by one SLAB_INTERCEPT_PRIOR_SD_KW, which is what keeps it inside the finite range on every configuration measured. Recorded as a `gap` rather than equivalent: the two arms are distinguishable, they are simply not reached. Measured at b7657ea2, whose sysid.py is byte-identical to this head's (`git diff b7657ea2 HEAD -- custom_components/heatpump_optimizer/sysid.py` is empty), 2026-09-23. Re-anchored by R8-P5b (#1524): the guard now lives once in `_ridged`, which both the shifted re-solve and identify_slab's own residual use, so this site also stands for identify_slab's former copy (unpinned at the base). `if False:` there leaves tests/features.py at rc=0, ALL 3208 FEATURE CHECKS PASSED, the same as its comment-only control, applied in a detached worktree at 97c2b32f, 2026-09-25.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/_slab_ua_profile_halfwidth.CMP_BOUND.870ea3aa.json b/tests/mutation_ledger/survivor_triage/sysid.py/_slab_ua_profile_halfwidth.CMP_BOUND.870ea3aa.json
index a50fe014dd..d100be6caf 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/_slab_ua_profile_halfwidth.CMP_BOUND.870ea3aa.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/_slab_ua_profile_halfwidth.CMP_BOUND.870ea3aa.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_ua_profile_halfwidth CMP_BOUND 870ea3aa",
+  "due": "2027-01-11",
   "old": "        if _profiled_cost(x_hat[0] + sign * UA_ADOPTION_HALFWIDTH_BAR) <= threshold:",
+  "owner": "debt:D3-s1",
   "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --drain` against c3530277373ddf87652858f9ecb0ee1cf36f4347: CMP_BOUND (`if _profiled_cost(x_hat[0] + sign * UA_ADOPTION_HALFWIDTH_BAR) < threshold:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/sysid.py/_slab_ua_profile_halfwidth.GUARD_OFF.870ea3aa.json b/tests/mutation_ledger/survivor_triage/sysid.py/_slab_ua_profile_halfwidth.GUARD_OFF.870ea3aa.json
index 2d2b932157..489d15a304 100644
--- a/tests/mutation_ledger/survivor_triage/sysid.py/_slab_ua_profile_halfwidth.GUARD_OFF.870ea3aa.json
+++ b/tests/mutation_ledger/survivor_triage/sysid.py/_slab_ua_profile_halfwidth.GUARD_OFF.870ea3aa.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_ua_profile_halfwidth GUARD_OFF 870ea3aa",
+  "due": "2027-01-11",
   "old": "        if _profiled_cost(x_hat[0] + sign * UA_ADOPTION_HALFWIDTH_BAR) <= threshold:",
+  "owner": "debt:D3-s1",
   "reason": "arrived with origin/main, commit 96374e62 (\"gate sysid adoption on the fitted UA's profile-likelihood interval\", #1410/#1437); a real gap: the refusal-by-name arm is untested. The mutant answers the Wald half-width where the ruling requires `inf` -- the case where the profiled cost at the bar is still inside the threshold, i.e. the interval extends past the bar. Every driven fit either has an interval far enough past the bar that the Wald width also exceeds it, or one inside it, so the driver's `hw > bar` comparison reads the same either way. Survival measured UNMARKED at 467d3d9c on 2026-09-23: no driver in the recorded net (13 drivers) detects the mutant behaviourally. The one driver that reddens it is tests/entities.py's #1217 mark-staleness self-check, which fires solely because THIS entry exists -- a property of the record, not of the mutant, and one it shares with the instrument's own D3-07 `equivalent` marks (pump_mode.py:242, __init__.py:340), which redden identically. It is not a behavioural kill and is not recorded under `killed_by`: moving the mark there removes the mechanism (measured -- entities.py rc=0, ALL 1707 pass).",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/tariff.py/_plateau_aware_topk_sum.CMP_BOUND.518b9490.json b/tests/mutation_ledger/survivor_triage/tariff.py/_plateau_aware_topk_sum.CMP_BOUND.518b9490.json
index e25fbb059c..97b0e09d3c 100644
--- a/tests/mutation_ledger/survivor_triage/tariff.py/_plateau_aware_topk_sum.CMP_BOUND.518b9490.json
+++ b/tests/mutation_ledger/survivor_triage/tariff.py/_plateau_aware_topk_sum.CMP_BOUND.518b9490.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/tariff.py:_plateau_aware_topk_sum CMP_BOUND 518b9490",
+  "due": "2027-01-11",
   "old": "    if int(np.sum(excess >= peak - _PEAK_TIE_BAND)) > k:",
+  "owner": "debt:D3-s1",
   "reason": "R10-TARIFF (#2282): The scalar tie rule `int(np.sum(excess >= peak - _PEAK_TIE_BAND)) > k`, which 01b folds onto one line (at base, lines 849-850, both unpinned). Two mutants survive: `>=` -> `>` at the band edge, which differs only for a window exactly at peak - 1e-3; and `> k` -> `>= k`, which sends a plan with exactly k tied windows to the smooth sum, a bounded under-approximation of its exact top-k. No driver prices an exactly-k plateau through the scalar surrogate. The batch twin's `n_at_peak > k` is killed (127889ed, by the parity checks), but the scalar alone is not. Gap, pre-existing at base. Survival measured by CI's mutation-pins run 38796525102 at f09549085: no driver killed it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/tariff.py/_plateau_aware_topk_sum_batch.CMP_BOUND.c1441c77.json b/tests/mutation_ledger/survivor_triage/tariff.py/_plateau_aware_topk_sum_batch.CMP_BOUND.c1441c77.json
index 75f4450b63..6659e7a2ac 100644
--- a/tests/mutation_ledger/survivor_triage/tariff.py/_plateau_aware_topk_sum_batch.CMP_BOUND.c1441c77.json
+++ b/tests/mutation_ledger/survivor_triage/tariff.py/_plateau_aware_topk_sum_batch.CMP_BOUND.c1441c77.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/tariff.py:_plateau_aware_topk_sum_batch CMP_BOUND c1441c77",
+  "due": "2027-01-11",
   "old": "    n_at_peak = np.sum(x >= peak[:, None] - _PEAK_TIE_BAND, axis=1)",
+  "owner": "debt:D3-s1",
   "reason": "R10-TARIFF (#2282): The batch tie count `x >= peak - _PEAK_TIE_BAND`, moved out of peak_cost_batch by 01b (at base: `chargeable >= peak[:, None] - _PEAK_TIE_BAND`, unpinned). `>=` -> `>` differs only for a window exactly at peak - 1e-3 in float, which no driver constructs; there the window would leave the tie count and the row could take the exact arm instead of the smooth one. That is a real if measure-zero difference, so it is a gap, not an equivalence. Pre-existing: the base's spelling of the same comparison was unpinned. Survival measured by CI's mutation-pins run 38796525102 at f09549085: no driver killed it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json
index cf1ac8a16f..a264f3d716 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 5bd5b2b0",
+  "due": "2027-01-11",
   "old": "        ) / max(dt, 1e-6)",
+  "owner": "debt:D3-s1",
   "reason": "Dropping `max(dt, 1e-6)` from the wood store's availability bound (`avail_wood`, two-tank branch) changes the arithmetic only for a sub-step shorter than 1e-6 h, the same shape as the heat-pump side's bound triaged under 673651e9: at dt = 0 every state increment is multiplied by dt, and for 0 < dt < 1e-6 h a separation needs the wood tank within C_w*1e-6*drawn of its floor. No killing input was found; the sibling's parity probes (dt_hours 1e-7..1e-9) cover the same expression. The bound sits in `_valve_two_zone_batch`, lifted out of `simulate_trajectory_batch` unchanged by R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510), which re-keyed the site; mutation-autofix reported it alive at eaaca4829d (run 47525773240), and a hand drive against tests/features_model.py left it alive at 759b97a991.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json
index 5baf5e0ff2..61d8b6f838 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 673651e9",
+  "due": "2027-01-11",
   "old": "            / max(dt, 1e-6)",
+  "owner": "debt:D3-s1",
   "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. Dropping `max(dt, 1e-6)` from the heat-pump side's availability bound (`avail_hp`) changes the arithmetic only for a sub-step shorter than 1e-6 h. At dt = 0 the mutant's 0/0 NaN reaches only `delivered`. There the selectors `drawn > delivered` and `delivered <= 0` both read False, so no scaling and no zeroing happen. The original also leaves deliveries unscaled whenever the store can back them, and every state increment is multiplied by dt = 0, so the trajectories are identical. The scalar twin `_valve_two_zone_delivery` keeps the clamp, so a separation needs a bitwise batch/scalar parity run at 0 < dt < 1e-6 h with the buffer within C_buf*1e-6*drawn of its floor. Parity probes at dt_hours 1e-7..1e-9 with buffer offsets 0..1e-3 K on a two-tank valved house (tests/profiles house, MODE_MANUAL) stayed bitwise equal under the mutant: no killing input was found.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json
index 3c039ad854..eedc3f87f0 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 673651e9#2",
+  "due": "2027-01-11",
   "old": "            / max(dt, 1e-6)",
+  "owner": "debt:D3-s1",
   "reason": "The second `/ max(dt, 1e-6)` in the scope, the single-store branch's `available`: dropping the clamp changes the arithmetic only for a sub-step shorter than 1e-6 h, the argument of the first occurrence's triage (673651e9, `avail_hp`) word for word, the expression being the same with the store's own capacity. No killing input was found. The bound sits in `_valve_two_zone_batch`, lifted out of `simulate_trajectory_batch` unchanged by R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510), which re-keyed the site; mutation-autofix reported it alive at eaaca4829d (run 47525773240), and a hand drive against tests/features_model.py left it alive at 759b97a991.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/modulation_floor_flow_c.CMP_BOUND.50038e0d.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/modulation_floor_flow_c.CMP_BOUND.50038e0d.json
index d5cc93fbf8..c8e229f2c2 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/modulation_floor_flow_c.CMP_BOUND.50038e0d.json
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/modulation_floor_flow_c.CMP_BOUND.50038e0d.json
@@ -1,6 +1,8 @@
 {
   "anchor": "custom_components/heatpump_optimizer/thermal_model.py:modulation_floor_flow_c CMP_BOUND 50038e0d",
+  "due": "2027-01-11",
   "old": "    return (inlet if gate is None or inlet > gate else gate) + float(lift_k)",
+  "owner": "debt:D3-s1",
   "reason": "Re-anchored by hand (feat/water-setpoint-lift-ceiling): the line's tail changed from `+ FLOW_MIN_LIFT_K` to `+ float(lift_k)` (the lift became an argument); the comparison this operator mutates (`inlet > gate` -> `inlet >= gate`) is untouched, so the verdict is carried, not re-measured. Was, at anchor 431e5f53: R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 52011c69ae04f8a725c82040669b7c158290f834: CMP_BOUND (`return (inlet if gate is None or inlet >= gate else gate) + FLOW_MIN_LIFT_K`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/metered_step.CMP_BOUND.67af1ccd.json b/tests/mutation_ledger/survivor_triage/valve_store.py/metered_step.CMP_BOUND.67af1ccd.json
new file mode 100644
index 0000000000..e4f413f550
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/metered_step.CMP_BOUND.67af1ccd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:metered_step CMP_BOUND 67af1ccd",
+  "old": "            if abs(delivered_kw - house_kw) <= METERED_TOLERANCE * house_kw or delivered_kw <= 0.0:",
+  "reason": "Equivalent, measured SURVIVED by `tools/audit/seat/mutant_run.py --probe --diff 11409a606b...HEAD --mutant 'custom_components/heatpump_optimizer/valve_store.py:543 CMP_BOUND'` against the R11-OWNER-FLOW-METER-HEAT-P2 block of tests/features.py. The tolerance test `abs(delivered - metered) <= METERED_TOLERANCE x metered` differs from `<` only at exact equality. For a nonzero metered kW that equality does not arise on float sums. For a zero metered kW, the zero factor delivers zero, and the `delivered_kw <= 0.0` arm stops the same pass. The second comparison (`<= 0.0` to `< 0.0`) differs only at a delivered mean of exactly 0 under a positive factor. That is unreachable: every forced pass starts from the opening state pass 0 delivered positive heat from, and its first sub-step draws k times that draw under the same positive tank bound. Every published state and MeteredStep is the same.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_survivors.json b/tests/mutation_survivors.json
index 8d8f91aa7d..eb8b5a76de 100644
--- a/tests/mutation_survivors.json
+++ b/tests/mutation_survivors.json
@@ -2,1191 +2,1303 @@
   "custom_components/heatpump_optimizer/__init__.py:_take_fresh_handover CMP_BOUND 0f14c523": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if age_min > interval_minutes:",
+    "owner": "debt:D3-s2",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/accuracy.py:<module> CONST 0f08d8c3": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "LEAD_SIGMA_ALPHA = 0.05",
+    "owner": "debt:D3-s2",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/accuracy.py:AccuracySample.from_dict GUARD_OFF bc58bfe0": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if not raw:",
+    "owner": "debt:D3-s2",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.cost_accuracy CMP_BOUND a52926e2": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "        if abs(total_act) < 1e-6:",
+    "owner": "debt:D3-s2",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.note_lead_prediction GUARD_OFF b9cf98bb": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if not np.isfinite(predicted_temp):",
+    "owner": "debt:D3-s2",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.score_lead_predictions CMP_BOUND 5744b4a4": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "            if age_h <= window:",
+    "owner": "debt:D3-s2",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/accuracy.py:delivered_ratio CMP_BOUND ba96e49d": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:",
+    "owner": "debt:D3-s2",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/away.py:_apply_return BOOLOP 11cbb614": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if return_time.tzinfo is None and now.tzinfo is not None:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/away.py:_apply_return CMP_BOUND a4138d66": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    if hours_left <= recovery_hours + RECOVERY_MARGIN_HOURS:",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/away.py:_holiday_span BOOLOP db3d0dd6": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if end.time() == datetime.min.time() and end > start:",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/away.py:_migrate_helpers GUARD_OFF 0d336c3f": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if mig[\"drop_presence\"] and CONF_AWAY_PRESENCE_ENTITY in options:",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/away.py:expire_override CMP_BOUND 1144eb54": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if active and return_time is not None and now >= return_time:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/away.py:interpret_presence GUARD_OFF 0411bb29": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if value == \"home\":",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/away.py:interpret_presence GUARD_OFF 9a374b0b": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if value in (\"not_home\", \"away\"):",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/away.py:interpret_presence GUARD_OFF acb761e5": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    if domain == \"calendar\":",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/away.py:interpret_presence RETURN_DEL da9e8e97": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    return None",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/away.py:resolve GUARD_OFF a98a7246": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    if return_time is None:",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/away.py:resolve RETURN_DEL 874a6461": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        return state",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND fff830d9": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if pair_day < minimum or pair_day > maximum:",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations GUARD_OFF 3114b16b": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if pair_night_low or pair_night > maximum:",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:<module> CONST 2158f928": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "LEARNING_RATE = 0.06",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.from_dict CMP_BOUND d0d7d8b0": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if stored_configured is None or abs(stored_configured - configured_weight) > 1e-6:",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.record_quiet_period CLAMP_DROP 3f6de51a": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "        self.evidence -= 0.35 * min(days, 7.0)",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.record_quiet_period CMP_BOUND ce78ab5f": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if comfort_band <= 0 or days <= 0:",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:OverrideEvent.evidence CLAMP_DROP 2e891fd2": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        return float(np.sign(self.delta_c)) * min(abs(self.delta_c), 3.0) * weight",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/comfort_learning.py:OverrideEvent.evidence CMP_BOUND 5a8356c3": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if abs(self.delta_c) < MIN_OVERRIDE_DELTA:",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow._entry_from_context GUARD_OFF 3978d04b": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            if entry.entry_id == entry_id:",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow BOOLOP 3b6ebe92": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if row.step == \"entities_pump\" and row.default is _STORED",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._building_wood_flag GUARD_OFF 6cb8c31e": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if wood_furnace_on(merged):",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/config_flow.py:_prefill_fits CMP_BOUND 4f9bb701": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    return bool(widget.config[\"min\"] <= value <= widget.config[\"max\"])",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/config_flow.py:_same_setting BOOLOP 8bcd0660": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if isinstance(stored, str) and isinstance(posted, (int, float)):",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/config_flow.py:_same_setting RETURN_DEL 4b4b35b0": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    return False",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit BOOLOP 26d4c6be": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if low is None and high is None:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 23bef3e8": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if fitted_high is not None and number_value > fitted_high:",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 994e9389": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if fitted_low is not None and number_value < fitted_low:",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit GUARD_OFF 26d4c6be": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    if low is None and high is None:",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/config_flow.py:validate_tibber_token RETURN_DEL ccab1713": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "            return \"cannot_connect\"",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/const.py:buffer_cooling_rate_bounds GUARD_OFF b75bc590": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if area <= 0.0 or capacity <= 0.0:",
+    "owner": "debt:D3-s2",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/const.py:default_buffer_cooling_rate GUARD_OFF b75bc590": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if area <= 0.0 or capacity <= 0.0:",
+    "owner": "debt:D3-s2",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/const.py:topology_layout_valid RETURN_DEL 4b4b35b0": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    return False",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_learn_house_heat_loss GUARD_OFF 16fff8db": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "        if not np.isfinite(residual):",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins CLAMP_DROP 38072755": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "        dt_h = max(ctx._opt_config.time_step_minutes, 1.0) / 60.0",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins CMP_BOUND 789d92ca": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        if damp <= 1e-9:",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._contract_comparison CMP_BOUND 8635e542": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "        if kwh > 0 and len(costs) > 1:",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_humidity GUARD_OFF cdf855f8": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "        if not self._weather_forecast:",
-    "run": "47725304194"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_mixed_water CMP_BOUND 5e696d34": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        if 40.0 - inlet < 1.0:",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_mixed_water CMP_BOUND 8c38caee": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "        if flow > 0:",
-    "run": "47242562693"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_forecast CMP_BOUND e55af298": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        return arr if bool(np.any(arr > 0.0)) else None",
-    "run": "47457229117"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override GUARD_OFF 1fcdcb9f": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        if not reading.ok or reading.text is None:",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._file_dhw_lead_predictions GUARD_OFF 43fd1c3a": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "        if not trajectory:",
-    "run": "47725304194"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._file_lead_predictions GUARD_OFF 43fd1c3a": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "        if not trajectory:",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_cop_evidence GUARD_OFF 6deb0603": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "        if modelled_cop <= 0.1:",
-    "run": "47725304194"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_solar_aperture CMP_BOUND 13bad77a": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "        if m[\"n\"] >= SOLAR_APERTURE_MIN_SAMPLES and m[\"var\"] > 1e-6:",
-    "run": "47242562693"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._indoor_humidity_value GUARD_OFF 84888766": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "        if not entity_id:",
-    "run": "47725304194"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor GUARD_OFF a184b139": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "        if fuse is None:",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._on_power_event CMP_BOUND ff55e496": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "            if 0.0 < spacing <= 0.25:",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._outage_dhw_hold CMP_BOUND 936e7a6e": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "        if self._outage_dhw_until is None or utc_elapsed_seconds(self._outage_dhw_until, now) <= 0:",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._predicted_next_room_temp CLAMP_DROP 30397d3b": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "        idx = min(steps, len(trajectory) - 1)",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_measured_production GUARD_OFF 84888766": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "        if not entity_id:",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_ecl110_command CLAMP_DROP f237d800": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "            np.clip(displace_value, self._ecl110_displace_min, self._ecl110_displace_max)",
-    "run": "47242562693"
-  },
-  "custom_components/heatpump_optimizer/coordinator.py:_open_loop_plan_value CMP_BOUND 78b040fc": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "    if now_s < starts[0]:",
+    "owner": "debt:D3-s2",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/curve_learning.py:<module> CONST 07c4986a": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "COMFORT_MARGIN_C = 0.3",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/curve_learning.py:<module> CONST 71200086": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "MAX_DOWN_PER_WEEK = 0.5",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/curve_learning.py:CurveLearner.record_day CMP_BOUND 4946f2fc": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if worst_margin_c <= 0.0:",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/curve_learning.py:CurveLearner.record_day CMP_BOUND 6308b707": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if worst_margin_c < COMFORT_MARGIN_C:",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/defrost.py:<module> CONST 589096c2": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "DEFROST_DUTY_MAX = 0.30",
+    "owner": "debt:D3-s1",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/defrost.py:DefrostWindow._accrue CMP_BOUND 81049507": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "            if delta is not None and delta > 0:",
+    "owner": "debt:D3-s1",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/defrost.py:DefrostWindow._elapsed BOOLOP ee9860cc": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "        if isinstance(raw, (int, float)) and not isinstance(raw, bool):",
+    "owner": "debt:D3-s1",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/defrost.py:_interp_position CMP_BOUND 21c73b80": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if value < centers[i + 1]:",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/defrost.py:_interp_position CMP_BOUND 7b9d8278": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if value <= centers[0]:",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/dhw_draws.py:window_label CMP_BOUND d1826ec9": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            inside = start <= hour < end",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_fold_draw_stats GUARD_OFF 7d0c5880": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if not params.dhw_enabled:",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_cooling CMP_BOUND 2f352e84": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "            if observed < self.cooling_rate",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_dynamics RETURN_DEL d7923b87": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        return None",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_usage GUARD_OFF be57bd74": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if weekend:",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.normalize_profile CMP_BOUND 0e888896": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if abs(float(np.mean(out)) - 1.0) > 1e-12:",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run CLAMP_DROP 44e7fc37": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "        run_power = min(min_run_power, p_dhw_max)",
+    "owner": "debt:D3-s1",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run CLAMP_DROP 540189d3": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "            unchanged: np.ndarray = np.clip(plan, 0.0, p_dhw_max)",
+    "owner": "debt:D3-s1",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run CMP_BOUND 219aebba": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        weak = np.where((plan > 1e-6) & (plan < min_run_power))[0]",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._build_dhw_requirements CLAMP_DROP 051a1593": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "            horizon = min(n_steps, max(1, int(round(2.0 / max(dt, 1e-6)))))",
+    "owner": "debt:D3-s1",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._build_dhw_requirements CLAMP_DROP 1bac3001": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        p_dhw_run = max(0.1, min(p_max * 0.8, p_max))",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._build_dhw_requirements GUARD_OFF 71cd0ad3": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "            if legionella_step is not None:",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CLAMP_DROP 0a26182e": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        runup_temps = np.zeros(max(n_steps, 0))",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CLAMP_DROP cb09571d": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                need = (need + drawn - gain - rise) / max(decay, 1e-6)",
+    "owner": "debt:D3-s1",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CMP_BOUND 8496f2c5": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if c_dhw > 0.0 and legionella_step is not None and n_steps > 0 and (",
+    "owner": "debt:D3-s1",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CMP_BOUND dfc0f176": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "            and n_steps > 0",
+    "owner": "debt:D3-s1",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CMP_BOUND e14c5dd0": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "            and interval_hours > 0",
+    "owner": "debt:D3-s1",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_window_floors CMP_BOUND fe4dab0c": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "                    if p90 is not None and np.isfinite(p90) and count > 0:",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first CMP_BOUND 2befee09": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                if 0.0 < plan[j] < min_run_power:",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first GUARD_OFF 4d962260#2": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "            if not candidates:",
+    "owner": "debt:D3-s1",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CLAMP_DROP 16576d0c": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "            headroom = np.clip(p_total_max - demand, 0.0, None)",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CMP_BOUND 97b4d8d0": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "            if not np.any(premium > 1e-9):",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CLAMP_DROP 388b55d0": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "                    runnable = min(min_run_power, p_dhw_max)",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CMP_BOUND 0de93a6e": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            usable &= room_c > 0.01",
+    "owner": "debt:D3-s1",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._repair_dhw_floor CMP_BOUND e477a434": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                    if runnable > plan[j] + room_kw + 1e-9:",
+    "owner": "debt:D3-s1",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_normalize CMP_BOUND ba2a512c": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if start <= last_end:",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_normalize CMP_BOUND c73643dc": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if len(merged) == 1 and merged[0][0] <= 0.0 and merged[0][1] >= 24.0:",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_normalize GUARD_OFF c73643dc": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if len(merged) == 1 and merged[0][0] <= 0.0 and merged[0][1] >= 24.0:",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_parse_one_range GUARD_OFF 09235d21": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    if \"-\" not in chunk:",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_parse_time CMP_BOUND 1ce931cd": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    if minute >= 60:",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_raw_windows GUARD_OFF 76104079": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if not raw:",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_raw_windows GUARD_OFF 958f0853": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    if spec is None:",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_segments BOOLOP 850fa61a": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "        if not re.search(r\"\\d\", chunk) and _parse_day_selector(chunk):",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_spec_text BOOLOP 3f6166c6": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            if isinstance(item, (list, tuple)) and len(item) == 2:",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_split_wrapping CLAMP_DROP 206b0319": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "            flat.append((start, min(end, 24.0)))",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:format_weekly_windows GUARD_OFF 4a89119b": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if not wins:",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:hour_in_windows GUARD_OFF 2d0b59e7": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if not windows:",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:overlap_fraction CMP_BOUND c08f7ac4": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    while remaining > 1e-9:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:overlap_fraction GUARD_OFF 2d0b59e7": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if not windows:",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:parse_weekly_windows GUARD_OFF 958f0853": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if spec is None:",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:spec_problem RETURN_DEL da9e8e97": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    return None",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/dhw_schedule.py:windows_for_day CMP_BOUND 423a8bc5": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        override = day_overrides[index] if index < len(day_overrides) else None",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._activate GUARD_OFF 2e99ab69": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if not state.active:",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._collect_evidence BOOLOP 1dd1faa6": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "            if ceiling is not None and ceiling > 0:",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._collect_evidence CMP_BOUND ccaf12c0": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                if rate > ceiling * cfg.capacity_margin:",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._deactivate GUARD_OFF 9e1d8537": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if state.active:",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._pump_idle CMP_BOUND af7db96b": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        return obs.commanded_power_kw <= self.config.idle_power_kw",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._pump_idle CMP_BOUND dbb50325": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "            return obs.measured_power_kw <= self.config.idle_power_kw",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_activation RETURN_DEL 24bebf96": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "                return self.state",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_displacement GUARD_OFF 66b67c4f": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if state.wood_energy_kwh is not None and state.wood_energy_kwh <= 0.0:",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_displacement GUARD_OFF 82516875": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if denom < WOOD_TANK_MIN_MARGIN:",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector.forecast_free_heat BOOLOP 24a64647": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "            if self.state.wood_energy_kwh is not None and not tank_modelled",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector.forecast_free_heat CLAMP_DROP 5a8220c3": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            fade = 1.0 - i / max(horizon_steps, 1)",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector.forecast_free_heat CMP_BOUND 510bef24": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "            if step_kwh > budget:",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatState._displacement_dict GUARD_OFF 375f2391": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if self.displacement > 0.0 or self.free_heat_kw > 0.0:",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatState._displacement_dict GUARD_OFF bd98f144": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if self.wood_energy_kwh is not None:",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/freq_control.py:<module> CONST a7f8a383": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "FREQ_DIVERGENCE_HZ = 5.0",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap._evidenced CMP_BOUND b109dcc7": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "            if int(entry[1]) < FREQ_MIN_SAMPLES:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap._evidenced GUARD_OFF b109dcc7": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "            if int(entry[1]) < FREQ_MIN_SAMPLES:",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.from_dict CMP_BOUND 06fe69d6": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            if not np.isfinite(ratio) or not 0 < ratio <= FREQ_MAX_KW_PER_HZ or count < 0:",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe CLAMP_DROP 9ffc3787": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if hz < max(1.0, float(hz_min)) or hz > float(hz_max) * 1.05:",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe CMP_BOUND 329be8f0": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "        if ratio > FREQ_MAX_KW_PER_HZ:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe CMP_BOUND 823ec0b5": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "        if kw <= 0.05:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe GUARD_OFF 092728a1": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if span <= 0 or not np.isfinite(hz) or not np.isfinite(kw):",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.summary CMP_BOUND 5e3d5665": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                if span > 0",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyWatchdog.note_report GUARD_OFF 370bfee6": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if reported is None or not np.isfinite(reported):",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyWatchdog.note_report GUARD_OFF de614da0": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "        if self.tripped or self.commanded is None:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/grid_fee.py:_parse_rule GUARD_OFF f8c4994a": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if not sep:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/grid_fee.py:max_abs_component CMP_BOUND 4a974762": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "            if abs(rule.rate) > worst:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/inputs.py:InputReader._age_gate CMP_BOUND 52401ac6": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if self.enabled and limit is not None and age is not None and age > limit:",
+    "owner": "debt:D3-s2",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/inputs.py:InputReader.read_bool GUARD_OFF 2997b054": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "        if reading.text is None:",
+    "owner": "debt:D3-s2",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/inputs.py:InputReader.read_power_kw RETURN_DEL 69557675#2": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "            return reading",
+    "owner": "debt:D3-s2",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/inputs.py:_value_in_model_units BOOLOP 7f8163c5": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if unit is not None and str(unit).strip() not in POWER_UNIT_TO_KW:",
+    "owner": "debt:D3-s2",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/inputs.py:_value_in_model_units GUARD_OFF 7f8163c5": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    if unit is not None and str(unit).strip() not in POWER_UNIT_TO_KW:",
+    "owner": "debt:D3-s2",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/inputs.py:age_of CMP_BOUND 4ad3ceeb": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    return None if age is None or age < timedelta(0) else age",
+    "owner": "debt:D3-s2",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/inputs.py:parse_bool GUARD_OFF f5aa49a8": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    if isinstance(raw, bool):",
+    "owner": "debt:D3-s2",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.is_expired CMP_BOUND 3514ea5b": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        return _instant(_coerce_awareness(now, self.expires_at)) >= _instant(self.expires_at)",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/mixing_valve.py:recommend_target CMP_BOUND ceef2c96": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if price_ratio is not None and price_ratio > 0.9:",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:<module> CONST bc617fb2": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "_MAX_PLAUSIBLE_GHI = 1400.0",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over CMP_BOUND 845bf38d": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if total_weight < 0.5 * requested:",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over CMP_BOUND 9e74df4f": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if total_weight <= 0:",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over GUARD_OFF ddea020a": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if not self.times:",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over GUARD_OFF e9d28106": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "        if end <= start:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar._fetch_forecast CMP_BOUND 3a77091d": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "            if fine.end >= coarse.end - timedelta(hours=6):",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar.snowfall_for RETURN_DEL 756e886c": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        return self._snowfall.mean_over(start, start + duration)",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._analyze_forecast_trajectory CLAMP_DROP d283bb4f": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        n_12h = min(int(12 / dt_hours), n)",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CMP_BOUND 384d6fb8": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if hi <= lo:",
+    "owner": "debt:D3-s1",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling GUARD_OFF cf0ef9fc": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if net(lo) <= 0.0:",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._derive_hold_schedule GUARD_OFF cf033f9b": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if n == 0 or len(prices) != n:",
+    "owner": "debt:D3-s1",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_space_only CLAMP_DROP e50408a5": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        initial_power = np.clip(initial_power, p_min, p_max)",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CLAMP_DROP 40f9510e": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "            filtered.append(round(float(np.clip(effective, d_min, d_max)), 1))",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CMP_BOUND 36d40b7b": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            out_t = outdoor_temps[i] if i < len(outdoor_temps) else outdoor_temps[-1]",
+    "owner": "debt:D3-s1",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports BOOLOP 02bb0a69": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            if requirement is not None and dhw_trajectory:",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 499eb4d6": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                steps = min(planned.size, req.size)",
+    "owner": "debt:D3-s1",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._pv_surplus_list CMP_BOUND 45535842": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if not np.any(self._pv_surplus > 1e-6):",
+    "owner": "debt:D3-s1",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 100f498e": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "                pin = float(space_pins[i]) if i < len(space_pins) else float(\"nan\")",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 60d71c27": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                    if i < len(temp_min_bounds)",
+    "owner": "debt:D3-s1",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._settlement_caps GUARD_OFF 495d6b24": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if p.two_tank_modelled:",
+    "owner": "debt:D3-s1",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._terminal_cost_batch.cost_batch CMP_BOUND a1e0230e": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                    (d := cap - traj[name][:, -1]) > 0.0, d, 0.0",
+    "owner": "debt:D3-s1",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._window_offset_steps GUARD_OFF 2295f470": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if phase == 0:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 3b62d281": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if not result.timestamps:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize CMP_BOUND d9b2b8a5": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "                    and candidate.objective_value < fixed_objective - 1e-9",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize CMP_BOUND de6d4fb9": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "                            if not _pin_is_free(value) and value < 0.5:",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 9d25ee00": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                if not rel_s and not rel_d:",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig.baseline_load_array GUARD_OFF 19e7fefe": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if values.size >= n_steps:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/optimizer.py:_apply_pins_to_bounds CLAMP_DROP c87a208a": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    for i in range(min(len(out), len(pins))):",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/optimizer.py:_apply_pins_to_bounds CMP_BOUND b5267853": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if pin >= 0.5:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CMP_BOUND 5e969940": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    fitting = np.abs(h) <= np.maximum(lower_dist, upper_dist)",
+    "owner": "debt:D3-s1",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/optimizer.py:_mark_manual_reasons CLAMP_DROP c87a208a": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    for i in range(min(len(out), len(pins))):",
+    "owner": "debt:D3-s1",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/optimizer.py:_solver_status GUARD_OFF 54840de4": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if result.success:",
+    "owner": "debt:D3-s1",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/optimizer.py:_terminal_row_cost.row_cost CLAMP_DROP a8295e2d": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                    + buffer_deficit / max(cop_buffer, 1e-6)",
+    "owner": "debt:D3-s1",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/optimizer.py:classify_dhw_steps CMP_BOUND 43242c56": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if power[i] <= threshold:",
+    "owner": "debt:D3-s1",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/optimizer.py:classify_space_steps CMP_BOUND ac6d90d7": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        room = room_temps[i + 1] if i + 1 < len(room_temps) else room_temps[-1]",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/optimizer.py:classify_space_steps GUARD_OFF 6db9f7d9": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if n_steps == 0:",
+    "owner": "debt:D3-s1",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/optimizer.py:stored_heat_survival CLAMP_DROP b145889a": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    return float(math.exp(-min(0.5 * ua * span / demand, 700.0)))",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/optimizer.py:stored_heat_survival GUARD_OFF ddd90b1f": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if span <= 0.0:",
+    "owner": "debt:D3-s1",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/power_guard.py:<module> CONST ea16c6a8": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "MIN_EVENT_SPACING_S = 10.0",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/power_guard.py:GuardState.update CMP_BOUND c8507d7d": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "            and projection_kw > threshold_kw - margin_kw",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/power_guard.py:GuardState.update RETURN_DEL bb849b4e": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "            return window_changed",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/presets.py:BuildingPreset.validate GUARD_OFF 0bd58a3c": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if self.era not in _ERA_LOSS_W_PER_M2K:",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/presets.py:BuildingPreset.validate GUARD_OFF 1e12a788": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if self.lower_emitter not in EMITTERS:",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/presets.py:_radiator_fraction GUARD_OFF 76974fc8": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if not preset.two_zone:",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/presets.py:derive GUARD_OFF c35136a7": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if preset.two_zone:",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/presets.py:response_hours GUARD_OFF 76974fc8": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if not preset.two_zone:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/price_model.py:PriceShapeModel.observe_day_quarters CLAMP_DROP 7fa4b874": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        updated = updated / np.maximum(updated.mean(axis=1, keepdims=True), 1e-6)",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/price_model.py:extend_price_series CLAMP_DROP 2eb5c32b": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "            for i in range(min(known_count, len(step_start_times)))",
+    "owner": "debt:D3-s1",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/price_model.py:extend_price_series CMP_BOUND b4032e2b": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if known_count >= n_steps:",
+    "owner": "debt:D3-s1",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/price_model.py:extend_price_series GUARD_OFF b4032e2b": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if known_count >= n_steps:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/pump_schedule.py:plan_commands_heat CLAMP_DROP 9a1b3407": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    idx = max(0, min(int(step_index), n - 1))",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/pump_signals.py:read_electric_heat GUARD_OFF 7401de12": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if started:",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/pv.py:forecast_production_kw CLAMP_DROP a09ef794": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    irradiance = np.clip(np.asarray(irradiance_w_m2, dtype=float), 0.0, None)",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/pv.py:summarize CMP_BOUND 032d7707": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        \"surplus_hours\": round(float(np.sum(surplus > 1e-6) * dt_hours), 2),",
+    "owner": "debt:D3-s3",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/repairs.py:DhwSetpointRepairFlow.async_step_confirm BOOLOP e2b4d39d": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if entity_id and value is not None:",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/silent_mode.py:caps GUARD_OFF c6a6886c": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/tariff.py:_one_per_day CMP_BOUND b77e0794": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        elif day not in best or kw > best[day][0]:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum CMP_BOUND 6bee434a": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    if not np.any(x > 0):",
+    "owner": "debt:D3-s1",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum_batch CLAMP_DROP 8322628c": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        z = np.clip((x - mid[:, None]) / scale[:, None], -60.0, 60.0)",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum_batch CMP_BOUND ba43bf7e": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    positive = np.flatnonzero(np.any(values > 0, axis=1))",
+    "owner": "debt:D3-s1",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/tariff.py:_window_means_batch CMP_BOUND c58ef9ab": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if per_window <= 1:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/tariff.py:metering_windows GUARD_OFF c58ef9ab": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if per_window <= 1:",
+    "owner": "debt:D3-s1",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.compute_solar_gain CMP_BOUND eae534b7": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if solar_radiation <= 0:",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.clamp CMP_BOUND 55e7d0fb": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "            if not np.isfinite(value) or value < THERMAL_MASS_FLOOR:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.seasonal_inlet_temp CMP_BOUND 855229b8": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if swing <= 0.0:",
+    "owner": "debt:D3-s1",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.topology_layout GUARD_OFF 0486e863": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if cached is not None and cached[0] == key:",
+    "owner": "debt:D3-s1",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.wood_tank_heat_loss_coefficient GUARD_OFF 0486e863": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if cached is not None and cached[0] == key:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_delivery CMP_BOUND 549bb130": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        elif available <= 0.0:",
+    "owner": "debt:D3-s1",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_delivery CMP_BOUND 63e4e0a8": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if drawn > available > 0.0:",
+    "owner": "debt:D3-s1",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:_wood_share_vec CLAMP_DROP 351c0e21": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    span = np.maximum(flow_set - floor_temp, 1e-6)",
+    "owner": "debt:D3-s1",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:_wood_share_vec CMP_BOUND 5ab630c7": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    r2 = (~r1) & (hp_temp > flow_set)",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:dhw_coil_draw_reduction CLAMP_DROP 6cd2cb5a": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    span = max(dhw_setpoint - inlet_temp, 1e-6)",
+    "owner": "debt:D3-s1",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:dhw_coil_draw_reduction CLAMP_DROP 774fbd01": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    t_in = min(t_in, dhw_setpoint)",
+    "owner": "debt:D3-s1",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:dhw_coil_draw_reduction CMP_BOUND 356d41c6": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    if draw_kw <= 0.0:",
+    "owner": "debt:D3-s1",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:mold_safe_room_floor CLAMP_DROP 89ce35db": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    t_surface_min = dew_point_for_pressure(e / max(surface_rh_limit, 0.05))",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:mold_safe_room_floor CLAMP_DROP b6999962": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    frsi = min(max(frsi, 0.3), 0.98)",
+    "owner": "debt:D3-s1",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:mold_safe_room_floor GUARD_OFF e547f6b8": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    if e <= 1e-9:",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/thermal_model.py:wood_share CLAMP_DROP cbb7802c": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        span = max(flow_set - floor_temp, 1e-6)",
+    "owner": "debt:D3-s1",
     "run": "47725304194"
   },
   "custom_components/heatpump_optimizer/wear.py:wear_price_per_start CMP_BOUND cbef328b": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if not np.isfinite(replacement_cost) or replacement_cost <= 0:",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   },
   "custom_components/heatpump_optimizer/wear.py:wear_price_per_start GUARD_OFF cbef328b": {
     "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
     "old": "    if not np.isfinite(replacement_cost) or replacement_cost <= 0:",
+    "owner": "debt:D3-s3",
     "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:_scan_wood_night CMP_BOUND 2e10144a": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if (hour >= 18.0 or hour < 6.0) and margin > best_margin:",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:_wood_slots_error GUARD_OFF 27cbab5f": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if not isinstance(slots, list):",
+    "owner": "debt:D3-s3",
     "run": "47242562693"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:build_wood_fuel_view BOOLOP 87c0fb6f": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if ready and sek is not None:",
+    "owner": "debt:D3-s3",
     "run": "47454846151"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:detected_wood_slots CMP_BOUND 99c3aa01": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if len(timestamps) >= 2:",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:night_advice CLAMP_DROP 22e27c2e": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    n = min(len(prices), len(timestamps), cop_n)",
+    "owner": "debt:D3-s3",
     "run": "47803733511"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:night_advice CMP_BOUND a02b3552": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if n <= 0:",
+    "owner": "debt:D3-s3",
     "run": "47590023953"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:night_advice CMP_BOUND e30209ab": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if tank_soc > 0.8 and expensive_next:",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:night_advice GUARD_OFF a02b3552": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if n <= 0:",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:simulate_wood_slots GUARD_OFF 27cbab5f": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if not isinstance(slots, list):",
+    "owner": "debt:D3-s3",
     "run": "47457229117"
   },
   "custom_components/heatpump_optimizer/wood_fuel.py:wood_fuel_ready CMP_BOUND 8d07036a": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    return price > 0.0 and 10.0 <= eff <= 95.0",
+    "owner": "debt:D3-s3",
     "run": "47957158879"
   }
 }
diff --git a/tests/mutation_table.py b/tests/mutation_table.py
index 603d0b10fe..8b73a118eb 100644
--- a/tests/mutation_table.py
+++ b/tests/mutation_table.py
@@ -95,7 +95,7 @@ import threading
 import time
 import tokenize
 from concurrent.futures import ThreadPoolExecutor
-from datetime import datetime, timezone
+from datetime import date, datetime, timezone
 from pathlib import Path
 from typing import Any, NamedTuple
 
@@ -1521,17 +1521,20 @@ def load_survivors(path: Path | None = None) -> dict[str, dict]:
     return {a: e for a, e in record.items() if isinstance(e, dict)}
 
 
-def record_survivors(pins_dir: str, run: str, unpinned: list[dict],
-                     path: Path | None = None) -> bool:
+def record_survivors(pins_dir: str, run: str, since: str,
+                     unpinned: list[dict], path: Path | None = None) -> bool:
     """Rewrite the record from a merged `--drain` measurement; True if it changed.
 
     `unpinned` is the inventory the push writes onto, after its kills were
     applied. A row stays only while its anchor is unpinned on the same `old`
-    text (a pin, a triage or an edit retires it). A night's survivor is
-    added only on that condition, so one measured on a line main has since
-    edited is not written. A row already held keeps the run that first
-    measured it, so a re-applied or re-drawn survivor rewrites nothing. No
-    `survived.json` -- a night that measured nothing -- changes nothing.
+    text (a pin, a triage or an edit retires it, its `owner` with it). A
+    night's survivor is added only on that condition, so one measured on a
+    line main has since edited is not written. A row already held is kept
+    whole: the run that first measured it, its `since` and the `owner` a
+    seat routed it to. So a re-applied or re-drawn survivor rewrites
+    nothing. A new row gets `since` (the run's date, `YYYY-MM-DD`) and no
+    owner, which `routing_problems` ages. No `survived.json` -- a night that
+    measured nothing -- changes nothing.
     """
     d = Path(pins_dir)
     try:
@@ -1545,7 +1548,8 @@ def record_survivors(pins_dir: str, run: str, unpinned: list[dict],
               if (a, e.get("old")) in live}
     for anchor, old in survived.items():
         if (anchor, old) in live and anchor not in record:
-            record[anchor] = {"old": old, "run": str(run), "head": head}
+            record[anchor] = {"old": old, "run": str(run), "head": head,
+                              "since": since}
     text = survivors_text(record)
     try:
         if path.read_text() == text:
@@ -1556,6 +1560,272 @@ def record_survivors(pins_dir: str, run: str, unpinned: list[dict],
     return True
 
 
+# ------------------------------------------------------- survivor routing
+#
+# The target is every site classified (tvofi, 2026-12-05): killed and pinned,
+# equivalent with its reason, or an accepted gap -- a known missing test with
+# an owner and a date. A register row and a `gap` row therefore carry `owner`,
+# one of three disjoint forms (first character `R`, `i`, `d`): a roster
+# group's bare ID, `issue:<N>`, or `debt:D3-s<k>` for the D3 finder seat whose
+# scope covers the row's module. A gap row also carries `due`, the last day
+# its time box stands; a register row carries `since`, the date the nightly
+# first recorded it. Routing assigns these and nothing else: no reader of a
+# count or a draw (`unpinned_sites`, `disposition_matches`, `drain_pool`) reads
+# them, and a verdict, its reason and its `old` pin stay a seat's own
+# (ci-autofix.md).
+OWNER_GROUP = re.compile(r"R[0-9]+-[A-Za-z0-9-]+\Z")
+OWNER_ISSUE = re.compile(r"issue:[1-9][0-9]*\Z")
+OWNER_DEBT = re.compile(r"debt:D3-(s[0-9]+)\Z")
+# Two missed daily routing passes: a row the night just recorded (age 0) is
+# never red, one three days old is still not, a fourth day is.
+ROUTING_AGE_DAYS = 3
+SCOPES_REL = "dev/audit/config/scopes.json"
+ROSTER_REF_GLOB = "refs/heads/handoff/audit-r*-roster"
+
+
+def _iso_day(value: object) -> date | None:
+    """`YYYY-MM-DD` as a date, else None: `fromisoformat` alone also takes
+    the basic (`20261209`) and week (`2026-W50-1`) forms, which the two dash
+    positions refuse."""
+    if not (isinstance(value, str) and value[4:5] == value[7:8] == "-"):
+        return None
+    try:
+        return date.fromisoformat(value)
+    except ValueError:
+        return None
+
+
+_CHECK_SCOPES: list = []
+
+
+def _check_scopes():
+    """tools/audit/check_scopes.py, loaded once: the one resolver of a seat's
+    `files` globs and `rest`."""
+    if not _CHECK_SCOPES:
+        import importlib.util
+        spec = importlib.util.spec_from_file_location(
+            "check_scopes", ROOT / "tools/audit/check_scopes.py")
+        cs = importlib.util.module_from_spec(spec)
+        spec.loader.exec_module(cs)
+        _CHECK_SCOPES.append(cs)
+    return _CHECK_SCOPES[0]
+
+
+def debt_seat_covers(seat: str, module: str, scopes: dict | None = None) -> bool:
+    """True when D3 finder seat `seat` owns `module` in scopes.json.
+
+    The seat's blocks resolve as `check_scopes.py` resolves them (`resolver`,
+    `rest` included), against the one-file tree `[module]`: a file outside the
+    D3 universe, or named only by another seat, is no seat's debt here.
+    """
+    d3 = (scopes or json.loads((ROOT / SCOPES_REL).read_text()))["D3"]
+    _uni, files_of = _check_scopes().resolver(d3, [module])
+    return any(module in files_of(b) for b in d3["seats"].get(seat, []))
+
+
+def owner_problem(owner: object, module: str) -> str | None:
+    """Why `owner` is outside the offline grammar for a site in `module`."""
+    if owner is None:
+        return "no owner -- an accepted gap names who owes its killing check"
+    if not isinstance(owner, str):
+        return f"owner {owner!r} is not a string"
+    if OWNER_GROUP.match(owner) or OWNER_ISSUE.match(owner):
+        return None
+    seat = OWNER_DEBT.match(owner)
+    if seat is None:
+        return (f"owner {owner!r} is none of a roster group's bare ID, "
+                "issue:<N> or debt:D3-s<k>")
+    if not debt_seat_covers(seat.group(1), module):
+        return (f"owner {owner!r}: D3 seat {seat.group(1)} in {SCOPES_REL} "
+                f"does not cover {module}")
+    return None
+
+
+def routing_problems(triage: dict, register: dict, today: date | None = None,
+                     live: dict | None = None) -> list[str]:
+    """Every unrouted, misrouted or expired survivor, one sentence each.
+
+    Offline (every lane, `today` None): a gap row with no valid `owner` or
+    `due`, a routing key on an equivalent row, a malformed register `owner`
+    or `since`. Graded on a date (Nightly and `--routing`): a register row
+    unowned past ROUTING_AGE_DAYS, a gap row past its `due` -- never on the
+    pull-request lane, where a date passes without a diff. `live` (the live
+    roster groups, `live_groups`) also refuses a bare-ID owner no live group
+    holds, and refuses itself when empty, so liveness never passes vacuously.
+    """
+    out: list[str] = []
+    if live is not None and not live:
+        out.append("the live roster group list is empty: no group owner "
+                   "can be checked")
+    for key, entry in sorted(triage.items()):
+        if not isinstance(entry, dict):
+            continue
+        module = key.split(":", 1)[0]
+        owner, due = entry.get("owner"), entry.get("due")
+        if entry.get("verdict") != "gap":
+            held = [k for k in ("owner", "due", "since") if k in entry]
+            if held:
+                out.append(f"{key}: {', '.join(held)} on a "
+                           f"{entry.get('verdict')} verdict -- only an "
+                           "accepted gap is owned and dated")
+            continue
+        if (why := owner_problem(owner, module)) is not None:
+            out.append(f"{key}: gap verdict: {why}")
+        day = _iso_day(due)
+        if day is None:
+            out.append(f"{key}: gap verdict with due {due!r}, not a "
+                       "YYYY-MM-DD date -- an accepted gap is time-boxed")
+        elif today is not None and day < today:
+            out.append(f"{key}: gap past due {due} (owner {owner}) -- pin "
+                       "the site or re-route it")
+        if live and isinstance(owner, str) and OWNER_GROUP.match(owner) \
+                and owner not in live:
+            out.append(f"{key}: owner {owner} is no live roster group -- "
+                       "re-route its residual")
+    for key, entry in sorted(register.items()):
+        module = key.split(":", 1)[0]
+        owner, since = entry.get("owner"), entry.get("since")
+        if owner is not None and (why := owner_problem(owner, module)):
+            out.append(f"{key}: {why}")
+        day = _iso_day(since)
+        if since is not None and day is None:
+            out.append(f"{key}: since {since!r} is not a YYYY-MM-DD date")
+        if today is not None and owner is None:
+            if day is None:
+                out.append(f"{key}: unrouted, and with no since its age is "
+                           "unknowable")
+            elif day > today:
+                out.append(f"{key}: unrouted, since {since} is after "
+                           f"{today}: its age is unknowable")
+            elif (today - day).days > ROUTING_AGE_DAYS:
+                out.append(f"{key}: unrouted since {since}, past "
+                           f"{ROUTING_AGE_DAYS} days")
+        if live and isinstance(owner, str) and OWNER_GROUP.match(owner) \
+                and owner not in live:
+            out.append(f"{key}: owner {owner} is no live roster group -- "
+                       "re-route it")
+    return out
+
+
+def suggest_owner(anchor: str, live: dict | None) -> str:
+    """A proposal for `--routing`, never a write: the first live group whose
+    files or brief name the site, else the D3 seat covering its module."""
+    module = anchor.split(":", 1)[0]
+    for group, names in sorted((live or {}).items()):
+        if module in names or anchor in names:
+            return group
+    for seat in ("s1", "s2", "s3"):
+        if debt_seat_covers(seat, module):
+            return f"debt:D3-{seat}"
+    return "?"
+
+
+def live_groups(repo: Path | None = None, remote: str = "origin") -> dict:
+    """{group: [its files and the anchors its brief names]} for every
+    `carry_receivable` group of the newest round roster on `remote`.
+
+    The round is the highest N of `ROSTER_REF_GLOB` on the remote; that ref
+    is fetched and its newest `wave-r<N>-groups.json` read (`roster_lib`).
+    A remote with no such ref, a failed fetch or an unreadable roster raise
+    ValueError naming the cause; an empty result is returned for the caller
+    -- `nightly_routing`, `routing_problems` -- to refuse.
+    """
+    repo = repo or ROOT
+    sys.path.insert(0, str(ROOT / "tools/audit/seat"))
+    import roster_lib
+
+    def git(*args: str) -> subprocess.CompletedProcess:
+        return subprocess.run(["git", *args], cwd=repo, capture_output=True,
+                              text=True)
+    ls = git("ls-remote", remote, ROSTER_REF_GLOB)
+    rounds = sorted((int(m.group(1)), m.group(0)) for m in re.finditer(
+        r"refs/heads/handoff/audit-r(\d+)-roster", ls.stdout))
+    if ls.returncode or not rounds:
+        raise ValueError(f"no {ROSTER_REF_GLOB} on {remote}: "
+                         f"{(ls.stderr or ls.stdout).strip()[:200]}")
+    ref = rounds[-1][1]
+    tracking = f"refs/remotes/{remote}/{ref[len('refs/heads/'):]}"
+    got = git("fetch", "-q", remote, f"+{ref}:{tracking}")
+    if got.returncode:
+        raise ValueError(f"fetching {ref} from {remote} failed: "
+                         f"{got.stderr.strip()[:200]}")
+    try:
+        roster = roster_lib.show_roster(str(repo), tracking)
+    except (roster_lib.RosterNotFound, ValueError) as exc:
+        raise ValueError(f"no roster readable at {ref}: {exc}") from None
+    out: dict[str, list[str]] = {}
+    for g in roster.get("groups", []):
+        if isinstance(g, dict) and g.get("group") and \
+                roster_lib.carry_receivable(g):
+            brief = str(g.get("brief", ""))
+            names = [f for f in g.get("files") or [] if isinstance(f, str)]
+            out[g["group"]] = names + [a for a in re.findall(
+                rf"{re.escape(PKG)}[^\s`'\"]+ [A-Z_]+ [0-9a-f]{{8}}", brief)]
+    return out
+
+
+def nightly_routing(today: str, repo: Path | None = None,
+                    remote: str = "origin", triage: dict | None = None,
+                    register: dict | None = None) -> int:
+    """The Nightly's routing grade: `live_groups` from `remote`, then
+    `routing_report` on `today` over this checkout's ledger and record
+    (`triage`, `register` override them). 1 with the cause printed when the
+    live list cannot be read or is empty, so liveness is never graded
+    against nothing."""
+    try:
+        live = live_groups(repo, remote)
+    except ValueError as exc:
+        print(f"LIVE GROUPS UNREADABLE: {exc}")
+        return 1
+    if not live:
+        print("LIVE GROUPS EMPTY: the newest round roster has no "
+              "carry_receivable group")
+        return 1
+    day = _iso_day(today)
+    if day is None:
+        print(f"ROUTING DATE {today!r} is not a YYYY-MM-DD date")
+        return 1
+    print(f"LIVE GROUPS: {len(live)}")
+    return routing_report(
+        load_budgets().get("survivor_triage", {}) if triage is None else triage,
+        load_survivors() if register is None else register, day, live)
+
+
+def head_day() -> date:
+    """HEAD's committer date in UTC: a board read of one head always grades
+    the same day."""
+    stamp = (_git_or_none("log", "-1", "--format=%ct", "HEAD") or "").strip()
+    return datetime.fromtimestamp(int(stamp), timezone.utc).date()
+
+
+def routing_report(triage: dict, register: dict, today: date,
+                   live: dict | None) -> int:
+    """`--routing`: the summary line, one line per unrouted or expired row,
+    every refusal; 1 on any refusal."""
+    gaps = {k: e for k, e in triage.items()
+            if isinstance(e, dict) and e.get("verdict") == "gap"}
+    unrouted = {k: e for k, e in register.items() if e.get("owner") is None}
+    overdue = [k for k, e in unrouted.items()
+               if (d := _iso_day(e.get("since"))) is None
+               or not 0 <= (today - d).days <= ROUTING_AGE_DAYS]
+    expired = {k: e for k, e in gaps.items()
+               if (d := _iso_day(e.get("due"))) is not None and d < today}
+    print(f"MUTATION ROUTING @{today}: {len(register)} open, "
+          f"{len(register) - len(unrouted)} routed, {len(unrouted)} unrouted "
+          f"({len(overdue)} past {ROUTING_AGE_DAYS} d), {len(gaps)} gap, "
+          f"{sum(1 for e in gaps.values() if e.get('owner') is None)} gap "
+          f"unowned, {len(expired)} gap past due")
+    for k, e in sorted(unrouted.items()):
+        print(f"  UNROUTED {k} since {e.get('since')} -> "
+              f"{suggest_owner(k, live)}")
+    for k, e in sorted(expired.items()):
+        print(f"  EXPIRED {k} due {e['due']} owner {e.get('owner')}")
+    problems = routing_problems(triage, register, today, live)
+    for p in problems:
+        print(f"    - {p}")
+    return 1 if problems else 0
+
+
 def drain_pool(unpinned: list[dict], closures: dict, allow: list[str],
                seed: int, cap: int,
                shard: tuple[int, int] | None = None,
@@ -2509,14 +2779,37 @@ def null_edit(tree: Path, null: dict):
     measuring nothing.
     """
     path = tree / null["file"]
-    original = path.read_text()
-    lines = original.splitlines(True)
+    lines = path.read_text().splitlines(True)
     lines[null["line"] - 1] = null["new"] + "\n"
-    path.write_text("".join(lines))
+    with source_swapped(path, "".join(lines)):
+        yield path
+
+
+@contextlib.contextmanager
+def source_swapped(path: Path, text: str):
+    """`path` holding `text`, its original restored on exit, and its cached
+    bytecode dropped at both writes.
+
+    A `.pyc` is validated on its source's size and whole-second mtime. So a
+    same-width mutant written in the second its tree last ran executes the
+    cached original, and the restored original, run by a lazy baseline right
+    after, executes the mutant. CI's shard 1 read `features_inputs.py`'s
+    baseline red that way (R11-MUTATION-TABLE-BASELINE). Dropping the file's
+    own `.pyc` also covers a driver's `python3 -I` child, which ignores
+    PYTHONDONTWRITEBYTECODE, and keeps every other module's cache warm.
+    """
+    original = path.read_text()
+    _write_dropping_bytecode(path, text)
     try:
         yield path
     finally:
-        path.write_text(original)
+        _write_dropping_bytecode(path, original)
+
+
+def _write_dropping_bytecode(path: Path, text: str) -> None:
+    path.write_text(text)
+    for pyc in (path.parent / "__pycache__").glob(path.stem + ".*.pyc"):
+        pyc.unlink(missing_ok=True)
 
 
 def clone_tree(dest: Path) -> Path:
@@ -4060,6 +4353,19 @@ def main(argv: list[str] | None = None) -> int:
                          "main's ledger and carry the branch's own rows onto "
                          "it (BASE = the old merge base, HEAD = the branch "
                          "before the merge); refuses a row both changed")
+    ap.add_argument("--routing", action="store_true",
+                    help="the survivor-routing board read: open, routed and "
+                         "gap counts, one UNROUTED or EXPIRED line per row "
+                         "with a proposed owner, and every refusal "
+                         "(routing_problems) graded on --today; exit 1 on "
+                         "any, and exit")
+    ap.add_argument("--today", metavar="YYYY-MM-DD",
+                    help="with --routing: the reference date (default: "
+                         "HEAD's committer date, UTC)")
+    ap.add_argument("--live-groups", metavar="FILE",
+                    help="with --routing: a JSON {group: [names]} of the live "
+                         "roster groups (`live_groups`); a bare-ID owner no "
+                         "live group holds is refused")
     ap.add_argument("--selftest-pin-drive", action="store_true",
                     help="run the pin-equality oracle and the split's "
                          "timing pair on a synthetic fixture "
@@ -4118,6 +4424,15 @@ def main(argv: list[str] | None = None) -> int:
     sys.stdout.reconfigure(line_buffering=True)
 
     budgets = load_budgets()
+    if args.routing:
+        today = _iso_day(args.today) if args.today else head_day()
+        if today is None:
+            print(f"--today {args.today!r} is not a YYYY-MM-DD date")
+            return 2
+        live = (json.loads(Path(args.live_groups).read_text())
+                if args.live_groups else None)
+        return routing_report(budgets.get("survivor_triage", {}),
+                              load_survivors(), today, live)
     if args.list:
         rows = listed_sites(args.list, budgets)
         for site, loose in rows:
@@ -4148,12 +4463,15 @@ def main(argv: list[str] | None = None) -> int:
     cap = float(budgets["max_survivor_fraction"][args.scope])
     # The survivor triage (#1217): recorded equivalence marks are audit
     # measurements pinned to the line text they were made on. A malformed one
-    # moves the fraction, so the run refuses before any baseline cost.
+    # moves the fraction, so the run refuses before any baseline cost. So does
+    # an accepted gap with no owner or no due date, and a routing key where no
+    # row may hold one (`routing_problems`, offline half: no date graded here).
     triage = budgets.get("survivor_triage", {})
-    problems = triage_problems(triage)
+    problems = triage_problems(triage) + routing_problems(triage,
+                                                          load_survivors())
     if problems:
-        print("MUTATION TABLE REFUSED -- survivor_triage in "
-              f"{BUDGETS.name} is malformed:")
+        print("MUTATION TABLE REFUSED -- survivor_triage or "
+              f"{SURVIVORS_REL} is malformed or unrouted:")
         for p in problems:
             print(f"    - {p}")
         return 1
@@ -4573,22 +4891,19 @@ def main(argv: list[str] | None = None) -> int:
                 reach_skipped.append((triage_key(mut), s))
                 outcomes[(id(mut), s)] = False
                 return False
-            path = trees[w] / mut["file"]
-            original = path.read_text()
             rows = {p: p.read_text() for p in
                     (trees[w] / rows_at / r for r in hidden[id(mut)])
                     if p.is_file()}
-            path.write_text(mutated[id(mut)])
-            for p in rows:
-                p.unlink()
-            try:
-                extra_args, extra_env = drive_spec(s, ref)
-                limit = driver_timeout(args.timeout, own_s.get(s, 0.0))
-                run = run_script(s, trees[w], limit, extra_args, extra_env)
-            finally:
-                path.write_text(original)
-                for p, text in rows.items():
-                    p.write_text(text)
+            with source_swapped(trees[w] / mut["file"], mutated[id(mut)]):
+                for p in rows:
+                    p.unlink()
+                try:
+                    extra_args, extra_env = drive_spec(s, ref)
+                    limit = driver_timeout(args.timeout, own_s.get(s, 0.0))
+                    run = run_script(s, trees[w], limit, extra_args, extra_env)
+                finally:
+                    for p, text in rows.items():
+                        p.write_text(text)
             if not run.timed_out:
                 # The budget's cost estimate: the dearest run seen.
                 seconds[s] = max(seconds.get(s, 0.0), run.seconds)
diff --git a/tests/plants.py b/tests/plants.py
index 3e7a3c50d9..6448e007ae 100644
--- a/tests/plants.py
+++ b/tests/plants.py
@@ -912,3 +912,81 @@ def _nh_cycle(indoor=None, rooms=None, *, stale=False, two_zone=False, plan=None
 
 _NH_ROOMS_COLD = {"climate.a": 17.0, "climate.b": 17.5}
 _NH_ROOMS_WARM = {"climate.a": 22.5, "climate.b": 23.0}
+
+# --- heat price per plan step (#4167): the solve and COP-spy fixtures the plan seam's heat-price
+# and D12 COP-input spans share
+from heatpump_optimizer import optimizer as _dsp_om  # noqa: E402
+from heatpump_optimizer.optimizer import HeatPumpOptimizer as _DspOpt, OptimizationConfig as _DspCfg  # noqa: E402
+from profiles import solve_inputs  # noqa: E402
+
+from dataclasses import replace as _hp_replace  # noqa: E402
+
+from profiles import prices as _hp_prices, weather as _hp_weather  # noqa: E402
+
+# Reached through the optimizer, whose published plan this block pins.
+_hp = _dsp_om.heat_price
+_HpDhwPlanner, _HpState, _HpTM, _HpTP = _dsp_om.DhwPlanner, _dsp_om.ThermalState, _dsp_om.ThermalModel, _dsp_om.ThermalParameters
+_hp_mode = _sa_pa.pump_mode
+from heatpump_optimizer.defrost import DefrostDerate as _HpDerate  # noqa: E402
+
+_HP_T0 = datetime(2025, 1, 13)
+_HP_MAP = "-7 2 7\n35 2.0 3.0 4.0\n55 1.5 2.2 3.0\n"
+_HP_STEPS = (0, 7, 40, 95)
+
+
+def _hp_solve(params=None, profile="winter_typical", price_known=None, humidity=None, pv_surplus=None, **fields):
+    """One 24 h solve of a default house with ``fields`` on its parameters."""
+    base = params if params is not None else _HpTP()
+    model = _HpTM(_hp_replace(base, **fields))
+    opt = _DspOpt(model, _DspCfg(horizon_hours=24, time_step_minutes=15))
+    out, wind, rain, sun = _hp_weather("winter_cold", _HP_T0)
+    state = _HpState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(out[0]),
+                     dhw_temperature=48.0, buffer_tank_temperature=40.0)
+    res = opt.optimize(inputs=solve_inputs(
+        initial_state=state, prices=_hp_prices(profile, _HP_T0), outdoor_temps=out, wind_speeds=wind,
+        precipitation=rain, solar_radiation=sun, start_time=_HP_T0, price_known=price_known,
+        humidity=humidity, pv_surplus=pv_surplus))
+    return model, res, (out, wind, rain, sun)
+
+
+def _hp_sim_cops(model, res, weather, i, humidity=None):
+    """The COPs ``simulate_step`` prices step ``i``'s heat at, from the plan's own start-of-step state.
+
+    Those are the calls whose flow is that state's tank behind a valve, or no flow without one.
+    Other calls, such as a capacity bound's, price no step heat."""
+    out, wind, rain, sun = weather
+    buf = res.buffer_temp_trajectory[i] if res.buffer_temp_trajectory else 40.0
+    state = _HpState(room_temperature=res.room_temp_trajectory[i], slab_temperature=res.slab_temp_trajectory[i],
+                     outdoor_temperature=float(out[i]), buffer_tank_temperature=buf)
+    seen = []
+    law = model.compute_cop
+
+    flow = buf if res.buffer_temp_trajectory else None
+
+    def spy(*a, **k):
+        cop = law(*a, **k)
+        if (k.get("flow_temp") is None) == (flow is None):
+            seen.append((k.get("flow_temp"), cop))
+        return cop
+
+    model.compute_cop = spy
+    try:
+        model.simulate_step(state, res.power_schedule[i], float(out[i]), float(wind[i]), float(rain[i]),
+                            float(sun[i]), humidity=None if humidity is None else float(humidity[i]))
+    finally:
+        del model.compute_cop
+    return flow, seen
+
+
+def _hp_coord():
+    return Coord(FakeHass({}), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))
+
+
+def _hp_learned_derate():
+    """A defrost derate learned in the humid frosting band the winter_cold profile spans (-17 to -3 degC,
+    90 % humidity), past its trust ramp; the dry bucket keeps no evidence, so no humidity reads no derate."""
+    derate = _HpDerate()
+    for t in (-17.0, -12.0, -8.0, -3.0):
+        for _ in range(30):
+            derate.observe(t, 90.0, 0.75)
+    return derate
diff --git a/tests/pwlane/package-lock.json b/tests/pwlane/package-lock.json
index 5df00477bf..19f69a7bc9 100644
--- a/tests/pwlane/package-lock.json
+++ b/tests/pwlane/package-lock.json
@@ -6,16 +6,16 @@
     "": {
       "name": "hpo-browser-lane",
       "dependencies": {
-        "playwright": "1.65.1"
+        "playwright": "1.65.2"
       }
     },
     "node_modules/playwright": {
-      "version": "1.65.1",
-      "resolved": "https://registry.npmjs.org/playwright/-/playwright-1.65.1.tgz",
-      "integrity": "sha512-vJ1FuoOrNwOKHUIVEvSt3jT1L+wjjDpwhwIstKtfvTh8XIG4FG4bIFuvNdMxi81LGfAhUgUZleVFaOLY4RIUUw==",
+      "version": "1.65.2",
+      "resolved": "https://registry.npmjs.org/playwright/-/playwright-1.65.2.tgz",
+      "integrity": "sha512-Bfg9lfUnqknFzjWrvz2GMckl656TWYwDHiR+T8MQK1V+Sp1D+ODuxpcsnMQ31BYH+LBiKs6kXRMInesqO8F41w==",
       "license": "Apache-2.0",
       "dependencies": {
-        "playwright-core": "1.65.1"
+        "playwright-core": "1.65.2"
       },
       "bin": {
         "playwright": "cli.js"
@@ -25,9 +25,9 @@
       }
     },
     "node_modules/playwright-core": {
-      "version": "1.65.1",
-      "resolved": "https://registry.npmjs.org/playwright-core/-/playwright-core-1.65.1.tgz",
-      "integrity": "sha512-hqPpz7blSMPxWVdoeE1yiBSzXsKiVOd2k+kjCvmUywD2GPO2Dd9HfcWnq9NN0GHbNZDFgZ9JfBFr+X5/BLo0qw==",
+      "version": "1.65.2",
+      "resolved": "https://registry.npmjs.org/playwright-core/-/playwright-core-1.65.2.tgz",
+      "integrity": "sha512-aHu9F46Mx5ha9iiB+VLZMUUtex3PBw4am9MHptc0IXaJhz++6YXsH96eEyThwCwMkIUiB8TdZcwXqnb3xKDzmA==",
       "license": "Apache-2.0",
       "bin": {
         "playwright-core": "cli.js"
diff --git a/tests/pwlane/package.json b/tests/pwlane/package.json
index 02eb3981b6..c568bd04fe 100644
--- a/tests/pwlane/package.json
+++ b/tests/pwlane/package.json
@@ -3,6 +3,6 @@
   "private": true,
   "description": "The browser CI job's playwright, installed by `npm ci` from package-lock.json so every tarball is integrity-checked (#1548). Not a test; tests/card_browser.mjs is.",
   "dependencies": {
-    "playwright": "1.65.1"
+    "playwright": "1.65.2"
   }
 }
diff --git a/tests/replay.py b/tests/replay.py
index 9d6e773384..fa2ad64b04 100644
--- a/tests/replay.py
+++ b/tests/replay.py
@@ -2973,12 +2973,20 @@ SYSID_KERNELS = ("identify", "identify_slab", "_size_step_power", "_unadoptable"
 #: ``away`` holds the set_away override with a return ahead and the house
 #: below its recovery target (D14-s1-01: the recovery estimate); ``learner``
 #: opens the space-heating learners' gates, which the DHW-only fixture keeps
-#: shut, so the interval replay runs.
-KERNEL_ARMS = {"base": 3.0, "fallback": 3.0, "sysid": 6.0, "away": 3.0, "learner": 3.0}
-
-
-def kernel_routes(arm: str, hours: float) -> dict:
-    """Kernel calls per route over ``hours`` of the synthetic day, in this process."""
+#: shut, so the interval replay runs; ``whatif`` replays the owner's day,
+#: whose steady plan prices the fuse advisor's what-if reference days
+#: (``whatif.reference_days``), a seam the DHW-only day never reaches
+#: (D14-s3-03); its first cycle prices them, so half an hour (one cycle at the
+#: 30-minute step) reaches the seam. Each arm: (fixture, hours replayed).
+_SYNTHETIC = "synthetic-dhw-only.json"
+KERNEL_ARMS = {"base": (_SYNTHETIC, 3.0), "fallback": (_SYNTHETIC, 3.0),
+               "sysid": (_SYNTHETIC, 6.0), "away": (_SYNTHETIC, 3.0),
+               "learner": (_SYNTHETIC, 3.0),
+               "whatif": ("owner-2026-10-30-away.json", 0.5)}
+
+
+def kernel_routes(arm: str, fixture: str, hours: float) -> dict:
+    """Kernel calls per route over ``hours`` of ``fixture``'s day, in this process."""
     import threading
     from collections import Counter
 
@@ -3126,7 +3134,7 @@ def kernel_routes(arm: str, hours: float) -> dict:
         # power on a DHW-only day) are their business, not this arm's.
         cm.HeatPumpOptimizerCoordinator._learning_frozen = lambda self, *a, **k: None
         cm.HeatPumpOptimizerCoordinator._interval_space_power = lambda self: 3.0
-    src = json.loads((FIXTURES / "synthetic-dhw-only.json").read_text())
+    src = json.loads((FIXTURES / fixture).read_text())
     start = datetime.fromisoformat(src["window"]["start"])
     src["window"]["end"] = (start + timedelta(hours=hours)).isoformat()
     with tempfile.TemporaryDirectory() as tmp:
@@ -3138,13 +3146,16 @@ def kernel_routes(arm: str, hours: float) -> dict:
             "sites": dict(sites.most_common(8)), "worker_sites": dict(worker_sites)}
 
 
-def kernel_checks() -> list[tuple[str, bool, str]]:
-    """Each arm in its own interpreter (patches never leak), run side by side."""
-    tz = json.loads((FIXTURES / "synthetic-dhw-only.json").read_text()).get("time_zone") or "UTC"
+def kernel_checks(arms: tuple[str, ...] = tuple(KERNEL_ARMS)) -> list[tuple[str, bool, str]]:
+    """Each arm in its own interpreter (patches never leak), run side by side;
+    ``arms`` narrows the run to those arms' checks (``--kernel-checks``)."""
+    def tz(fixture):
+        return json.loads((FIXTURES / fixture).read_text()).get("time_zone") or "UTC"
+
     procs = {arm: subprocess.Popen(
         [sys.executable, str(Path(__file__).resolve()), "--kernels", arm],
         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
-        env=child_env(tz), cwd=ROOT) for arm in KERNEL_ARMS}
+        env=child_env(tz(KERNEL_ARMS[arm][0])), cwd=ROOT) for arm in arms}
     runs: dict[str, dict | None] = {}
     for arm, proc in procs.items():
         out, err = proc.communicate()
@@ -3152,11 +3163,12 @@ def kernel_checks() -> list[tuple[str, bool, str]]:
         runs[arm] = None if line is None else json.loads(line[len(MARK):])
         if line is None:
             print(f"  P10 arm {arm}: rc={proc.returncode}: {err.strip()[-600:]}")
-    return kernel_verdicts(runs)
+    verdicts = kernel_verdicts(runs)
+    return [verdicts[arm] for arm in arms]
 
 
-def kernel_verdicts(runs: dict[str, dict | None]) -> list[tuple[str, bool, str]]:
-    """The P10 barrier over the arms' counts (``None``: the arm did not run)."""
+def kernel_verdicts(runs: dict[str, dict | None]) -> dict[str, tuple[str, bool, str]]:
+    """The P10 barrier over the arms' counts (``None``: the arm did not run), by arm."""
     def got(arm, key):
         return ((runs.get(arm) or {}).get("counts") or {}).get(key, 0)
 
@@ -3171,34 +3183,45 @@ def kernel_verdicts(runs: dict[str, dict | None]) -> list[tuple[str, bool, str]]
         return seam in (run.get("worker_sites") or {}) or any(
             k.split(" ")[1] == seam for k in run.get("sites") or {})
 
-    return [
-        ("P10: on a replayed day no model kernel runs on the event loop or an "
-         "executor thread; every one runs in the process worker",
-         runs.get("base") is not None and got("base", "worker") > 0
-         and got("base", "loop") == 0 and got("base", "executor") == 0,
-         detail("base")),
-        ("P10: with the process route unusable the kernels land on the executor "
-         "(the #511 trade, counted), never on the loop",
-         runs.get("fallback") is not None and got("fallback", "executor") > 0
-         and got("fallback", "loop") == 0,
-         detail("fallback")),
-        ("P10: an armed system identification sizes, gates and fits its night "
-         "in the process worker, never on the loop",
-         runs.get("sysid") is not None and got("sysid", "phase:done") == 1
-         and got("sysid", "loop") == 0 and got("sysid", "executor") == 0
-         and got("sysid", "worker:identify") + got("sysid", "worker:identify_slab") > 0,
-         detail("sysid")),
-        ("P10: an away override's recovery estimate simulates the ramp in the "
-         "process worker, never on the loop (D14-s1-01)",
-         reached("away", "away.py:estimate_recovery_hours")
-         and got("away", "loop") == 0 and got("away", "executor") == 0,
-         detail("away")),
-        ("P10: the space-heating learners replay the elapsed interval in the "
-         "process worker, never on the loop",
-         reached("learner", "coordinator.py:_replay_interval")
-         and got("learner", "loop") == 0 and got("learner", "executor") == 0,
-         detail("learner")),
-    ]
+    return {
+        "base": (
+            "P10: on a replayed day no model kernel runs on the event loop or an "
+            "executor thread; every one runs in the process worker",
+            runs.get("base") is not None and got("base", "worker") > 0
+            and got("base", "loop") == 0 and got("base", "executor") == 0,
+            detail("base")),
+        "fallback": (
+            "P10: with the process route unusable the kernels land on the executor "
+            "(the #511 trade, counted), never on the loop",
+            runs.get("fallback") is not None and got("fallback", "executor") > 0
+            and got("fallback", "loop") == 0,
+            detail("fallback")),
+        "sysid": (
+            "P10: an armed system identification sizes, gates and fits its night "
+            "in the process worker, never on the loop",
+            runs.get("sysid") is not None and got("sysid", "phase:done") == 1
+            and got("sysid", "loop") == 0 and got("sysid", "executor") == 0
+            and got("sysid", "worker:identify") + got("sysid", "worker:identify_slab") > 0,
+            detail("sysid")),
+        "away": (
+            "P10: an away override's recovery estimate simulates the ramp in the "
+            "process worker, never on the loop (D14-s1-01)",
+            reached("away", "away.py:estimate_recovery_hours")
+            and got("away", "loop") == 0 and got("away", "executor") == 0,
+            detail("away")),
+        "learner": (
+            "P10: the space-heating learners replay the elapsed interval in the "
+            "process worker, never on the loop",
+            reached("learner", "coordinator.py:_replay_interval")
+            and got("learner", "loop") == 0 and got("learner", "executor") == 0,
+            detail("learner")),
+        "whatif": (
+            "P10: the fuse advisor's what-if prices its reference days in the "
+            "process worker, never on the loop (D14-s3-03)",
+            reached("whatif", "whatif.py:reference_days")
+            and got("whatif", "loop") == 0 and got("whatif", "executor") == 0,
+            detail("whatif")),
+    }
 
 
 def grade_ran(R, ran: list[tuple[Path, dict, dict[str, dict]]]) -> None:
@@ -3243,10 +3266,18 @@ def main(argv: list[str] | None = None) -> int:
     ap.add_argument("--one", type=Path, help=argparse.SUPPRESS)
     ap.add_argument("--inject-cost", choices=("cpu", "memory", "loop"), help=argparse.SUPPRESS)
     ap.add_argument("--kernels", choices=tuple(KERNEL_ARMS), help=argparse.SUPPRESS)
+    ap.add_argument("--kernel-checks", nargs="+", choices=tuple(KERNEL_ARMS), metavar="ARM",
+                    help="run only these P10 arms' checks; rc 1 when one fails")
     args = ap.parse_args(argv)
 
+    if args.kernel_checks:
+        verdicts = kernel_checks(tuple(args.kernel_checks))
+        for name, ok, detail in verdicts:
+            print(f"{'ok  ' if ok else 'FAIL'} {name}  [{detail}]")
+        return 0 if all(ok for _, ok, _ in verdicts) else 1
+
     if args.kernels:
-        print(MARK + json.dumps(kernel_routes(args.kernels, KERNEL_ARMS[args.kernels])))
+        print(MARK + json.dumps(kernel_routes(args.kernels, *KERNEL_ARMS[args.kernels])))
         return 0
 
     if args.one:
diff --git a/tests/run.sh b/tests/run.sh
index de1c5ba94b..ef78187067 100755
--- a/tests/run.sh
+++ b/tests/run.sh
@@ -614,6 +614,10 @@ lane_units() {
   # dev/audit/harnesses/features_freeze.py names for a span over the arbiter
   # and the supply gate.
   run "$PYTHON" tests/features_actuation.py
+  # The cycle seam script (R11-OWNER-FEATURES-SPLIT), the seam
+  # dev/audit/harnesses/features_freeze.py names for a span naming no
+  # production module but const, coordinator and the package.
+  run "$PYTHON" tests/features_cycle.py
   run "$PYTHON" tests/entities.py
   # The block-switch mutants, without features.py's solves (R9-SW-5). A
   # selectable script left out of every lane fails the gate twice: unwired
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 7c770f3505..4b5a36deb5 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16973,
+ "class_excess_loc": 16983,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7587,
+ "max_class_loc": 7582,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21521,
+ "module_excess_loc": 21562,
  "name_kept_members": 38,
  "recorded_at": "44bcd608243a2333aecde2f6be61460c67f2bc58",
- "seam_cut_total": 414,
+ "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }
diff --git a/tools/audit/check_scopes.py b/tools/audit/check_scopes.py
index 20028b4ea0..22cb242128 100644
--- a/tools/audit/check_scopes.py
+++ b/tools/audit/check_scopes.py
@@ -116,6 +116,19 @@ def ledger_units(dim, d, files_of, units):
             for seat, blocks in d["seats"].items()}
 
 
+def hermetic_caps(scopes, tree, units):
+    """A copy of scopes whose every ledger cap is its dimension's largest seat at this tree plus one.
+
+    A cap bounds a sum over all the files a seat holds, so two pull requests each under it merge
+    over it, a red no diff owns (dev/audit/rca/instrument-selftest-main-red.md); --self-test pins
+    the checker on this copy, and the committed cap is the default run's, at the round's baseline."""
+    out = copy.deepcopy(scopes)
+    for dim, d in out.items():
+        if not dim.startswith("_") and "ledger" in d:
+            d["ledger"]["max_units"] = max(ledger_units(dim, d, resolver(d, tree)[1], units).values(), default=0) + 1
+    return out
+
+
 def classify_errors(d, tree, uni, dim=None):
     """The measured line: classified paths in neither or both, static entries naming nothing or unreasoned.
     A ledger dimension must draw one, and D5's must classify every suffix text_ledger reads comments from."""
@@ -1105,6 +1118,9 @@ def main():
     seats = sum(len(d["seats"]) for k, d in scopes.items() if not k.startswith("_"))
     print(f"ref={subprocess.check_output(['git','-C',a.repo,'rev-parse',a.ref],text=True).strip()} seats={seats}")
     if a.self_test:
+        # Every arm below reads the hermetic caps, so the tree's headroom under a committed cap,
+        # which any merge spends, cannot redden a self-test; the cap's own arms read its boundary.
+        committed, scopes = scopes, hermetic_caps(scopes, tree, units)
         # Two perturbations, each checked alone so neither masks the other: a
         # block owned twice (D1's first seat's block copied into its second) and
         # cells owned by nobody (D2's last seat emptied). Seat keys are read off
@@ -1216,7 +1232,20 @@ def main():
         r_dead, _ = _q(deadst)
         bare_st = copy.deepcopy(scopes); bare_st["D6"]["static"]["dev/archive/**"] = " "
         r_bare, _ = _q(bare_st)
+        def at_cap(dim, delta):
+            b = copy.deepcopy(scopes)
+            per = ledger_units(dim, b[dim], resolver(b[dim], tree)[1], units)
+            top = max(per, key=per.get)
+            b[dim]["ledger"]["max_units"] = per[top] + delta
+            return _q(b), top
+        (r_eq, _), _top = at_cap("D5", 0)
+        (r_lo, o_lo), top5 = at_cap("D5", -1)
+        uncapped = lambda sc: {k: ({**v, "ledger": {**v["ledger"], "max_units": None}} if isinstance(v, dict) and "ledger" in v else v)
+                               for k, v in sc.items()}
         cov.update({
+            "the hermetic caps differ from the committed scopes in max_units alone": uncapped(scopes) == uncapped(committed),
+            "a D5 seat exactly at its cap passes": r_eq,
+            "a D5 cap one under its largest seat refuses that seat by name": not r_lo and f": {top5} holds" in o_lo,
             "null control: the live D5 and D6 pass the cap and the line": live_l,
             "a seat over ledger.max_units is refused by name": not r_cap and "over ledger.max_units 1: s1 holds" in o_cap,
             "a classified path in neither universe nor static is refused": not r_un and "classified in neither universe nor static: dev/archive/README.md" in o_un,
@@ -1224,7 +1253,8 @@ def main():
             "a static entry naming nothing is refused": not r_dead,
             "a static entry with no reason is refused": not r_bare,
         })
-        print(f"   ledger arms: live {live_l}, cap refused {not r_cap}, line refused {not r_un}/{not r_both}/{not r_dead}/{not r_bare}")
+        print(f"   ledger arms: live {live_l}, cap refused {not r_cap}, line refused {not r_un}/{not r_both}/{not r_dead}/{not r_bare}; "
+              f"D5 at its cap {r_eq}, one under refuses {top5} {not r_lo}")
         # D5's comment line (fix review 3571, class-open): the verdict's plant, a committed
         # .claude/workflows/zz-planted.js holding one comment, is now a unit of a D5 seat; the same
         # plant in .claude/ (another dimension covers it, D5 does not) is refused by name; and the D6 null control,
diff --git a/tools/audit/enumerate.py b/tools/audit/enumerate.py
index d317870f81..308a9e4526 100644
--- a/tools/audit/enumerate.py
+++ b/tools/audit/enumerate.py
@@ -16,7 +16,8 @@ Usage: python3 -I tools/audit/enumerate.py <universe> [--repo DIR] [options]
                          with its grid (population axes, tests/golden.py SCENARIOS, or levels the register states)
   d3-sites [--state S] [--by-file] [--ast]   the mutation universe, `<file>:<line> <kind> <state>`, joined
                          to the ledger through tests/mutation_table.py's own `inventory` and
-                         `disposition_matches`; --ast is the ledger-free fallback (if/ifexp/minmax/except)
+                         `disposition_matches`; state `debt:D3-s<k>` is an accepted gap or recorded survivor
+                         routed to that D3 seat (`--state debt` all seats); --ast is the ledger-free fallback
   d8-cells               strings.json entity name / state / attribute, once per translation file
   d9-collections         coordinator.py `self.<attr>` bound to a container, once per class and attribute
   d9-attributes          classes defining or assigning extra_state_attributes
@@ -283,17 +284,22 @@ def d3(repo, state=None, by_file=False, ast_only=False, **_):
         with contextlib.redirect_stdout(sys.stderr):
             import mutation_table as m
             b, inv = m.load_budgets(), m.inventory()
-        kb, tr = b.get("killed_by", {}), b.get("survivor_triage", {})
+        kb, tr, sv = b.get("killed_by", {}), b.get("survivor_triage", {}), m.load_survivors()
         for s in inv:
             a = s["anchor"]
             st = "killed" if m.disposition_matches(kb.get(a), s) else "triaged" if m.disposition_matches(tr.get(a), s) else "unrecorded"
-            if state in (None, st):
+            # test debt routed to a D3 seat: an accepted gap, or a recorded survivor on its own line, owned debt:D3-s<k>
+            owner = (tr.get(a) or {}).get("owner") if st == "triaged" and tr[a].get("verdict") == "gap" else \
+                (sv.get(a) or {}).get("owner") if st == "unrecorded" and (sv.get(a) or {}).get("old") == s["old"] else None
+            if isinstance(owner, str) and owner.startswith("debt:D3-"):
+                st = owner
+            if state in (None, st) or (state == "debt" and st.startswith("debt:")):
                 rows.append((s["file"], f"{s['file']}:{s['line']} {s['kind']}", st))
     if by_file:
         c = collections.Counter(f for f, _l, _s in rows)
         if ast_only:
             return [f"{f} {c[f]}" for f in c]
-        return [f"{f} {c[f]} " + " ".join(str(sum(1 for r in rows if r[0] == f and r[2] == s)) for s in ("killed", "triaged", "unrecorded")) for f in c]
+        return [f"{f} {c[f]} " + " ".join(str(sum(1 for r in rows if r[0] == f and r[2].split(":")[0] == s)) for s in ("killed", "triaged", "unrecorded", "debt")) for f in c]
     return [f"{l} {s}" if s else l for _f, l, s in rows]
 
 
@@ -1284,12 +1290,16 @@ def self_test(production=False):
     try:
         with contextlib.redirect_stderr(io.StringIO()):
             d3_all = run("d3-sites", live)
-            by_state = {st: run("d3-sites", live, state=st) for st in ("killed", "triaged", "unrecorded") if any(l.split(" #")[0].endswith(" " + st) for l in d3_all)}
+            by_state = {st: run("d3-sites", live, state=st) for st in ("killed", "triaged", "unrecorded", "debt") if any(l.split(" #")[0].rsplit(" ", 1)[1].split(":")[0] == st for l in d3_all)}
             by_file = [l.split() for l in run("d3-sites", live, by_file=True)]
         arm("live d3-sites: the --state filters partition the universe", sorted(l for ls in by_state.values() for l in ls), d3_all)
-        arm("live d3-sites: each --state filter holds only its state", all(l.split(" #")[0].endswith(" " + st) for st, ls in by_state.items() for l in ls), True)
-        arm("live d3-sites --by-file: each file's three state counts sum to its total, and the totals to the universe",
-            (all(int(r[1]) == sum(map(int, r[2:5])) for r in by_file), sum(int(r[1]) for r in by_file)), (True, len(d3_all)))
+        arm("live d3-sites: each --state filter holds only its state", all(l.split(" #")[0].rsplit(" ", 1)[1].split(":")[0] == st for st, ls in by_state.items() for l in ls), True)
+        seats = {k: run("d3-sites", live, state=f"debt:D3-{k}") for k in ("s1", "s2", "s3")}
+        arm("live d3-sites: --state debt:D3-s<k> holds that seat's debt, and the seats partition --state debt",
+            (all(l.split(" #")[0].endswith(f" debt:D3-{k}") for k, ls in seats.items() for l in ls),
+             sorted(l for ls in seats.values() for l in ls) == sorted(by_state.get("debt", []))), (True, True))
+        arm("live d3-sites --by-file: each file's four state counts sum to its total, and the totals to the universe",
+            (all(int(r[1]) == sum(map(int, r[2:6])) for r in by_file), sum(int(r[1]) for r in by_file)), (True, len(d3_all)))
     except Refuse as e:
         fails.append(f"live d3-sites options: {e}")
     try:
@@ -1509,7 +1519,7 @@ def main(argv=None):
     ap.add_argument("--ledger")
     ap.add_argument("--status")
     ap.add_argument("--plane", choices=("price-weather",))
-    ap.add_argument("--state", choices=("killed", "triaged", "unrecorded"))
+    ap.add_argument("--state", help="killed, triaged, unrecorded, debt, or debt:D3-s<k> for one D3 seat's routed test debt")
     ap.add_argument("--by-file", action="store_true")
     ap.add_argument("--ast", action="store_true")
     ap.add_argument("--self-test", action="store_true")
diff --git a/tools/audit/seat/beat_jobs.py b/tools/audit/seat/beat_jobs.py
index ceb99b18a2..8f9f1c138b 100644
--- a/tools/audit/seat/beat_jobs.py
+++ b/tools/audit/seat/beat_jobs.py
@@ -64,8 +64,11 @@ ROWS (the job table's `interval_s` in brackets):
                      lines to the digest, its other output appended to
                      `S/postmerge.drain.log`; `postmerge-drain: UNREADABLE rc=<n>`
                      when it fails. No spool directory: nothing runs.
-  plan-beat [1800]   replan.py `--out`, then state_docs.py `--push --mirror
-                     --plan`; `plan-beat: PLAN UNAVAILABLE` on a replan failure
+  plan-beat [1800]   replan.py `--out --live-refs --in-flight` (its own `git
+                     ls-remote` and `gh pr list` reads, or the overlay's files;
+                     a failed read is `plan-beat: liveness by stage word: ...`
+                     and replan runs without that flag), then state_docs.py
+                     `--push --mirror --plan`; `plan-beat: PLAN UNAVAILABLE` on a replan failure
                      or state_docs rc 1, `plan-beat: REFUSED` on its rc 2; on
                      success `plan-beat: PLAN MOVED` when the mirrored PLAN.html
                      differs from the last pass's (a republish is owed). A
@@ -77,7 +80,8 @@ ROWS (the job table's `interval_s` in brackets):
                      `state/gantt/`, the `gantt_acks` file, the roster at
                      `gantt_roster` (`<branch>:<path>`), the open pull requests,
                      the handoff tips (fetched to `refs/gantt/`) and the
-                     overlay's `fire_ledger`; its GANTT-SLIP and GANTT-BASELINE lines.
+                     overlay's `fire_ledger`; its GANTT-SLIP, GANTT-BASELINE and
+                     GANTT-ACK-STALE lines.
   verdict-audit [1800] verdict_audit.py `--repo` (+ `fire_ledger`, `train_glob`,
                      `unheld_skip`); its UNHELD lines.
   pulse [300]        pulse.py into `S/beatd/pulse.txt`; its STOPPED and
@@ -458,17 +462,12 @@ def plan_beat(ctx: Ctx) -> None:
     plan, slots, seats, mirror, repo = got
     # the overlay's plan_coordinator_cap rides to replan.py; absent, replan's own default stands
     cap = ["--coordinator-cap", str(ctx.overlay["plan_coordinator_cap"])] if ctx.overlay.get("plan_coordinator_cap") else []
-    # Liveness by evidence, not the stage word (a stage-word read priced running
-    # groups as not started): the overlay's saved ref listing and in-flight PRs.
-    evidence: list = []
-    for key, flag in (("plan_live_refs", "--live-refs"), ("plan_in_flight", "--in-flight")):
-        if ctx.overlay.get(key):
-            evidence += [flag, str(ctx.overlay[key])]
+    evidence, liveness = plan_evidence(ctx, repo)
     rc, _, err = ctx.py("tools/plan/replan.py", "--out", plan, "--slots", slots, "--seats", seats,
                         *cap, *evidence)
     if rc != 0:
         last = (err.strip().splitlines() or [""])[-1]
-        return write_job(ctx, "plan-beat", [f"plan-beat: PLAN UNAVAILABLE replan rc={rc}: {last}"])
+        return write_job(ctx, "plan-beat", [f"plan-beat: PLAN UNAVAILABLE replan rc={rc}: {last}", *liveness])
     # the train log feeds the page's skip-share and train-skips table (UNAVAILABLE without it)
     train = ["--train-log", str(ctx.overlay["train_log"])] if ctx.overlay.get("train_log") else []
     rc, out, err = ctx.py("tools/audit/seat/state_docs.py", "--push", "--mirror", mirror, "--plan", plan, *train)
@@ -490,11 +489,37 @@ def plan_beat(ctx: Ctx) -> None:
                                ctx.repo, ctx.env)
         if drc != 0:
             lines.append(f"plan-beat: PAGES NOT DISPATCHED rc={drc}: {(derr.strip().splitlines() or [''])[-1]}")
-    write_job(ctx, "plan-beat", lines)
+    write_job(ctx, "plan-beat", lines + liveness)
+
+
+def plan_evidence(ctx: Ctx, repo: str) -> tuple[list, list]:
+    """(replan's liveness flags, one line per failed read). Liveness by evidence, not the
+    stage word (a stage-word read priced running groups as not started): the beat's own
+    ref listing and open pull requests, saved under state/plan-beat/; an overlay key
+    (`plan_live_refs`, `plan_in_flight`) overrides its read. A failed read leaves replan
+    without that flag and says so."""
+    d = ctx.digest / "state" / "plan-beat"
+    reads = (("plan_live_refs", "--live-refs", "refs.txt", "ls-remote",
+              ["git", "-C", str(ctx.repo), "ls-remote", "--heads", "origin"]),
+             ("plan_in_flight", "--in-flight", "inflight.json", "gh pr list",
+              ["gh", "pr", "list", "--repo", repo, "--state", "open", "--limit", "100",
+               "--json", "number,headRefOid,headRefName,isDraft"]))
+    flags, lines = [], []
+    for key, flag, name, label, argv in reads:
+        if ctx.overlay.get(key):
+            flags += [flag, str(ctx.overlay[key])]
+            continue
+        rc, out, err = ctx.run(argv, ctx.repo, ctx.env)
+        if rc != 0:
+            lines.append(f"plan-beat: liveness by stage word: {label} rc={rc}: {(err.strip().splitlines() or [''])[-1]}")
+            continue
+        atomic(d / name, out)
+        flags += [flag, str(d / name)]
+    return flags, lines
 
 
 def gantt(ctx: Ctx) -> None:
-    """sweep_gantt.py against the plan plan-beat wrote; its GANTT-SLIP and GANTT-BASELINE lines."""
+    """sweep_gantt.py against the plan plan-beat wrote; its GANTT-SLIP, GANTT-BASELINE and GANTT-ACK-STALE lines."""
     got = ctx.need("gantt", "repo", "plan_json", "gantt_roster", "gantt_acks")
     if got is None:
         return
@@ -527,7 +552,7 @@ def gantt(ctx: Ctx) -> None:
                           "--handoff-rows", str(d / "handoff-rows.tsv"), "--fired", str(d / "fired.txt"))
     if rc != 0:
         return write_job(ctx, "gantt", [f"gantt: UNREADABLE sweep_gantt rc={rc}: {(err.strip().splitlines() or [''])[-1]}"])
-    write_job(ctx, "gantt", [ln for ln in out.splitlines() if re.match(r"^GANTT-(?:SLIP|BASELINE) ", ln)])
+    write_job(ctx, "gantt", [ln for ln in out.splitlines() if re.match(r"^GANTT-(?:SLIP|BASELINE|ACK-STALE) ", ln)])
 
 
 def verdict_audit(ctx: Ctx) -> None:
diff --git a/tools/audit/seat/beat_jobs_selftest.py b/tools/audit/seat/beat_jobs_selftest.py
index 73f5804722..54f17a8f05 100644
--- a/tools/audit/seat/beat_jobs_selftest.py
+++ b/tools/audit/seat/beat_jobs_selftest.py
@@ -140,9 +140,14 @@ def cases(bj) -> dict[str, bool]:
         return bj.Ctx(s, root, run=fake, free_gib=free, now=now), fake
 
     def files(ctx):
+        """Every file under the digest but plan-beat's saved liveness reads (state/plan-beat/)."""
         d = ctx.digest
-        return {p.relative_to(d).as_posix(): p.read_bytes() for p in d.rglob("*") if p.is_file()} \
-            if d.exists() else {}
+        return {k: p.read_bytes() for p in d.rglob("*") if p.is_file()
+                and not (k := p.relative_to(d).as_posix()).startswith("state/plan-beat/")} if d.exists() else {}
+
+    def call(f, tool):
+        """The first argv the fake ran for tool (a basename), or []."""
+        return next((x for x in f.calls if any(Path(a).name == tool for a in x)), [])
 
     def digest(ctx):
         return bj.read(ctx.digest / "digest.txt")
@@ -360,14 +365,19 @@ def cases(bj) -> dict[str, bool]:
     res["plan-beat: a replan failure is PLAN UNAVAILABLE and publishes nothing"] = (
         "PLAN UNAVAILABLE replan rc=2" in digest(c) and f.ran("state_docs.py") == 0)
 
+    c, f = fresh(answers={"replan.py": (2, "", "refused: no round\n"), "gh": (1, "", "no network\n")})
+    bj.plan_beat(c)
+    res["plan-beat: a replan failure still says which liveness read failed"] = digest(c) == (
+        "plan-beat: PLAN UNAVAILABLE replan rc=2: refused: no round\n"
+        "plan-beat: liveness by stage word: gh pr list rc=1: no network\n")
     c, f = fresh(answers={"state_docs.py": (2, "", "state_docs: refused: dirty mirror REFUSED\n")})
     bj.plan_beat(c)
     res["plan-beat: state_docs rc 2 is REFUSED, not PLAN UNAVAILABLE"] = digest(c).startswith("plan-beat: REFUSED rc=2")
-    sd = f.calls[1]
+    sd = call(f, "state_docs.py")
     res["plan-beat: state_docs is handed the mirror and the plan"] = (
-        arg(sd, "--mirror") == str(c.state / "mirror") and arg(sd, "--plan") == arg(f.calls[0], "--out")
+        arg(sd, "--mirror") == str(c.state / "mirror") and arg(sd, "--plan") == arg(call(f, "replan.py"), "--out")
         and "--push" in sd)
-    a = f.calls[0]
+    a = call(f, "replan.py")
     res["plan-beat: replan is handed the plan, slots and seats"] = (
         arg(a, "--out") == str(c.state.parent / "p.json") or arg(a, "--out").endswith("p.json")) and (
         arg(a, "--slots") == "10" and arg(a, "--seats") == "99")
@@ -376,24 +386,37 @@ def cases(bj) -> dict[str, bool]:
                           "state_mirror": str(root / "pcm"), "plan_coordinator_cap": 3})
     bj.plan_beat(c)
     res["plan-beat: the overlay's plan_coordinator_cap is handed to replan as --coordinator-cap"] = (
-        arg(f.calls[0], "--coordinator-cap") == "3")
-    res["plan-beat null: no evidence files leaves replan on the stage word"] = (
-        "--live-refs" not in a and "--in-flight" not in a)
+        arg(call(f, "replan.py"), "--coordinator-cap") == "3")
+    pb, a = c.digest / "state" / "plan-beat", call(f, "replan.py")
+    res["plan-beat: with no overlay keys the beat's own ref listing and open PRs reach replan"] = (
+        arg(a, "--live-refs") == str(pb / "refs.txt") and arg(a, "--in-flight") == str(pb / "inflight.json")
+        and any(x[:3] == ["git", "-C", str(root)] and x[3:] == ["ls-remote", "--heads", "origin"] for x in f.calls)
+        and any(x[:3] == ["gh", "pr", "list"] and arg(x, "--json") == "number,headRefOid,headRefName,isDraft"
+                and arg(x, "--repo") == "o/r" for x in f.calls))
+    for tool, label, flag in (("gh", "gh pr list", "--in-flight"), ("git", "ls-remote", "--live-refs")):
+        c, f = fresh(answers={tool: (1, "", "boom\nno network\n")})
+        bj.plan_beat(c)
+        r = call(f, "replan.py")
+        other = "--live-refs" if flag == "--in-flight" else "--in-flight"
+        res[f"plan-beat: a failed {label} drops {flag}, keeps {other} and says liveness by stage word"] = (
+            flag not in r and other in r and f.ran("state_docs.py") == 1
+            and f"plan-beat: liveness by stage word: {label} rc=1: no network\n" in digest(c))
     c, f = fresh(overlay={"repo": "o/r", "plan_json": str(root / "pe.json"), "plan_slots": 10, "plan_seats": 99,
                           "state_mirror": str(root / "pem"), "plan_live_refs": "/x/refs.txt",
                           "plan_in_flight": "/x/prs.json"})
     bj.plan_beat(c)
     res["plan-beat: the overlay's ref listing and in-flight PRs reach replan (liveness by evidence)"] = (
-        arg(f.calls[0], "--live-refs") == "/x/refs.txt" and arg(f.calls[0], "--in-flight") == "/x/prs.json")
+        arg(call(f, "replan.py"), "--live-refs") == "/x/refs.txt" and arg(call(f, "replan.py"), "--in-flight") == "/x/prs.json"
+        and not any(x[:3] == ["gh", "pr", "list"] or "ls-remote" in x for x in f.calls))
     c, f = fresh(answers={"state_docs.py": (0, "pushed handoff/audit-r10-plan at abc\n", "")})
     bj.plan_beat(c)
-    gh = [x for x in f.calls if x[0] == "gh"]
+    gh = [x for x in f.calls if x[:2] == ["gh", "workflow"]]
     res["plan-beat: a state push that landed dispatches the Pages deploy on main, once"] = (
         not files(c) and len(gh) == 1 and gh[0][1:4] == ["workflow", "run", "pages.yml"]
         and arg(gh[0], "--ref") == "main" and arg(gh[0], "--repo") == "o/r")
     c, f = fresh(answers={"state_docs.py": (0, "already current: handoff/audit-r10-plan at abc carries it\n", "")})
     bj.plan_beat(c)
-    res["plan-beat null: an already-current state ref dispatches nothing"] = not any(x[0] == "gh" for x in f.calls)
+    res["plan-beat null: an already-current state ref dispatches nothing"] = not any(x[:2] == ["gh", "workflow"] for x in f.calls)
     c, f = fresh(answers={"state_docs.py": (0, "pushed handoff/audit-r10-plan at abc\n", ""),
                           "gh": (1, "", "HTTP 403: Resource not accessible\n")})
     bj.plan_beat(c)
@@ -636,7 +659,7 @@ def cases(bj) -> dict[str, bool]:
         return ans
     c, f = fresh(answers={"state_docs.py": page_rc(0, "pushed handoff/audit-r10-plan at abc\n", "", "<p>moved</p>")})
     bj.plan_beat(c)
-    gh = [x for x in f.calls if x[0] == "gh"]
+    gh = [x for x in f.calls if x[:2] == ["gh", "workflow"]]
     res["plan-beat: a moved page whose push landed is PLAN MOVED and still dispatches Pages, once"] = (
         digest(c).startswith("plan-beat: PLAN MOVED") and len(gh) == 1 and gh[0][1:4] == ["workflow", "run", "pages.yml"])
     c, f = fresh(answers={"state_docs.py": page_rc(1, "", "state_docs: PLAN.html UNAVAILABLE: stale plan\n", "<p>x</p>")})
@@ -666,6 +689,13 @@ def cases(bj) -> dict[str, bool]:
     st = c.digest / "state" / "gantt"
     res["gantt: a GANTT-SLIP line reaches the digest, and nothing else sweep_gantt prints"] = (
         pre and digest(c) == bj.norm(slip) + "\n")
+    base_record = digest(c)
+    stale = "GANTT-ACK-STALE CLOSURE accept carries no value=: not honoured"
+    c, f = fresh(overlay=gov, answers={"git": git_g, "gh": (0, "[]", ""),
+                                       "sweep_gantt.py": (0, "noise\n" + slip + "\n" + stale + "\n", "")})
+    bj.gantt(c)
+    res["gantt: a GANTT-ACK-STALE line reaches the digest beside the slip, and nothing else"] = (
+        digest(c) == base_record + bj.norm(stale) + "\n")
     res["gantt: sweep_gantt is handed the plan, acks, roster, open PRs, live handoff rows and the fire ledger"] = (
         arg(g, "--plan") == "/p.json" and arg(g, "--acks") == "/acks.txt"
         and bj.read(Path(arg(g, "--roster") or "/x")) == '{"groups": []}'
@@ -1366,7 +1396,17 @@ MUTANTS = {
                              "plan-beat: state_docs rc 2 is REFUSED, not PLAN UNAVAILABLE"),
     "plan_replan_args_dropped": ('"--out", plan, "--slots", slots, "--seats", seats,\n                        *cap, *evidence)', '"--out", plan,\n                        *cap, *evidence)',
                                  "plan-beat: replan is handed the plan, slots and seats"),
-    "plan_evidence_dropped": ('            evidence += [flag, str(ctx.overlay[key])]', '            pass',
+    "plan_replan_fail_liveness_dropped": (': {last}", *liveness])', ': {last}"])',
+                                          "plan-beat: a replan failure still says which liveness read failed"),
+    "plan_own_reads_dropped": ("        flags += [flag, str(d / name)]\n", "",
+                               "plan-beat: with no overlay keys the beat's own ref listing and open PRs reach replan"),
+    "plan_failed_read_passed": ("            continue\n        atomic(d / name, out)", "        atomic(d / name, out)",
+                                "plan-beat: a failed gh pr list drops --in-flight, keeps --live-refs and says liveness by stage word"),
+    "plan_liveness_line_dropped": ("    write_job(ctx, \"plan-beat\", lines + liveness)", "    write_job(ctx, \"plan-beat\", lines)",
+                                   "plan-beat: a failed ls-remote drops --live-refs, keeps --in-flight and says liveness by stage word"),
+    "plan_overlay_read_anyway": ("            flags += [flag, str(ctx.overlay[key])]\n            continue\n", "            flags += [flag, str(ctx.overlay[key])]\n",
+                                 "plan-beat: the overlay's ref listing and in-flight PRs reach replan (liveness by evidence)"),
+    "plan_evidence_dropped": ('            flags += [flag, str(ctx.overlay[key])]', '            pass',
                               "plan-beat: the overlay's ref listing and in-flight PRs reach replan (liveness by evidence)"),
     "pulse_unreadable_ignored": ("    if rc not in (0, 1, 2) or not out:", "    if not out:",
                                  "pulse: an rc outside 0-2 is UNREADABLE, whatever it printed"),
@@ -1421,6 +1461,8 @@ MUTANTS = {
                            "plan-beat: a changed PLAN.html is PLAN MOVED once; an unchanged one is no line"),
     "plan_moved_every_pass": ('        ctx.remember("plan-page.json", sha, "")\n', "",
                               "plan-beat: a changed PLAN.html is PLAN MOVED once; an unchanged one is no line"),
+    "gantt_stale_filtered": ('r"^GANTT-(?:SLIP|BASELINE|ACK-STALE) "', 'r"^GANTT-(?:SLIP|BASELINE) "',
+                             "gantt: a GANTT-ACK-STALE line reaches the digest beside the slip, and nothing else"),
     "gantt_filter_dropped": ('write_job(ctx, "gantt", [ln for ln in out.splitlines() if re.match(',
                              'write_job(ctx, "gantt", [ln for ln in out.splitlines() if True or re.match(',
                              "gantt: a GANTT-SLIP line reaches the digest, and nothing else sweep_gantt prints"),
diff --git a/tools/audit/seat/beatd.py b/tools/audit/seat/beatd.py
index 5dc4227854..1bc461304d 100644
--- a/tools/audit/seat/beatd.py
+++ b/tools/audit/seat/beatd.py
@@ -29,7 +29,9 @@ RUN. `run` holds `S/beatd/beatd.lock` (a second run exits 75, `ALREADY
 RUNNING`). Each job runs on its own thread, in its own process group, under
 `S/beatd/<job>.lock` (held elsewhere: `outcome=locked`). At timeout_s the group
 gets SIGTERM, and SIGKILL 10 s later unless it has emptied, even when its
-leader exited on the SIGTERM (`outcome=timeout`). A class job holds
+leader exited on the SIGTERM (`outcome=timeout`); a group that refuses the
+signal (macOS answers EPERM for one whose leader is a zombie) counts as
+emptied, so the instance still ends with its PASS line. A class job holds
 `S/beatd/<class>.lock` for its whole run and waits at most class_wait_s for it,
 then records `outcome=busy`; its timeout_s clock starts once it holds the lock,
 so a wait never shortens its run (PASS `dur` still counts from before the wait). A lock file holds its owner's pid while held and
@@ -296,8 +298,8 @@ def kill_group(pgid: int, at: float) -> None:
             os.killpg(pgid, 0)
             time.sleep(0.1)
         os.killpg(pgid, signal.SIGKILL)
-    except ProcessLookupError:  # the group is empty
-        pass
+    except (ProcessLookupError, PermissionError):  # empty, or unsignalable: macOS EPERM
+        pass  # killed the pulse loop thread on 2026-12-03 (P-R11-BEATD-KILLPG-EPERM)
 
 
 def next_start(kind: str, prev: float, start: float, end: float, interval_s: float) -> float:
@@ -884,6 +886,64 @@ def case3(prog, w):
             nl_ok and nl_gone and "rc=-9 " in nl_p[0] and graced(nl_p)}
 
 
+def case3e(prog, w):
+    """(a)3e P-R11-BEATD-KILLPG-EPERM: os.killpg(pgid, 0) raising PermissionError inside
+    kill_group (macOS, a group whose leader is a zombie) ends the timed-out instance
+    with its PASS and the job's loop thread schedules it again. In-process, on prog's
+    own Beat, with only killpg's signal-0 probe stubbed; the TERM and KILL stay real.
+    Null control: the same arm raising ProcessLookupError, the pre-fix catch."""
+    import importlib.util
+    import shutil
+    import types
+
+    def arm(label: str, exc: type) -> tuple[int, bool]:
+        spec = importlib.util.spec_from_file_location(f"beatd_{label}_{os.getpid()}", prog)
+        mod = importlib.util.module_from_spec(spec)
+        spec.loader.exec_module(mod)
+        real = mod.os
+
+        class Os(types.ModuleType):
+            def __getattr__(self, k):
+                return getattr(real, k)
+
+            @staticmethod
+            def killpg(pgid, sig):
+                if sig == 0:
+                    raise exc(1, "stub")
+                return real.killpg(pgid, sig)
+        mod.os = Os("os")
+        s = w / f"s3e-{label}"
+        (s / "beatd").mkdir(parents=True)
+        b = mod.Beat(s, {"version": 1, "jobs": []}, s, shutil.which("git") or "git")
+        b.once = True  # no fresh(): the restart check would act on the checkout holding prog
+        err: list[BaseException] = []
+
+        def loop():
+            try:
+                b.loop(_job(label, ["/bin/sleep", "300"], timeout_s=1, interval_s=0), False)
+            except BaseException as e:  # the defect: the loop thread dies with it
+                err.append(e)
+        t = threading.Thread(target=loop, daemon=True)
+        t.start()
+        end = time.monotonic() + 30
+        while t.is_alive() and len(_passes(s, label)) < 2 and time.monotonic() < end:
+            time.sleep(0.1)
+        b.stop.set()
+        t.join(15)
+        for p in list(b.procs.values()):
+            try:
+                real.killpg(p.pid, signal.SIGKILL)
+            except OSError:
+                pass
+        p = _passes(s, label)
+        return len(p), not err and all(x.endswith("outcome=timeout") for x in p)
+    n, ok = arm("eperm", PermissionError)
+    n0, ok0 = arm("esrch", ProcessLookupError)
+    return {"an EPERM group probe ends the instance with PASS and the loop runs it again":
+            n >= 2 and ok,
+            "null: an ESRCH group probe does the same": n0 >= 2 and ok0}
+
+
 def case4(prog, w):
     """(a)4 a slow job does not delay a fast one; null: the fast job alone runs as often."""
     s = w / "s4"
@@ -1365,7 +1425,7 @@ def case9(prog, w):
     return res
 
 
-CASES = {"1": case1, "2": case2, "3": case3, "4": case4, "5": case5, "6": case6,
+CASES = {"1": case1, "2": case2, "3": case3, "3e": case3e, "4": case4, "5": case5, "6": case6,
          "6b": case6_beat, "7": case7, "7c": case7_cli, "8": case8, "9": case9}
 
 # One predicate change per case: (file, anchor, replacement, case, the check it must break).
@@ -1404,6 +1464,10 @@ MUTANTS = {
     "m3_no_heartbeat": (
         "beatd", "elif hb and now - beat >= hb:", "elif False:", "3",
         "a heartbeat job journals RUNNING past elapsed=0"),
+    "m3e_kill_group_eperm_uncaught": (
+        "beatd", "    except (ProcessLookupError, PermissionError):  # empty, or unsignalable",
+        "    except ProcessLookupError:  # empty, or unsignalable", "3e",
+        "an EPERM group probe ends the instance with PASS and the loop runs it again"),
     "m4_watch_as_periodic": (
         "beatd", '(end if kind == "watch" else max(prev, start))', "max(prev, start)", "4",
         "a watch job restarts interval_s after its instance ends"),
diff --git a/tools/audit/seat/gantt_drift.py b/tools/audit/seat/gantt_drift.py
index dcfe9e9e36..30496232e4 100644
--- a/tools/audit/seat/gantt_drift.py
+++ b/tools/audit/seat/gantt_drift.py
@@ -18,9 +18,11 @@ INPUTS. plan.json is replan.py's output (groups{g:{start,finish,done}},
 summary.closure, critical_path). baseline.json is {"closure": iso, "finish":
 {group: iso}}; absent LATE/CLOSURE entries are not graded. acks.json is a list
 of {"key": "IDLE:<g>"|"LATE:<g>"|"CLOSURE", "kind": "act"|"defer"|"accept",
-"until": iso}. act and defer silence the key while now < until (no until: for
-good). accept silences the key and re-baselines it into --out (printed as
-GANTT-BASELINE). roster.json supplies each group's resume.branch; prs.json is a
+"until": iso, "value": iso}. act and defer silence the key while now < until (no
+until: for good). accept silences the key and re-baselines it into --out
+(printed as GANTT-BASELINE) only while sweep_gantt.accept_holds(value, forecast):
+past its value it lapses and the slip prints; an accept with no value, or on
+IDLE, holds nothing and prints sweep_gantt's GANTT-ACK-STALE line. roster.json supplies each group's resume.branch; prs.json is a
 list with headRefName; refs.txt is a saved `git ls-remote` listing; fired.txt is
 the dispatch ledger, of which only FIRED lines count.
 """
@@ -33,6 +35,10 @@ import io
 import json
 import re
 import sys
+from pathlib import Path
+
+sys.path.insert(0, str(Path(__file__).resolve().parent))
+import sweep_gantt  # noqa: E402 -- the accept rule's one owner (accept_holds, forecast_of, stale_acks)
 
 FMT = "%Y-%m-%dT%H:%M:%SZ"
 
@@ -86,13 +92,14 @@ def apply_acks(slips, acks, base, plan, now):
     """(unsilenced lines, new baseline, GANTT-BASELINE lines)."""
     now_t = ts(now)
     new = json.loads(json.dumps(base))
-    lines, notes = [], []
+    accepts = {a.get("key"): a.get("value") for a in acks if a.get("kind") == "accept"}
+    lines, notes = [], sweep_gantt.stale_acks(accepts)
     for key, kind, line in slips:
         silenced = False
         for a in acks:
             if a.get("key") != key:
                 continue
-            if a.get("kind") == "accept":
+            if a.get("kind") == "accept" and sweep_gantt.accept_holds(a.get("value"), sweep_gantt.forecast_of(key, plan)):
                 silenced = True
                 if kind == "LATE":
                     g = key.split(":", 1)[1]
@@ -197,15 +204,27 @@ def _conf(mod):
     check("act without until silences for good", len(out) == len(sl) - 1)
     out, _, _ = ap(sl, [{"key": "LATE:NOPE", "kind": "act"}], base, plan, NOW)
     check("null: an ack for another key silences nothing", len(out) == len(sl))
-    acks = [{"key": "LATE:LATEG", "kind": "accept"}, {"key": "CLOSURE", "kind": "accept"},
-            {"key": "IDLE:EDGE", "kind": "accept"}]
+    acks = [{"key": "LATE:LATEG", "kind": "accept", "value": "2026-11-02T10:00:01Z"},
+            {"key": "CLOSURE", "kind": "accept", "value": "2026-11-05T12:00:01Z"}]
     out, nb, notes = ap(sl, acks, base, plan, NOW)
-    check("accept silences its key", not any(" LATE LATEG" in l or "CLOSURE closure" in l or "IDLE EDGE" in l for l in out))
+    check("accept silences its key", not any(" LATE LATEG" in l or "CLOSURE closure" in l for l in out))
     check("accept re-baselines LATE", nb["finish"]["LATEG"] == "2026-11-02T10:00:01Z")
     check("accept re-baselines CLOSURE", nb["closure"] == "2026-11-05T12:00:01Z")
     check("accept leaves other baselines alone", nb["finish"]["NEARG"] == base["finish"]["NEARG"])
     check("accept prints GANTT-BASELINE lines", len(notes) == 2 and all(x.startswith("GANTT-BASELINE") for x in notes))
     check("accept does not mutate the input baseline", base["closure"] == "2026-11-05T10:00:00Z")
+    # an accept lapses after the slip it accepted (R10-TICK-RESIDUE-P3): accepted at X, forecast X+1 h prints CLOSURE
+    lap = [{"key": "CLOSURE", "kind": "accept", "value": "2026-11-05T11:00:01Z"}]
+    out, nb, notes = ap(sl, lap, base, plan, NOW)
+    check("an accept lapses past its value: CLOSURE prints, nothing folds",
+          any("GANTT-SLIP CLOSURE" in l for l in out) and nb["closure"] == base["closure"] and not notes)
+    out, _, _ = ap(sl, [{"key": "CLOSURE", "kind": "accept", "value": "2026-11-05T12:00:01Z"}], base, plan, NOW)
+    check("null: a forecast at the accepted value stays silent", not any("GANTT-SLIP CLOSURE" in l for l in out))
+    out, nb, notes = ap(sl, [{"key": "CLOSURE", "kind": "accept"}, {"key": "IDLE:EDGE", "kind": "accept", "value": NOW}],
+                        base, plan, NOW)
+    check("a value-less accept and an IDLE accept hold nothing and print GANTT-ACK-STALE",
+          any("GANTT-SLIP CLOSURE" in l for l in out) and any("IDLE EDGE" in l for l in out) and nb == base
+          and [x.split()[:2] for x in notes] == [["GANTT-ACK-STALE", "CLOSURE"], ["GANTT-ACK-STALE", "IDLE:EDGE"]])
     isn = mod["is_named"]
     check("a longer group's branch does not silence the shorter name (word boundary)",
           not isn("PRG", roster, [{"headRefName": "fix/prg-extra"}], "", ""))
@@ -232,6 +251,8 @@ MUTANTS = [
     ("accept-late", "new.setdefault(\"finish\", {})[g] = plan[\"groups\"][g][\"finish\"]", "pass"),
     ("accept-closure", "new[\"closure\"] = plan[\"summary\"][\"closure\"]", "pass"),
     ("accept-silence", "silenced = True\n                if kind == \"LATE\":", "if kind == \"LATE\":"),
+    ("accept-holds-dropped", "sweep_gantt.accept_holds(a.get(\"value\"), sweep_gantt.forecast_of(key, plan))", "True"),
+    ("accept-stale-dropped", "sweep_gantt.stale_acks(accepts)", "[]"),
 ]
 
 
diff --git a/tools/audit/seat/instruments/beat_jobs.py.md b/tools/audit/seat/instruments/beat_jobs.py.md
index 108a5f9341..1134ed15b7 100644
--- a/tools/audit/seat/instruments/beat_jobs.py.md
+++ b/tools/audit/seat/instruments/beat_jobs.py.md
@@ -13,10 +13,12 @@
   reported nor marked `UNRUN` and pending, a refusal by a worktree on no origin
   ref pending under one `CASCADE` line, `hold <tree-path> <op>` released once
   main carries the path and `HOLD-STALE` after 24 h), `postmerge-drain` (one `postmerge.py drain --queue-state S` pass over the merges the train spooled, a no-op while the train's own drain holds the lock: its `postmerge-drain: BACKLOG`, `OWED` and `UNREADABLE` lines, the rest of its output appended to `S/postmerge.drain.log`), `plan-beat` (`replan.py`
-  then `state_docs.py --push --mirror --plan`, `PLAN MOVED` when the
+  with `--live-refs` and `--in-flight` from its own `git ls-remote` and `gh pr list`
+  reads, the overlay's `plan_live_refs`/`plan_in_flight` overriding each, a failed
+  read one `plan-beat: liveness by stage word` line, then `state_docs.py --push --mirror --plan`, `PLAN MOVED` when the
   mirrored `PLAN.html` changed, and a `pages.yml` dispatch after a state push that
-  landed, so `plan_public.py` republishes the public page), `gantt` (`sweep_gantt.py`'s `GANTT-SLIP` and
-  `GANTT-BASELINE` lines), `verdict-audit` (`verdict_audit.py`'s `UNHELD`
+  landed, so `plan_public.py` republishes the public page), `gantt` (`sweep_gantt.py`'s `GANTT-SLIP`,
+  `GANTT-BASELINE` and `GANTT-ACK-STALE` lines), `verdict-audit` (`verdict_audit.py`'s `UNHELD`
   lines), `pulse` (into `S/beatd/pulse.txt`), `cancel-sweep`,
   `disk` (`worktree_gc.sh` under the floor), `opener` (one `open_driver.py
   --board` pass, its refusals and `STUCK` forwarded) `head-watch`
diff --git a/tools/audit/seat/instruments/check_scopes.py.md b/tools/audit/seat/instruments/check_scopes.py.md
index d277045463..5a89e94275 100644
--- a/tools/audit/seat/instruments/check_scopes.py.md
+++ b/tools/audit/seat/instruments/check_scopes.py.md
@@ -8,6 +8,10 @@
   over its `ledger.max_units` of `text_ledger.py` units, a D6 document or a
   D5 comment carrier (a suffix `text_ledger.D5_SUFFIXES` reads) neither
   measured nor named `static`, and a ledger dimension drawing no `classify`.
+  The cap is the default run's, read at the round's baseline: `--self-test`
+  reads each cap as its dimension's largest seat plus one and pins the cap at
+  its boundary, so headroom two merges spend never reddens a pull request
+  (`dev/audit/rca/instrument-selftest-main-red.md`).
   `--round N` adds decision 0018's start evaluation: an accepted card holds
   the start only if its `gates_finders` is true; one that gates no finder and
   is unmerged prints `PARALLEL <card>`. `--round N --open-cards` prints P3's
diff --git a/tools/audit/seat/instruments/gantt_drift.py.md b/tools/audit/seat/instruments/gantt_drift.py.md
index e77d56808f..288ebe8d01 100644
--- a/tools/audit/seat/instruments/gantt_drift.py.md
+++ b/tools/audit/seat/instruments/gantt_drift.py.md
@@ -7,7 +7,9 @@
   critical path, listed first), LATE (a planned finish moved past the
   baseline's by more than `--late-hours`), CLOSURE (the plan closure moved by
   more than `--closure-hours`). Acks are act, defer (silence a key until a
-  time) or accept (silence it and re-baseline it into `--out`). When: after
+  time) or accept (silence it and re-baseline it into `--out` while the forecast is
+  at or before its `value`, by `sweep_gantt.accept_holds`; past it the slip
+  prints, and an accept with no `value` or on IDLE prints `GANTT-ACK-STALE`). When: after
   each replan and plan page render. Refusal: none; a slip is surfaced for the
   owner to act on, defer or accept. `--self-test` runs each slip kind and ack
   kind with its null, and a mutant per arm.
diff --git a/tools/audit/seat/instruments/sweep_gantt.py.md b/tools/audit/seat/instruments/sweep_gantt.py.md
index 16f6600d85..e6143b5896 100644
--- a/tools/audit/seat/instruments/sweep_gantt.py.md
+++ b/tools/audit/seat/instruments/sweep_gantt.py.md
@@ -9,7 +9,10 @@
   on, defer or accept. Handoffs count as live only when the tip was committed
   within 12 h, and fire lines are filtered to 12 h (ruling 2026-11-06); the
   `--handoff-rows` form and `--fired` apply both filters here. Acks
-  are `<ISO> <KEY> act|defer|accept` lines; `accept` also re-baselines. When:
+  are `<ISO> <KEY> act|defer [until=<ISO>]` or `<ISO> <KEY> accept value=<ISO>`
+  lines; an accept silences and re-baselines its key only while the forecast is
+  at or before its `value` (`accept_holds`), and lapses past it; one with no
+  `value=`, or on `IDLE`, holds nothing and prints `GANTT-ACK-STALE`. When:
   the beat's `gantt` row (`beat_jobs.py`) every 30 minutes, or by hand after a plan update.
   Refusal: a missing baseline is seeded from `--plan`, never an error.
   `--self-test` drives each slip kind, the 12 h filters and the ack forms
diff --git a/tools/audit/seat/plan_page.py b/tools/audit/seat/plan_page.py
index 79ea9e4ff1..ab20e45c16 100644
--- a/tools/audit/seat/plan_page.py
+++ b/tools/audit/seat/plan_page.py
@@ -209,6 +209,7 @@ def build_rows(roster: dict, plan: dict, snap: dict) -> list:
     """One row per roster group: status, PR, issues, blockers, schedule."""
     G = roster_lib.groups_of(roster)
     PG = plan["groups"]
+    demoted = set((plan.get("generated") or {}).get("demoted_live") or [])
     start0 = plan["generated"]["start"]
     crit = set(plan["critical_path"])
     # `closed` is the roster's own predicate (done stages and `absorbed`): it
@@ -279,10 +280,11 @@ def build_rows(roster: dict, plan: dict, snap: dict) -> list:
             st = "held"
             into = entry.get("absorbed_into")
             label = _stage(entry) + (f" into {short(into)}" if into else "") + sfx
-        elif _stage(entry) in replan.LIVE_STAGES:
+        elif pg.get("live"):  # replan's liveness (groups[g].live): the stage word, or refs and open PRs
             st = "live"
             queued = not pg.get("inherited") and pg["start"] > start0
-            label = _stage(entry) + (", queued for a slot" if queued else "") + sfx
+            word = _stage(entry) if _stage(entry) in replan.LIVE_STAGES else "running (open PR or work ref)"
+            label = word + (", queued for a slot" if queued else "") + sfx
         elif blk and not part:
             st, label = "blocked", "waiting on " + ", ".join(map(short, blk))
         elif part:
@@ -291,6 +293,8 @@ def build_rows(roster: dict, plan: dict, snap: dict) -> list:
                      + (", waiting on " + ", ".join(map(short, blk)) if blk else ""))
         else:
             st, label = "ready", "ready"
+        if g in demoted:
+            label += f", stage word {_stage(entry)} has no ref or PR"
         fixes = set(entry.get("fixes") or [])
         rows.append({
             "g": g, "lane": pg["lane"], "st": st, "label": label, "pr": pr,
@@ -1041,7 +1045,9 @@ def render(roster: dict, roster_src: str, plan: dict, snap: dict,
         "tier_legend": e(", ".join(f"{t} {w}" for t, w in sorted(replan.TIER_LEGEND.items()))),
         "slots": str(slots), "every": str(every),
         "slots_note": e(
-            f"Read from plan.json: {summ['groups_open']} scheduled open groups (the lanes), "
+            ("Running groups are read from refs and open pull requests. "
+             if gen.get("liveness") == "evidence" else "")
+            + f"Read from plan.json: {summ['groups_open']} scheduled open groups (the lanes), "
             f"of the {n_open_rows} the table lists as not merged; the other {n_open_rows - n_sched} "
             f"are held without a schedule. {summ['batches']} "
             f"merge batches, closure {summ['closure']}. The programme is closed only when "
@@ -1920,6 +1926,28 @@ def _self_test() -> int:
                   and "2 more group(s) belong to rounds after 10" in render(far, src, pf_, snap77)
                   and p2["next_round"]["beyond"] == 0 and "more group(s) belong" not in tabbed,
                   pf_["next_round"].get("beyond"))
+            # Liveness is replan's (groups[g].live), not the stage word: a group running by
+            # evidence is live, a demoted stage word is not; the lede names refs only on evidence.
+            pe = json.loads(json.dumps(p0))
+            pe["groups"]["R9-READY"]["live"] = True
+            pe["groups"]["R9-LIVE"]["live"] = False
+            pe["generated"].update(liveness="evidence", demoted_live=["R9-LIVE"])
+            re_ = {r["g"]: r for r in build_rows(roster, pe, snap)}
+            r0 = {r["g"]: r for r in build_rows(roster, p0, snap)}
+            check("a group live by evidence (no live stage word) renders live and running; one "
+                  "whose stage word has no ref or PR renders not live, saying so (null control: "
+                  "the stage-word plan keeps both as before)",
+                  re_["R9-READY"]["st"] == "live" and re_["R9-READY"]["label"].startswith("running (open PR or work ref)")
+                  and re_["R9-LIVE"]["st"] != "live"
+                  and re_["R9-LIVE"]["label"].endswith(", stage word in-progress has no ref or PR")
+                  and r0["R9-READY"]["st"] == "ready" and r0["R9-LIVE"]["st"] == "live"
+                  and r0["R9-LIVE"]["label"].startswith("in-progress"),
+                  {g: (re_[g]["st"], re_[g]["label"], r0[g]["st"], r0[g]["label"]) for g in ("R9-READY", "R9-LIVE")})
+            clause = "Running groups are read from refs and open pull requests."
+            check("the lede names refs and open PRs only on an evidence plan (null control: a "
+                  "stage-word plan's page carries no such clause)",
+                  clause in render(roster, src, pe, snap) and p0["generated"]["liveness"] == "stage word"
+                  and clause not in only, p0["generated"].get("liveness"))
             # Carry 3: a figure on the page equals the rows it counts.
             part_snap = dict(snap, merged_prs=snap["merged_prs"] + [
                 {"number": 24, "title": "R9-HELD: part", "head_ref": "fix/held",
diff --git a/tools/audit/seat/sweep_gantt.py b/tools/audit/seat/sweep_gantt.py
index 53b5d92af5..126bd3a9d8 100755
--- a/tools/audit/seat/sweep_gantt.py
+++ b/tools/audit/seat/sweep_gantt.py
@@ -28,10 +28,16 @@ Slip kinds, one line each, `GANTT-SLIP <KEY> <detail>`:
   CLOSURE          the plan's closure moved more than CLOSURE_H hours past the baseline's.
 The baseline is the plan as last accepted; a missing baseline is seeded from --plan.
 
-Acks file, one per line: `<ISO> <KEY> act|defer|accept [until=<ISO>] <reason>`.
+Acks file, one per line: `<ISO> <KEY> act|defer [until=<ISO>] <reason>` or
+`<ISO> <KEY> accept value=<ISO> <reason>`.
   act / defer   silence KEY until `until` (default: 6 h after the ack's own time).
-  accept        silence KEY for good AND re-baseline it (LATE: that group's finish;
-                CLOSURE: the whole plan), so only a further slip reports again.
+  accept        names the forecast it accepts (CLOSURE: the plan's closure; LATE:g:
+                that group's finish). While the forecast is at or before `value`
+                (accept_holds) it silences KEY and re-baselines it (LATE: that group's
+                finish; CLOSURE: the whole plan); a forecast past `value` lapses it, and
+                the slip prints against the last folded baseline. An accept with no
+                `value=`, or on IDLE:g (no forecast to lapse on), holds nothing and prints
+                one `GANTT-ACK-STALE <KEY> ...: not honoured` line per run.
 """
 import argparse, datetime as dt, json, re, sys
 from pathlib import Path
@@ -80,15 +86,29 @@ def recent_fired(lines, now):
     return [l for l in lines if (w := owed_watch.fire_stamp(l)) and w >= cut]
 
 
+def accept_holds(value, forecast):
+    """An accept holds while the forecast is at or before the value it accepted."""
+    return bool(value and forecast) and ts(forecast) <= ts(value)
+
+
+def forecast_of(key, plan):
+    """The plan's forecast an accept on KEY names: CLOSURE the closure, LATE:g g's finish."""
+    if key == "CLOSURE":
+        return plan["summary"]["closure"]
+    return plan["groups"].get(key[5:], {}).get("finish") if key.startswith("LATE:") else None
+
+
 def read_acks(lines, now):
-    live, accepted = {}, set()
+    """(live {key: until}, accepted {key: value or None}); the last accept per key wins."""
+    live, accepted = {}, {}
     for ln in lines:
         p = ln.split()
         if len(p) < 3 or p[2] not in ("act", "defer", "accept"):
             continue
         at, key, verb = ts(p[0]), p[1], p[2]
         if verb == "accept":
-            accepted.add(key)
+            m = re.search(r"\bvalue=(\S+)", ln)
+            accepted[key] = m.group(1) if m else None
             continue
         m = re.search(r"until=(\S+)", ln)
         until = ts(m.group(1)) if m else at + dt.timedelta(hours=ACT_DEFAULT_H)
@@ -97,22 +117,40 @@ def read_acks(lines, now):
     return live, accepted
 
 
+def stale_acks(accepted):
+    """One GANTT-ACK-STALE line per accept that can hold nothing."""
+    out = []
+    for key, value in sorted(accepted.items()):
+        if key.startswith("IDLE:"):
+            out.append(f"GANTT-ACK-STALE {key} accept on IDLE has no forecast to lapse on: not honoured (act|defer until= cover IDLE)")
+        elif not value:
+            out.append(f"GANTT-ACK-STALE {key} accept carries no value=: not honoured")
+    return out
+
+
+def hours(a, b):
+    return (ts(b) - ts(a)).total_seconds() / 3600
+
+
 def rebaseline(base, plan, accepted):
-    """Fold accepted keys into the baseline; return (baseline, changed)."""
-    changed = False
-    if "CLOSURE" in accepted and base.get("accepted_closure") != plan["summary"]["closure"]:
+    """Fold each holding accept into a copy of the baseline; return (baseline, one line per fold)."""
+    base, folds = json.loads(json.dumps(base)), []
+    c = plan["summary"]["closure"]
+    if accept_holds(accepted.get("CLOSURE"), c) and base.get("accepted_closure") != c:
+        old = base["summary"]["closure"]
         base = {"summary": dict(plan["summary"]), "groups": {n: {"finish": g.get("finish")} for n, g in plan["groups"].items()},
-                "accepted_closure": plan["summary"]["closure"], "accepted": sorted(accepted)}
-        return base, True
-    for key in accepted:
+                "accepted_closure": c, "accepted": sorted(k for k, v in accepted.items() if accept_holds(v, forecast_of(k, plan)))}
+        return base, [f"CLOSURE closure {iso(ts(old))} -> {iso(ts(c))} ({hours(old, c):+.1f} h)"]
+    for key, value in sorted(accepted.items()):
         if key.startswith("LATE:"):
-            n = key[5:]
-            f = plan["groups"].get(n, {}).get("finish")
-            if f and base["groups"].get(n, {}).get("finish") != f and n not in base.get("accepted_groups", {}):
+            n, f = key[5:], forecast_of(key, plan)
+            old = base["groups"].get(n, {}).get("finish")
+            if accept_holds(value, f) and old != f:
                 base["groups"].setdefault(n, {})["finish"] = f
                 base.setdefault("accepted_groups", {})[n] = f
-                changed = True
-    return base, changed
+                folds.append(f"{key} finish {iso(ts(old)) if old else 'none'} -> {iso(ts(f))}"
+                             + (f" ({hours(old, f):+.1f} h)" if old else ""))
+    return base, folds
 
 
 def slips(plan, base, roster, open_prs, handoffs, fired, now):
@@ -161,10 +199,12 @@ def run(a):
     except FileNotFoundError:
         ack_lines = []
     live, accepted = read_acks(ack_lines, now)
-    base, changed = rebaseline(base, plan, accepted)
-    if changed:
+    for ln in stale_acks(accepted):
+        print(ln)
+    base, folds = rebaseline(base, plan, accepted)
+    if folds:
         json.dump(base, open(a.baseline, "w"), indent=1)
-        print(f"GANTT-BASELINE re-baselined (accepted: {', '.join(sorted(accepted))})")
+        print(f"GANTT-BASELINE re-baselined (accepted: {'; '.join(folds)})")
     roster = json.load(open(a.roster))
     roster = roster["groups"] if isinstance(roster, dict) else roster
     prs = json.load(open(a.open_prs))
@@ -175,13 +215,47 @@ def run(a):
     fired = [l for l in recent_fired(open(a.fired).read().splitlines(), now) if "FIRED" in l]
     n = 0
     for key, detail in slips(plan, base, roster, prs, handoffs, fired, now):
-        if key in live or key in accepted:
+        if key in live or accept_holds(accepted.get(key), forecast_of(key, plan)):
             continue
-        print(f"GANTT-SLIP {key} {detail} -> ack: {iso(now)} {key} act|defer|accept [until=ISO] <reason> >> {a.acks}")
+        fc = forecast_of(key, plan)
+        accept = f" or {iso(now)} {key} accept value={fc} <reason>" if fc else ""
+        print(f"GANTT-SLIP {key} {detail} -> ack: {iso(now)} {key} act|defer [until=ISO] <reason>{accept} >> {a.acks}")
         n += 1
     return 0
 
 
+def closure_lines(lines):
+    """The lines about CLOSURE alone (a fold names it after `accepted:`)."""
+    return [l for l in lines if l.split()[1] == "CLOSURE" or "accepted: CLOSURE" in l]
+
+
+def gantt_run_lines(plan, base, acks, *closures, late=None, busy=True):
+    """run() over temp files, once per closure in turn (one baseline file across runs); every printed line."""
+    import contextlib, io, tempfile
+    out = []
+    with tempfile.TemporaryDirectory() as d:
+        f = {k: Path(d) / k for k in ("plan", "base", "acks", "roster", "prs", "rows", "fired")}
+        f["base"].write_text(json.dumps(base))
+        f["acks"].write_text("\n".join(acks) + "\n")
+        f["roster"].write_text(json.dumps([{"group": n, "resume": {"stage": "in-progress"}} for n in plan["groups"]]))
+        f["prs"].write_text(json.dumps([{"title": n} for n in plan["groups"] if busy]))
+        f["rows"].write_text("")
+        f["fired"].write_text("")
+        for c in closures:
+            p = json.loads(json.dumps(plan))
+            p["summary"]["closure"] = c
+            if late:
+                p["groups"]["G-LATER"]["finish"] = late
+            f["plan"].write_text(json.dumps(p))
+            a = argparse.Namespace(plan=f["plan"], baseline=f["base"], acks=f["acks"], roster=f["roster"], open_prs=f["prs"],
+                                   handoffs=None, handoff_rows=f["rows"], fired=f["fired"], now="2026-11-01T18:00:00Z")
+            buf = io.StringIO()
+            with contextlib.redirect_stdout(buf):
+                run(a)
+            out += buf.getvalue().splitlines()
+    return out
+
+
 def self_test():
     now = ts("2026-11-01T18:00:00Z")
     plan = {"critical_path": ["G-CP"], "summary": {"closure": "2026-11-05T04:00:00Z"},
@@ -207,13 +281,32 @@ def self_test():
     # acks: act silences for 6 h by default, expired act does not, accept re-baselines
     live, acc = read_acks(["2026-11-01T17:30Z IDLE:G-CP act fixer firing",
                            "2026-11-01T08:00Z LATE:G-LATER defer waits on X",
-                           "2026-11-01T17:40Z CLOSURE accept owner ruled"], now)
-    assert "IDLE:G-CP" in live and "LATE:G-LATER" not in live and acc == {"CLOSURE"}, (live, acc)
+                           "2026-11-01T17:40Z CLOSURE accept value=2026-11-05T04:00:00Z owner ruled"], now)
+    assert "IDLE:G-CP" in live and "LATE:G-LATER" not in live and acc == {"CLOSURE": "2026-11-05T04:00:00Z"}, (live, acc)
     nb, ch = rebaseline(base, plan, acc)
-    assert ch and nb["summary"]["closure"] == plan["summary"]["closure"]
+    assert ch == ["CLOSURE closure 2026-11-04T00:00Z -> 2026-11-05T04:00Z (+28.0 h)"] and nb["summary"]["closure"] == plan["summary"]["closure"], ch
     assert "CLOSURE" not in dict(slips(plan, nb, roster, [], [], [], now))
-    nb2, ch2 = rebaseline(base, plan, {"LATE:G-LATER"})
+    nb2, ch2 = rebaseline(base, plan, {"LATE:G-LATER": "2026-11-03T20:00:00Z"})
     assert ch2 and "LATE:G-LATER" not in dict(slips(plan, nb2, roster, [], [], [], now))
+    # an accept lapses after the slip it accepted (R10-TICK-RESIDUE-P3): run() end to end, twice
+    assert closure_lines(gantt_run_lines(plan, base, ["2026-11-01T17:40Z CLOSURE accept value=2026-11-04T00:00:00Z one day"],
+                                         "2026-11-06T20:00:00Z"))[-1].startswith("GANTT-SLIP CLOSURE closure 2026-11-06T20:00Z, +68.0 h vs baseline 2026-11-04T00:00Z")
+    X = "2026-11-05T04:00:00Z"
+    acks = [f"2026-11-01T17:40Z CLOSURE accept value={X} slipped a day"]
+    two = [l.split(" -> ack: ")[0] for l in closure_lines(gantt_run_lines(plan, base, acks, X, "2026-11-05T07:01:00Z"))]
+    assert two == ["GANTT-BASELINE re-baselined (accepted: CLOSURE closure 2026-11-04T00:00Z -> 2026-11-05T04:00Z (+28.0 h))",
+                   "GANTT-SLIP CLOSURE closure 2026-11-05T07:01Z, +3.0 h vs baseline 2026-11-05T04:00Z"], two
+    # null control: a forecast at the value, then before it, folds and stays silent
+    assert [l.split()[0] for l in closure_lines(gantt_run_lines(plan, base, acks, X, "2026-11-05T01:00:00Z"))] == ["GANTT-BASELINE", "GANTT-BASELINE"]
+    # the same pair for LATE:g: its accept lapses past its value, and holds at it
+    lacks = ["2026-11-01T17:40Z LATE:G-LATER accept value=2026-11-03T20:00:00Z"]
+    assert "GANTT-SLIP LATE:G-LATER" in "".join(gantt_run_lines(plan, base, lacks, "2026-11-05T04:00:00Z", "2026-11-04T04:00:00Z", late="2026-11-04T04:00:00Z"))
+    assert "GANTT-SLIP LATE:G-LATER" not in "".join(gantt_run_lines(plan, base, lacks, "2026-11-05T04:00:00Z", "2026-11-03T20:00:00Z"))
+    # a value-less accept and an IDLE accept hold nothing: one STALE line each, and the slip still prints
+    sl = gantt_run_lines(plan, base, ["2026-11-01T17:40Z CLOSURE accept owner ruled", "2026-11-01T17:41Z IDLE:G-CP accept x"], "2026-11-06T20:00:00Z", busy=False)
+    assert sl[:2] == ["GANTT-ACK-STALE CLOSURE accept carries no value=: not honoured",
+                      "GANTT-ACK-STALE IDLE:G-CP accept on IDLE has no forecast to lapse on: not honoured (act|defer until= cover IDLE)"], sl
+    assert any(l.startswith("GANTT-SLIP CLOSURE ") for l in sl) and any(l.startswith("GANTT-SLIP IDLE:G-CP ") for l in sl), sl
     # 12 h filters (2026-11-06); a null control beside each: the same input inside the window counts
     now2 = ts("2026-11-06T12:00:00Z")
     hrs = lambda h: int(now2.timestamp() - h * 3600)
diff --git a/tools/audit/seat/sweep_template.md b/tools/audit/seat/sweep_template.md
index 679cade87c..7a6900f28a 100644
--- a/tools/audit/seat/sweep_template.md
+++ b/tools/audit/seat/sweep_template.md
@@ -35,8 +35,8 @@ rendered text that no overlay value supplied.
 | `plan_slots` | `replan.py --slots`: concurrent fixer slots the plan schedules (10 unless the owner set another) |
 | `plan_seats` | `replan.py --seats`: seats the plan may use (99 unless the owner set another) |
 | `plan_coordinator_cap` | `replan.py --coordinator-cap`: the plan's coordinator cap (replan's own default when absent) |
-| `plan_live_refs` | `replan.py --live-refs`: a saved `git ls-remote --heads` listing, so the plan prices a group with a fixer, handoff or dispatch ref as working and not by its stage word (absent: the stage word) |
-| `plan_in_flight` | `replan.py --in-flight`: a JSON list of open pull requests (`number`, `headRefOid`, `headRefName`, `isDraft`), the other half of that evidence (absent: the stage word) |
+| `plan_live_refs` | `replan.py --live-refs`: a saved `git ls-remote --heads` listing, so the plan prices a group with a fixer, handoff or dispatch ref as working and not by its stage word (absent: the beat's own `git ls-remote --heads origin` read) |
+| `plan_in_flight` | `replan.py --in-flight`: a JSON list of open pull requests (`number`, `headRefOid`, `headRefName`, `isDraft`), the other half of that evidence (absent: the beat's own `gh pr list` read) |
 | `plan_json` | the plan JSON `replan.py --out` writes and `state_docs.py --plan` draws |
 | `plan_page` | the plan page, `PLAN.html` in the state mirror (`state_docs.py --plan` writes it), republished at the same path |
 | `state_mirror` | the directory `state_docs.py --mirror` writes |
@@ -75,7 +75,7 @@ ORCHESTRATOR SWEEP, round {{round}}, repository {{repo}}. Read {{seat_ledger}} f
 
 (4) After each merge (`dev/governance/roles/standing-merge.md`: `tools/audit/seat/postmerge.py` runs after each merge and prints what is still `OWED`): read the merge seat's `merged` report and its read-back of the issues the merge closed (`dev/governance/roles/orchestrator.md` section 4), queue `set-stage` for a roster group to the `roster-drain` row, make one #3394 comment through `tools/pr/gh_comment.py` with its read-back, and remove the finished seat's worktrees under {{seat_root}} and its scratch; the `disk` row (step 8) runs `worktree_gc.sh`.
 
-(4b) Record beat. The beat's `plan-beat` row runs `python3 tools/plan/replan.py --out {{plan_json}} --slots {{plan_slots}} --seats {{plan_seats}} {{plan_coordinator_cap}}` (plus `--live-refs {{plan_live_refs}} --in-flight {{plan_in_flight}}` when the overlay names those files, so a group with a fixer ref or an open pull request is priced as working, not by its stage word), then `tools/audit/seat/state_docs.py --push --mirror {{state_mirror}} --plan {{plan_json}}`, every 30 minutes, merge or none; it publishes the plan page as `PLAN.html` in the plan table's commit at the state ref and mirrors it as {{plan_page}}, republished at the same path. A `plan-beat: PLAN UNAVAILABLE` line in {{digest}}/digest.txt is the page UNAVAILABLE (the other docs are still pushed; the ref keeps the last good page): answer its reason and re-run that replan, never hand-run `plan_page.py` around the refusal; a `plan-beat: REFUSED` line is the docs push's own refusal. A `plan-beat: PLAN MOVED` line is a page that changed since the last beat: republish it at {{plan_page}} this sweep (owner ruling, 2026-11-06: every sweep updates the plan artifact). The beat's `gantt` row compares that plan with the Gantt baseline through `tools/audit/seat/sweep_gantt.py`: it reads the roster at {{gantt_roster}}, the fire ledger {{fire_ledger}} and the acks file {{gantt_acks}}; each `GANTT-SLIP` line of {{digest}}/digest.txt is owed `act`, `defer` or `accept`, appended to {{gantt_acks}} (owner ruling, 2026-11-01). The beat's `scorecard` row runs `python3 tools/audit/seat/scorecard.py report {{sweep_record}}` (its other arguments are the beat's own), report-only; K prints unread when no sweep record is given. Before it, the row sums the session transcripts under {{claude_projects}} into the token ledger (`tools/audit/seat/token_ledger.py collect`), whose `tokens` line in the scorecard prints unread while the cloud class has no row.
+(4b) Record beat. The beat's `plan-beat` row runs `python3 tools/plan/replan.py --out {{plan_json}} --slots {{plan_slots}} --seats {{plan_seats}} {{plan_coordinator_cap}}` with `--live-refs` and `--in-flight` always, from the beat's own `git -C {{orch_checkout}} ls-remote --heads origin` and `gh pr list` reads (the overlay's {{plan_live_refs}} and {{plan_in_flight}} override them), so a group with a fixer ref or an open pull request is priced as working, not by its stage word (a `plan-beat: liveness by stage word` line names a failed read, priced by stage word that pass), then `tools/audit/seat/state_docs.py --push --mirror {{state_mirror}} --plan {{plan_json}}`, every 30 minutes, merge or none; it publishes the plan page as `PLAN.html` in the plan table's commit at the state ref and mirrors it as {{plan_page}}, republished at the same path. A `plan-beat: PLAN UNAVAILABLE` line in {{digest}}/digest.txt is the page UNAVAILABLE (the other docs are still pushed; the ref keeps the last good page): answer its reason and re-run that replan, never hand-run `plan_page.py` around the refusal; a `plan-beat: REFUSED` line is the docs push's own refusal. A `plan-beat: PLAN MOVED` line is a page that changed since the last beat: republish it at {{plan_page}} this sweep (owner ruling, 2026-11-06: every sweep updates the plan artifact). The beat's `gantt` row compares that plan with the Gantt baseline through `tools/audit/seat/sweep_gantt.py`: it reads the roster at {{gantt_roster}}, the fire ledger {{fire_ledger}} and the acks file {{gantt_acks}}; each `GANTT-SLIP` line of {{digest}}/digest.txt is owed `act`, `defer` or `accept value=<the forecast accepted>`, appended to {{gantt_acks}} (owner ruling, 2026-11-01); an accept lapses once the forecast passes its value, and a `GANTT-ACK-STALE` line is an accept with no `value=` (or on `IDLE`), owed a rewritten ack. The beat's `scorecard` row runs `python3 tools/audit/seat/scorecard.py report {{sweep_record}}` (its other arguments are the beat's own), report-only; K prints unread when no sweep record is given. Before it, the row sums the session transcripts under {{claude_projects}} into the token ledger (`tools/audit/seat/token_ledger.py collect`), whose `tokens` line in the scorecard prints unread while the cloud class has no row.
 
 (4c) Open pull requests. Reconcile every open pull request to one bucket, with its reason: in train, review out, fixer out, CI wait, or owner-held; none waits without one; critical path first. The beat's `verdict-audit` row (`tools/audit/seat/verdict_audit.py`, reading {{fire_ledger}}, the train logs {{train_glob}} and the skip file {{unheld_skip}}) prints an `UNHELD` line in {{digest}}/digest.txt for each pull request whose next step nobody holds: give each a holder this sweep, or put a pull request held by an owner ruling on {{unheld_skip}} (owner ruling, 2026-11-06: no pull request waits unheld). The beat's `cp-owed` row (`tools/audit/seat/owed_watch.py`, reading {{fire_ledger}}) prints a `CP-OWED <arm> <subject>` line for each step of a critical-path or outside group, or of its pull request, past its grace: act on each this sweep, critical path and outside first (owner directive, tvofi 2026-11-09: never let the critical path or outside pull requests slip). The beat's `bottleneck` row (`tools/audit/seat/bottleneck_check.py`, reading the train log {{train_log}} and the cap {{plan_slots}}) prints a `BOTTLENECK:` line in {{digest}}/digest.txt once per trip of a flow metric past the owner's threshold, with a suggested action: decide whether to act on it this sweep; the line takes no action itself (owner request, tvofi 2026-11-07). A `BOTTLENECK-UNREADABLE:` line is a metric the alert cannot see.
 
diff --git a/tools/audit/seat/verify_eight.py b/tools/audit/seat/verify_eight.py
index f1c6c650e3..7f5d81517f 100644
--- a/tools/audit/seat/verify_eight.py
+++ b/tools/audit/seat/verify_eight.py
@@ -87,18 +87,19 @@ def main(argv: list[str]) -> int:
             idx = s["line"] - 1
             assert lines[idx].rstrip("\n") == s["old"], (s["line"], s["kind"], repr(lines[idx]))
             lines[idx] = s["new"] + "\n"
-            ec.write_text("".join(lines))
+            # features.py imports the mutated module, so the write and its
+            # restore drop its cached bytecode (mutation_table.source_swapped).
             try:
-                p = subprocess.run([str(PY), "tests/features.py"], cwd=str(tree),
-                                   capture_output=True, text=True,
-                                   env={**os.environ, "PYTHONPATH": "tests/hastub"}, timeout=2400)
+                with mt.source_swapped(ec, "".join(lines)):
+                    p = subprocess.run([str(PY), "tests/features.py"], cwd=str(tree),
+                                       capture_output=True, text=True,
+                                       env={**os.environ, "PYTHONPATH": "tests/hastub"},
+                                       timeout=2400)
                 real = [ln.strip() for ln in p.stdout.splitlines()
                         if ln.strip().startswith("FAIL ") and BASELINE not in ln]
             except Exception as exc:  # noqa: BLE001
                 real = [f"RUNERROR {exc}"]
             finally:
-                subprocess.run(["git", "-C", str(tree), "checkout", "--", EC],
-                               capture_output=True)
                 free.put(tree)
             res[(s["line"], s["kind"], s["new"])] = (
                 "KILLED -- " + "; ".join(real)) if real else "SURVIVES"
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 37db98ea8e..79944c0e4a 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -358,6 +358,7 @@
     "tools/ci/codescan_wait.py",
     "tools/ci/gate.py",
     "tools/ci/ghapi.py",
+    "tools/ci/nightly_gate.py",
     "tools/ci/prelude.py",
     "tools/ci/ruleset_cutover.py",
     "tools/ci/selftest_scope.py",
@@ -369,6 +370,7 @@
     "tools/coverage/**",
     "tools/devices/**",
     "tools/merge/**",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement.mjs",
@@ -5607,16 +5609,25 @@
   "corpus-mirror": {
    "run_sha": "18ca9d3ff14c99bc06a1eadd170061d280e575e8c46d8607be1cbbc072bbc698",
    "files": [
+    "tests/throwaway_git.py",
     "tools/audit/seat/corpus_mirror.py",
     "tools/audit/seat/gh_read.py"
    ],
    "probes": [
     ".",
+    "config",
+    "gc.pid",
+    "objects",
+    "packed-refs",
+    "refs",
+    "shallow",
+    "tests",
     "tools",
     "tools/audit",
     "tools/audit/seat"
    ],
    "dirs": [
+    "tests",
     "tools/audit/seat"
    ],
    "index": false,
@@ -5767,6 +5778,7 @@
     "dev/audit/config",
     "dev/audit/harnesses",
     "dev/audit/harnesses/ci-version-edit",
+    "dev/audit/harnesses/dhw_short_charge",
     "dev/audit/harnesses/r10_ci_layout_p1",
     "dev/audit/harnesses/r10_ci_layout_p2_u1u2u7",
     "dev/audit/harnesses/r10_ci_layout_u0c",
@@ -6724,6 +6736,7 @@
     "tests/mutation_ledger/survivor_triage/sysid.py",
     "tests/mutation_ledger/survivor_triage/tariff.py",
     "tests/mutation_ledger/survivor_triage/thermal_model.py",
+    "tests/mutation_ledger/survivor_triage/topology.py",
     "tests/mutation_ledger/survivor_triage/valve_store.py",
     "tests/mutation_ledger/survivor_triage/whatif.py",
     "tests/mutation_ledger/survivor_triage/wood_fuel.py",
@@ -7037,6 +7050,7 @@
     "tools/ci/codescan_wait.py",
     "tools/ci/gate.py",
     "tools/ci/ghapi.py",
+    "tools/ci/nightly_gate.py",
     "tools/ci/prelude.py",
     "tools/ci/ruleset_cutover.py",
     "tools/ci/selftest_scope.py",
@@ -7047,6 +7061,7 @@
     "tools/ci/sweep_selftest.py",
     "tools/coverage/partition.py",
     "tools/merge/ledger_merge.py",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement.mjs",
@@ -7302,6 +7317,7 @@
     "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci_priority.py",
     "tools/audit/seat/fixtures/churn_3907/world.json",
+    "tools/audit/seat/gh_calls.py",
     "tools/audit/seat/gh_read.py",
     "tools/audit/seat/merge_train.py",
     "tools/audit/seat/owed_watch.py",
@@ -8075,6 +8091,7 @@
     "tools/ci/codescan_wait.py",
     "tools/ci/gate.py",
     "tools/ci/ghapi.py",
+    "tools/ci/nightly_gate.py",
     "tools/ci/prelude.py",
     "tools/ci/ruleset_cutover.py",
     "tools/ci/selftest_scope.py",
@@ -8084,6 +8101,7 @@
     "tools/coverage/partition.py",
     "tools/devices/**",
     "tools/merge/**",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement_py.py",
@@ -8473,6 +8491,7 @@
     "tools/ci/codescan_wait.py",
     "tools/ci/gate.py",
     "tools/ci/ghapi.py",
+    "tools/ci/nightly_gate.py",
     "tools/ci/prelude.py",
     "tools/ci/ruleset_cutover.py",
     "tools/ci/selftest_scope.py",
@@ -8484,6 +8503,7 @@
     "tools/coverage/**",
     "tools/devices/**",
     "tools/merge/**",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement.mjs",
@@ -8586,6 +8606,7 @@
     "tests/throwaway_git.py",
     "tools/audit/machinery_ratchet.py",
     "tools/audit/seat/ci_priority.py",
+    "tools/audit/seat/gh_calls.py",
     "tools/audit/seat/gh_read.py",
     "tools/audit/seat/head_ready.py",
     "tools/audit/seat/ledger.py",
@@ -9153,6 +9174,7 @@
     "tools/audit/carry_audit.py",
     "tools/audit/merge_throughput.py",
     "tools/audit/seat/bottleneck_check.py",
+    "tools/audit/seat/gh_calls.py",
     "tools/audit/seat/plan_page.py",
     "tools/audit/seat/plan_phases.py",
     "tools/audit/seat/plan_public.py",
@@ -9445,6 +9467,7 @@
     "dev/audit/config/.gitattributes",
     "dev/audit/harnesses/.gitattributes",
     "dev/audit/harnesses/ci-version-edit/.gitattributes",
+    "dev/audit/harnesses/dhw_short_charge/.gitattributes",
     "dev/audit/harnesses/r10_ci_layout_p1/.gitattributes",
     "dev/audit/harnesses/r10_ci_layout_p2_u1u2u7/.gitattributes",
     "dev/audit/harnesses/r10_ci_layout_u0c/.gitattributes",
@@ -10305,12 +10328,16 @@
     "dev/governance/roles/standing-merge.md",
     "tests/layout.py",
     "tools/audit/carry_audit.py",
+    "tools/audit/seat/gh_read.py",
+    "tools/audit/seat/ledger.py",
+    "tools/audit/seat/merge_train.py",
     "tools/audit/seat/postmerge.py",
     "tools/audit/seat/record_beat.py",
     "tools/audit/seat/ref_privacy.py",
     "tools/audit/seat/roster_edit.py",
     "tools/audit/seat/roster_lib.py",
     "tools/audit/seat/roster_queue.py",
+    "tools/audit/seat/roster_sync.py",
     "tools/audit/seat/topic_grammar.py",
     "tools/policy/budget_raise_gate.py"
    ],
@@ -10525,6 +10552,7 @@
     "tools/ci/codescan_wait.py",
     "tools/ci/gate.py",
     "tools/ci/ghapi.py",
+    "tools/ci/nightly_gate.py",
     "tools/ci/prelude.py",
     "tools/ci/ruleset_cutover.py",
     "tools/ci/selftest_scope.py",
@@ -10536,6 +10564,7 @@
     "tools/coverage/**",
     "tools/devices/**",
     "tools/merge/**",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement.mjs",
@@ -10822,6 +10851,7 @@
     "dev/audit/config",
     "dev/audit/harnesses",
     "dev/audit/harnesses/ci-version-edit",
+    "dev/audit/harnesses/dhw_short_charge",
     "dev/audit/harnesses/r10_ci_layout_p1",
     "dev/audit/harnesses/r10_ci_layout_p2_u1u2u7",
     "dev/audit/harnesses/r10_ci_layout_u0c",
@@ -11779,6 +11809,7 @@
     "tests/mutation_ledger/survivor_triage/sysid.py",
     "tests/mutation_ledger/survivor_triage/tariff.py",
     "tests/mutation_ledger/survivor_triage/thermal_model.py",
+    "tests/mutation_ledger/survivor_triage/topology.py",
     "tests/mutation_ledger/survivor_triage/valve_store.py",
     "tests/mutation_ledger/survivor_triage/whatif.py",
     "tests/mutation_ledger/survivor_triage/wood_fuel.py",
@@ -12566,6 +12597,7 @@
     ".claude/workflows/web-fix-wave.js",
     "dev/audit/config/bugclasses.json",
     "tests/throwaway_git.py",
+    "tools/audit/seat/gh_calls.py",
     "tools/audit/seat/roster_lib.py",
     "tools/audit/seat/topic_grammar.py",
     "tools/ci/shards.py",
@@ -13161,6 +13193,7 @@
     "tests/mutation_ledger/survivor_triage/sysid.py",
     "tests/mutation_ledger/survivor_triage/tariff.py",
     "tests/mutation_ledger/survivor_triage/thermal_model.py",
+    "tests/mutation_ledger/survivor_triage/topology.py",
     "tests/mutation_ledger/survivor_triage/valve_store.py",
     "tests/mutation_ledger/survivor_triage/whatif.py",
     "tests/mutation_ledger/survivor_triage/wood_fuel.py",
@@ -13479,6 +13512,7 @@
     "tools/ci/codescan_wait.py",
     "tools/ci/gate.py",
     "tools/ci/ghapi.py",
+    "tools/ci/nightly_gate.py",
     "tools/ci/prelude.py",
     "tools/ci/ruleset_cutover.py",
     "tools/ci/selftest_scope.py",
@@ -13490,6 +13524,7 @@
     "tools/coverage/**",
     "tools/devices/**",
     "tools/merge/**",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement.mjs",
@@ -13653,6 +13688,7 @@
     "tools/audit/carry_audit.py",
     "tools/audit/merge_throughput.py",
     "tools/audit/seat/bottleneck_check.py",
+    "tools/audit/seat/gh_calls.py",
     "tools/audit/seat/handover_prompt.py",
     "tools/audit/seat/plan_page.py",
     "tools/audit/seat/plan_phases.py",
@@ -14005,6 +14041,7 @@
     "tests/mutation_ledger/survivor_triage/sysid.py/.gitattributes",
     "tests/mutation_ledger/survivor_triage/tariff.py/.gitattributes",
     "tests/mutation_ledger/survivor_triage/thermal_model.py/.gitattributes",
+    "tests/mutation_ledger/survivor_triage/topology.py/.gitattributes",
     "tests/mutation_ledger/survivor_triage/valve_store.py/.gitattributes",
     "tests/mutation_ledger/survivor_triage/whatif.py/.gitattributes",
     "tests/mutation_ledger/survivor_triage/wood_fuel.py/.gitattributes",
@@ -14401,6 +14438,7 @@
     "tools/ci/codescan_wait.py",
     "tools/ci/gate.py",
     "tools/ci/ghapi.py",
+    "tools/ci/nightly_gate.py",
     "tools/ci/prelude.py",
     "tools/ci/ruleset_cutover.py",
     "tools/ci/selftest_scope.py",
@@ -14412,6 +14450,7 @@
     "tools/coverage/**",
     "tools/devices/**",
     "tools/merge/**",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement.mjs",
diff --git a/tools/site/package-lock.json b/tools/site/package-lock.json
index 795b1ee5b1..1b5de3cbef 100644
--- a/tools/site/package-lock.json
+++ b/tools/site/package-lock.json
@@ -6,7 +6,7 @@
     "": {
       "name": "hpo-docs-site",
       "dependencies": {
-        "mermaid": "12.3.0"
+        "mermaid": "12.4.1"
       }
     },
     "node_modules/@antfu/install-pkg": {
@@ -932,9 +932,9 @@
       }
     },
     "node_modules/mermaid": {
-      "version": "12.3.0",
-      "resolved": "https://registry.npmjs.org/mermaid/-/mermaid-12.3.0.tgz",
-      "integrity": "sha512-4113TdXeLAsMruJ79OpFL5O8+LTFXhQqZ260rF3tgUmiNAtRm4Uume04I+65PRN6yZ69J4f8rVYWW8zRk65UYw==",
+      "version": "12.4.1",
+      "resolved": "https://registry.npmjs.org/mermaid/-/mermaid-12.4.1.tgz",
+      "integrity": "sha512-8uCLCSeow+N6CrNzAB54lbNFipC1DOPXZeOTeSlfvJaNUohg0A9eebmJNxs4Ik/OyEDqmF2thvyCzkwkmNnTtg==",
       "license": "MIT",
       "dependencies": {
         "@braintree/sanitize-url": "^7.1.2",
diff --git a/tools/site/package.json b/tools/site/package.json
index 299015761d..a2d963c657 100644
--- a/tools/site/package.json
+++ b/tools/site/package.json
@@ -3,6 +3,6 @@
   "private": true,
   "description": "The documentation sub-pages build's one runtime dependency: mermaid, installed by `npm ci` from package-lock.json in the Pages workflow only, so every tarball is integrity-checked (the tests/pwlane precedent, #1548). Never installed by a test; tools/site/build_docs.mjs needs nothing from it.",
   "dependencies": {
-    "mermaid": "12.3.0"
+    "mermaid": "12.4.1"
   }
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
