# Review packet #3869
head: 085dd50be479462958db4f52ed5ba20cb816e8eb
base: 258b0909976bb13884ec10b5c61cf6105b660ad9

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141271848956 success
arch-score / arch-score id=141271544997 success
budget-raise-gate / budget-raise-gate id=141271544911 failure
cancel-superseded id=141271065407 success
codeql / Analyze (actions) id=141271544993 success
codeql / Analyze (javascript-typescript) id=141271544954 success
codeql / Analyze (python) id=141271544972 success
governance / env-matrix id=141271544943 success
governance / instrument-self-tests id=141271545024 success
governance / policy-docs id=141271544970 success
governance / record id=141271546571 skipped
governance / wave-script id=141271545082 success
hassfest / hassfest id=141271544886 success
kernel-points id=141271545982 skipped
prelude id=141271065567 success
tests / arch-instrument id=141273442482 success
tests / briefs id=141271544961 success
tests / browser id=141273442505 success
tests / claims-autofix id=141279895423 skipped
tests / closure-scope id=141271545037 success
tests / closures id=141273442528 in_progress
tests / coverage id=141273442475 success
tests / coverage-ratchet id=141284559209 success
tests / fast (3.14, 1/4) id=141273442616 success
tests / fast (3.14, 2/4) id=141273442537 success
tests / fast (3.14, 3/4) id=141273442545 success
tests / fast (3.14, 4/4) id=141273442556 success
tests / graders-head-copy id=141284559224 queued
tests / lane-proofs id=141284559214 success
tests / mutation id=141271544944 success
tests / mutation-autofix id=141284489633 skipped
tests / mutation-pins id=141284489141 skipped
tests / nightly-ha (2025.2.0) id=141273442533 failure
tests / nightly-ha (stable) id=141273442501 failure
tests / nightly-status id=141271545012 failure
tests / replay id=141273442502 success
tests / typing id=141273442539 success
validate / validate-hacs id=141271544919 success

## Refusals
none

## Advisories
none

## carry_audit at the head
NOTE body item 53489090: dismissed:a detector's cost test belongs to a root-cause seat (`defect-root-cause.md`), and this seat may write only its handoff refs; the relay routes it.
NOTE body item 05701723: R11-OWNER-FAULT-HOLD
NOTE body item d89b17c8: dismissed:built here
NOTE body item 55610a50: dismissed:measured flat, the generator does not reach the lease; the soak on the owner's install is the reading that can.
CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/boost_drift_replay.py
             `tests/boost_drift_replay.py` is in the tree at this head
  ok         tests/cycle_lane.py
             `tests/cycle_lane.py` is in the tree at this head
  ok         tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         python3 tests/mutation_table.py --scope changed --base origin/main --max 10 --jobs 3
             `tests/mutation_table.py` is in the tree at this head
  ok         tests/env_drift.py
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 -I tools/audit/archscore/score.py --diff origin/main
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         dev/audit/harnesses/mode_legs.py
             `dev/audit/harnesses/mode_legs.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/mode_legs.py --synthetic --seed S --heat H --dhw M
             `dev/audit/harnesses/mode_legs.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff HEAD
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 8ef450936a17
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 8ef450936a17
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=8ef450936a17 ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/env_drift.py --all
             `tests/env_drift.py` is in the tree at this head
  ok         tests/finite_boundary.py
             `tests/finite_boundary.py` is in the tree at this head
  ok         dev/audit/rounds/round3/D5/option_doc_coverage.py
             `dev/audit/rounds/round3/D5/option_doc_coverage.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head

FIGURES: 23 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.67752ca1.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.6fc80c0e.json
similarity index 61%
rename from tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.67752ca1.json
rename to tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.6fc80c0e.json
index 1ff31b6214..67f8ed4848 100644
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.67752ca1.json
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.6fc80c0e.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._peak_tariff_errors GUARD_OFF 67752ca1",
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._peak_tariff_errors GUARD_OFF 6fc80c0e",
   "killed_by": "tests/config_flow_steps.py",
-  "old": "        if not _valid_months_spec(submit.get(CONF_PEAK_TARIFF_MONTHS, \"\")):",
+  "old": "        if not grid_fee.valid_months_spec(submit.get(CONF_PEAK_TARIFF_MONTHS, \"\")):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.GUARD_OFF.0907c89f.json b/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.GUARD_OFF.0907c89f.json
deleted file mode 100644
index 3eed19eb06..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.GUARD_OFF.0907c89f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_valid_months_spec GUARD_OFF 0907c89f",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            if chunk.strip():",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.RETURN_DEL.80a0007e.json b/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.RETURN_DEL.80a0007e.json
deleted file mode 100644
index e572fc9304..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.RETURN_DEL.80a0007e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_valid_months_spec RETURN_DEL 80a0007e",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "    return True",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_legs.RETURN_DEL.74f6f91e.json b/tests/mutation_ledger/killed_by/duty_legs.py/_legs.RETURN_DEL.74f6f91e.json
new file mode 100644
index 0000000000..a544deaf4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_legs.RETURN_DEL.74f6f91e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_legs RETURN_DEL 74f6f91e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return _with_minimums(*_split(space, dhw, floor, step_minutes, rule), rule, step_minutes)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.a4744748.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.a4744748.json
new file mode 100644
index 0000000000..f6ae9dffa4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.a4744748.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CLAMP_DROP a4744748",
+  "killed_by": "tests/features_plan.py",
+  "old": "    right = np.where(e_idx < idx[-1], np.take_along_axis(codes, np.minimum(e_idx + 1, idx[-1]), axis=-1), IDLE)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`right = np.where(e_idx < idx[-1], np.take_along_axis(codes, (e_idx + 1), axis=-1), IDLE)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.5ba171ad.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.5ba171ad.json
new file mode 100644
index 0000000000..435290c58f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.5ba171ad.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CMP_BOUND 5ba171ad",
+  "killed_by": "tests/features_plan.py",
+  "old": "    codes = np.where(known >= 0, np.take_along_axis(codes, np.maximum(known, 0), axis=-1), before)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`codes = np.where(known > 0, np.take_along_axis(codes, np.maximum(known, 0), axis=-1), before)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.66bb4d09.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.66bb4d09.json
new file mode 100644
index 0000000000..a8e8da9a9c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.66bb4d09.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CMP_BOUND 66bb4d09",
+  "killed_by": "tests/features_plan.py",
+  "old": "    left = np.where(s_idx > 0, np.take_along_axis(codes, np.maximum(s_idx - 1, 0), axis=-1), before)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`left = np.where(s_idx >= 0, np.take_along_axis(codes, np.maximum(s_idx - 1, 0), axis=-1), before)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json
new file mode 100644
index 0000000000..7cbbfbb8a0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs RETURN_DEL 362cc6b6",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return run, left, right",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.c6cf73a1.json b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.c6cf73a1.json
new file mode 100644
index 0000000000..df8f6b80a8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.c6cf73a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_split CMP_BOUND c6cf73a1",
+  "killed_by": "tests/features_plan.py",
+  "old": "    to_space = both & (dhw_min < SPLIT_MIN_MINUTES)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`to_space = both & (dhw_min <= SPLIT_MIN_MINUTES)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.d90f16a9.json b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.d90f16a9.json
new file mode 100644
index 0000000000..50efbecf82
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.d90f16a9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_split CMP_BOUND d90f16a9",
+  "killed_by": "tests/features_plan.py",
+  "old": "    to_dhw = both & ~to_space & (step_minutes - dhw_min < SPLIT_MIN_MINUTES)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`to_dhw = both & ~to_space & (step_minutes - dhw_min <= SPLIT_MIN_MINUTES)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.3ab3f318.json b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.f3ea0e35.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.3ab3f318.json
rename to tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.f3ea0e35.json
index 4ecc5f9a4c..2f66920375 100644
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.3ab3f318.json
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.f3ea0e35.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends CMP_BOUND 3ab3f318",
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_split CMP_BOUND f3ea0e35",
   "killed_by": "tests/features.py",
-  "old": "        whole = split & next_second & (second_min < SPLIT_MIN_MINUTES + extra)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`whole = split & next_second & (second_min <= SPLIT_MIN_MINUTES + extra)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "        whole = split & next_second & (second_min < SPLIT_MIN_MINUTES + rule.extra)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`whole = split & next_second & (second_min <= SPLIT_MIN_MINUTES + rule.extra)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.7944d7be.json b/tests/mutation_ledger/killed_by/duty_legs.py/_split.GUARD_OFF.14025c8a.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.7944d7be.json
rename to tests/mutation_ledger/killed_by/duty_legs.py/_split.GUARD_OFF.14025c8a.json
index 5fe8ddf5cc..379bb05345 100644
--- a/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.7944d7be.json
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_split.GUARD_OFF.14025c8a.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability GUARD_OFF 7944d7be",
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_split GUARD_OFF 14025c8a",
   "killed_by": "tests/features.py",
-  "old": "    if not lost > 0:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "    if rule.extra is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_split.RETURN_DEL.f63c1271.json b/tests/mutation_ledger/killed_by/duty_legs.py/_split.RETURN_DEL.f63c1271.json
new file mode 100644
index 0000000000..89c791a5e4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_split.RETURN_DEL.f63c1271.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_split RETURN_DEL f63c1271",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return np.where(two, lead, single), np.where(two, trail, single), two, first_min",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.4c27fbc3.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.4c27fbc3.json
new file mode 100644
index 0000000000..a32ec1f73a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.4c27fbc3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums CMP_BOUND 4c27fbc3",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not (heat_min > 0 or dhw_min > 0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not (heat_min >= 0 or dhw_min > 0):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.70943e07.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.70943e07.json
new file mode 100644
index 0000000000..36c60cc284
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.70943e07.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums CMP_BOUND 70943e07",
+  "killed_by": "tests/features_plan.py",
+  "old": "        sandwich = two & (space_run < heat_min) & (left[..., s_slot] == DHW) & (right[..., s_slot] == DHW)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`sandwich = two & (space_run <= heat_min) & (left[..., s_slot] == DHW) & (right[..., s_slot] == DHW)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.adec9ba8.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.adec9ba8.json
new file mode 100644
index 0000000000..0e5adc6445
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.adec9ba8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums CMP_BOUND adec9ba8",
+  "killed_by": "tests/features_plan.py",
+  "old": "        whole = (short & (step_minutes - longer < SPLIT_MIN_MINUTES)) | sandwich",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`whole = (short & (step_minutes - longer <= SPLIT_MIN_MINUTES)) | sandwich`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.463d143f.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.463d143f.json
new file mode 100644
index 0000000000..995c2d3af0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.463d143f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums GUARD_OFF 463d143f",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not (whole.any() or lengthen.any()):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.4c27fbc3.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.4c27fbc3.json
new file mode 100644
index 0000000000..05bc965727
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.4c27fbc3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums GUARD_OFF 4c27fbc3",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not (heat_min > 0 or dhw_min > 0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.RETURN_DEL.32b3478f.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.RETURN_DEL.32b3478f.json
new file mode 100644
index 0000000000..12451ce5a4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.RETURN_DEL.32b3478f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums RETURN_DEL 32b3478f",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return first, last, two, first_min",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.CLAMP_DROP.b7002cce.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CLAMP_DROP.b7002cce.json
new file mode 100644
index 0000000000..bd9884e099
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CLAMP_DROP.b7002cce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability CLAMP_DROP b7002cce",
+  "killed_by": "tests/features_plan.py",
+  "old": "    avail: np.ndarray = np.clip(1.0 - moved - np.where(charged, lost, 0.0), 0.0, 1.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`avail: np.ndarray = (1.0 - moved - np.where(charged, lost, 0.0))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.29849d37.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.29849d37.json
new file mode 100644
index 0000000000..1b74d39734
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.29849d37.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability CMP_BOUND 29849d37",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not (charged.any() or (moved > 0).any()):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not (charged.any() or (moved >= 0).any()):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.65cdfc68.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.65cdfc68.json
new file mode 100644
index 0000000000..a3bbf6e386
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.65cdfc68.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability CMP_BOUND 65cdfc68",
+  "killed_by": "tests/features_plan.py",
+  "old": "    charged &= lost > 0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`charged &= lost >= 0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.7944d7be.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.7944d7be.json
deleted file mode 100644
index a9bfee0d6f..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.7944d7be.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability CMP_BOUND 7944d7be",
-  "killed_by": "tests/features.py",
-  "old": "    if not lost > 0:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not lost >= 0:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.29849d37.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.29849d37.json
new file mode 100644
index 0000000000..0443d74e38
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.29849d37.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability GUARD_OFF 29849d37",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not (charged.any() or (moved > 0).any()):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.c8a3376c.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.c8a3376c.json
deleted file mode 100644
index 4c0fa43148..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.c8a3376c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability GUARD_OFF c8a3376c",
-  "killed_by": "tests/features.py",
-  "old": "    if not charged.any():",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.1e8a99b4.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.1e8a99b4.json
deleted file mode 100644
index 8b77a58bd7..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.1e8a99b4.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability RETURN_DEL 1e8a99b4",
-  "killed_by": "tests/features.py",
-  "old": "    return np.where(charged, 1.0 - lost, 1.0)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.dc7afe9b.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.dc7afe9b.json
new file mode 100644
index 0000000000..38a554cfcf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.dc7afe9b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability RETURN_DEL dc7afe9b",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return avail",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8c5f2676.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8c5f2676.json
deleted file mode 100644
index a486ec72f3..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8c5f2676.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs CMP_BOUND 8c5f2676",
-  "killed_by": "tests/features.py",
-  "old": "    if extra is not None and next_duty in (second, \"both\") and step_minutes - first_min < SPLIT_MIN_MINUTES + extra:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if extra is not None and next_duty in (second, \"both\") and step_minutes - first_min <= SPLIT_MIN_MINUTES + extra:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8cc0b854.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8cc0b854.json
deleted file mode 100644
index 5b9f922606..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8cc0b854.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs CMP_BOUND 8cc0b854",
-  "killed_by": "tests/features.py",
-  "old": "    if dhw_min < SPLIT_MIN_MINUTES:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if dhw_min <= SPLIT_MIN_MINUTES:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.b7055f00.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.b7055f00.json
deleted file mode 100644
index 281083ad1c..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.b7055f00.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs CMP_BOUND b7055f00",
-  "killed_by": "tests/features.py",
-  "old": "    if step_minutes - dhw_min < SPLIT_MIN_MINUTES:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if step_minutes - dhw_min <= SPLIT_MIN_MINUTES:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8c5f2676.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8c5f2676.json
deleted file mode 100644
index 6c867a0e65..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8c5f2676.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs GUARD_OFF 8c5f2676",
-  "killed_by": "tests/features.py",
-  "old": "    if extra is not None and next_duty in (second, \"both\") and step_minutes - first_min < SPLIT_MIN_MINUTES + extra:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8cc0b854.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8cc0b854.json
deleted file mode 100644
index 8bf42582fa..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8cc0b854.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs GUARD_OFF 8cc0b854",
-  "killed_by": "tests/features.py",
-  "old": "    if dhw_min < SPLIT_MIN_MINUTES:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.b7055f00.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.b7055f00.json
deleted file mode 100644
index a78fee0176..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.b7055f00.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs GUARD_OFF b7055f00",
-  "killed_by": "tests/features.py",
-  "old": "    if step_minutes - dhw_min < SPLIT_MIN_MINUTES:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.RETURN_DEL.a22518ce.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.RETURN_DEL.a22518ce.json
deleted file mode 100644
index a4d13d0d1c..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.RETURN_DEL.a22518ce.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs RETURN_DEL a22518ce",
-  "killed_by": "tests/features.py",
-  "old": "    return ((first, first_min), (second, step_minutes - first_min))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.c6cf73a1.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.c6cf73a1.json
deleted file mode 100644
index a4272a0a60..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.c6cf73a1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends CMP_BOUND c6cf73a1",
-  "killed_by": "tests/features.py",
-  "old": "    to_space = both & (dhw_min < SPLIT_MIN_MINUTES)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`to_space = both & (dhw_min <= SPLIT_MIN_MINUTES)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.d90f16a9.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.d90f16a9.json
deleted file mode 100644
index f780f7f6c2..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.d90f16a9.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends CMP_BOUND d90f16a9",
-  "killed_by": "tests/features.py",
-  "old": "    to_dhw = both & ~to_space & (step_minutes - dhw_min < SPLIT_MIN_MINUTES)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`to_dhw = both & ~to_space & (step_minutes - dhw_min <= SPLIT_MIN_MINUTES)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.GUARD_OFF.fe24fd6b.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.GUARD_OFF.fe24fd6b.json
deleted file mode 100644
index 55c4842343..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.GUARD_OFF.fe24fd6b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends GUARD_OFF fe24fd6b",
-  "killed_by": "tests/features.py",
-  "old": "    if extra is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.4932ea42.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.4932ea42.json
deleted file mode 100644
index 7652f8a015..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.4932ea42.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends RETURN_DEL 4932ea42",
-  "killed_by": "tests/features.py",
-  "old": "    return np.where(two, lead, single), np.where(two, trail, single), two",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.e645dc64.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.e645dc64.json
new file mode 100644
index 0000000000..b137b7f99d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.e645dc64.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends RETURN_DEL e645dc64",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return first, last, two",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.CLAMP_DROP.4db3f655.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.CLAMP_DROP.4db3f655.json
new file mode 100644
index 0000000000..a3f6109409
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.CLAMP_DROP.4db3f655.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_minimum CLAMP_DROP 4db3f655",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return 0.0 if value is None else min(max(value, 0.0), LEG_MIN_MAX_MINUTES)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return 0.0 if value is None else (max(value, 0.0))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.RETURN_DEL.4db3f655.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.RETURN_DEL.4db3f655.json
new file mode 100644
index 0000000000..0596cbea3b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.RETURN_DEL.4db3f655.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_minimum RETURN_DEL 4db3f655",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return 0.0 if value is None else min(max(value, 0.0), LEG_MIN_MAX_MINUTES)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.24cb0425.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.24cb0425.json
new file mode 100644
index 0000000000..7f85bac336
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.24cb0425.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_rule RETURN_DEL 24cb0425",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return LegRule(first, off_seconds[into] / 60.0 if stops[into] else None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.3e796948.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.3e796948.json
deleted file mode 100644
index 76abb6147e..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.3e796948.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_rule RETURN_DEL 3e796948",
-  "killed_by": "tests/features.py",
-  "old": "    return first, (off_seconds[into] / 60.0 if stops[into] else None)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_fields.GUARD_OFF.10440db2.json b/tests/mutation_ledger/killed_by/duty_switch.py/_fields.GUARD_OFF.10440db2.json
new file mode 100644
index 0000000000..4d0e2aad39
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_fields.GUARD_OFF.10440db2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_fields GUARD_OFF 10440db2",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if rec is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.CMP_BOUND.e54ba5a2.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.CMP_BOUND.e54ba5a2.json
new file mode 100644
index 0000000000..8280a92413
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.CMP_BOUND.e54ba5a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg CMP_BOUND e54ba5a2",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if 0.0 <= age_min < keep or _kept_minutes(legs, start, now, wanted) < need:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if 0.0 < age_min < keep or _kept_minutes(legs, start, now, wanted) < need:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 3 sites under this anchor was killed. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.31fb802e.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.31fb802e.json
new file mode 100644
index 0000000000..bdb42dbf4d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.31fb802e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg GUARD_OFF 31fb802e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if rec.leg is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.b99e4db9.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.b99e4db9.json
new file mode 100644
index 0000000000..b8996903c7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.b99e4db9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg GUARD_OFF b99e4db9",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if wanted not in (\"space\", \"dhw\") or current is None or current == wanted:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.e54ba5a2.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.e54ba5a2.json
new file mode 100644
index 0000000000..fac01eb33b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.e54ba5a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg GUARD_OFF e54ba5a2",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if 0.0 <= age_min < keep or _kept_minutes(legs, start, now, wanted) < need:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.6d1f537b.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.6d1f537b.json
new file mode 100644
index 0000000000..3c21372353
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.6d1f537b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg RETURN_DEL 6d1f537b",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return wanted",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.BOOLOP.c9a79694.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.BOOLOP.c9a79694.json
new file mode 100644
index 0000000000..0aa3697696
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.BOOLOP.c9a79694.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_minutes BOOLOP c9a79694",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if at + minutes > 0.0 and leg not in (duty, \"idle\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if at + minutes > 0.0 or leg not in (duty, \"idle\"):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CLAMP_DROP.c344d965.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CLAMP_DROP.c344d965.json
new file mode 100644
index 0000000000..648a967d6f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CLAMP_DROP.c344d965.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_minutes CLAMP_DROP c344d965",
+  "killed_by": "tests/features_plan.py",
+  "old": "            return max(at, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (at)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CMP_BOUND.c9a79694.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CMP_BOUND.c9a79694.json
new file mode 100644
index 0000000000..28d56ea43d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CMP_BOUND.c9a79694.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_minutes CMP_BOUND c9a79694",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if at + minutes > 0.0 and leg not in (duty, \"idle\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if at + minutes >= 0.0 and leg not in (duty, \"idle\"):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.GUARD_OFF.c9a79694.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.GUARD_OFF.c9a79694.json
new file mode 100644
index 0000000000..9ff56e8fbc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.GUARD_OFF.c9a79694.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_minutes GUARD_OFF c9a79694",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if at + minutes > 0.0 and leg not in (duty, \"idle\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.RETURN_DEL.1c1d953a.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.RETURN_DEL.1c1d953a.json
new file mode 100644
index 0000000000..95a9b682f4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.RETURN_DEL.1c1d953a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_minutes RETURN_DEL 1c1d953a",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return math.inf",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_plan_legs.RETURN_DEL.f5595c1d.json b/tests/mutation_ledger/killed_by/duty_switch.py/_plan_legs.RETURN_DEL.f5595c1d.json
new file mode 100644
index 0000000000..567beb4c63
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_plan_legs.RETURN_DEL.f5595c1d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_plan_legs RETURN_DEL f5595c1d",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return duty_legs.plan_legs(space, dhw, getattr(result, \"duty_floor_kw\", None), rule, step_min)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.CMP_BOUND.5bea58be.json b/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.CMP_BOUND.5bea58be.json
deleted file mode 100644
index 74e43e4a49..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.CMP_BOUND.5bea58be.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:both_step_duty CMP_BOUND 5bea58be",
-  "killed_by": "tests/features.py",
-  "old": "    return legs[0][0] if now - start < timedelta(minutes=legs[0][1]) else legs[-1][0]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return legs[0][0] if now - start <= timedelta(minutes=legs[0][1]) else legs[-1][0]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.RETURN_DEL.5bea58be.json b/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.RETURN_DEL.5bea58be.json
deleted file mode 100644
index 84168efae5..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.RETURN_DEL.5bea58be.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:both_step_duty RETURN_DEL 5bea58be",
-  "killed_by": "tests/features.py",
-  "old": "    return legs[0][0] if now - start < timedelta(minutes=legs[0][1]) else legs[-1][0]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json
new file mode 100644
index 0000000000..710e072654
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:leg_rule RETURN_DEL b1af03d9",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return duty_legs.entry_rule(split, cfg, rec.solve_before)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/note_mode_write.GUARD_OFF.5fb1e141.json b/tests/mutation_ledger/killed_by/duty_switch.py/note_mode_write.GUARD_OFF.5fb1e141.json
new file mode 100644
index 0000000000..572927bd57
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/note_mode_write.GUARD_OFF.5fb1e141.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:note_mode_write GUARD_OFF 5fb1e141",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if rec.leg is None or rec.leg[0] != new:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.c60f412a.json b/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.c60f412a.json
deleted file mode 100644
index 133b5c0dd5..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.c60f412a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:planner_fields RETURN_DEL c60f412a",
-  "killed_by": "tests/features.py",
-  "old": "    return (rec.learner if rec is not None else DutySwitchLearner()).config_fields()",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.ed8dcb9a.json b/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.ed8dcb9a.json
new file mode 100644
index 0000000000..46eb24acd1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.ed8dcb9a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:planner_fields RETURN_DEL ed8dcb9a",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return _fields(_RECORDS.get(coord), cfg)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.BOOLOP.821919d0.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.BOOLOP.821919d0.json
new file mode 100644
index 0000000000..4f0d2d2df9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.BOOLOP.821919d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg BOOLOP 821919d0",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if rec.order is not None and rec.order[0] == start:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if rec.order is not None or rec.order[0] == start:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.CMP_BOUND.d5548b0f.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.CMP_BOUND.d5548b0f.json
new file mode 100644
index 0000000000..4ef588a5c1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.CMP_BOUND.d5548b0f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg CMP_BOUND d5548b0f",
+  "killed_by": "tests/features_plan.py",
+  "old": "        duty = legs[i][0][0] if now - start < timedelta(minutes=legs[i][0][1]) else legs[i][-1][0]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`duty = legs[i][0][0] if now - start <= timedelta(minutes=legs[i][0][1]) else legs[i][-1][0]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.560bc44e.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.09beccc9.json
similarity index 60%
rename from tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.560bc44e.json
rename to tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.09beccc9.json
index 7daa2286d9..4c78f659c5 100644
--- a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.560bc44e.json
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.09beccc9.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:both_step_duty GUARD_OFF 560bc44e",
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg GUARD_OFF 09beccc9",
   "killed_by": "tests/features.py",
-  "old": "        if rec.order is None or rec.order[0] != start:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "old": "    if duty == \"both\" and rec.loaded and (rec.order is None or rec.order[0] != start):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.fa002675.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.821919d0.json
similarity index 66%
rename from tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.fa002675.json
rename to tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.821919d0.json
index 5a625d6948..13e0dc486f 100644
--- a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.fa002675.json
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.821919d0.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:both_step_duty GUARD_OFF fa002675",
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg GUARD_OFF 821919d0",
   "killed_by": "tests/features.py",
-  "old": "    if rec.loaded:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+  "old": "    if rec.order is not None and rec.order[0] == start:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.c2e70124.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.c2e70124.json
new file mode 100644
index 0000000000..ec2f602c66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.c2e70124.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg GUARD_OFF c2e70124",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if duty == \"both\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=23. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.2b970c16.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.2b970c16.json
new file mode 100644
index 0000000000..d559c8cb80
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.2b970c16.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg RETURN_DEL 2b970c16",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return _kept_leg(rec, duty, now, rule, legs[i:], start)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=69. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.BOOLOP.2a3fd227.json b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.BOOLOP.2a3fd227.json
new file mode 100644
index 0000000000..321b39b674
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.BOOLOP.2a3fd227.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entry_config.py:_leg_minutes BOOLOP 2a3fd227",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return minutes if minutes is not None and 0.0 <= minutes <= PLAN_STEP_MINUTES else default",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return minutes if minutes is not None or 0.0 <= minutes <= PLAN_STEP_MINUTES else default`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.CMP_BOUND.2a3fd227.json b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.CMP_BOUND.2a3fd227.json
new file mode 100644
index 0000000000..fc50fba524
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.CMP_BOUND.2a3fd227.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entry_config.py:_leg_minutes CMP_BOUND 2a3fd227",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return minutes if minutes is not None and 0.0 <= minutes <= PLAN_STEP_MINUTES else default",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return minutes if minutes is not None and 0.0 < minutes <= PLAN_STEP_MINUTES else default`) took tests/features.py from rc=0 failed=0 to rc=1 failed=31. Each of the 2 sites under this anchor was killed. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.RETURN_DEL.2a3fd227.json b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.RETURN_DEL.2a3fd227.json
new file mode 100644
index 0000000000..9d41132ba7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.RETURN_DEL.2a3fd227.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entry_config.py:_leg_minutes RETURN_DEL 2a3fd227",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return minutes if minutes is not None and 0.0 <= minutes <= PLAN_STEP_MINUTES else default",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.GUARD_OFF.0907c89f.json b/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.GUARD_OFF.0907c89f.json
new file mode 100644
index 0000000000..0a8fea4742
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.GUARD_OFF.0907c89f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/grid_fee.py:valid_months_spec GUARD_OFF 0907c89f",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if chunk.strip():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.RETURN_DEL.80a0007e.json b/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.RETURN_DEL.80a0007e.json
new file mode 100644
index 0000000000..07470d0dfa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.RETURN_DEL.80a0007e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/grid_fee.py:valid_months_spec RETURN_DEL 80a0007e",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return True",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=14."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_stop_availability.GUARD_OFF.1bb04241.json b/tests/mutation_ledger/killed_by/optimizer.py/_stop_availability.GUARD_OFF.1bb04241.json
deleted file mode 100644
index 1c267e14ee..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_stop_availability.GUARD_OFF.1bb04241.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_stop_availability GUARD_OFF 1bb04241",
-  "killed_by": "tests/plan_view.py",
-  "old": "    if stops is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.5ba171ad.json b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.5ba171ad.json
new file mode 100644
index 0000000000..e8838dc8e6
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.5ba171ad.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CLAMP_DROP 5ba171ad",
+  "old": "    codes = np.where(known >= 0, np.take_along_axis(codes, np.maximum(known, 0), axis=-1), before)",
+  "reason": "Equivalent (CLAMP_DROP, `np.maximum(known, 0)` to `known`). `known` is -1 only before the first slot with a mode; there np.take_along_axis reads index -1 (numpy wraps it to the last slot, a valid read) and np.where discards that read for `before` under `known >= 0`. The clamp only keeps the index non-negative for a value no output uses. Measured by the #3869 round-4 fixer: the mutant SURVIVED the R11-OWNER-MODE-LEGS block of tests/features.py (24 checks) beside five killed mutants of the same drive, and a differential probe of plan_legs and availability, original against mutant, over 3000 seeded random plans (1-8 steps, both leg orders, extra None/0.5/2/5, minimums 0-45 min, before IDLE/SPACE/DHW, lost 0/0.1/0.5) found 0 differing outputs.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.66bb4d09.json b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.66bb4d09.json
new file mode 100644
index 0000000000..d2dfb0ad31
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.66bb4d09.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CLAMP_DROP 66bb4d09",
+  "old": "    left = np.where(s_idx > 0, np.take_along_axis(codes, np.maximum(s_idx - 1, 0), axis=-1), before)",
+  "reason": "Equivalent (CLAMP_DROP, `np.maximum(s_idx - 1, 0)` to `s_idx - 1`). `s_idx - 1` is -1 only for a run starting at slot 0; numpy wraps the read to the last slot and np.where discards it for `before` under `s_idx > 0`. The clamp only keeps the index non-negative for a value no output uses. Measured by the #3869 round-4 fixer: the mutant SURVIVED the R11-OWNER-MODE-LEGS block of tests/features.py (24 checks) beside five killed mutants of the same drive, and a differential probe of plan_legs and availability, original against mutant, over 3000 seeded random plans (1-8 steps, both leg orders, extra None/0.5/2/5, minimums 0-45 min, before IDLE/SPACE/DHW, lost 0/0.1/0.5) found 0 differing outputs.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CMP_BOUND.a4744748.json b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CMP_BOUND.a4744748.json
new file mode 100644
index 0000000000..d592de728e
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CMP_BOUND.a4744748.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CMP_BOUND a4744748",
+  "old": "    right = np.where(e_idx < idx[-1], np.take_along_axis(codes, np.minimum(e_idx + 1, idx[-1]), axis=-1), IDLE)",
+  "reason": "Equivalent (CMP_BOUND, `e_idx < idx[-1]` to `<=`). The mutant gives the plan's last run its own code as its right neighbour instead of IDLE. `right` is read only by R2's sandwich test, `two & ... & (right[..., s_slot] == DHW)`, and the slot it reads there is a split step's heating slot, whose run is SPACE; its own code is never DHW, so the test is false under both, as it is for IDLE. Measured by the #3869 round-4 fixer: the mutant SURVIVED the R11-OWNER-MODE-LEGS block of tests/features.py (24 checks) beside five killed mutants of the same drive, and a differential probe of plan_legs and availability, original against mutant, over 3000 seeded random plans (1-8 steps, both leg orders, extra None/0.5/2/5, minimums 0-45 min, before IDLE/SPACE/DHW, lost 0/0.1/0.5) found 0 differing outputs.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/duty_legs.py/_with_minimums.CMP_BOUND.a257ad19.json b/tests/mutation_ledger/survivor_triage/duty_legs.py/_with_minimums.CMP_BOUND.a257ad19.json
new file mode 100644
index 0000000000..e83ba9f24f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/duty_legs.py/_with_minimums.CMP_BOUND.a257ad19.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums CMP_BOUND a257ad19",
+  "old": "        short = two & (dhw_run < dhw_min)",
+  "reason": "Equivalent (CMP_BOUND, `dhw_run < dhw_min` to `<=`). A hot-water run exactly at its minimum becomes `short` with `longer = dhw_leg + 0`: lengthening leaves first_min unchanged, and the whole-step test reads `step_minutes - dhw_leg`, the step's own heating leg, which _split and every lengthening keep at SPLIT_MIN_MINUTES or more in a split step (a shorter one is made whole), so it never fires. The only change is that the loop no longer breaks early and runs to its cap of 2n+1 passes with nothing changing. Measured by the #3869 round-4 fixer: the mutant SURVIVED the R11-OWNER-MODE-LEGS block of tests/features.py (24 checks) beside five killed mutants of the same drive, and a differential probe of plan_legs and availability, original against mutant, over 3000 seeded random plans (1-8 steps, both leg orders, extra None/0.5/2/5, minimums 0-45 min, before IDLE/SPACE/DHW, lost 0/0.1/0.5) found 0 differing outputs.",
+  "verdict": "equivalent"
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index 051f88b068..86a13816d9 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -422,6 +422,9 @@ from .const import (
     CONF_PUMP_DUTY_MODE,
     DEFAULT_PUMP_DUTY_MODE,
     PUMP_DUTY_MODES,
+    CONF_MODE_LEG_HEAT_MIN_MINUTES,
+    CONF_MODE_LEG_DHW_MIN_MINUTES,
+    DEFAULT_MODE_LEG_MIN_MINUTES,
     CONF_SPACE_HYSTERESIS_ENTITY,
     CONF_DHW_HYSTERESIS_ENTITY,
     CONF_MOLD_GUARD_ENABLED,
@@ -476,6 +479,7 @@ from .inputs import number_reading
 from . import (
     comfort_band,
     device_prefill,
+    duty_legs,
     grid_fee,
     mixing_valve,
     modbus_prefill,
@@ -1109,20 +1113,6 @@ def _dhw_legionella_warning(
     }
 
 
-def _valid_months_spec(spec: Any) -> bool:
-    """Whether a #13 month-mask spec parses; empty means every month."""
-    text = str(spec or "").strip()
-    if not text:
-        return True
-    try:
-        for chunk in text.replace(";", ",").split(","):
-            if chunk.strip():
-                grid_fee.parse_month_range(chunk)
-    except grid_fee.GridFeeError:
-        return False
-    return True
-
-
 def _entity_of(
     domain: str | list[str], device_class: str | None = None
 ) -> selector.EntitySelector:
@@ -1766,6 +1756,8 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     # -- entities_pump
     _F("entities_pump", CONF_HEAT_PUMP_MODE_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_MODE_ENTITY]))),
     _F("entities_pump", CONF_PUMP_DUTY_MODE, DEFAULT_PUMP_DUTY_MODE, _select(list(PUMP_DUTY_MODES), 'pump_duty_mode')),
+    *(_F("entities_pump", key, DEFAULT_MODE_LEG_MIN_MINUTES, _number(0, duty_legs.LEG_MIN_MAX_MINUTES, 1, 'min'))
+      for key in (CONF_MODE_LEG_HEAT_MIN_MINUTES, CONF_MODE_LEG_DHW_MIN_MINUTES)),
     # The pump's own start hysteresis per duty: one picker each, a number or a sensor.
     *(
         _F("entities_pump", key, _STORED, _entity_of(['sensor', 'number', 'input_number']))
@@ -4012,7 +4004,7 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
         self, submit: dict[str, Any], _current: dict[str, Any]
     ) -> dict[str, str]:
         errors: dict[str, str] = {}
-        if not _valid_months_spec(submit.get(CONF_PEAK_TARIFF_MONTHS, "")):
+        if not grid_fee.valid_months_spec(submit.get(CONF_PEAK_TARIFF_MONTHS, "")):
             errors[CONF_PEAK_TARIFF_MONTHS] = "invalid_peak_months"
         if not is_valid_spec(submit.get(CONF_PEAK_TARIFF_HOURS, "")):
             errors[CONF_PEAK_TARIFF_HOURS] = "invalid_peak_hours"
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 70cf88588b..a9d9228ef2 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1083,6 +1083,12 @@ DEFAULT_DHW_DISINFECTION_MODE: Final = "observe"
 CONF_PUMP_DUTY_MODE: Final = "pump_duty_mode"
 DEFAULT_PUMP_DUTY_MODE: Final = "off"
 PUMP_DUTY_MODES: Final = ("off", "observe", "control")
+#: The shortest heating leg between two hot-water legs and the shortest
+#: hot-water leg the arbiter serves and the planner prices, minutes, 0 off
+#: (duty_legs.LegRule; tvofi, 2026-11-22: "as settings, default 10 min").
+CONF_MODE_LEG_HEAT_MIN_MINUTES: Final = "mode_leg_heat_min_minutes"
+CONF_MODE_LEG_DHW_MIN_MINUTES: Final = "mode_leg_dhw_min_minutes"
+DEFAULT_MODE_LEG_MIN_MINUTES: Final = 10.0
 #: The pump's own start hysteresis per duty, K, read from an entity as a
 #: temperature difference (``inputs.read_temperature_delta_k``) with no age
 #: gate: a setting changes only when someone changes it. Hot water: the pump
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 04736b2307..dc9a582876 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -6241,7 +6241,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             price_risk_lambda=ctx._config.price_risk_lambda,
             baseline_load_kw=self._baseline_house_load(n_steps),
             cycling_cost=self._effective_cycling_cost(),
-            **duty_switch.planner_fields(self),
+            **duty_switch.planner_fields(self, ctx._config),
             # The optimizer prices surplus consumption at this; an
             # entity-supplied compensation can change between runs.
             pv_export_price=self._pv_export_price(),
diff --git a/custom_components/heatpump_optimizer/duty_legs.py b/custom_components/heatpump_optimizer/duty_legs.py
index fca775ddef..896b499d32 100644
--- a/custom_components/heatpump_optimizer/duty_legs.py
+++ b/custom_components/heatpump_optimizer/duty_legs.py
@@ -21,11 +21,12 @@ hot water)``.
 from __future__ import annotations
 
 import math
-from typing import Any
+from typing import Any, NamedTuple
 
 import numpy as np
 
 from .batchmath import AFTER as _AFTER, BEFORE as _BEFORE, row_sums
+from .const import finite_float
 from .plan_step import PLAN_STEP_MINUTES
 from .thermal_model import MIN_RUNNING_DRAW_KW
 
@@ -36,19 +37,45 @@ SPLIT_MIN_MINUTES = 5.0
 #: Leg codes of :func:`leg_ends`.
 IDLE, SPACE, DHW = 0, 1, 2
 
-#: How a both step is served: the duty served first, and the minutes past
-#: :data:`SPLIT_MIN_MINUTES` the second share must reach to be served when
-#: the switch into it stops the compressor (``None``: it is never merged).
-LegRule = tuple[str, "float | None"]
+#: The longest minimum leg: one plan step. Whole steps are never shorter, so
+#: only a split step can make a short leg and the rule reads adjacent steps.
+LEG_MIN_MAX_MINUTES = PLAN_STEP_MINUTES
+
+
+class LegRule(NamedTuple):
+    """How a both step is served, and the shortest legs (R11-OWNER-MODE-LEGS).
+
+    ``first`` is the duty served first; ``extra`` the minutes past
+    :data:`SPLIT_MIN_MINUTES` the second share must reach to be served when
+    the switch into it stops the compressor (``None``: it is never merged).
+    ``heat_min`` and ``dhw_min`` are the shortest heating leg between two
+    hot-water legs and the shortest hot-water leg, in minutes, 0 off;
+    ``before`` is the leg code the pump is in as the plan starts, step 0's
+    left neighbour.
+    """
+
+    first: str
+    extra: float | None
+    heat_min: float = 0.0
+    dhw_min: float = 0.0
+    before: int = IDLE
+
+
 #: The legs of one step, in order, each with its minutes.
 Legs = tuple[tuple[str, float], ...]
-#: The rule with no learned stop: hot water first, never merged.
-DEFAULT_RULE: LegRule = ("dhw", None)
+#: The rule with no learned stop and no minimum leg: hot water first, never merged.
+DEFAULT_RULE = LegRule("dhw", None)
+_NAMES = {IDLE: "idle", SPACE: "space", DHW: "dhw"}
+
+
+def leg_minimum(minutes: Any) -> float:
+    """A minimum leg in ``[0, LEG_MIN_MAX_MINUTES]``; anything not a finite number is 0, off."""
+    value = finite_float(minutes)
+    return 0.0 if value is None else min(max(value, 0.0), LEG_MIN_MAX_MINUTES)
 
 
 def leg_rule(
-    stop_probability: tuple[float, float],
-    off_seconds: tuple[float, float],
+    stop_probability: tuple[float, float], off_seconds: tuple[float, float],
     unlatched: tuple[bool, bool] = (False, False),
 ) -> LegRule:
     """The leg order and whole-step rule of a both step, from the per-direction pairs.
@@ -63,40 +90,24 @@ def leg_rule(
     :data:`SPLIT_MIN_MINUTES` plus that direction's off time goes to the
     first duty when the next step serves the second. Its delivery then moves
     one step and is not dropped. With no latched stop this is
-    :data:`DEFAULT_RULE`.
+    :data:`DEFAULT_RULE`; :func:`entry_rule` adds the minimum legs.
     """
     stops = [p > 0 and not free for p, free in zip(stop_probability, unlatched)]
     first = "space" if stops[0] and not stops[1] else "dhw"
     into = 0 if first == "dhw" else 1
-    return first, (off_seconds[into] / 60.0 if stops[into] else None)
+    return LegRule(first, off_seconds[into] / 60.0 if stops[into] else None)
 
 
-def both_step_legs(
-    space_kw: float,
-    dhw_kw: float,
-    step_minutes: float = PLAN_STEP_MINUTES,
-    rule: LegRule = DEFAULT_RULE,
-    next_duty: str | None = None,
-) -> Legs:
-    """The legs of a step both circuits run in, in order, each with its minutes.
-
-    Hot water's share is the step's hot-water power over its total (tvofi,
-    2026-09-27); a share under :data:`SPLIT_MIN_MINUTES` on either side
-    collapses the step onto the other duty. Otherwise ``rule``
-    (:func:`leg_rule`) orders the legs, and merges them onto the first where
-    ``next_duty``, the next step's duty, serves the second.
+def entry_rule(split: LegRule, cfg: Any, before: int) -> LegRule:
+    """``split`` with the entry's minimum legs and ``before``, the leg the pump is in as the plan starts.
+
+    The one reading of ``cfg.mode_leg_heat_min_minutes`` and
+    ``cfg.mode_leg_dhw_min_minutes`` the arbiter (``duty_switch.leg_rule``)
+    and the planner (``optimizer._leg_rule``) share, so the legs a solve
+    prices are the legs the arbiter serves.
     """
-    dhw_min = step_minutes * dhw_kw / (space_kw + dhw_kw)
-    if dhw_min < SPLIT_MIN_MINUTES:
-        return (("space", step_minutes),)
-    if step_minutes - dhw_min < SPLIT_MIN_MINUTES:
-        return (("dhw", step_minutes),)
-    first, extra = rule
-    second = "space" if first == "dhw" else "dhw"
-    first_min = dhw_min if first == "dhw" else step_minutes - dhw_min
-    if extra is not None and next_duty in (second, "both") and step_minutes - first_min < SPLIT_MIN_MINUTES + extra:
-        return ((first, step_minutes),)
-    return ((first, first_min), (second, step_minutes - first_min))
+    return split._replace(heat_min=leg_minimum(cfg.mode_leg_heat_min_minutes),
+                          dhw_min=leg_minimum(cfg.mode_leg_dhw_min_minutes), before=before)
 
 
 def _runs(kw: np.ndarray, floor: float | None) -> np.ndarray:
@@ -105,43 +116,137 @@ def _runs(kw: np.ndarray, floor: float | None) -> np.ndarray:
     return on if floor is None else on & ~(kw < floor)
 
 
-def leg_ends(
-    space_kw: Any,
-    dhw_kw: Any,
-    floor: float | None = None,
-    step_minutes: float = PLAN_STEP_MINUTES,
-    rule: LegRule = DEFAULT_RULE,
-) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
-    """Per step: the first leg, the last leg, and whether the step has two.
-
-    The arbiter's rule elementwise: ``step_duty`` reads each circuit alone
-    against the plan's ``floor``, and a both step splits by
-    :func:`both_step_legs` under ``rule``, the next step's duty read from the
-    plan itself (none after the last). ``space_kw`` may be a ``[B, n]`` batch
-    against one ``[n]`` hot-water plan.
-    """
-    space = np.asarray(space_kw, dtype=float)
-    dhw = np.asarray(dhw_kw, dtype=float)
+def _split(
+    space: np.ndarray, dhw: np.ndarray, floor: float | None, step_minutes: float, rule: LegRule,
+) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
+    """Per step, before the minimum legs: first leg, last leg, two legs, the first leg's minutes."""
     s_on, d_on = _runs(space, floor), _runs(dhw, floor)
     both = s_on & d_on
     dhw_min = step_minutes * dhw / np.where(both, space + dhw, 1.0)
     to_space = both & (dhw_min < SPLIT_MIN_MINUTES)
     to_dhw = both & ~to_space & (step_minutes - dhw_min < SPLIT_MIN_MINUTES)
     split = both & ~to_space & ~to_dhw
-    first, extra = rule
-    lead, trail = (DHW, SPACE) if first == "dhw" else (SPACE, DHW)
+    lead, trail = (DHW, SPACE) if rule.first == "dhw" else (SPACE, DHW)
     whole = np.zeros(split.shape, dtype=bool)
-    if extra is not None:
-        second_on, second_min = (s_on, step_minutes - dhw_min) if first == "dhw" else (d_on, dhw_min)
+    if rule.extra is not None:
+        second_on, second_min = (s_on, step_minutes - dhw_min) if rule.first == "dhw" else (d_on, dhw_min)
         next_second = np.zeros(np.shape(second_on), dtype=bool)
         next_second[..., :-1] = second_on[..., 1:]
-        whole = split & next_second & (second_min < SPLIT_MIN_MINUTES + extra)
+        whole = split & next_second & (second_min < SPLIT_MIN_MINUTES + rule.extra)
     two = split & ~whole
     single = np.where(
         (s_on & ~d_on) | to_space | (whole & (lead == SPACE)), SPACE,
         np.where((d_on & ~s_on) | to_dhw | (whole & (lead == DHW)), DHW, IDLE),
     )
-    return np.where(two, lead, single), np.where(two, trail, single), two
+    first_min = np.where(two, dhw_min if lead == DHW else step_minutes - dhw_min, step_minutes)
+    return np.where(two, lead, single), np.where(two, trail, single), two, first_min
+
+
+def _mode_runs(
+    first: np.ndarray, last: np.ndarray, two: np.ndarray, first_min: np.ndarray, before: int, step_minutes: float,
+) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
+    """Per leg slot (two per step): its run's minutes, the code left of the run, the code right of it.
+
+    A run is mode time: an idle step writes no mode, so it continues the leg
+    before it (``before`` ahead of step 0), and so does a single step's empty
+    second slot. A first run continuing ``before`` is joined to the leg the
+    pump is in, of unknown length (``inf``); nothing is known right of the
+    plan's last run (``IDLE``).
+    """
+    codes = np.stack([first, np.where(two, last, IDLE)], axis=-1).reshape(*first.shape[:-1], -1)
+    minutes = np.stack([first_min, step_minutes - first_min], axis=-1).reshape(codes.shape)
+    idx = np.arange(codes.shape[-1])
+    known = np.maximum.accumulate(np.where(codes != IDLE, idx, -1), axis=-1)
+    codes = np.where(known >= 0, np.take_along_axis(codes, np.maximum(known, 0), axis=-1), before)
+    change, edge = np.diff(codes, axis=-1) != 0, np.ones(codes.shape[:-1] + (1,), dtype=bool)
+    starts, ends = np.concatenate([edge, change], axis=-1), np.concatenate([change, edge], axis=-1)
+    s_idx = np.maximum.accumulate(np.where(starts, idx, 0), axis=-1)
+    e_idx = np.flip(np.minimum.accumulate(np.flip(np.where(ends, idx, idx[-1]), -1), axis=-1), -1)
+    cum = np.concatenate([np.zeros(codes.shape[:-1] + (1,)), np.cumsum(minutes, axis=-1)], axis=-1)
+    run = np.take_along_axis(cum, e_idx + 1, axis=-1) - np.take_along_axis(cum, s_idx, axis=-1)
+    run = np.where((s_idx == 0) & (codes == before), math.inf, run)
+    left = np.where(s_idx > 0, np.take_along_axis(codes, np.maximum(s_idx - 1, 0), axis=-1), before)
+    right = np.where(e_idx < idx[-1], np.take_along_axis(codes, np.minimum(e_idx + 1, idx[-1]), axis=-1), IDLE)
+    return run, left, right
+
+
+def _with_minimums(
+    first: np.ndarray, last: np.ndarray, two: np.ndarray, first_min: np.ndarray, rule: LegRule, step_minutes: float,
+) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
+    """The legs after the minimum-leg rule, to a fixed point.
+
+    R1: a hot-water run shorter than ``dhw_min`` in a split step is lengthened
+    to it, the heating leg shrinking; a heating leg left under
+    :data:`SPLIT_MIN_MINUTES` serves the step whole hot water. R2: a heating
+    run with hot water on both sides and shorter than ``heat_min`` serves its
+    step whole hot water. Both only turn legs into hot water or lengthen it,
+    so the loop ends; one pass is not enough (a merge makes a new sandwich
+    next door), and it is capped at two passes a step.
+    """
+    heat_min, dhw_min = leg_minimum(rule.heat_min), leg_minimum(rule.dhw_min)
+    if not (heat_min > 0 or dhw_min > 0):
+        return first, last, two, first_min
+    lead_dhw = rule.first == "dhw"
+    d_slot = np.arange(first.shape[-1]) * 2 + (0 if lead_dhw else 1)
+    s_slot = d_slot + (1 if lead_dhw else -1)
+    for _ in range(2 * first.shape[-1] + 1):
+        run, left, right = _mode_runs(first, last, two, first_min, rule.before, step_minutes)
+        dhw_run, space_run = run[..., d_slot], run[..., s_slot]
+        dhw_leg = first_min if lead_dhw else step_minutes - first_min
+        short = two & (dhw_run < dhw_min)
+        longer = dhw_leg + (dhw_min - dhw_run)
+        sandwich = two & (space_run < heat_min) & (left[..., s_slot] == DHW) & (right[..., s_slot] == DHW)
+        whole = (short & (step_minutes - longer < SPLIT_MIN_MINUTES)) | sandwich
+        lengthen = short & ~whole
+        if not (whole.any() or lengthen.any()):
+            break
+        first, last, two = np.where(whole, DHW, first), np.where(whole, DHW, last), two & ~whole
+        stretched = np.where(lengthen, longer if lead_dhw else step_minutes - longer, first_min)
+        first_min = np.where(whole, step_minutes, stretched)
+    return first, last, two, first_min
+
+
+def _legs(
+    space_kw: Any, dhw_kw: Any, floor: float | None, step_minutes: float, rule: LegRule,
+) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
+    """:func:`_split` then :func:`_with_minimums`: the legs the arbiter serves."""
+    space, rule = np.asarray(space_kw, dtype=float), LegRule(*rule)
+    dhw = np.broadcast_to(np.asarray(dhw_kw, dtype=float), space.shape)
+    return _with_minimums(*_split(space, dhw, floor, step_minutes, rule), rule, step_minutes)
+
+
+def leg_ends(
+    space_kw: Any,
+    dhw_kw: Any,
+    floor: float | None = None,
+    step_minutes: float = PLAN_STEP_MINUTES,
+    rule: LegRule = DEFAULT_RULE,
+) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
+    """Per step: the first leg, the last leg, and whether the step has two.
+
+    The arbiter's rule elementwise. ``step_duty`` reads each circuit alone
+    against the plan's ``floor``. A both step's hot-water share is its
+    hot-water power over its total (tvofi, 2026-09-27); a share under
+    :data:`SPLIT_MIN_MINUTES` on either side collapses the step onto the
+    other duty. ``rule`` orders the legs, merges them onto the first where
+    the next step serves the second, and applies the minimum legs.
+    ``space_kw`` may be a ``[B, n]`` batch against one ``[n]`` hot-water plan.
+    """
+    first, last, two, _first_min = _legs(space_kw, dhw_kw, floor, step_minutes, rule)
+    return first, last, two
+
+
+def plan_legs(
+    space_kw: Any, dhw_kw: Any, floor: float | None = None, rule: LegRule = DEFAULT_RULE,
+    step_minutes: float = PLAN_STEP_MINUTES,
+) -> tuple[Legs, ...]:
+    """Each step's legs of one plan, in order, each with its minutes: :func:`leg_ends` as legs."""
+    first, last, two, first_min = _legs(space_kw, dhw_kw, floor, step_minutes, rule)
+    return tuple(
+        ((_NAMES[int(f)], float(m)), (_NAMES[int(l)], step_minutes - float(m))) if t
+        else ((_NAMES[int(f)], float(step_minutes)),)
+        for f, l, t, m in zip(first, last, two, first_min)
+    )
 
 
 def priced_pair(values: Any, upper: float = math.inf) -> tuple[float, float]:
@@ -226,29 +331,44 @@ def lost_share(
     return min(1.0, stop_probability[0] * off_seconds[0] / (step_minutes * 60.0))
 
 
+def _space_minutes(first: np.ndarray, two: np.ndarray, first_min: np.ndarray, step_minutes: float) -> np.ndarray:
+    """Per step, the minutes its legs serve heating."""
+    return np.where(two, np.where(first == SPACE, first_min, step_minutes - first_min),
+                    np.where(first == SPACE, step_minutes, 0.0))
+
+
 def availability(
     space_start_kw: np.ndarray,
     dhw_kw: np.ndarray,
     lost: float,
     floor: float | None = None,
     rule: LegRule = DEFAULT_RULE,
+    step_minutes: float = PLAN_STEP_MINUTES,
 ) -> np.ndarray | None:
-    """Per step, the share of it the compressor can run after a priced stop.
-
-    One step is charged per hot-water block end: the step holding the heating
-    leg that follows the hot-water leg in ``space_start_kw`` under ``rule``, the profile the
-    solve starts from, because which step that is is the solve's own variable.
-    ``None`` when nothing is charged, so the caller makes today's calls on
-    today's arrays instead of multiplying by ones.
+    """Per step, the share of it heating can run: less a priced stop, less what the minimum legs moved.
+
+    One step is charged ``lost`` per hot-water block end: the step holding
+    the heating leg that follows the hot-water leg in ``space_start_kw``
+    under ``rule``, the profile the solve starts from, because which step that
+    is is the solve's own variable. The minimum legs move a step's heating
+    minutes to hot water at its fixed draw (R11-OWNER-MODE-LEGS), so the
+    house gets fewer: those minutes over the step come off it too. ``None``
+    when nothing is charged, so the caller makes today's calls on today's
+    arrays instead of multiplying by ones.
     """
-    if not lost > 0:
-        return None
-    first, last, two = leg_ends(space_start_kw, dhw_kw, floor, rule=rule)
+    space, rule = np.asarray(space_start_kw, dtype=float), LegRule(*rule)
+    dhw = np.asarray(dhw_kw, dtype=float)
+    split = _split(space, dhw, floor, step_minutes, rule)
+    first, last, two, first_min = _with_minimums(*split, rule, step_minutes)
+    moved = (_space_minutes(split[0], split[2], split[3], step_minutes)
+             - _space_minutes(first, two, first_min, step_minutes)) / step_minutes
     charged = two & (first == DHW)
     charged[1:] |= (last[:-1] == DHW) & (first[1:] == SPACE)
-    if not charged.any():
+    charged &= lost > 0
+    if not (charged.any() or (moved > 0).any()):
         return None
-    return np.where(charged, 1.0 - lost, 1.0)
+    avail: np.ndarray = np.clip(1.0 - moved - np.where(charged, lost, 0.0), 0.0, 1.0)
+    return avail
 
 
 def space_headroom(
diff --git a/custom_components/heatpump_optimizer/duty_switch.py b/custom_components/heatpump_optimizer/duty_switch.py
index ee7c06f34b..70c9c98a24 100644
--- a/custom_components/heatpump_optimizer/duty_switch.py
+++ b/custom_components/heatpump_optimizer/duty_switch.py
@@ -7,7 +7,7 @@ return the hot-water leg has just heated. Whether it does, and for how long
 the pump then stays off, is learned per install and per direction. It is
 recorded, persisted and published on the compressor-starts sensor. Its
 latches are read twice, through one leg rule: the arbiter's split of a both
-step (:func:`both_step_duty`, part B) and the planner (:func:`planner_fields`),
+step (:func:`served_leg`, part B) and the planner (:func:`planner_fields`),
 which prices the switch through ``duty_legs``; both feed
 ``duty_legs.leg_rule`` the same pairs and unlatched mask
 (:meth:`DutySwitchLearner.split`), so the plan prices the legs the arbiter
@@ -470,6 +470,13 @@ class _Record:
     order: tuple[datetime, duty_legs.Legs] | None = None
     #: Whether the compressor ran as the last scheduled solve started (:func:`running_now`).
     solved_running: bool = False
+    #: The landed mode the pump is in, since when, and the mode before it: the
+    #: one record of mode legs (R11-OWNER-MODE-LEGS), heard from every landed
+    #: mode write and kept in memory only, so a restart holds nothing.
+    leg: tuple[Any, datetime, Any] | None = None
+    #: The leg code the last solve started in (:func:`planner_fields`): its
+    #: plan's step 0 has that on its left, for the arbiter as for the planner.
+    solve_before: int = duty_legs.IDLE
 
     def feed(self, edge: tuple[datetime, bool | None] | None) -> None:
         """Hand a confirmed edge, if any, to the learner."""
@@ -504,7 +511,9 @@ def detach(coord: Any) -> None:
 
 
 def note_mode_write(rec: _Record, when: datetime, old: Any, new: Any, ctx: SwitchContext) -> None:
-    """The arbiter's mode write landed. A report before the load is dropped."""
+    """The arbiter's mode write landed: a new leg if the mode moved. A report before the load is learned from by nothing."""
+    if rec.leg is None or rec.leg[0] != new:
+        rec.leg = (new, when, old if rec.leg is None else rec.leg[0])
     if not rec.loaded:
         return
     running = running_signal.running_now(rec.signal) is True
@@ -548,21 +557,80 @@ def starts_attributes(coord: Any) -> dict[str, float]:
     return (rec.learner if rec is not None else DutySwitchLearner()).published(dt_util.now())
 
 
-def both_step_duty(rec: _Record, start: datetime, now: datetime, space_kw: float, dhw_kw: float,
-                   step_min: float, next_duty: str | None) -> str:
-    """The duty the both step starting at ``start`` serves at ``now``: its
-    first leg for that leg's minutes, then its last, the legs being
-    ``duty_legs.both_step_legs`` under :meth:`DutySwitchLearner.split`, decided
-    once per step, of a step ``step_min`` long. A record not yet loaded splits by ``duty_legs.DEFAULT_RULE``,
-    as before the learner existed, and latches nothing."""
-    if rec.loaded:
-        if rec.order is None or rec.order[0] != start:
-            rec.order = (start, duty_legs.both_step_legs(space_kw, dhw_kw, step_min, rec.learner.split(),
-                                                         next_duty=next_duty))
-        legs = rec.order[1]
-    else:
-        legs = duty_legs.both_step_legs(space_kw, dhw_kw, step_min)
-    return legs[0][0] if now - start < timedelta(minutes=legs[0][1]) else legs[-1][0]
+_LEG_CODE = {pump_mode.MODE_HEAT: duty_legs.SPACE, pump_mode.MODE_DHW: duty_legs.DHW}
+
+
+def leg_rule(rec: _Record, cfg: Any) -> duty_legs.LegRule:
+    """The rule a pass serves legs by: :meth:`DutySwitchLearner.split`, or
+    ``duty_legs.DEFAULT_RULE`` while the record is not loaded (as before the
+    learner existed), with the entry's minimum legs and the last solve's left
+    neighbour, so arbiter and planner read one rule."""
+    split = rec.learner.split() if rec.loaded else duty_legs.DEFAULT_RULE
+    return duty_legs.entry_rule(split, cfg, rec.solve_before)
+
+
+def _plan_legs(result: Any, rule: duty_legs.LegRule, step_min: float) -> tuple[duty_legs.Legs, ...]:
+    """Every step's legs of the plan, the hot-water plan padded with zeros to the space one's length."""
+    space = list(result.power_schedule or [])
+    dhw = (list(getattr(result, "dhw_power_schedule", None) or []) + [0.0] * len(space))[:len(space)]
+    return duty_legs.plan_legs(space, dhw, getattr(result, "duty_floor_kw", None), rule, step_min)
+
+
+def served_leg(rec: _Record, result: Any, i: int, duty: str | None, now: datetime, cfg: Any,
+               step_min: float) -> str | None:
+    """The duty plan step ``i`` of ``result`` serves at ``now``, ``duty`` being the step's.
+
+    A both step serves its first leg for that leg's minutes, then its last,
+    the legs being ``duty_legs.plan_legs`` under :func:`leg_rule`, decided
+    once per step of ``step_min`` minutes (a record not loaded latches
+    nothing). Then the minimum legs (:func:`_kept_leg`) may keep the leg the
+    pump is in.
+    """
+    start, rule = result.timestamps[i], leg_rule(rec, cfg)
+    legs = _plan_legs(result, rule, step_min)
+    if duty == "both" and rec.loaded and (rec.order is None or rec.order[0] != start):
+        rec.order = (start, legs[i])
+    if rec.order is not None and rec.order[0] == start:
+        legs = (*legs[:i], rec.order[1], *legs[i + 1:])
+    if duty == "both":
+        duty = legs[i][0][0] if now - start < timedelta(minutes=legs[i][0][1]) else legs[i][-1][0]
+    return _kept_leg(rec, duty, now, rule, legs[i:], start)
+
+
+def _kept_leg(rec: _Record, wanted: str | None, now: datetime, rule: duty_legs.LegRule,
+              legs: tuple[duty_legs.Legs, ...], start: datetime) -> str | None:
+    """``wanted``, or the single duty the pump is in while the minimum legs keep it.
+
+    A hot-water leg is kept while younger than ``rule.dhw_min``, and a heating
+    leg entered from hot water while younger than ``rule.heat_min``. Nor is
+    the leg left for a duty the plan (``legs``, from the step starting at
+    ``start``) keeps for less than that duty's minimum. A minimum of 0 keeps
+    nothing. Only a single duty is kept or entered: idle, both and the
+    baseline pass through, and a leg whose age is unknowable (a stamp ahead
+    of now) holds nothing.
+    """
+    if rec.leg is None:
+        return wanted
+    mode, since, previous = rec.leg
+    current = pump_mode.SINGLE_DUTY.get(mode)
+    if wanted not in ("space", "dhw") or current is None or current == wanted:
+        return wanted
+    age_min = utc_elapsed_seconds(now, since) / 60.0
+    keep = rule.dhw_min if current == "dhw" else rule.heat_min if previous == pump_mode.MODE_DHW else 0.0
+    need = rule.dhw_min if wanted == "dhw" else rule.heat_min
+    if 0.0 <= age_min < keep or _kept_minutes(legs, start, now, wanted) < need:
+        return current
+    return wanted
+
+
+def _kept_minutes(legs: tuple[duty_legs.Legs, ...], start: datetime, now: datetime, duty: str) -> float:
+    """Minutes from ``now`` the plan keeps ``duty``, idle continuing it; unbounded past the plan's end."""
+    at = -utc_elapsed_seconds(now, start) / 60.0
+    for leg, minutes in (leg for step in legs for leg in step):
+        if at + minutes > 0.0 and leg not in (duty, "idle"):
+            return max(at, 0.0)
+        at += minutes
+    return math.inf
 
 
 def running_now(rec: _Record, action: Any) -> bool:
@@ -584,7 +652,20 @@ def running_now(rec: _Record, action: Any) -> bool:
     return running
 
 
-def planner_fields(coord: Any) -> dict[str, tuple[Any, Any]]:
-    """The ``OptimizationConfig`` fields a solve prices a duty switch by; a pump never arbitrated reads zeros."""
-    rec = _RECORDS.get(coord)
-    return (rec.learner if rec is not None else DutySwitchLearner()).config_fields()
+def planner_fields(coord: Any, cfg: Any) -> dict[str, Any]:
+    """The ``OptimizationConfig`` fields a solve prices duty switches and serves legs by (:func:`_fields`)."""
+    return _fields(_RECORDS.get(coord), cfg)
+
+
+def _fields(rec: _Record | None, cfg: Any) -> dict[str, Any]:
+    """The pump's pairs, unlatched mask and minimum legs; a pump never arbitrated reads zero pairs and starts idle.
+
+    The leg the pump is in is kept as the solve's left neighbour
+    (``solve_before``), which the arbiter's :func:`leg_rule` reads back.
+    """
+    fields: dict[str, Any] = (rec.learner if rec is not None else DutySwitchLearner()).config_fields()
+    before = duty_legs.IDLE if rec is None or rec.leg is None else _LEG_CODE.get(rec.leg[0], duty_legs.IDLE)
+    if rec is not None:
+        rec.solve_before = before
+    return {**fields, "mode_leg_heat_min_minutes": cfg.mode_leg_heat_min_minutes,
+            "mode_leg_dhw_min_minutes": cfg.mode_leg_dhw_min_minutes, "duty_leg_before": before}
diff --git a/custom_components/heatpump_optimizer/entry_config.py b/custom_components/heatpump_optimizer/entry_config.py
index 910039de0a..365ee8a8f8 100644
--- a/custom_components/heatpump_optimizer/entry_config.py
+++ b/custom_components/heatpump_optimizer/entry_config.py
@@ -23,6 +23,7 @@ from typing import Any
 from . import mixing_valve
 from . import const
 from .const import FREQ_MODE_CONTROL, FREQ_MODE_OBSERVE, finite_float
+from .plan_step import PLAN_STEP_MINUTES
 
 Parse = Callable[[Any, Any], Any]
 
@@ -105,6 +106,12 @@ def _as_stored(value: Any, default: Any) -> Any:
     return value
 
 
+def _leg_minutes(value: Any, default: float) -> float:
+    """A minimum mode leg within one plan step, else the default (``duty_legs.leg_minimum`` clamps again)."""
+    minutes = finite_float(value)
+    return minutes if minutes is not None and 0.0 <= minutes <= PLAN_STEP_MINUTES else default
+
+
 def _one_of(allowed: Container[str]) -> Parse:
     return lambda value, default: value if value in allowed else default
 
@@ -336,6 +343,8 @@ class EntryConfig(Mapping[str, Any]):
     quiet_off_windows: str = _key("", _spec)
     quiet_silent_windows: str = _key("", _spec)
     pump_duty_mode: str = _key(const.DEFAULT_PUMP_DUTY_MODE, _one_of(frozenset(const.PUMP_DUTY_MODES)))
+    mode_leg_heat_min_minutes: float = _key(const.DEFAULT_MODE_LEG_MIN_MINUTES, _leg_minutes)
+    mode_leg_dhw_min_minutes: float = _key(const.DEFAULT_MODE_LEG_MIN_MINUTES, _leg_minutes)
     silent_mode_windows: Any = _key(const.DEFAULT_SILENT_MODE_WINDOWS, _or_default)
     solar_forecast_source: str = _key(const.DEFAULT_SOLAR_FORECAST_SOURCE, _text)
     solar_location: Any = _key(None, _as_stored)
@@ -388,7 +397,7 @@ class EntryConfig(Mapping[str, Any]):
 #: The parses that read a value they refuse as the key's default, so a refused
 #: stored value and an absent key parse alike.
 _DEFAULTED_NUMBERS: tuple[Parse, ...] = (
-    finite_float, _nonzero_number, _interval_minutes, _lead_minutes, _whole,
+    finite_float, _nonzero_number, _interval_minutes, _lead_minutes, _leg_minutes, _whole,
 )
 
 
diff --git a/custom_components/heatpump_optimizer/grid_fee.py b/custom_components/heatpump_optimizer/grid_fee.py
index 785dfb70fa..5926bbed65 100644
--- a/custom_components/heatpump_optimizer/grid_fee.py
+++ b/custom_components/heatpump_optimizer/grid_fee.py
@@ -141,6 +141,18 @@ def parse_month_range(token: str) -> frozenset[int]:
     return _parse_cyclic_range(token, _MONTHS, 1, 12, "month")
 
 
+def valid_months_spec(spec: Any) -> bool:
+    """Whether a #13 month-mask spec parses; empty means every month."""
+    text = str(spec or "").strip()
+    try:
+        for chunk in text.replace(";", ",").split(","):
+            if chunk.strip():
+                parse_month_range(chunk)
+    except GridFeeError:
+        return False
+    return True
+
+
 def parse_day_range(token: str) -> frozenset[int]:
     """``"Mon-Fri"`` or ``"Sat"`` as the set of ``datetime.weekday()`` values."""
     return _parse_cyclic_range(token, _DAYS, 0, 7, "weekday")
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index f19377797c..4e49f76aa0 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -264,27 +264,24 @@ def _priced_stops(opt: HeatPumpOptimizer) -> tuple[float, float] | None:
 
 
 def _leg_rule(opt: HeatPumpOptimizer) -> duty_legs.LegRule:
-    """The leg rule the arbiter serves a both step by: the latched of the pairs this solve prices."""
-    return duty_legs.leg_rule(
+    """The leg rule the arbiter serves a both step by: the latched pairs and the minimum legs this solve prices."""
+    return duty_legs.entry_rule(duty_legs.leg_rule(
         _priced_stops(opt) or (0.0, 0.0), duty_legs.priced_pair(opt.config.duty_switch_off_seconds),
-        opt.config.duty_switch_unlatched)
+        opt.config.duty_switch_unlatched), opt.config, opt.config.duty_leg_before)
 
 
 def _stop_availability(
     opt: HeatPumpOptimizer, start: np.ndarray, dhw_plan: np.ndarray, p_max: float
 ) -> np.ndarray | None:
-    """The running share a priced stop leaves each step of the profile a solve starts from.
+    """The running share a priced stop and the minimum legs leave each step of the profile a solve starts from.
 
     Read on the levels that profile ships, so the charged step holds a
     heating leg the arbiter serves. ``None`` unless a stop with a measured off
-    time is priced: the caller then makes today's calls.
+    time is priced or a minimum leg moves heating minutes: the caller then
+    makes today's calls.
     """
     stops = _priced_stops(opt)
-    if stops is None:
-        return None
-    lost = duty_legs.lost_share(
-        stops, duty_legs.priced_pair(opt.config.duty_switch_off_seconds)
-    )
+    lost = 0.0 if stops is None else duty_legs.lost_share(stops, duty_legs.priced_pair(opt.config.duty_switch_off_seconds))
     space, tank = _realize_joint(
         opt.config.clamp_planned_levels,
         np.minimum(start, np.maximum(0.0, p_max - dhw_plan)),
@@ -2776,6 +2773,11 @@ class OptimizationConfig:
     duty_switch_stop_probability: tuple[float, float] = (0.0, 0.0)
     duty_switch_off_seconds: tuple[float, float] = (0.0, 0.0)
     duty_switch_unlatched: tuple[bool, bool] = (False, False)
+    #: The minimum mode legs (``duty_legs.LegRule``), minutes, 0 off, and the
+    #: leg code the pump is in as the solve starts.
+    mode_leg_heat_min_minutes: float = 0.0
+    mode_leg_dhw_min_minutes: float = 0.0
+    duty_leg_before: int = 0
 
     # --- Capacity tariff (item 8) --------------------------------------
     #: Currency per kW of new monthly peak, already divided by the number of
diff --git a/custom_components/heatpump_optimizer/pump_arbiter.py b/custom_components/heatpump_optimizer/pump_arbiter.py
index f36417bdba..aa8e2911e1 100644
--- a/custom_components/heatpump_optimizer/pump_arbiter.py
+++ b/custom_components/heatpump_optimizer/pump_arbiter.py
@@ -39,11 +39,12 @@ own tank thermostat must not spend them. A disinfection cycle the
 integration holds on (``DisinfectionSwitch.memo``) turns a space-only step
 into Heating + DHW, so the planned anti-legionella run can make hot water.
 *Idle* writes no mode: see :func:`desired`. A both step is split by
-:func:`_share` into the legs of ``duty_legs.both_step_legs``: by default DHW
+:func:`_share` into the legs of ``duty_legs.plan_legs``: by default DHW
 only for the step's hot-water share of its 15 minutes, then Heating, each
 through its own row above; a share under ``duty_legs.SPLIT_MIN_MINUTES`` goes
 to the other duty (tvofi, 2026-09-27); a learned stop reorders or merges the
-legs by ``duty_legs.leg_rule``, the rule the planner prices.
+legs by ``duty_legs.leg_rule``, the rule the planner prices, and so do the
+minimum mode legs, which ``duty_switch.served_leg`` also holds at execution.
 A block drops its duty out of :func:`_planned_duty` and again out of
 whatever :func:`_share` and the hot-water lease return, so a blocked
 duty is served as idle and a lease expiry cannot hand it back. The
@@ -1693,7 +1694,7 @@ def _report_write(
     if slot != "mode":
         return
     context, mode = _switch_context(boosts, held, inp, now), held.written["mode"][0]
-    target = {pump_mode.MODE_HEAT: "space", pump_mode.MODE_DHW: "dhw"}.get(mode)
+    target = pump_mode.SINGLE_DUTY.get(mode)
     if command is not None and target is not None and inp.plan is not None:
         room, tank = getattr(inp.state, "room_temperature", None), getattr(inp.state, "dhw_temperature", None)
         planned = _planned_room(inp.plan, now)
@@ -1951,7 +1952,7 @@ async def _lead_mode(coord: Any, on: bool) -> None:
 
 
 def _share(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime) -> str | None:
-    """On a planned both step, the first duty for its share, then the other.
+    """The duty the plan step serves now: ``duty_switch.served_leg``, its legs and minimum legs.
 
     Hot water goes first unless ``duty_switch`` has learned that only the
     switch from hot water to heating stops the compressor; the order, and
@@ -1959,18 +1960,15 @@ def _share(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime) -> s
 
     Heating + DHW leaves the split to the pump's own two thermostats (tvofi,
     2026-09-27). The share is the step's hot-water power over its total.
-    A boost, a disinfection hold or a non-plan mode keeps Heating + DHW.
+    A boost, a block, a disinfection hold or a non-plan mode keeps ``duty``.
     """
     held = boost.held_for(coord)
-    result = inp.plan
-    i = plan_step_index(result, now)
-    if (i is None or duty != "both" or inp.mode not in (MODE_AUTO, MODE_ECONOMY) or inp.disinfecting
-            or held.active(boost.CHANNEL_SPACE, now) or held.active(boost.CHANNEL_DHW, now)):
+    i = plan_step_index(inp.plan, now)
+    if (i is None or inp.mode not in (MODE_AUTO, MODE_ECONOMY) or inp.disinfecting
+            or any(held.active(c, now) or held.block_active(c, now) for c in (boost.CHANNEL_SPACE, boost.CHANNEL_DHW))):
         return duty
-    start = result.timestamps[i]
-    return duty_switch.both_step_duty(
-        duty_switch.record_for(coord), start, now, result.power_schedule[i], result.dhw_power_schedule[i],
-        PLAN_STEP_MINUTES, step_duty(result, utc_shift(start, timedelta(minutes=PLAN_STEP_MINUTES))))
+    return duty_switch.served_leg(
+        duty_switch.record_for(coord), inp.plan, i, duty, now, EntryConfig.from_mapping(inp.config), PLAN_STEP_MINUTES)
 
 
 def on_off_service(entity_id: str, on: bool) -> tuple[str, str]:
diff --git a/custom_components/heatpump_optimizer/pump_mode.py b/custom_components/heatpump_optimizer/pump_mode.py
index 250e272d95..77bf6af873 100644
--- a/custom_components/heatpump_optimizer/pump_mode.py
+++ b/custom_components/heatpump_optimizer/pump_mode.py
@@ -101,6 +101,11 @@ FULL_CAPABILITY = ModeCapability(
 )
 
 
+#: The duty each single-duty mode serves, the one reading of a landed mode
+#: as a duty (the duty-switch learner's directions, the mode legs).
+SINGLE_DUTY: dict[str, str] = {MODE_HEAT: "space", MODE_DHW: "dhw"}
+
+
 #: Every mode the reference unit exposes, keyed by its device enum value.
 #: Every entry is built with a MODE_* constant, so the `is not None` guard
 #: closing this comprehension drops nothing: `key` is `str | None` for the
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 96894e0acd..2c2dee94c5 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -1293,6 +1293,8 @@
         "data": {
           "heat_pump_mode_entity": "Heat pump operating mode",
           "pump_duty_mode": "Pump duty control",
+          "mode_leg_heat_min_minutes": "Shortest heating leg between hot-water legs (min)",
+          "mode_leg_dhw_min_minutes": "Shortest hot-water leg (min)",
           "space_hysteresis_entity": "Heating start hysteresis (optional)",
           "dhw_hysteresis_entity": "Hot water start hysteresis (optional)",
           "heat_pump_defrost_entity": "Defrosting",
@@ -1307,7 +1309,9 @@
         },
         "data_description": {
           "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
-          "pump_duty_mode": "Off (the default) never writes the pump's operating mode or set-points. Observe writes none either and keeps a 24-hour ledger, in the diagnostics, of the duty each plan step asked for against what the pump did (from the power entity, the mode and the tank temperature). With any of the three, the heat pump on/off switch, if you have set one, is still switched by the plan. Control writes the operating mode above (hot water only on hot-water-only steps, heating only on space-heating-only steps, unchanged on idle steps; on a step that plans both, hot water only for the hot-water share of the step and then heating, a share under 5 minutes going to the other duty; Heating + DHW while a boost or an anti-legionella cycle calls for both, and whenever the plan is not in charge), the hot water set-point entity (the hot water set-point configured on the hot water page, or the anti-legionella temperature during a cycle) and the space set-point entity (for a flow set-point, a target that follows the planned power — the heating flow (55 °C, or the Heating flow ceiling) at full power, toward 5 °C (or the Minimum lift above the inlet water) above the first fresh reading of the heat-pump return, buffer tank, floor return or valve outlet (35 °C when none is configured) at the modulation floor — on steps that heat the house, 25 °C on steps that do not (20 °C for a Return temperature set-point, or the entity's own minimum if that is higher), and 35 °C or the weather curve, whichever is higher, when the plan is not in charge; for an indoor one, the planned room temperature). Where the mode offers no single-duty option, as on the GCHV Modbus package, the other duty's set-point is lowered instead: the hot water one to 30 °C, a flow set-point to the same 25 °C (20 °C for Return temperature), an indoor one to 5 °C, each never below the entity's own minimum. A hot-water-only stretch is capped at 90 minutes (30 below -10 °C outdoors), unless the room is already at its planned temperature. Where Capacity limited (night mode) is a switch and silent windows are scheduled, Control also holds that switch on inside a silent window and off outside one. While Optimizer active is on, any change to those entities the optimizer did not make is written back at once; turn Optimizer active off to change the pump by hand. A value the pump does not hold raises a warning and is sent again every 5 minutes.",
+          "pump_duty_mode": "Off (the default) never writes the pump's operating mode or set-points. Observe writes none either and keeps a 24-hour ledger, in the diagnostics, of the duty each plan step asked for against what the pump did (from the power entity, the mode and the tank temperature). With any of the three, the heat pump on/off switch, if you have set one, is still switched by the plan. Control writes the operating mode above (hot water only on hot-water-only steps, heating only on space-heating-only steps, unchanged on idle steps; on a step that plans both, hot water only for the hot-water share of the step and then heating, a share under 5 minutes going to the other duty; the shortest legs below lengthen or merge legs, and the pump neither leaves a hot-water leg, or a heating leg between two hot-water legs, sooner nor enters one the plan keeps for less; Heating + DHW while a boost or an anti-legionella cycle calls for both, and whenever the plan is not in charge), the hot water set-point entity (the hot water set-point configured on the hot water page, or the anti-legionella temperature during a cycle) and the space set-point entity (for a flow set-point, a target that follows the planned power — the heating flow (55 °C, or the Heating flow ceiling) at full power, toward 5 °C (or the Minimum lift above the inlet water) above the first fresh reading of the heat-pump return, buffer tank, floor return or valve outlet (35 °C when none is configured) at the modulation floor — on steps that heat the house, 25 °C on steps that do not (20 °C for a Return temperature set-point, or the entity's own minimum if that is higher), and 35 °C or the weather curve, whichever is higher, when the plan is not in charge; for an indoor one, the planned room temperature). Where the mode offers no single-duty option, as on the GCHV Modbus package, the other duty's set-point is lowered instead: the hot water one to 30 °C, a flow set-point to the same 25 °C (20 °C for Return temperature), an indoor one to 5 °C, each never below the entity's own minimum. A hot-water-only stretch is capped at 90 minutes (30 below -10 °C outdoors), unless the room is already at its planned temperature. Where Capacity limited (night mode) is a switch and silent windows are scheduled, Control also holds that switch on inside a silent window and off outside one. While Optimizer active is on, any change to those entities the optimizer did not make is written back at once; turn Optimizer active off to change the pump by hand. A value the pump does not hold raises a warning and is sent again every 5 minutes.",
+          "mode_leg_heat_min_minutes": "The pump stays in heating at least this long between two hot-water runs; a shorter heating stretch is served as hot water instead. Each switch into hot water can trip the pump's own protection on some installs. 0 turns this off.",
+          "mode_leg_dhw_min_minutes": "A hot-water run is at least this long; a shorter one is lengthened. 0 turns this off.",
           "space_hysteresis_entity": "Optional. A sensor or number holding the pump's own heating start hysteresis as a temperature difference in K (°C reads the same, °F is scaled; 0 to 20 K): its controller starts heating only once the target sits that far above the water. On a flow or return set-point the lift written above the measured water at the lowest planned level is then never smaller than it, so a planned heating step is one the pump starts. A controller that publishes only the start threshold itself (a Luxtronik's Demand border, input 10107, for example) needs a template sensor of the return target minus that threshold. Left empty or unreadable, the configured lift stands.",
           "dhw_hysteresis_entity": "Optional. A sensor or number holding the pump's own hot water start hysteresis as a temperature difference in K (°C reads the same, °F is scaled; 0 to 20 K): the pump starts a charge only once the tank is below the hot water target minus this. The plan then places no charge on a tank warmer than that (a charge planned for the current step is kept, as it may already be running; a disinfection charge is judged against the disinfection temperature), and the duty ledger marks an idle hot water step on such a tank not-startable instead of idle-instead. A hot water minimum above that start temperature cannot be held by the pump and raises a warning. Left empty, unreadable or 0, every planned charge is taken to start.",
           "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index e092265ea6..fec7cf2cd2 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -1293,6 +1293,8 @@
         "data": {
           "heat_pump_mode_entity": "Betriebsart der Wärmepumpe",
           "pump_duty_mode": "Steuerung der Pumpenfunktion",
+          "mode_leg_heat_min_minutes": "Kürzester Heizabschnitt zwischen Warmwasserabschnitten (min)",
+          "mode_leg_dhw_min_minutes": "Kürzester Warmwasserabschnitt (min)",
           "space_hysteresis_entity": "Starthysterese Heizen (optional)",
           "dhw_hysteresis_entity": "Starthysterese Warmwasser (optional)",
           "heat_pump_defrost_entity": "Abtauen",
@@ -1307,7 +1309,9 @@
         },
         "data_description": {
           "heat_pump_mode_entity": "Optional. Die eigene Modusauswahl der Wärmepumpe – Kühlen, Heizen, Warmwasser oder eine Kombination aus zwei. Nur lesend, außer die Steuerung der Pumpenfunktion steht auf Steuern. Eine Wärmepumpe im Kühl- oder reinen Warmwassermodus kann das Haus nicht heizen, und eine im reinen Heizmodus kann kein Warmwasser bereiten; ohne diese Angabe kann der Plan Wärme versprechen, die die Wärmepumpe gerade nicht liefern kann. Bleibt sie leer, geht der Optimierer davon aus, dass die Wärmepumpe alles kann.",
-          "pump_duty_mode": "Aus (Standard) schreibt nie den Betriebsmodus oder die Sollwerte der Wärmepumpe. Beobachten schreibt ebenfalls nichts und führt in den Diagnosedaten ein 24-Stunden-Protokoll darüber, welche Funktion jeder Planschritt angefordert hat und was die Wärmepumpe getan hat (aus der Leistungsentität, dem Modus und der Speichertemperatur). Bei jeder der drei Einstellungen wird der Ein/Aus-Schalter der Wärmepumpe, falls du einen eingerichtet hast, weiterhin vom Plan geschaltet. Steuern schreibt den oben gewählten Betriebsmodus (nur Warmwasser bei reinen Warmwasserschritten, nur Heizen bei reinen Raumheizungsschritten, unverändert bei Leerlaufschritten; bei einem Schritt, der beides plant, nur Warmwasser für den Warmwasseranteil des Schritts und danach Heizen, wobei ein Anteil unter 5 Minuten der anderen Funktion zugeschlagen wird; Heizen + Warmwasser, solange ein Boost oder ein Anti-Legionellen-Zyklus beides verlangt, und immer dann, wenn der Plan nicht die Führung hat), die Entität für den Warmwasser-Sollwert (der auf der Warmwasserseite konfigurierte Warmwasser-Sollwert oder während eines Zyklus die Anti-Legionellen-Temperatur) und die Entität für den Raumheizungs-Sollwert (bei einem Vorlauf-Sollwert ein Ziel, das der geplanten Leistung folgt – die Heizungsvorlauftemperatur (55 °C, oder Obergrenze der Heizungsvorlauftemperatur) bei voller Leistung, in Richtung 5 °C (oder Mindesthub über dem Eingangswasser) über dem ersten aktuellen Wert von Wärmepumpen-Rücklauf, Pufferspeicher, Fußbodenrücklauf oder Ventilauslass (35 °C, wenn keiner konfiguriert ist) an der Modulationsuntergrenze – bei Schritten, die das Haus heizen, 25 °C bei Schritten, die es nicht tun (20 °C bei einem Rücklauftemperatur-Sollwert oder das eigene Minimum der Entität, falls höher), und 35 °C oder die Wetterkurve, je nachdem, was höher ist, wenn der Plan nicht die Führung hat; bei einem Raum-Sollwert die geplante Raumtemperatur). Wo der Modus keine Einzelfunktion anbietet, etwa beim GCHV-Modbus-Paket, wird stattdessen der Sollwert der anderen Funktion gesenkt: der für Warmwasser auf 30 °C, ein Vorlauf-Sollwert auf dieselben 25 °C (20 °C bei Rücklauftemperatur), ein Raum-Sollwert auf 5 °C, jeweils nie unter das eigene Minimum der Entität. Ein reiner Warmwasserabschnitt ist auf 90 Minuten begrenzt (30 unter -10 °C Außentemperatur), außer der Raum hat bereits seine geplante Temperatur. Wo Leistung begrenzt (Nachtmodus) ein Schalter ist und Ruhefenster geplant sind, hält Steuern diesen Schalter außerdem innerhalb eines Ruhefensters an und außerhalb aus. Solange Optimierer aktiv eingeschaltet ist, wird jede Änderung an diesen Entitäten, die der Optimierer nicht vorgenommen hat, sofort zurückgeschrieben; schalte Optimierer aktiv aus, um die Wärmepumpe von Hand zu ändern. Ein Wert, den die Wärmepumpe nicht übernimmt, löst eine Warnung aus und wird alle 5 Minuten erneut gesendet.",
+          "pump_duty_mode": "Aus (Standard) schreibt nie den Betriebsmodus oder die Sollwerte der Wärmepumpe. Beobachten schreibt ebenfalls nichts und führt in den Diagnosedaten ein 24-Stunden-Protokoll darüber, welche Funktion jeder Planschritt angefordert hat und was die Wärmepumpe getan hat (aus der Leistungsentität, dem Modus und der Speichertemperatur). Bei jeder der drei Einstellungen wird der Ein/Aus-Schalter der Wärmepumpe, falls du einen eingerichtet hast, weiterhin vom Plan geschaltet. Steuern schreibt den oben gewählten Betriebsmodus (nur Warmwasser bei reinen Warmwasserschritten, nur Heizen bei reinen Raumheizungsschritten, unverändert bei Leerlaufschritten; bei einem Schritt, der beides plant, nur Warmwasser für den Warmwasseranteil des Schritts und danach Heizen, wobei ein Anteil unter 5 Minuten der anderen Funktion zugeschlagen wird; die kürzesten Abschnitte unten verlängern oder verschmelzen Abschnitte, und die Wärmepumpe verlässt weder einen Warmwasserabschnitt noch einen Heizabschnitt zwischen zwei Warmwasserabschnitten früher, noch beginnt sie einen, den der Plan kürzer hält; Heizen + Warmwasser, solange ein Boost oder ein Anti-Legionellen-Zyklus beides verlangt, und immer dann, wenn der Plan nicht die Führung hat), die Entität für den Warmwasser-Sollwert (der auf der Warmwasserseite konfigurierte Warmwasser-Sollwert oder während eines Zyklus die Anti-Legionellen-Temperatur) und die Entität für den Raumheizungs-Sollwert (bei einem Vorlauf-Sollwert ein Ziel, das der geplanten Leistung folgt – die Heizungsvorlauftemperatur (55 °C, oder Obergrenze der Heizungsvorlauftemperatur) bei voller Leistung, in Richtung 5 °C (oder Mindesthub über dem Eingangswasser) über dem ersten aktuellen Wert von Wärmepumpen-Rücklauf, Pufferspeicher, Fußbodenrücklauf oder Ventilauslass (35 °C, wenn keiner konfiguriert ist) an der Modulationsuntergrenze – bei Schritten, die das Haus heizen, 25 °C bei Schritten, die es nicht tun (20 °C bei einem Rücklauftemperatur-Sollwert oder das eigene Minimum der Entität, falls höher), und 35 °C oder die Wetterkurve, je nachdem, was höher ist, wenn der Plan nicht die Führung hat; bei einem Raum-Sollwert die geplante Raumtemperatur). Wo der Modus keine Einzelfunktion anbietet, etwa beim GCHV-Modbus-Paket, wird stattdessen der Sollwert der anderen Funktion gesenkt: der für Warmwasser auf 30 °C, ein Vorlauf-Sollwert auf dieselben 25 °C (20 °C bei Rücklauftemperatur), ein Raum-Sollwert auf 5 °C, jeweils nie unter das eigene Minimum der Entität. Ein reiner Warmwasserabschnitt ist auf 90 Minuten begrenzt (30 unter -10 °C Außentemperatur), außer der Raum hat bereits seine geplante Temperatur. Wo Leistung begrenzt (Nachtmodus) ein Schalter ist und Ruhefenster geplant sind, hält Steuern diesen Schalter außerdem innerhalb eines Ruhefensters an und außerhalb aus. Solange Optimierer aktiv eingeschaltet ist, wird jede Änderung an diesen Entitäten, die der Optimierer nicht vorgenommen hat, sofort zurückgeschrieben; schalte Optimierer aktiv aus, um die Wärmepumpe von Hand zu ändern. Ein Wert, den die Wärmepumpe nicht übernimmt, löst eine Warnung aus und wird alle 5 Minuten erneut gesendet.",
+          "mode_leg_heat_min_minutes": "Die Wärmepumpe bleibt mindestens so lange im Heizbetrieb zwischen zwei Warmwasserläufen; ein kürzerer Heizabschnitt wird stattdessen als Warmwasser gefahren. Jeder Wechsel zu Warmwasser kann bei manchen Anlagen den eigenen Schutz der Wärmepumpe auslösen. 0 schaltet dies aus.",
+          "mode_leg_dhw_min_minutes": "Ein Warmwasserlauf dauert mindestens so lange; ein kürzerer wird verlängert. 0 schaltet dies aus.",
           "space_hysteresis_entity": "Optional. Ein Sensor oder eine Zahl mit der eigenen Starthysterese der Pumpe fürs Heizen als Temperaturdifferenz in K (°C gilt unverändert, °F wird umgerechnet; 0 bis 20 K): Ihre Regelung beginnt erst zu heizen, wenn das Ziel so weit über dem Wasser liegt. Bei einem Vorlauf- oder Rücklauf-Sollwert ist die Anhebung über dem gemessenen Wasser auf der niedrigsten geplanten Stufe dann nie kleiner, sodass ein geplanter Heizschritt auch wirklich von der Pumpe gestartet wird. Eine Regelung, die nur die Startschwelle selbst veröffentlicht (zum Beispiel bei einer Luxtronik der Bedarfsgrenzwert, Eingang 10107), braucht einen Template-Sensor aus Rücklaufziel minus dieser Schwelle. Bleibt sie leer oder unlesbar, gilt die konfigurierte Anhebung.",
           "dhw_hysteresis_entity": "Optional. Ein Sensor oder eine Zahl mit der eigenen Starthysterese der Pumpe für Warmwasser als Temperaturdifferenz in K (°C gilt unverändert, °F wird umgerechnet; 0 bis 20 K): Die Pumpe startet eine Ladung erst, wenn der Speicher unter dem Warmwasser-Sollwert minus diesem Wert liegt. Der Plan setzt dann keine Ladung auf einen wärmeren Speicher (eine für den aktuellen Schritt geplante Ladung bleibt, da sie schon laufen kann; eine Desinfektionsladung wird an der Desinfektionstemperatur gemessen), und das Funktionsprotokoll markiert einen Warmwasser-Leerlaufschritt auf so einem Speicher als not-startable statt idle-instead. Ein Warmwasser-Minimum über dieser Starttemperatur kann die Pumpe nicht halten und löst eine Warnung aus. Bleibt sie leer, unlesbar oder 0, gilt jede geplante Ladung als startend.",
           "heat_pump_defrost_entity": "Optional. Ein, solange die Wärmepumpe den Kreislauf umkehrt, um Frost vom Außenwärmetauscher zu schmelzen. Der während einer Abtauung bezogene Strom geht in den Wärmetauscher statt ins Haus. Beachte, dass viele Wärmepumpen nur alle paar Minuten abgefragt werden, kurze Abtauvorgänge also komplett übersehen werden: Dies ist eine Stichprobe der Abtauaktivität, keine Stoppuhr.",
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 96894e0acd..2c2dee94c5 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -1293,6 +1293,8 @@
         "data": {
           "heat_pump_mode_entity": "Heat pump operating mode",
           "pump_duty_mode": "Pump duty control",
+          "mode_leg_heat_min_minutes": "Shortest heating leg between hot-water legs (min)",
+          "mode_leg_dhw_min_minutes": "Shortest hot-water leg (min)",
           "space_hysteresis_entity": "Heating start hysteresis (optional)",
           "dhw_hysteresis_entity": "Hot water start hysteresis (optional)",
           "heat_pump_defrost_entity": "Defrosting",
@@ -1307,7 +1309,9 @@
         },
         "data_description": {
           "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
-          "pump_duty_mode": "Off (the default) never writes the pump's operating mode or set-points. Observe writes none either and keeps a 24-hour ledger, in the diagnostics, of the duty each plan step asked for against what the pump did (from the power entity, the mode and the tank temperature). With any of the three, the heat pump on/off switch, if you have set one, is still switched by the plan. Control writes the operating mode above (hot water only on hot-water-only steps, heating only on space-heating-only steps, unchanged on idle steps; on a step that plans both, hot water only for the hot-water share of the step and then heating, a share under 5 minutes going to the other duty; Heating + DHW while a boost or an anti-legionella cycle calls for both, and whenever the plan is not in charge), the hot water set-point entity (the hot water set-point configured on the hot water page, or the anti-legionella temperature during a cycle) and the space set-point entity (for a flow set-point, a target that follows the planned power — the heating flow (55 °C, or the Heating flow ceiling) at full power, toward 5 °C (or the Minimum lift above the inlet water) above the first fresh reading of the heat-pump return, buffer tank, floor return or valve outlet (35 °C when none is configured) at the modulation floor — on steps that heat the house, 25 °C on steps that do not (20 °C for a Return temperature set-point, or the entity's own minimum if that is higher), and 35 °C or the weather curve, whichever is higher, when the plan is not in charge; for an indoor one, the planned room temperature). Where the mode offers no single-duty option, as on the GCHV Modbus package, the other duty's set-point is lowered instead: the hot water one to 30 °C, a flow set-point to the same 25 °C (20 °C for Return temperature), an indoor one to 5 °C, each never below the entity's own minimum. A hot-water-only stretch is capped at 90 minutes (30 below -10 °C outdoors), unless the room is already at its planned temperature. Where Capacity limited (night mode) is a switch and silent windows are scheduled, Control also holds that switch on inside a silent window and off outside one. While Optimizer active is on, any change to those entities the optimizer did not make is written back at once; turn Optimizer active off to change the pump by hand. A value the pump does not hold raises a warning and is sent again every 5 minutes.",
+          "pump_duty_mode": "Off (the default) never writes the pump's operating mode or set-points. Observe writes none either and keeps a 24-hour ledger, in the diagnostics, of the duty each plan step asked for against what the pump did (from the power entity, the mode and the tank temperature). With any of the three, the heat pump on/off switch, if you have set one, is still switched by the plan. Control writes the operating mode above (hot water only on hot-water-only steps, heating only on space-heating-only steps, unchanged on idle steps; on a step that plans both, hot water only for the hot-water share of the step and then heating, a share under 5 minutes going to the other duty; the shortest legs below lengthen or merge legs, and the pump neither leaves a hot-water leg, or a heating leg between two hot-water legs, sooner nor enters one the plan keeps for less; Heating + DHW while a boost or an anti-legionella cycle calls for both, and whenever the plan is not in charge), the hot water set-point entity (the hot water set-point configured on the hot water page, or the anti-legionella temperature during a cycle) and the space set-point entity (for a flow set-point, a target that follows the planned power — the heating flow (55 °C, or the Heating flow ceiling) at full power, toward 5 °C (or the Minimum lift above the inlet water) above the first fresh reading of the heat-pump return, buffer tank, floor return or valve outlet (35 °C when none is configured) at the modulation floor — on steps that heat the house, 25 °C on steps that do not (20 °C for a Return temperature set-point, or the entity's own minimum if that is higher), and 35 °C or the weather curve, whichever is higher, when the plan is not in charge; for an indoor one, the planned room temperature). Where the mode offers no single-duty option, as on the GCHV Modbus package, the other duty's set-point is lowered instead: the hot water one to 30 °C, a flow set-point to the same 25 °C (20 °C for Return temperature), an indoor one to 5 °C, each never below the entity's own minimum. A hot-water-only stretch is capped at 90 minutes (30 below -10 °C outdoors), unless the room is already at its planned temperature. Where Capacity limited (night mode) is a switch and silent windows are scheduled, Control also holds that switch on inside a silent window and off outside one. While Optimizer active is on, any change to those entities the optimizer did not make is written back at once; turn Optimizer active off to change the pump by hand. A value the pump does not hold raises a warning and is sent again every 5 minutes.",
+          "mode_leg_heat_min_minutes": "The pump stays in heating at least this long between two hot-water runs; a shorter heating stretch is served as hot water instead. Each switch into hot water can trip the pump's own protection on some installs. 0 turns this off.",
+          "mode_leg_dhw_min_minutes": "A hot-water run is at least this long; a shorter one is lengthened. 0 turns this off.",
           "space_hysteresis_entity": "Optional. A sensor or number holding the pump's own heating start hysteresis as a temperature difference in K (°C reads the same, °F is scaled; 0 to 20 K): its controller starts heating only once the target sits that far above the water. On a flow or return set-point the lift written above the measured water at the lowest planned level is then never smaller than it, so a planned heating step is one the pump starts. A controller that publishes only the start threshold itself (a Luxtronik's Demand border, input 10107, for example) needs a template sensor of the return target minus that threshold. Left empty or unreadable, the configured lift stands.",
           "dhw_hysteresis_entity": "Optional. A sensor or number holding the pump's own hot water start hysteresis as a temperature difference in K (°C reads the same, °F is scaled; 0 to 20 K): the pump starts a charge only once the tank is below the hot water target minus this. The plan then places no charge on a tank warmer than that (a charge planned for the current step is kept, as it may already be running; a disinfection charge is judged against the disinfection temperature), and the duty ledger marks an idle hot water step on such a tank not-startable instead of idle-instead. A hot water minimum above that start temperature cannot be held by the pump and raises a warning. Left empty, unreadable or 0, every planned charge is taken to start.",
           "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index ebca957ee3..7c59759743 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -1293,6 +1293,8 @@
         "data": {
           "heat_pump_mode_entity": "Värmepumpens driftläge",
           "pump_duty_mode": "Styrning av pumpens uppgift",
+          "mode_leg_heat_min_minutes": "Kortaste värmeperiod mellan varmvattenperioder (min)",
+          "mode_leg_dhw_min_minutes": "Kortaste varmvattenperiod (min)",
           "space_hysteresis_entity": "Starthysteres uppvärmning (valfritt)",
           "dhw_hysteresis_entity": "Starthysteres varmvatten (valfritt)",
           "heat_pump_defrost_entity": "Avfrostning",
@@ -1307,7 +1309,9 @@
         },
         "data_description": {
           "heat_pump_mode_entity": "Valfritt. Pumpens eget lägesval - kyla, värme, varmvatten eller en kombination av två. Läses bara av, om inte Styrning av pumpens uppgift står på Styrning. En pump som står i kylläge eller enbart varmvatten kan inte värma huset, och en som står i enbart värmeläge kan inte göra varmvatten. Utan det här kan planen alltså lova värme som pumpen just då inte kan leverera. Lämnas fältet tomt antar optimeringen att pumpen klarar allt.",
-          "pump_duty_mode": "Av (standard) skriver aldrig pumpens driftläge eller börvärden. Observera skriver inte heller något och för en 24-timmarslogg, i diagnostiken, över vilken uppgift varje planerat steg bad om och vad pumpen gjorde (från effektentiteten, driftläget och tanktemperaturen). Med något av de tre styrs strömbrytaren för värmepumpen, om du har ställt in en, ändå av planen. Styrning skriver driftläget ovan (bara varmvatten på steg med bara varmvatten, bara värme på steg med bara rumsvärme, oförändrat på vilande steg; på ett steg som planerar båda bara varmvatten under stegets varmvattendel och sedan värme, där en andel under 5 minuter går till den andra uppgiften; Värme + varmvatten medan en boost eller en legionellacykel kräver båda, och närhelst planen inte styr), varmvattnets börvärdesentitet (varmvattnets börvärde från varmvattensidan, eller legionellatemperaturen under en cykel) och rumsvärmens börvärdesentitet (för ett framledningsbörvärde ett mål som följer den planerade effekten — värmeframledningen (55 °C, eller Högsta framledning vid värme) vid full effekt, mot 5 °C (eller Minsta höjning över inkommande vatten) över den första färska avläsningen av värmepumpens retur, ackumulatortanken, golvreturen eller ventilens utlopp (35 °C när ingen är inställd) vid moduleringsgolvet — på steg som värmer huset, 25 °C på steg som inte gör det (20 °C för ett Returtemperatur-börvärde, eller entitetens eget minimum om det är högre), och 35 °C eller värmekurvan, det som är högst, när planen inte styr; för ett inomhusbörvärde den planerade rumstemperaturen). Där driftläget saknar ett läge för bara en uppgift, som i GCHV Modbus-paketet, sänks i stället den andra uppgiftens börvärde: varmvattnets till 30 °C, ett framledningsbörvärde till samma 25 °C (20 °C för Returtemperatur), ett inomhusbörvärde till 5 °C, aldrig under entitetens eget minimum. En sträcka med bara varmvatten begränsas till 90 minuter (30 under -10 °C ute), om inte rummet redan har sin planerade temperatur. Där Begränsad effekt (nattläge) är en brytare och tysta tidsfönster är schemalagda håller Styrning också den brytaren på inom ett tyst fönster och av utanför ett. Medan Optimeraren aktiv är på skrivs varje ändring av entiteterna som optimeraren inte gjorde tillbaka direkt; stäng av Optimeraren aktiv för att ändra pumpen för hand. Ett värde som pumpen inte behåller ger en varning och skickas igen var 5:e minut.",
+          "pump_duty_mode": "Av (standard) skriver aldrig pumpens driftläge eller börvärden. Observera skriver inte heller något och för en 24-timmarslogg, i diagnostiken, över vilken uppgift varje planerat steg bad om och vad pumpen gjorde (från effektentiteten, driftläget och tanktemperaturen). Med något av de tre styrs strömbrytaren för värmepumpen, om du har ställt in en, ändå av planen. Styrning skriver driftläget ovan (bara varmvatten på steg med bara varmvatten, bara värme på steg med bara rumsvärme, oförändrat på vilande steg; på ett steg som planerar båda bara varmvatten under stegets varmvattendel och sedan värme, där en andel under 5 minuter går till den andra uppgiften; de kortaste perioderna nedan förlänger eller slår ihop perioder, och pumpen lämnar varken en varmvattenperiod, eller en värmeperiod mellan två varmvattenperioder, tidigare eller går in i en som planen håller kortare; Värme + varmvatten medan en boost eller en legionellacykel kräver båda, och närhelst planen inte styr), varmvattnets börvärdesentitet (varmvattnets börvärde från varmvattensidan, eller legionellatemperaturen under en cykel) och rumsvärmens börvärdesentitet (för ett framledningsbörvärde ett mål som följer den planerade effekten — värmeframledningen (55 °C, eller Högsta framledning vid värme) vid full effekt, mot 5 °C (eller Minsta höjning över inkommande vatten) över den första färska avläsningen av värmepumpens retur, ackumulatortanken, golvreturen eller ventilens utlopp (35 °C när ingen är inställd) vid moduleringsgolvet — på steg som värmer huset, 25 °C på steg som inte gör det (20 °C för ett Returtemperatur-börvärde, eller entitetens eget minimum om det är högre), och 35 °C eller värmekurvan, det som är högst, när planen inte styr; för ett inomhusbörvärde den planerade rumstemperaturen). Där driftläget saknar ett läge för bara en uppgift, som i GCHV Modbus-paketet, sänks i stället den andra uppgiftens börvärde: varmvattnets till 30 °C, ett framledningsbörvärde till samma 25 °C (20 °C för Returtemperatur), ett inomhusbörvärde till 5 °C, aldrig under entitetens eget minimum. En sträcka med bara varmvatten begränsas till 90 minuter (30 under -10 °C ute), om inte rummet redan har sin planerade temperatur. Där Begränsad effekt (nattläge) är en brytare och tysta tidsfönster är schemalagda håller Styrning också den brytaren på inom ett tyst fönster och av utanför ett. Medan Optimeraren aktiv är på skrivs varje ändring av entiteterna som optimeraren inte gjorde tillbaka direkt; stäng av Optimeraren aktiv för att ändra pumpen för hand. Ett värde som pumpen inte behåller ger en varning och skickas igen var 5:e minut.",
+          "mode_leg_heat_min_minutes": "Pumpen stannar i värmedrift minst så här länge mellan två varmvattenkörningar; en kortare värmeperiod körs som varmvatten i stället. Varje byte till varmvatten kan på vissa installationer lösa ut pumpens eget skydd. 0 stänger av detta.",
+          "mode_leg_dhw_min_minutes": "En varmvattenkörning är minst så här lång; en kortare förlängs. 0 stänger av detta.",
           "space_hysteresis_entity": "Valfritt. En sensor eller ett tal med pumpens egen starthysteres för uppvärmning som temperaturskillnad i K (°C läses likadant, °F räknas om; 0 till 20 K): dess styrning börjar värma först när målet ligger så mycket över vattnet. För ett framlednings- eller returbörvärde blir lyftet över det uppmätta vattnet på den lägsta planerade nivån då aldrig mindre, så ett planerat värmesteg är ett som pumpen startar. En styrning som bara publicerar själva startgränsen (till exempel en Luxtroniks Demand border, ingång 10107) behöver en mallsensor av returmålet minus den gränsen. Lämnas fältet tomt eller oläsbart gäller det konfigurerade lyftet.",
           "dhw_hysteresis_entity": "Valfritt. En sensor eller ett tal med pumpens egen starthysteres för varmvatten som temperaturskillnad i K (°C läses likadant, °F räknas om; 0 till 20 K): pumpen startar en laddning först när tanken ligger under varmvattenbörvärdet minus detta. Planen lägger då ingen laddning på en varmare tank (en laddning som planerats för det aktuella steget behålls, eftersom den kan redan pågå; en desinfektionsladdning bedöms mot desinfektionstemperaturen), och pumploggen märker ett vilande varmvattensteg på en sådan tank not-startable i stället för idle-instead. Ett varmvattenminimum över den starttemperaturen kan pumpen inte hålla och ger en varning. Lämnas fältet tomt, oläsbart eller 0 antas varje planerad laddning starta.",
           "heat_pump_defrost_entity": "Valfritt. På medan pumpen vänder cykeln för att smälta bort frost från utomhusbatteriet. Elen som köps under en avfrostning går till batteriet i stället för in i huset. Tänk på att många pumpar bara avfrågas med några minuters mellanrum, så korta avfrostningar missas helt: det här är ett stickprov på avfrostning, inte ett tidtagarur.",
diff --git a/dev/audit/harnesses/mode_legs.py b/dev/audit/harnesses/mode_legs.py
new file mode 100644
index 0000000000..1db0c79fc4
--- /dev/null
+++ b/dev/audit/harnesses/mode_legs.py
@@ -0,0 +1,212 @@
+"""R11-OWNER-MODE-LEGS (#3859): mode legs served by the arbiter over invented days.
+
+    PYTHONPATH=tests/hastub:custom_components:tests \\
+        python3 dev/audit/harnesses/mode_legs.py --synthetic --seed S [--hours H] [--heat N] [--dhw M]
+
+No finder harness exists (owner report); this one is the design's
+(design/R11-OWNER-MODE-LEGS 0e59437a, "Harness"). Synthetic only: no bundle is
+read, and the ``--history`` mode the design names for the owner's bundle is
+not built here, the bundle being private and its output never pushed.
+
+A plan of 15-minute steps is drawn from the seed: heating on most steps, hot
+water in blocks, and both steps whose hot-water share is a whole number of
+minutes, so a pass each minute meets every planned leg end exactly. Every 30
+minutes a re-solve, at a second offset the seed draws (never on a step
+boundary), redraws the hot water of the step being served and the next one;
+its pass runs at that second, the cycle's, and ``duty_switch.planner_fields``
+reads the leg the pump is in, as a solve does. ``pump_arbiter.apply`` runs at
+every minute and every re-solve second, and the pump echoes each mode write.
+
+Printed, one ``RESULT`` line each:
+
+* ``h2d_per_hour``: Heating to DHW mode writes per hour.
+* ``legs_under_10_<cause>``: closed mode legs under 10 minutes, by cause:
+  ``resolve`` (the leg starts or ends at a re-solve second), ``plan`` (both
+  ends on a whole minute, as planned legs do here), ``other``.
+* ``lease_expiries``: writes of Heating + DHW, the baseline row a hot-water
+  lease expiry falls back to (the only baseline here: no boost, no block).
+* ``space_priced_minus_delivered_kwh``: heating the plans in force price, at
+  the step's combined level for the heating minutes ``duty_legs.plan_legs``
+  gives under the run's rule (a both step's legs as the arbiter latched them
+  at its first pass), less the heating minutes the pump served at that level:
+  what the execution checks moved after the plan priced it.
+* ``tank_unpriced_kwh``: hot-water minutes served beyond the plans' own split
+  with no minimum (``--heat 0 --dhw 0``), at the step's level.
+
+On a tree without the minimum legs (the merge base) only the counts print:
+they are the null's reference. Null control: ``--heat 0 --dhw 0`` turns
+both checks off; its counts must equal the merge base's, its
+``legs_under_10_resolve`` must be above 0 (the generator reaches the case) and
+both kWh figures must read 0.
+"""
+from __future__ import annotations
+
+import argparse
+import asyncio
+import random
+from datetime import datetime, timedelta, timezone
+from types import SimpleNamespace
+
+from harness import FakeEntry, FakeHass, FakeState
+from homeassistant.util import dt as dt_util
+
+from heatpump_optimizer import duty_legs, duty_switch, pump_arbiter, pump_mode, running_signal
+from heatpump_optimizer.entry_config import EntryConfig
+
+T0 = datetime(2026, 1, 10, 0, 0, tzinfo=timezone.utc)
+OPTIONS = ("Heating", "DHW (Hot Water)", "Heating + DHW")
+STEP_S = 900
+#: The tree has the minimum legs. On the merge base the counts still print, the kWh figures do not.
+BUILT = hasattr(duty_legs, "plan_legs")
+
+
+class Pump:
+    """The arbiter's coordinator surface: a mode select, a running signal, a plan."""
+
+    def __init__(self, heat: float, dhw: float, plan: SimpleNamespace) -> None:
+        self.hass = FakeHass({
+            "select.pump_mode": FakeState("Heating + DHW", attributes={"options": list(OPTIONS)}),
+            "sensor.freq": FakeState("40"),
+        })
+        self._config = {"pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode",
+                        "compressor_freq_sensor": "sensor.freq",
+                        "mode_leg_heat_min_minutes": heat, "mode_leg_dhw_min_minutes": dhw}
+        self.plan = plan
+        self.params = SimpleNamespace(dhw_setpoint=48.0, dhw_max_temp=60.0, dhw_cycle_temp=None,
+                                      min_electrical_power=1.0, max_electrical_power=5.0)
+        self.entry = FakeEntry(entry_id=f"ml{id(self)}")
+        self.attached = False
+
+    def arbiter_inputs(self) -> pump_arbiter.ArbiterInputs:
+        if not self.attached:
+            running_signal.attach(running_signal.signal_for(self), *running_signal.source(
+                self.hass, EntryConfig.from_mapping(self._config), lambda: self.params, lambda kw: False))
+            self.attached = True
+        return pump_arbiter.ArbiterInputs(
+            hass=self.hass, config=self._config, mode="auto", plan=self.plan, plan_stale=False,
+            entry_released=False, state=SimpleNamespace(outdoor_temperature=2.0, room_temperature=20.0,
+                                                        dhw_temperature=45.0),
+            thermal=SimpleNamespace(params=self.params), params=self.params, action={"heat_pump_on": True},
+            measured_power_kw=None, disinfecting=False, defrosting=None)
+
+
+def _step(rng: random.Random, dhw_block: bool) -> tuple[float, float]:
+    """One step's (space kW, hot-water kW); a both step's hot-water share is whole minutes."""
+    space = rng.uniform(0.8, 3.0) if rng.random() < 0.75 else 0.0
+    if not dhw_block:
+        return space, 0.0
+    if space == 0.0 or rng.random() < 0.4:
+        return 0.0, rng.uniform(1.0, 3.0)
+    minutes = rng.randint(5, 10)
+    return space, space * minutes / (15 - minutes)
+
+
+def _plan(levels: list[tuple[float, float]]) -> SimpleNamespace:
+    return SimpleNamespace(timestamps=[T0 + timedelta(seconds=STEP_S * i) for i in range(len(levels))],
+                           power_schedule=[s for s, _d in levels], dhw_power_schedule=[d for _s, d in levels],
+                           optimal_setpoints=[21.0] * len(levels))
+
+
+def run(seed: int, hours: int, heat: float, dhw: float) -> dict[str, float]:
+    """The seed's plan at 00:00, a re-solve every 30 minutes, driven through the arbiter."""
+    rng = random.Random(seed)
+    n = hours * 4
+    levels = [_step(rng, rng.random() < 0.3) for _ in range(n)]
+    plans = {0: _plan(levels)}
+    for at in range(0, n * STEP_S - 2 * STEP_S, 1800):
+        at += rng.randint(30, STEP_S - 30)
+        levels = list(levels)
+        for j in (at // STEP_S, at // STEP_S + 1):
+            levels[j] = _step(rng, rng.random() < 0.5)
+        plans[at] = _plan(levels)
+    return _drive(Pump(heat, dhw, plans[0]), plans, n, heat, dhw)
+
+
+def _drive(pump: Pump, plans: dict[int, SimpleNamespace], n: int, heat: float, dhw: float) -> dict[str, float]:
+    writes: list[tuple[int, str]] = []
+    served: list[tuple[int, str, SimpleNamespace, duty_legs.Legs, duty_legs.Legs]] = []
+    latched: dict[datetime, SimpleNamespace] = {}
+    rec = duty_switch.record_for(pump)
+    rec.loaded = True
+    cfg = EntryConfig.from_mapping(pump._config)
+    rule = duty_legs.LegRule("dhw", None, heat, dhw) if BUILT else None
+
+    async def go() -> None:
+        for s in sorted(set(range(0, n * STEP_S, 60)) | set(plans)):
+            now = T0 + timedelta(seconds=s)
+            dt_util.freeze(now)
+            if s in plans:
+                pump.plan = plans[s]
+                if BUILT:
+                    duty_switch.planner_fields(pump, cfg)
+            await pump_arbiter.apply(pump, now)
+            mode = pump_arbiter.state_for(pump).written.get("mode")
+            if mode and (not writes or writes[-1][1] != mode[0]):
+                writes.append((s, mode[0]))
+                pump.hass.states.set("select.pump_mode", FakeState(
+                    next(o for o in OPTIONS if pump_mode.resolve(o) == mode[0]), attributes={"options": list(OPTIONS)}))
+            if not BUILT:
+                served.append((s, writes[-1][1] if writes else "", pump.plan, (), ()))
+                continue
+            i, plan = s // STEP_S, pump.plan
+            if pump_arbiter.step_duty(plan, now) == "both" and rec.order is not None \
+                    and rec.order[0] == plan.timestamps[i]:
+                plan = latched.setdefault(rec.order[0], plan)  # the plan the both step's legs were latched on
+            legs = duty_legs.plan_legs(plan.power_schedule, plan.dhw_power_schedule, rule=rule)[i]
+            bare = duty_legs.plan_legs(plan.power_schedule, plan.dhw_power_schedule)[i]
+            served.append((s, writes[-1][1] if writes else "", plan, legs, bare))
+    try:
+        asyncio.run(go())
+    finally:
+        dt_util.freeze(None)
+    return _figures(writes, served, set(plans) - {0}, n)
+
+
+def _figures(writes: list[tuple[int, str]],
+             served: list[tuple[int, str, SimpleNamespace, duty_legs.Legs, duty_legs.Legs]],
+             resolve_s: set[int], n: int) -> dict[str, float]:
+    out: dict[str, float] = {"h2d_per_hour": 0.0, "legs_under_10_resolve": 0, "legs_under_10_plan": 0,
+                             "legs_under_10_other": 0, "lease_expiries": 0}
+    for (s0, m0), (s1, m1) in zip(writes, writes[1:]):
+        out["h2d_per_hour"] += (m0, m1) == (pump_mode.MODE_HEAT, pump_mode.MODE_DHW)
+        out["lease_expiries"] += m1 == pump_mode.MODE_HEAT_DHW
+        if s1 - s0 < 600:
+            cause = "resolve" if s0 in resolve_s or s1 in resolve_s else "plan" if s0 % 60 == s1 % 60 == 0 else "other"
+            out[f"legs_under_10_{cause}"] += 1
+    out["h2d_per_hour"] /= n / 4
+    if not BUILT:
+        return out
+    priced = delivered = unpriced = 0.0
+    for (s, mode, plan, legs, bare), nxt in zip(served, [*served[1:], (n * STEP_S, "", None, (), ())]):
+        i = s // STEP_S
+        level = plan.power_schedule[i] + plan.dhw_power_schedule[i]
+        span_min = (nxt[0] - s) / 60.0
+        minute = (s % STEP_S) / 60.0
+        priced += level * span_min / 60.0 * (_at(legs, minute) == "space")
+        delivered += level * span_min / 60.0 * (mode == pump_mode.MODE_HEAT)
+        unpriced += level * span_min / 60.0 * (mode == pump_mode.MODE_DHW and _at(bare, minute) != "dhw"
+                                               and plan.dhw_power_schedule[i] > 0)
+    out["space_priced_minus_delivered_kwh"] = round(priced - delivered, 3)
+    out["tank_unpriced_kwh"] = round(unpriced, 3)
+    return out
+
+
+def _at(legs: duty_legs.Legs, minute: float) -> str:
+    """The leg served at ``minute`` into its step, compared as the arbiter compares (``timedelta``)."""
+    return legs[0][0] if timedelta(minutes=minute) < timedelta(minutes=legs[0][1]) else legs[-1][0]
+
+
+def main() -> None:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--synthetic", action="store_true", required=True)
+    ap.add_argument("--seed", type=int, default=3859)
+    ap.add_argument("--hours", type=int, default=48)
+    ap.add_argument("--heat", type=float, default=10.0)
+    ap.add_argument("--dhw", type=float, default=10.0)
+    args = ap.parse_args()
+    for key, value in run(args.seed, args.hours, args.heat, args.dhw).items():
+        print(f"RESULT {key}={value}")
+
+
+if __name__ == "__main__":
+    main()
diff --git a/dev/programme/delivery/3869.md b/dev/programme/delivery/3869.md
new file mode 100644
index 0000000000..885064dd0e
--- /dev/null
+++ b/dev/programme/delivery/3869.md
@@ -0,0 +1 @@
+- [#3869](https://github.com/tvofi/heatpump_optimizer/pull/3869) — **open**, R11-OWNER-MODE-LEGS: minimum heating and DHW mode legs as settings (R11-OWNER-MODE-LEGS)
diff --git a/docs/configuration.md b/docs/configuration.md
index 71878597f7..1c3e87ba55 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -663,6 +663,8 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 |---|---|---|---|
 | Heat pump operating mode | from setup | the pump's mode entity | Read only unless **Pump duty control** is set to Control. Left empty, the optimizer assumes the pump can do everything. |
 | Pump duty control | Off | Off / Observe / Control | Whether the optimizer tells the pump which duty to serve on each plan step. See [Pump duty control](#pump-duty-control) below. |
+| Shortest heating leg between hot-water legs (`mode_leg_heat_min_minutes`) | 10 min | 0–15, 1 steps | With **Pump duty control** at Control, the pump stays in heating at least this long between two hot-water legs; a shorter heating stretch is served as hot water. 0 turns it off. See [Pump duty control](#pump-duty-control) below. |
+| Shortest hot-water leg (`mode_leg_dhw_min_minutes`) | 10 min | 0–15, 1 steps | With **Pump duty control** at Control, a hot-water leg is at least this long; a shorter one is lengthened. 0 turns it off. |
 | Heating start hysteresis | none | `sensor` / `number` / `input_number`, K | Optional. The pump's own heating start hysteresis, a temperature difference; the heating floor's lift is never below it. |
 | Hot water start hysteresis | none | `sensor` / `number` / `input_number`, K | Optional. The pump's own hot water start hysteresis, a temperature difference; the plan places no charge on a tank at or above the hot water target less this. |
 | Defrosting | from setup | a binary sensor | On while the pump reverses to melt frost off the outdoor coil. |
@@ -866,6 +868,18 @@ writes, at every 15-minute plan step:
   the whole step and the other follows in the next one. On a pump with no single-duty mode, each part is *Heating
   + DHW* with the other duty's set-point lowered to its gate. A boost or a
   disinfection cycle keeps *Heating + DHW* for the whole step.
+- **Legs have a shortest length.** A hot-water leg shorter than *Shortest
+  hot-water leg* is lengthened to it and the step's heating shrinks; a step
+  left with under 5 minutes of heating is served as hot water. A heating leg
+  shorter than *Shortest heating leg between hot-water legs* with hot water on
+  both sides is served as hot water. An idle step keeps the mode before it, so
+  a leg counts the idle steps after it. When a re-plan changes the step being
+  served, the pump leaves neither a hot-water leg nor a heating leg entered
+  from hot water before its shortest length, and enters no duty the plan keeps
+  for less than that duty's shortest leg. A boost, a block, a disinfection
+  cycle and a mode the plan does not command are never held. The plan prices
+  the heating minutes this moves to hot water as heat the house does not get.
+  Both default to 10 minutes; 0 turns either off.
 - **A switch that stops the compressor is priced.** Some pumps stop the
   compressor when the mode changes between hot water and heating. The
   optimizer counts only some of the switches it writes, among the conditions
diff --git a/tests/case_closures.json b/tests/case_closures.json
index b80b16093f..701826ebd2 100644
--- a/tests/case_closures.json
+++ b/tests/case_closures.json
@@ -1,5 +1,5 @@
 {"version": 1,
- "recorded_at": "f184477ba8280d0b18b2937533ee3e0c3b3d2905",
+ "recorded_at": "dc73afe7b49e52e36bdf4e274aba12688ac99fd6",
  "files": [
   "blueprints/automation/notifications.yaml",
   "custom_components/heatpump_optimizer/__init__.py",
@@ -599,7 +599,12 @@
   "tools/replay/debug_replay.py",
   "tools/replay/export.py",
   "tools/replay/synthesize.py",
-  "tools/site/package-lock.json"
+  "tools/site/package-lock.json",
+  "custom_components/heatpump_optimizer/comfort_floor.py",
+  "custom_components/heatpump_optimizer/dhw_start.py",
+  "custom_components/heatpump_optimizer/flow_anchor.py",
+  "custom_components/heatpump_optimizer/flow_limit.py",
+  "tests/features_plan.py"
  ],
  "scripts": {
   "tests/entities.py": {
@@ -926,6 +931,13 @@
     "Room history and the identifiability report": {"files": [1, 2, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 79, 80, 81, 82, 83, 84, 85, 86, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 105, 106, 107, 111, 112, 114, 121, 127, 128, 132, 134, 135, 136, 138, 140, 141, 142, 143, 144, 145, 146, 147, 149, 151, 152, 153, 155, 156], "hash": "46d856d5b083dc65f60599963f041bfdc3937c35", "needs": ["#1067 W1067-G3 \u2014 a direct plant prices its flow-curve lift", "#1067 W1067-G5 \u2014 the disinfection switch, observe first", "#1067 W1067-G7b-1 \u2014 pre-filling options from a heat-pump device", "#1067 W1067-G7b-3 \u2014 the fuzzy fallback and its labelled corpus", "#1230 \u2014 _apply_dhw_min_run replays the whole horizon per weak slot", "#1329: the sysid arm/adopt gate opens on the plants the tree ships", "#1755 \u2014 the worker-fallback streak and cause are per entry, not per hass", "#1913 SW-4 \u2014 GCHV Modbus silent transport via night-mode 518/519", "#2255 \u2014 one cost source and a coverage-scaled open month", "#236/#237/#240 \u2014 the coordinator's lifecycle seam", "#3616 R11-OUTSIDE-ROOMS-P1: a room list read, summarised, kept out of input health", "#3616 R11-OUTSIDE-ROOMS-P2: a room short of its target lifts the solve's comfort floor", "#3616: a floor-return reading far above the room does not seed the slab", "#369/#370/#1738 \u2014 the duplication window can fire, and --record refuses a laundered regression", "#511 \u2014 the solve worker under Home Assistant's module naming", "#524 \u2014 an unpicklable solve RESULT must raise, never become the plan", "#525 \u2014 nothing blocking runs on Home Assistant's event loop", "#783 \u2014 in-process fallback is capped, not permanent", "3L-G5 \u2014 DHW set-point consistency (#408)", "A factory reset returns settings, learners or both to their defaults", "A zone-sensor swap and the reset action void the heat-loss learners", "Active system identification (item 18)", "Actuation routing: every accepted domain reaches its consumer (#1526)", "Capacity tariff (item 8)", "DHW refill coil in the wood tank (v3.15.1)", "Economy mode (audit item 4)", "Input staleness watchdog (item 12)", "Lower floor temperature sensor (item 30)", "N-service-clamp/P1 \u2014 the manual plan's expiry clamps to its window and a store sample count loads bounded (D1-s2-54, D1-s2-03)", "One bounded Newton step behind both heat-loss learners (#193 S7)", "P1/P2 \u2014 a stored instant loads aware, or not at all (D1-s1-01, D1-s3-01, D1-s1-02, D1-s3-05)", "P1/P2 \u2014 the pump-duty arbiter's record, unload and mode route, and the frequency map (D1-s3-02, D1-s3-03, D12-s2-02, D1-s3-06)", "P1/P2/N-min-gap \u2014 the defrost, price-shape and peak stores and the feed parsers (D1-s4-01, D1-s4-03, D1-s5-02, D1-s5-03, D1-s5-04)", "P5 \u2014 sysid stands down on the learner freeze, and names every refusal (#1523, #1525)", "R10 N-staleness: the age limit keyed on how a source reports (D14-s3-02)", "R10-CEILING-PROBE: the experiment's step reaches the pump; the ceiling store", "R10-DEMAND-OVERBOOK: the unsensed slab advances by metered heat (#2499)", "R10-DRAW-MAP-EVIDENCE part A: map rows and the learner exclusion", "R10-DUTY-SWITCH-PLANNER-PRICE: the planner prices a duty switch that stops the compressor (pull request 3420, Bankaifan)", "R10-GENERIC-HEAT-CURVE \u2014 the displace through a number entity, kind offset", "R10-GENERIC-HEAT-CURVE-PERSISTENT \u2014 kind persistent: a stored curve parameter", "R10-HEAT-METER: a delivered-heat counter, split by the mode dwell (#2261)", "R10-HOTFIX-COP-UNMEASURED: a COP sample is measured only from metered heat over metered power", "R10-PROD-RESIDUE-PINS: one plan step width in the arbiter; shutdown re-arms the hass latches", "R10-PUMP-MODEL -- DHW lift, the duty floor channel, the step-start fold", "R11-OUTSIDE-HONEST-STARTS-RUNS: the start count and committed runs", "R11-SEAM-actuation-release: one restore owner for every written entity (ADR-004, D16 ruling 2026-11-15)", "R8-D2-s2-01 \u2014 the capacity bill from each tariff's stated rule (#1512)", "R8-P3 \u2014 one COP law, one humidity, at every planning seam (#1520, #1530)", "R8-P8 round 3: mutation survivors on lines this diff's files carry", "R9 F1.5 \u2014 the worker's spawn and its stop (D1-s2-55, D1-s2-05)", "R9 N-future-instant: a persisted instant ahead of the clock (FI-sw1, FI-sw2, FI-sw3, FI-sw4, FI-rca1)", "R9 P11: the stub clock is aware by default and the stub Store honours version (D1-s1-52, #1740)", "R9 P2: presence answers, not key presence (D12-s3-01, D14-s2-01)", "R9 P2: the cycle's own outcome -- covering quarter, fenced steps, failed solves, an honest press (D2-s3-01, D1-s2-51, D1-s2-91, D1-s4-02, D10-s1-02)", "R9 P6: the unprobed plant state advances from the plan (D12-s1-01)", "R9 P8: money units follow the price feed; bounds scale (D14-s2-02, D12-s3-81)", "R9 vi-b: the evaluation memo's own arms (UX-6)", "Regressions", "Runtime parameter updates", "Store loaders discard corrupt payloads (#238)", "T2 \u2014 peak & power (#7 #5 #3 #22)", "T3 \u2014 hot water (#32 #18 #20 #24 #47 #9 #28 #6)", "T4a \u2014 insurance and detectors (#42 #26 #11 #12)", "T4b \u2014 weather inputs and learners (#21 #30 #17 #36 #53 #2)", "T5 \u2014 comfort floors (#16 #54)", "T7 \u2014 inverter frequency (#61)", "The batched objective prices the cost half per batch (#948)", "The batched trajectory is the scalar trajectory, bit for bit", "Two-hour boost overlays", "Two-zone loss split learning (item 31)", "Unit-correct write target for flow set-point entities (#398)", "Unknown price horizon (item 7)", "Unload lifecycle and Tibber failure semantics (D10-06/07/09)", "W5-G7 t1: the coordinator's core lifecycle and error paths (#195)", "W5-G7 t2: the learning seam's guards and store arms (#195)", "W5-G7 t5: the lifecycle methods (#195)", "W5-G8 b: advisories and the worker bootstrap (#195)", "apply_topology accepts every place the setup page draws (#546)", "duty-switch restart learning, part A (design duty-switch-restart-learning)", "early cut-off \u2014 a warm room stops a space-heating pump inside the interval", "exception translations (D10-17, #217)", "pump-duty arbiter \u2014 mode and set-points per plan step, held while the optimizer is active", "service operational failures raise (D10-04, #294)", "smart_write: the optimizer commands the valve (item 29)", "stuck prices skip the service solve (#239)", "supply switch at step boundaries (#2492, R10-SAV-ACTUATION)", "supply switch: minimum run and pause, restart", "supply switch: the cycle writes the step it lands in", "sysid refuses a shrunk drift that landed in UA (R3-D2-03 / #778)", "sysid two-state fit survives a drifting room sensor (R6 D7-03)", "sysid under sensor noise (D2-01) and a reachable gate (D7-02)", "v4.0.2 \u2014 entry lifecycle, the solve boundary, store writes", "v5.1.1 \u2014 reloads that change nothing, and setups that do not solve", "v5.1.10 \u2014 a commanded cycle is credited only when something saw it", "v5.1.10 \u2014 free disinfection cannot latch the timer either", "v5.1.10 \u2014 the disinfection timer cannot latch", "v5.1.3 \u2014 an unusable sensor freezes the learners, not just a quiet one", "v5.3.0 review 2 \u2014 the block never actuates", "v5.3.0 review 2 \u2014 the health watch judges like against like", "v5.3.0 review 2 \u2014 the smaller repairs", "v5.3.0 review \u2014 presence is not trust (the defrost derate)", "v5.3.0 \u2014 offline, fault and cooling freeze the real learners", "\u00b0F set-points: one unit rule for every set-point write (D12-s3-01, L1, L2)"], "seconds": 0.23},
     "R11-OWNER-CARD-EXTERNAL-HEAT: the binary sensors the card reads by id suffix": {"files": [1, 2, 3, 5, 6, 7, 9, 11, 12, 14, 15, 16, 17, 20, 22, 23, 24, 25, 26, 28, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 80, 81, 82, 83, 84, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 103, 105, 106, 107, 108, 111, 112, 114, 121, 128, 134, 135, 138, 149, 151, 152, 155, 156], "hash": "6c8ce18d30e776679bd1e81b5d668ee5a4f3afed", "needs": ["#1067 W1067-G3 \u2014 a direct plant prices its flow-curve lift", "#1067 W1067-G5 \u2014 the disinfection switch, observe first", "#1067 W1067-G7b-1 \u2014 pre-filling options from a heat-pump device", "#1067 W1067-G7b-3 \u2014 the fuzzy fallback and its labelled corpus", "#1755 \u2014 the worker-fallback streak and cause are per entry, not per hass", "#1913 SW-4 \u2014 GCHV Modbus silent transport via night-mode 518/519", "#2255 \u2014 one cost source and a coverage-scaled open month", "#236/#237/#240 \u2014 the coordinator's lifecycle seam", "#3616 R11-OUTSIDE-ROOMS-P1: a room list read, summarised, kept out of input health", "#3616 R11-OUTSIDE-ROOMS-P2: a room short of its target lifts the solve's comfort floor", "#3616: a floor-return reading far above the room does not seed the slab", "#369/#370/#1738 \u2014 the duplication window can fire, and --record refuses a laundered regression", "#511 \u2014 the solve worker under Home Assistant's module naming", "#524 \u2014 an unpicklable solve RESULT must raise, never become the plan", "#525 \u2014 nothing blocking runs on Home Assistant's event loop", "#783 \u2014 in-process fallback is capped, not permanent", "3L-G5 \u2014 DHW set-point consistency (#408)", "A factory reset returns settings, learners or both to their defaults", "A zone-sensor swap and the reset action void the heat-loss learners", "Actuation routing: every accepted domain reaches its consumer (#1526)", "DHW refill coil in the wood tank (v3.15.1)", "Economy mode (audit item 4)", "Input staleness watchdog (item 12)", "N-service-clamp/P1 \u2014 the manual plan's expiry clamps to its window and a store sample count loads bounded (D1-s2-54, D1-s2-03)", "One bounded Newton step behind both heat-loss learners (#193 S7)", "P1/P2 \u2014 a stored instant loads aware, or not at all (D1-s1-01, D1-s3-01, D1-s1-02, D1-s3-05)", "P1/P2 \u2014 the pump-duty arbiter's record, unload and mode route, and the frequency map (D1-s3-02, D1-s3-03, D12-s2-02, D1-s3-06)", "P5 \u2014 sysid stands down on the learner freeze, and names every refusal (#1523, #1525)", "R10 N-staleness: the age limit keyed on how a source reports (D14-s3-02)", "R10-CEILING-PROBE: the experiment's step reaches the pump; the ceiling store", "R10-DEMAND-OVERBOOK: the unsensed slab advances by metered heat (#2499)", "R10-DRAW-MAP-EVIDENCE part A: map rows and the learner exclusion", "R10-GENERIC-HEAT-CURVE \u2014 the displace through a number entity, kind offset", "R10-GENERIC-HEAT-CURVE-PERSISTENT \u2014 kind persistent: a stored curve parameter", "R10-HEAT-METER: a delivered-heat counter, split by the mode dwell (#2261)", "R10-HOTFIX-COP-UNMEASURED: a COP sample is measured only from metered heat over metered power", "R10-PROD-RESIDUE-PINS: one plan step width in the arbiter; shutdown re-arms the hass latches", "R10-PUMP-MODEL -- DHW lift, the duty floor channel, the step-start fold", "R11-SEAM-actuation-release: one restore owner for every written entity (ADR-004, D16 ruling 2026-11-15)", "R8-P3 \u2014 one COP law, one humidity, at every planning seam (#1520, #1530)", "R8-P8 round 3: mutation survivors on lines this diff's files carry", "R9 F1.5 \u2014 the worker's spawn and its stop (D1-s2-55, D1-s2-05)", "R9 N-future-instant: a persisted instant ahead of the clock (FI-sw1, FI-sw2, FI-sw3, FI-sw4, FI-rca1)", "R9 P11: the stub clock is aware by default and the stub Store honours version (D1-s1-52, #1740)", "R9 P2: presence answers, not key presence (D12-s3-01, D14-s2-01)", "R9 P2: the cycle's own outcome -- covering quarter, fenced steps, failed solves, an honest press (D2-s3-01, D1-s2-51, D1-s2-91, D1-s4-02, D10-s1-02)", "R9 P6: the unprobed plant state advances from the plan (D12-s1-01)", "R9 P8: money units follow the price feed; bounds scale (D14-s2-02, D12-s3-81)", "Room history and the identifiability report", "Store loaders discard corrupt payloads (#238)", "T2 \u2014 peak & power (#7 #5 #3 #22)", "T3 \u2014 hot water (#32 #18 #20 #24 #47 #9 #28 #6)", "T4a \u2014 insurance and detectors (#42 #26 #11 #12)", "T4b \u2014 weather inputs and learners (#21 #30 #17 #36 #53 #2)", "T7 \u2014 inverter frequency (#61)", "Two-hour boost overlays", "Two-zone loss split learning (item 31)", "Unit-correct write target for flow set-point entities (#398)", "Unknown price horizon (item 7)", "Unload lifecycle and Tibber failure semantics (D10-06/07/09)", "W5-G7 t1: the coordinator's core lifecycle and error paths (#195)", "W5-G7 t2: the learning seam's guards and store arms (#195)", "W5-G7 t5: the lifecycle methods (#195)", "W5-G8 b: advisories and the worker bootstrap (#195)", "apply_topology accepts every place the setup page draws (#546)", "duty-switch restart learning, part A (design duty-switch-restart-learning)", "early cut-off \u2014 a warm room stops a space-heating pump inside the interval", "exception translations (D10-17, #217)", "pump-duty arbiter \u2014 mode and set-points per plan step, held while the optimizer is active", "service operational failures raise (D10-04, #294)", "smart_write: the optimizer commands the valve (item 29)", "stuck prices skip the service solve (#239)", "supply switch at step boundaries (#2492, R10-SAV-ACTUATION)", "supply switch: minimum run and pause, restart", "supply switch: the cycle writes the step it lands in", "sysid two-state fit survives a drifting room sensor (R6 D7-03)", "v4.0.2 \u2014 entry lifecycle, the solve boundary, store writes", "v5.1.1 \u2014 reloads that change nothing, and setups that do not solve", "v5.1.10 \u2014 a commanded cycle is credited only when something saw it", "v5.1.10 \u2014 free disinfection cannot latch the timer either", "v5.1.10 \u2014 the disinfection timer cannot latch", "v5.1.3 \u2014 an unusable sensor freezes the learners, not just a quiet one", "v5.3.0 review 2 \u2014 the block never actuates", "v5.3.0 review 2 \u2014 the health watch judges like against like", "v5.3.0 review 2 \u2014 the smaller repairs", "v5.3.0 \u2014 offline, fault and cooling freeze the real learners", "\u00b0F set-points: one unit rule for every set-point write (D12-s3-01, L1, L2)"], "seconds": 0.01}
    }
+  },
+  "tests/features_plan.py": {
+   "blob": "d517f8cc1c521e82f648df8c0cbfebac4322e436", "header_hash": "de9969deea827c35a9fcc2b46b904734708d7b44",
+   "header": [1, 2, 3, 4, 7, 12, 14, 17, 20, 22, 24, 25, 29, 30, 32, 33, 34, 36, 37, 39, 41, 46, 47, 49, 51, 52, 53, 54, 59, 61, 62, 64, 68, 69, 71, 72, 75, 77, 82, 83, 84, 91, 94, 98, 99, 100, 105, 107, 112, 121, 122, 134, 135, 136, 138, 139, 141, 143, 145, 146, 147, 149, 151, 152, 153, 154, 155, 599, 600, 601, 602, 603],
+   "spans": {
+    "minimum heating and hot-water mode legs (R11-OWNER-MODE-LEGS, #3859)": {"files": [1, 2, 3, 4, 7, 11, 12, 13, 14, 16, 17, 20, 21, 24, 25, 29, 30, 32, 33, 34, 36, 37, 39, 41, 43, 44, 46, 47, 49, 51, 52, 53, 54, 55, 59, 61, 62, 64, 66, 67, 68, 69, 71, 72, 75, 76, 77, 82, 83, 84, 91, 94, 95, 98, 99, 100, 101, 102, 103, 104, 105, 107, 112, 121, 134, 135, 136, 137, 140, 141, 145, 146, 147, 148, 149, 150, 151, 153, 155, 599, 601, 602, 603], "hash": "014edbe3a6e73510a480a008ed45a0184fb38260", "needs": [], "seconds": 2.06}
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
index ef895f036c..9e889a0d95 100644
--- a/tests/ci_budgets.json
+++ b/tests/ci_budgets.json
@@ -25,8 +25,8 @@
  "archscore.untyped_payload_keys": 0,
  "archscore.unused_boundary_imports": 0,
  "critical_path_minutes": 23.574,
- "reason": "Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
+ "reason": "script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
  "recorded_at": "96d8a05b21594b9df107588a80b46a9d245c0e17",
- "script_runs_full_case_pr": 68,
- "script_runs_per_push": 56
+ "script_runs_full_case_pr": 70,
+ "script_runs_per_push": 58
 }
diff --git a/tests/closures.json b/tests/closures.json
index 550777f443..5d04504a88 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -1651,6 +1651,7 @@
    "tests/entities.py",
    "tests/env_drift.py",
    "tests/features.py",
+   "tests/features_plan.py",
    "tests/finite_boundary.py",
    "tests/frontend.py",
    "tests/gate_lock.py",
@@ -2084,6 +2085,7 @@
    "tests/env_drift.py",
    "tests/features.py",
    "tests/features_frozen_budgets.json",
+   "tests/features_plan.py",
    "tests/finite_boundary.py",
    "tests/frontend.py",
    "tests/gate_lock.py",
@@ -2807,6 +2809,100 @@
    "tools/devices/gen_device_fixtures.py",
    "tools/devices/measure_prefill_corpus.py"
   ],
+  "tests/features_plan.py": [
+   "custom_components/heatpump_optimizer/__init__.py",
+   "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/away.py",
+   "custom_components/heatpump_optimizer/batchmath.py",
+   "custom_components/heatpump_optimizer/boost.py",
+   "custom_components/heatpump_optimizer/comfort_band.py",
+   "custom_components/heatpump_optimizer/comfort_floor.py",
+   "custom_components/heatpump_optimizer/comfort_learning.py",
+   "custom_components/heatpump_optimizer/config_flow.py",
+   "custom_components/heatpump_optimizer/const.py",
+   "custom_components/heatpump_optimizer/currency.py",
+   "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_draws.py",
+   "custom_components/heatpump_optimizer/dhw_planner.py",
+   "custom_components/heatpump_optimizer/dhw_schedule.py",
+   "custom_components/heatpump_optimizer/dhw_start.py",
+   "custom_components/heatpump_optimizer/draw_range.py",
+   "custom_components/heatpump_optimizer/drift.py",
+   "custom_components/heatpump_optimizer/duty_ledger.py",
+   "custom_components/heatpump_optimizer/duty_legs.py",
+   "custom_components/heatpump_optimizer/duty_switch.py",
+   "custom_components/heatpump_optimizer/entity.py",
+   "custom_components/heatpump_optimizer/entry_config.py",
+   "custom_components/heatpump_optimizer/flow_anchor.py",
+   "custom_components/heatpump_optimizer/flow_lift.py",
+   "custom_components/heatpump_optimizer/flow_limit.py",
+   "custom_components/heatpump_optimizer/freq_control.py",
+   "custom_components/heatpump_optimizer/frost_hold.py",
+   "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_curve.py",
+   "custom_components/heatpump_optimizer/inputs.py",
+   "custom_components/heatpump_optimizer/issues.py",
+   "custom_components/heatpump_optimizer/ledger.py",
+   "custom_components/heatpump_optimizer/log_latch.py",
+   "custom_components/heatpump_optimizer/manual_plan.py",
+   "custom_components/heatpump_optimizer/mixing_valve.py",
+   "custom_components/heatpump_optimizer/modbus_prefill.py",
+   "custom_components/heatpump_optimizer/name_match.py",
+   "custom_components/heatpump_optimizer/off_restore.py",
+   "custom_components/heatpump_optimizer/optimizer.py",
+   "custom_components/heatpump_optimizer/payload.py",
+   "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/prefill_offer.py",
+   "custom_components/heatpump_optimizer/presets.py",
+   "custom_components/heatpump_optimizer/price_model.py",
+   "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/pump_arbiter.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
+   "custom_components/heatpump_optimizer/pv.py",
+   "custom_components/heatpump_optimizer/quick_setup.py",
+   "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/rooms.py",
+   "custom_components/heatpump_optimizer/running_signal.py",
+   "custom_components/heatpump_optimizer/runs.py",
+   "custom_components/heatpump_optimizer/slot_drivers.py",
+   "custom_components/heatpump_optimizer/store.py",
+   "custom_components/heatpump_optimizer/strings.json",
+   "custom_components/heatpump_optimizer/supply_hold.py",
+   "custom_components/heatpump_optimizer/sysid.py",
+   "custom_components/heatpump_optimizer/tariff.py",
+   "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/translations/de.json",
+   "custom_components/heatpump_optimizer/translations/en.json",
+   "custom_components/heatpump_optimizer/translations/sv.json",
+   "custom_components/heatpump_optimizer/wear.py",
+   "custom_components/heatpump_optimizer/wood_fuel.py",
+   "tests/features_plan.py",
+   "tests/harness.py",
+   "tests/hastub/homeassistant/__init__.py",
+   "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/const.py",
+   "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/data_entry_flow.py",
+   "tests/hastub/homeassistant/exceptions.py",
+   "tests/hastub/homeassistant/helpers/__init__.py",
+   "tests/hastub/homeassistant/helpers/aiohttp_client.py",
+   "tests/hastub/homeassistant/helpers/config_validation.py",
+   "tests/hastub/homeassistant/helpers/entity.py",
+   "tests/hastub/homeassistant/helpers/entity_registry.py",
+   "tests/hastub/homeassistant/helpers/event.py",
+   "tests/hastub/homeassistant/helpers/issue_registry.py",
+   "tests/hastub/homeassistant/helpers/selector.py",
+   "tests/hastub/homeassistant/helpers/storage.py",
+   "tests/hastub/homeassistant/helpers/translation.py",
+   "tests/hastub/homeassistant/helpers/typing.py",
+   "tests/hastub/homeassistant/helpers/update_coordinator.py",
+   "tests/hastub/homeassistant/loader.py",
+   "tests/hastub/homeassistant/util/__init__.py",
+   "tests/hastub/homeassistant/util/dt.py"
+  ],
   "tests/finite_boundary.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
@@ -4814,6 +4910,7 @@
    "dev/audit/harnesses/learner_inputs_swap.py",
    "dev/audit/harnesses/livehead_cancels.py",
    "dev/audit/harnesses/merge_subject_guard_block.mjs",
+   "dev/audit/harnesses/mode_legs.py",
    "dev/audit/harnesses/mutant_guard.py",
    "dev/audit/harnesses/mutant_run_diff_shards.py",
    "dev/audit/harnesses/mutation_draw_cost.py",
@@ -6404,7 +6501,7 @@
   },
   "tests/block_duty.py": {
    "rc": 0,
-   "seconds": 23.4
+   "seconds": 10.5
   },
   "tests/boost_drift_replay.py": {
    "rc": 0,
@@ -6424,7 +6521,7 @@
   },
   "tests/cycle_lane.py": {
    "rc": 0,
-   "seconds": 317.8
+   "seconds": 39.5
   },
   "tests/debug_collect.py": {
    "rc": 0,
@@ -6436,7 +6533,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 62.4
+   "seconds": 22.7
   },
   "tests/dst_checks.py": {
    "rc": 0,
@@ -6444,11 +6541,11 @@
   },
   "tests/edge.py": {
    "rc": 0,
-   "seconds": 60.2
+   "seconds": 29.1
   },
   "tests/entities.py": {
    "rc": 0,
-   "seconds": 1067.1
+   "seconds": 2725.0
   },
   "tests/env_drift.py": {
    "rc": 0,
@@ -6458,6 +6555,10 @@
    "rc": 0,
    "seconds": 2235.0
   },
+  "tests/features_plan.py": {
+   "rc": 0,
+   "seconds": 3.7
+  },
   "tests/finite_boundary.py": {
    "rc": 0,
    "seconds": 96.8
@@ -6468,7 +6569,7 @@
   },
   "tests/golden.py": {
    "rc": 0,
-   "seconds": 0.5
+   "seconds": 1.1
   },
   "tests/guard_pins.py": {
    "rc": 0,
@@ -6504,7 +6605,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 1.7
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -6512,15 +6613,15 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 434.9
+   "seconds": 732.5
   },
   "tests/structure.py": {
    "rc": 0,
-   "seconds": 50.4
+   "seconds": 23.2
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 37.7
+   "seconds": 0.8
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index cca37c391a..2cd2195e87 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -5502,8 +5502,8 @@ async def self_check():
         config_flow.validate_tibber_token = real_validate
 
     # Mutation 3: the options grid page's month-mask validation is a no-op.
-    real_months = config_flow._valid_months_spec
-    config_flow._valid_months_spec = lambda spec: True
+    real_months = config_flow.grid_fee.valid_months_spec
+    config_flow.grid_fee.valid_months_spec = lambda spec: True
     try:
         await seed_base_entry()
         flow, entry, _ = fresh_options()
@@ -5523,7 +5523,7 @@ async def self_check():
             )
         )
     finally:
-        config_flow._valid_months_spec = real_months
+        config_flow.grid_fee.valid_months_spec = real_months
 
     # Mutation 4: the reconfigure guard runs on the entry's OWN identity --
     # the exemption removed. The wrapper runs the REAL guard against the
diff --git a/tests/entities.py b/tests/entities.py
index 7f4c513dd3..0477924175 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -16215,7 +16215,7 @@ def _mig_raw_numbers(read):
 
 _MIG_NUMERIC_PARSES = {
     const.finite_float, _mig_entry._nonzero_number, _mig_entry._interval_minutes,
-    _mig_entry._lead_minutes, _mig_entry._whole, _mig_entry._refused_number,
+    _mig_entry._lead_minutes, _mig_entry._leg_minutes, _mig_entry._whole, _mig_entry._refused_number,
 }
 _mig_parse = {f.name: f.metadata["parse"] for f in _mig_fields(_MigEC) if f.metadata}
 _mig_class = {
diff --git a/tests/features.py b/tests/features.py
index d87e61200d..acaa66a89d 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -65751,6 +65751,7 @@ def _pa_result(duties):
 
 
 _PA_IDS = __import__("itertools").count()
+_ML_OFF = {"mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}  # the minimum mode legs off (R11-OWNER-MODE-LEGS): its users pin the split alone
 
 
 class _PaCoord:
@@ -65765,7 +65766,7 @@ class _PaCoord:
             "heat_pump_mode_entity": "select.pump_mode",
             "dhw_setpoint_entity": "number.dhw_set",
             "space_setpoint_entity": "number.water_set",
-            "space_setpoint_unit": "flow" if flow else "indoor",
+            "space_setpoint_unit": "flow" if flow else "indoor", **_ML_OFF,
         })
         self._mode = _PA_AUTO
         self.stale = False
@@ -92046,7 +92047,7 @@ class _DsArb:
         })
         self._config = {
             "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode",
-            "compressor_freq_sensor": "sensor.freq", **(extra or {}),
+            "compressor_freq_sensor": "sensor.freq", **_ML_OFF, **(extra or {}),
         }
         self.plan = SimpleNamespace(
             timestamps=[_DS_T0, _DS_T0 + timedelta(minutes=15)], power_schedule=[1.0, 1.5],
@@ -92636,7 +92637,7 @@ R.check(
 
 
 # Part B (the group's ruling on rule c): the arbiter's split of a both step reads
-# the learner's latches through ``duty_switch.both_step_duty``.
+# the learner's latches through ``duty_switch.served_leg``.
 def _ds_split(learner, plan=None, minutes=range(15), between=None, c=None):
     """The duty ``_share`` serves at each minute of ``minutes``; ``between(c, minute)`` runs before each read."""
     if c is None:
@@ -92721,14 +92722,14 @@ R.check(
 _ds_censored = _ds_learner(dhw_space=(6.0, 0.0, True, []), space_dhw=_DS_ON)
 _ds_cens_rule = _ds_censored.split()
 _ds_edges = (_ds_split(_ds_mod.DutySwitchLearner(), minutes=(7.5 - 1 / 60, 7.5)), _ds_cens_rule,
-             [leg for leg, _m in _ds_legs.both_step_legs(5.01, 9.99, 15.0, _ds_cens_rule, "space")],
-             [leg for leg, _m in _ds_legs.both_step_legs(5.01, 9.99, 15.0, (_ds_cens_rule[0], _ds_cens_rule[1] + 0.02),
-                                                         "space")])
+             [leg for leg, _m in _ds_legs.plan_legs([5.01, 1.0], [9.99, 0.0], rule=_ds_cens_rule)[0]],
+             [leg for leg, _m in _ds_legs.plan_legs([5.01, 1.0], [9.99, 0.0],
+                                                    rule=(_ds_cens_rule[0], _ds_cens_rule[1] + 0.02))[0]])
 R.check(
     "on the bounds: hot water's share ends at its own instant, a second later than one second before it; and a "
     "direction whose every off time was censored adds no off time to the whole-step bound (5.01 min second share "
     "split, under a 5.02 min minimum whole)",
-    _ds_edges == ("ds", ("dhw", 0.0), ["dhw", "space"], ["dhw"]),
+    _ds_edges == ("ds", _ds_legs.LegRule("dhw", 0.0), ["dhw", "space"], ["dhw"]),
     str(_ds_edges),
 )
 # One leg rule (R10-DUTY-SWITCH-PLANNER-PRICE carry c3ad1545): the planner's
@@ -92882,9 +92883,9 @@ R.check(
     "signal it hears imports none of them nor it; the pure half of wear stays pure",
     _ds_readers == ["coordinator.py", "pump_arbiter.py", "sensor.py"]
     and sorted(set(_ds_plan_uses)) == ["planner_fields", "record_for", "running_now"]
-    and _ds_uses == ["STOP_WINDOW_S", "SwitchContext", "attach", "both_step_duty", "detach",
+    and _ds_uses == ["STOP_WINDOW_S", "SwitchContext", "attach", "detach",
                      "note_mode_write", "note_pass", "planner_fields", "record_for", "running_now",
-                     "starts_attributes"]
+                     "served_leg", "starts_attributes"]
     and not _ds_own & {"pump_arbiter", "sensor", "coordinator"}
     and not _ds_rs_own & {"duty_switch", "pump_arbiter", "sensor", "coordinator"}
     and "homeassistant" not in (_ds_pkg / "wear.py").read_text(),
@@ -94478,7 +94479,7 @@ _rp2_plan = _PaNS(
     timestamps=[_PA_T0], power_schedule=[3.0], dhw_power_schedule=[2.0],
     optimal_setpoints=[21.0],
 )
-_rp2_inp = _PaNS(mode=_PA_AUTO, disinfecting=False, plan=_rp2_plan)
+_rp2_inp = _PaNS(mode=_PA_AUTO, disinfecting=False, plan=_rp2_plan, config=_ML_OFF)
 
 
 def _rp2_share(minutes_in):
@@ -97494,7 +97495,7 @@ def _dsp_served(space, dhw, minute, floor):
         optimal_setpoints=[21.0], duty_floor_kw=floor,
     )
     now = _DSP_T0 + timedelta(minutes=minute)
-    inp = _DspNS(mode=_DSP_AUTO, disinfecting=False, plan=plan)
+    inp = _DspNS(mode=_DSP_AUTO, disinfecting=False, plan=plan, config=_ML_OFF)
     return _dsp_pa._share(_dsp_coord, inp, _dsp_pa.step_duty(plan, now), now)
 
 
@@ -98212,7 +98213,7 @@ R.check(
     "(leg_rule), so its ban is only the step before heating, a two-leg step's inside "
     "switch is heating to hot water and weighs nothing, and the step is not charged; "
     "control, the default rule bans the heating step too, weighs and charges it",
-    _DSP_SF == ("space", None)
+    _DSP_SF == _dsp_dl.LegRule("space", None)
     and _dsp_sf_ban == [False, True, False, False, False]
     and _dsp_dl.switch_ban(np.array([0, 0, 2.0, 0, 0]), (1.0, 0.0), None).tolist()
     == [False, True, True, False, False]
@@ -99043,8 +99044,8 @@ R.check(
     "3849's read is DEFAULT_RULE, hot water first and never merged; control: "
     "the same pairs read as latched serve space first",
     _dsp_i49.split() == _dsp_dl.DEFAULT_RULE
-    and _dsp_dl.leg_rule(*_dsp_i49.planner_pairs()) == ("space", None)
-    and _dsp_i49_on.split() == ("space", None),
+    and _dsp_dl.leg_rule(*_dsp_i49.planner_pairs()) == _dsp_dl.LegRule("space", None)
+    and _dsp_i49_on.split() == _dsp_dl.LegRule("space", None),
     f"{_dsp_i49.split()} {_dsp_dl.leg_rule(*_dsp_i49.planner_pairs())} {_dsp_i49_on.split()}",
 )
 R.check(
@@ -99052,10 +99053,10 @@ R.check(
     "priced switch the other way serves space first, as with that switch unpriced; "
     "control: both latched serve hot water first and merge into heating",
     _dsp_dl.leg_rule((1.0, 0.4), (501.0, 0.0), (False, True))
-    == _dsp_dl.leg_rule((1.0, 0.0), (501.0, 0.0)) == ("space", None)
-    and _dsp_dl.leg_rule((1.0, 0.4), (501.0, 0.0)) == ("dhw", 501.0 / 60.0)
-    and _dsp_dl.leg_rule((0.4, 1.0), (0.0, 300.0), (True, False)) == ("dhw", None)
-    and _dsp_dl.leg_rule((0.4, 1.0), (0.0, 300.0)) == ("dhw", 0.0),
+    == _dsp_dl.leg_rule((1.0, 0.0), (501.0, 0.0)) == _dsp_dl.LegRule("space", None)
+    and _dsp_dl.leg_rule((1.0, 0.4), (501.0, 0.0)) == _dsp_dl.LegRule("dhw", 501.0 / 60.0)
+    and _dsp_dl.leg_rule((0.4, 1.0), (0.0, 300.0), (True, False)) == _dsp_dl.LegRule("dhw", None)
+    and _dsp_dl.leg_rule((0.4, 1.0), (0.0, 300.0)) == _dsp_dl.LegRule("dhw", 0.0),
 )
 # One rule, read twice: every learner state the census enumerates (each
 # direction empty, unlatched with a stop, latched with a stop, latched all kept)
@@ -99097,20 +99098,19 @@ _dsp_nomask_cfg.duty_switch_stop_probability = (1.0, 0.0)
 R.check(
     "a configuration that never sets the mask reads its pair as latched: hot "
     "water to heating alone stopping serves space first",
-    _dsp_om._leg_rule(_DspOpt(_DspTM(_DspTP()), _dsp_nomask_cfg)) == ("space", None),
+    _dsp_om._leg_rule(_DspOpt(_DspTM(_DspTP()), _dsp_nomask_cfg)) == _dsp_dl.LegRule("space", None),
 )
 _dsp_i49_rec = _dsp_ds._Record(None, None, learner=_dsp_i49, loaded=True)
 _dsp_i49_start = datetime(2026, 11, 21, 12, 30, tzinfo=UTC)
-_dsp_i49_legs = [
-    _dsp_ds.both_step_duty(_dsp_i49_rec, _dsp_i49_start, _dsp_i49_start + timedelta(minutes=m),
-                           2.0, 2.0, 15.0, "space")
-    for m in (0, 7, 8, 14)
-]
+_dsp_i49_res = SimpleNamespace(timestamps=[_dsp_i49_start, _dsp_i49_start + timedelta(minutes=15)],
+                               power_schedule=[2.0, 2.0], dhw_power_schedule=[2.0, 0.0], duty_floor_kw=None)
+_dsp_i49_legs = [_dsp_ds.served_leg(_dsp_i49_rec, _dsp_i49_res, 0, "both", _dsp_i49_start + timedelta(minutes=m),
+                                    SimpleNamespace(**_ML_OFF), 15.0) for m in (0, 7, 8, 14)]
 R.check(
     "the arbiter serves issue 3849's both step as before the learner existed: "
     "hot water for its share, then heating",
     _dsp_i49_legs == ["dhw", "dhw", "space", "space"]
-    and _dsp_i49_rec.order[1] == _dsp_dl.both_step_legs(2.0, 2.0, 15.0),
+    and _dsp_i49_rec.order[1] == _dsp_dl.plan_legs([2.0], [2.0], None, _dsp_dl.DEFAULT_RULE, 15.0)[0],
     f"{_dsp_i49_legs}",
 )
 _dsp_i49_solved = {
diff --git a/tests/features_plan.py b/tests/features_plan.py
new file mode 100644
index 0000000000..aeca2290bc
--- /dev/null
+++ b/tests/features_plan.py
@@ -0,0 +1,675 @@
+"""Feature checks of the plan seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).
+
+    PYTHONPATH=tests/hastub python tests/features_plan.py
+
+The frozen feature script takes no new span and no new line
+(dev/audit/harnesses/features_freeze.py). A span whose production modules
+are mostly the plan seam's runs here instead, in its own process. Its
+fixtures are built below rather than imported: a seam script shares no
+process and no kill path with the frozen file.
+
+The span here is R11-OWNER-MODE-LEGS (#3859): the minimum heating and
+hot-water mode legs, through ``duty_legs`` (the plan rule), ``duty_switch``
+(the execution check) and ``optimizer`` (the solve's availability).
+"""
+from __future__ import annotations
+
+import asyncio as _asyncio
+import json
+import sys
+from datetime import datetime, timedelta
+from pathlib import Path as _DsPath
+from types import SimpleNamespace
+
+import numpy as np
+from homeassistant.util import dt as _sa_dt
+
+from harness import FakeEntry as _DsFakeEntry, FakeHass, FakeState, Results, UTC
+
+from heatpump_optimizer import boost as boost_mod
+from heatpump_optimizer import duty_legs as _ds_legs
+from heatpump_optimizer import duty_switch as _ds_mod
+from heatpump_optimizer import frost_hold as _ml_frost_hold
+from heatpump_optimizer import optimizer as _dsp_om
+from heatpump_optimizer import pump_arbiter as _sa_pa
+from heatpump_optimizer import running_signal as _ds_rs
+from heatpump_optimizer.entry_config import EntryConfig as _DsConfig
+from heatpump_optimizer.optimizer import HeatPumpOptimizer as _DspOpt, OptimizationConfig as _DspCfg
+from heatpump_optimizer.thermal_model import ThermalModel as _DspTM, ThermalParameters as _DspTP
+
+R = Results("Feature modules: the plan seam")
+
+R.section("minimum heating and hot-water mode legs (R11-OWNER-MODE-LEGS, #3859)")
+# The fixtures, rebuilt from the duty-switch sections of tests/features.py: the
+# arbiter's coordinator surface, a plan of steps, and the split ``_share`` serves.
+_DS_T0 = datetime(2026, 1, 10, 0, 0, tzinfo=UTC)
+_DS_OPTS = ("Heating", "DHW (Hot Water)", "Heating + DHW")
+_DS_LEG = {"d": _ds_legs.DHW, "s": _ds_legs.SPACE}
+_ML_OFF = {"mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}
+
+
+class _DsArb:
+    """The arbiter's coordinator surface: a both step split hot water first, then a space step."""
+
+    def __init__(self, extra=None, entry_id=None):
+        self.hass = FakeHass({
+            "select.pump_mode": FakeState("Heating + DHW", attributes={"options": list(_DS_OPTS)}),
+            "sensor.freq": FakeState("40"),
+            "binary_sensor.defrost": FakeState("on"),
+        })
+        self._config = {
+            "pump_duty_mode": "control", "heat_pump_mode_entity": "select.pump_mode",
+            "compressor_freq_sensor": "sensor.freq", **_ML_OFF, **(extra or {}),
+        }
+        self.plan = SimpleNamespace(
+            timestamps=[_DS_T0, _DS_T0 + timedelta(minutes=15)], power_schedule=[1.0, 1.5],
+            dhw_power_schedule=[1.0, 0.0], optimal_setpoints=[21.0, 21.0])
+        self.params = SimpleNamespace(
+            dhw_setpoint=48.0, dhw_max_temp=60.0, dhw_cycle_temp=None, min_electrical_power=1.0,
+            max_electrical_power=5.0)
+        # A FakeEntry, weak-referenceable as a real entry is: off_restore keys its record on it.
+        self.entry = _DsFakeEntry(entry_id=entry_id or f"ds{id(self)}")
+        self.passes = 0
+        self.mode, self.disinfecting, self.room_c = "auto", False, 20.0
+        self.defrosting, self.tank_c, self.action = None, 45.0, {"heat_pump_on": True}
+
+    def signal(self):
+        """The coordinator's attach of the running signal, over this surface's frequency source."""
+        _ds_rs.attach(_ds_rs.signal_for(self), *_ds_rs.source(
+            self.hass, _DsConfig.from_mapping(self._config), lambda: self.params, lambda kw: False))
+        return _ds_rs.signal_for(self)
+
+    def arbiter_inputs(self):
+        self.passes += 1
+        # The coordinator attaches the running signal at the first pass's frozen clock.
+        self.signal()
+        return _sa_pa.ArbiterInputs(
+            hass=self.hass, config=self._config, mode=self.mode, plan=self.plan, plan_stale=False,
+            entry_released=False, state=SimpleNamespace(
+                outdoor_temperature=2.0, room_temperature=self.room_c, dhw_temperature=self.tank_c),
+            thermal=SimpleNamespace(params=self.params), params=self.params,
+            action=self.action, measured_power_kw=None, disinfecting=self.disinfecting,
+            defrosting=self.defrosting)
+
+
+def _ds_plan(*steps):
+    """A plan of (start second, space kW, hot-water kW) steps."""
+    return SimpleNamespace(
+        timestamps=[_DS_T0 + timedelta(seconds=s) for s, _space, _dhw in steps],
+        power_schedule=[space for _s, space, _dhw in steps], dhw_power_schedule=[dhw for _s, _space, dhw in steps],
+        optimal_setpoints=[21.0] * len(steps))
+
+
+def _ds_split(learner, plan=None, minutes=range(15), between=None, c=None):
+    """The duty ``_share`` serves at each minute of ``minutes``; ``between(c, minute)`` runs before each read."""
+    if c is None:
+        c = _DsArb()
+        rec = _ds_mod.record_for(c)
+        rec.learner, rec.loaded = learner, True
+    c.plan = plan or c.plan
+    out = ""
+    for m in minutes:
+        if between is not None:
+            between(c, m)
+        out += str(_sa_pa._share(c, c.arbiter_inputs(), "both", _DS_T0 + timedelta(minutes=m)))[0]
+    return out
+
+
+def _dsp_opt():
+    """A solver over an install with hot water and a buffer tank, no stop priced."""
+    params = _DspTP()
+    params.mixing_valve_mode = "none"
+    params.buffer_tank_volume = 750.0
+    params.min_electrical_power, params.max_electrical_power = 1.5, 5.5
+    params.dhw_enabled = True
+    cfg = _DspCfg(clamp_planned_levels=False, cycling_cost=0.3)
+    cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = (0.0, 0.0), (0.0, 0.0)
+    cfg.duty_switch_unlatched = (False, False)
+    return _DspOpt(_DspTM(params), cfg)
+
+
+_ds_pkg = _DsPath("custom_components/heatpump_optimizer")
+
+# --- R11-OWNER-MODE-LEGS (#3859): minimum heating and hot-water mode legs ------
+# Design: design/R11-OWNER-MODE-LEGS 0e59437a. Two rules, each driven through
+# the production symbols. The plan rule is ``duty_legs``'s R1/R2 to a fixed
+# point, idle continuing the mode. The execution check is
+# ``duty_switch.served_leg``: no leaving a young leg, and no entering a leg the
+# plan keeps for less than its minimum.
+# Every number is invented. tests/features.py's duty-switch checks run with both
+# options at 0, the null control that reproduces today's writes.
+_ML_ON = {"mode_leg_heat_min_minutes": 10, "mode_leg_dhw_min_minutes": 10}
+
+
+def _ml_rule(heat=0.0, dhw=0.0, before=_ds_legs.IDLE):
+    return _ds_legs.LegRule("dhw", None, heat, dhw, before)
+
+
+def _ml_legs(space_kw, dhw_kw, **rule):
+    """Each step's legs as ``duty:minutes`` strings."""
+    return [" ".join(f"{d}:{m:g}" for d, m in step)
+            for step in _ds_legs.plan_legs(space_kw, dhw_kw, rule=_ml_rule(**rule))]
+
+
+def _ml_writes(plans, options=_ML_ON, until_s=1740, every=60, hook=None):
+    """Mode writes ``(second, mode)`` of passes every ``every`` s from 00:00, each plan in ``plans``
+    (second -> plan) adopted by a pass at that second, the cycle's; ``hook(c, second)`` runs first."""
+    c = _DsArb(options)
+    _ds_mod.record_for(c).loaded = True
+    writes = []
+
+    async def run():
+        for s in sorted(set(range(0, until_s + 1, every)) | set(plans)):
+            now = _DS_T0 + timedelta(seconds=s)
+            _sa_dt.freeze(now)
+            c.plan = plans.get(s, c.plan)
+            if hook is not None:
+                hook(c, s)
+            await _sa_pa.apply(c, now)
+            mode = _sa_pa.state_for(c).written.get("mode")
+            if mode and (not writes or writes[-1][1] != mode[0]):
+                writes.append((s, mode[0]))
+                c.hass.states.set("select.pump_mode", FakeState(
+                    next(o for o in _DS_OPTS if _sa_pa.pump_mode.resolve(o) == mode[0]),
+                    attributes={"options": list(_DS_OPTS)}))
+    try:
+        _asyncio.run(run())
+    finally:
+        _sa_dt.freeze(None)
+    return writes
+
+
+_ML_H, _ML_D, _ML_HD = _sa_pa.pump_mode.MODE_HEAT, _sa_pa.pump_mode.MODE_DHW, _sa_pa.pump_mode.MODE_HEAT_DHW
+_ml_space2 = _ds_plan((0, 1.0, 0.0), (900, 1.0, 0.0))
+# T1: a re-solve at 00:09:48 turns the executing space step into a both step whose
+# hot-water leg (10 min, dhw 2.0 of 3.0 kW) ends 12 s later.
+_ml_t1_both = _ds_plan((0, 1.0, 2.0), (900, 1.0, 0.0))
+_ml_t1 = {name: _ml_writes(plans, options) for name, (plans, options) in {
+    "fixed": ({0: _ml_space2, 588: _ml_t1_both}, _ML_ON),
+    "off": ({0: _ml_space2, 588: _ml_t1_both}, {}),
+    "adopted at 00:00": ({0: _ml_t1_both}, _ML_ON),
+}.items()}
+R.check(
+    "T1, a cycle pass inside a re-solved both step does not enter a hot-water leg the plan leaves 12 s later: "
+    "one Heating write; with the options at 0 the cycle writes hot water and the tick Heating 12 s on; null "
+    "control, the same plan adopted at 00:00 writes hot water at 00:00 and Heating at 00:10",
+    _ml_t1 == {"fixed": [(0, _ML_H)], "off": [(0, _ML_H), (588, _ML_D), (600, _ML_H)],
+               "adopted at 00:00": [(0, _ML_D), (600, _ML_H)]},
+    str(_ml_t1),
+)
+# T1b: a re-solve changes the executing step's single duty: 00:00 becomes a hot-water
+# step with 4 min left (00:11) or 11 min left (00:04, the null).
+_ml_t1b_dhw = _ds_plan((0, 0.0, 1.0), (900, 1.0, 0.0))
+_ml_t1b = {name: _ml_writes(plans, options) for name, (plans, options) in {
+    "fixed": ({0: _ml_space2, 660: _ml_t1b_dhw}, _ML_ON),
+    "off": ({0: _ml_space2, 660: _ml_t1b_dhw}, {}),
+    "re-solved at 00:04": ({0: _ml_space2, 240: _ml_t1b_dhw}, _ML_ON),
+    "next step idle": ({0: _ml_space2, 660: _ds_plan((0, 0.0, 1.0), (900, 0.0, 0.0))}, _ML_ON),
+}.items()}
+R.check(
+    "T1b, a re-solve's single duty is entered only if the plan keeps it for its minimum: hot water with 4 min "
+    "left is not written (with the options at 0 it is, for a 4-min leg); null controls, 11 min left is written "
+    "at once and left for Heating at the step's end, and 4 min followed by an idle step, which keeps the mode, "
+    "is written",
+    _ml_t1b == {"fixed": [(0, _ML_H)], "off": [(0, _ML_H), (660, _ML_D), (900, _ML_H)],
+                "re-solved at 00:04": [(0, _ML_H), (240, _ML_D), (900, _ML_H)],
+                "next step idle": [(0, _ML_H), (660, _ML_D)]},
+    str(_ml_t1b),
+)
+# T2: hot water written at 00:00; a re-solve a minute later makes the step space.
+_ml_dhw2 = _ds_plan((0, 0.0, 1.0), (900, 0.0, 1.0))
+
+
+def _ml_boost_space(c, s):
+    if s == 60:
+        boost_mod.held_for(c).set(boost_mod.CHANNEL_SPACE, True, _DS_T0 + timedelta(seconds=s))
+
+
+_ml_t2 = {
+    "fixed": _ml_writes({0: _ml_dhw2, 60: _ml_space2}),
+    "off": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, {}),
+    "leg already 10.5 min old": _ml_writes({0: _ml_dhw2, 630: _ml_space2}),
+    "space boost": _ml_writes({0: _ml_dhw2}, hook=_ml_boost_space),
+}
+R.check(
+    "T2, a hot-water leg younger than its minimum is not left: the re-solve at 00:01 switches to Heating at "
+    "00:10, not 00:01 (options at 0: 00:01); null controls, a leg already past its minimum and a space boost "
+    "pressed at 00:01 switch at once",
+    _ml_t2 == {"fixed": [(0, _ML_D), (600, _ML_H)], "off": [(0, _ML_D), (60, _ML_H)],
+               "leg already 10.5 min old": [(0, _ML_D), (630, _ML_H)],
+               "space boost": [(0, _ML_D), (60, _ML_HD)]},
+    str(_ml_t2),
+)
+# T3, R1: (space, both with a 6-min hot-water share, space); null, after a hot-water step.
+_ml_t3 = {m: _ml_legs([1.0, 1.5, 1.0], [0.0, 1.0, 0.0], dhw=m)[1] for m in (0, 10, 12, 15)}
+_ml_t3_null = {m: _ml_legs([0.0, 1.5, 1.0], [1.0, 1.0, 0.0], dhw=m)[1] for m in (0, 10, 12, 15)}
+R.check(
+    "T3, R1: a lone 6-min hot-water leg is lengthened to M = 10 (heating 5), and served whole hot water at "
+    "M = 12 (heating 3 < SPLIT_MIN_MINUTES) and 15; null control, the same step after a hot-water step is "
+    "unchanged at every M",
+    _ml_t3 == {0: "dhw:6 space:9", 10: "dhw:10 space:5", 12: "dhw:15", 15: "dhw:15"}
+    and set(_ml_t3_null.values()) == {"dhw:6 space:9"} and _ds_legs.SPLIT_MIN_MINUTES == 5.0,
+    f"{_ml_t3} {_ml_t3_null}",
+)
+# T4, R2: (dhw, both with hot water 8 and heating 7, dhw); null, the next step space.
+_ml_t4 = (_ml_legs([0.0, 7.0, 0.0], [1.0, 8.0, 1.0], heat=10), _ml_legs([0.0, 7.0, 1.0], [1.0, 8.0, 0.0], heat=10),
+          _ml_legs([0.0, 7.0, 0.0], [1.0, 8.0, 1.0], heat=7))
+R.check(
+    "T4, R2: a 7-min heating leg between hot-water legs is served as hot water at N = 10; null controls, the "
+    "next step serving space keeps the split, and N = 7 keeps it",
+    _ml_t4 == (["dhw:15"] * 3, ["dhw:15", "dhw:8 space:7", "space:15"], ["dhw:15", "dhw:8 space:7", "dhw:15"]),
+    str(_ml_t4),
+)
+# T5: a cascade. (space, both hot water 6 heating 9, dhw) at M = 10, N = 8: R1 lengthens the
+# hot-water leg to 10, which leaves a 5-min heating leg between hot-water legs that R2 then merges.
+_ml_t5 = (_ml_legs([1.0, 1.5, 0.0], [0.0, 1.0, 1.0], heat=8, dhw=10),
+          _ml_legs([1.0, 1.5, 0.0], [0.0, 1.0, 1.0], dhw=10), _ml_legs([1.0, 1.5, 0.0], [0.0, 1.0, 1.0], heat=8))
+R.check(
+    "T5, the rule runs to a fixed point: R1's lengthening leaves a 5-min heating leg between hot-water legs, "
+    "which R2 merges; controls, R1 alone stops at that leg and R2 alone (9 >= 8) merges nothing",
+    _ml_t5 == (["space:15", "dhw:15", "dhw:15"], ["space:15", "dhw:10 space:5", "dhw:15"],
+               ["space:15", "dhw:6 space:9", "dhw:15"]),
+    str(_ml_t5),
+)
+# T6: idle continues the mode.
+_ml_t6 = (_ml_legs([0.0, 5.0, 0.0, 0.0], [1.0, 10.0, 0.0, 1.0], heat=10), _ml_legs([0.0, 5.0, 0.0], [1.0, 10.0, 1.0], heat=10))
+R.check(
+    "T6, an idle step continues the heating leg before it: (dhw, both with heating 5, idle, dhw) is not "
+    "merged; null control, without the idle step it is",
+    _ml_t6 == (["dhw:15", "dhw:10 space:5", "idle:15", "dhw:15"], ["dhw:15", "dhw:15", "dhw:15"]),
+    str(_ml_t6),
+)
+# T6b: R2's two sides, each alone. (a) a DHW-first both step at the plan's end, heating 9 < N = 10,
+# nothing to its right; null, a hot-water step after it. (b) a space-first rule: an idle step, then a
+# both step with heating 9 first; null, a hot-water step in place of the idle one.
+_ml_space_first = _ds_legs.LegRule("space", None, 10.0, 0.0, _ds_legs.IDLE)
+
+
+def _ml_space_first_legs(space_kw, dhw_kw):
+    return [" ".join(f"{d}:{m:g}" for d, m in step)
+            for step in _ds_legs.plan_legs(space_kw, dhw_kw, rule=_ml_space_first)]
+
+
+_ml_space_first_fed = {before: _ds_legs.LegRule("space", None, 10.0, 0.0, before)
+                       for before in (_ds_legs.DHW, _ds_legs.SPACE)}
+# T6d: R2's sides at the plan's two edges, space first. (a) step 0's heating leg has the pump's leg
+# on its left; null, the pump in heating. (b) the plan's last step's heating leg has its own
+# hot-water leg on its right; null, N = 9.
+_ml_t6d = tuple([" ".join(f"{d}:{m:g}" for d, m in step) for step in _ds_legs.plan_legs(space, dhw, rule=rule)]
+                for space, dhw, rule in (
+                    ([1.5, 0.0], [1.0, 1.0], _ml_space_first_fed[_ds_legs.DHW]),
+                    ([1.5, 0.0], [1.0, 1.0], _ml_space_first_fed[_ds_legs.SPACE]),
+                    ([0.0, 1.5], [1.0, 1.0], _ml_space_first),
+                    ([0.0, 1.5], [1.0, 1.0], _ds_legs.LegRule("space", None, 9.0, 0.0, _ds_legs.IDLE))))
+R.check(
+    "T6d, R2 reads the plan's edges: a space-first heating leg in step 0 after the pump's hot-water leg, and one "
+    "in the last step before its own hot-water leg, merge at N = 10; null controls, the pump in heating and N = 9 "
+    "keep them",
+    _ml_t6d == (["dhw:15", "dhw:15"], ["space:9 dhw:6", "dhw:15"], ["dhw:15", "dhw:15"], ["dhw:15", "space:9 dhw:6"]),
+    str(_ml_t6d),
+)
+# T6e: leg_minimum's refusals and bounds, and the rule over a batch equal to it per row.
+_ml_t6e_min = [_ds_legs.leg_minimum(v) for v in (None, "abc", float("nan"), -1.0, 7.5, 20.0)]
+_ml_t6e_rows = ([1.0, 1.5, 0.0, 0.0], [0.0, 1.5, 1.0, 0.0])
+_ml_t6e_dhw = ([0.0, 1.0, 1.0, 1.0], [1.0, 1.0, 0.0, 1.0])
+_ml_t6e_rule = _ml_rule(heat=10, dhw=10)
+_ml_t6e_batch = _ds_legs.leg_ends(np.array(_ml_t6e_rows), np.array(_ml_t6e_dhw), rule=_ml_t6e_rule)
+_ml_t6e_each = [_ds_legs.leg_ends(np.array(s), np.array(d), rule=_ml_t6e_rule) for s, d in zip(_ml_t6e_rows, _ml_t6e_dhw)]
+R.check(
+    "T6e, a minimum leg that is not a finite number is 0 and one outside 0..LEG_MIN_MAX_MINUTES is clamped; the "
+    "rule over a two-row batch equals it per row, and the rows differ, so the batch cannot pass by repeating one",
+    _ml_t6e_min == [0.0, 0.0, 0.0, 0.0, 7.5, _ds_legs.LEG_MIN_MAX_MINUTES] and _ds_legs.LEG_MIN_MAX_MINUTES == 15.0
+    and all(np.array_equal(_ml_t6e_batch[k][i], _ml_t6e_each[i][k]) for i in range(2) for k in range(3))
+    and not np.array_equal(_ml_t6e_each[0][0], _ml_t6e_each[1][0]),
+    f"{_ml_t6e_min} {_ml_t6e_batch} {_ml_t6e_each}",
+)
+_ml_t6b = (_ml_legs([1.5], [1.0], heat=10), _ml_legs([1.5, 0.0], [1.0, 1.0], heat=10),
+           _ml_space_first_legs([0.0, 1.5, 0.0], [0.0, 1.0, 1.0]),
+           _ml_space_first_legs([0.0, 1.5, 0.0], [1.0, 1.0, 1.0]))
+R.check(
+    "T6b, R2 merges a heating leg only with hot water on both sides: a 9-min heating leg at the plan's end, "
+    "nothing to its right, is kept at N = 10, and so is a space-first 9-min heating leg after an idle step; null "
+    "controls, a hot-water step after the first and in place of the idle step before the second merge each",
+    _ml_t6b == (["dhw:6 space:9"], ["dhw:15", "dhw:15"], ["idle:15", "space:9 dhw:6", "dhw:15"],
+                ["dhw:15", "dhw:15", "dhw:15"]),
+    str(_ml_t6b),
+)
+# T6c: idle steps continue the leg the pump is in. The pump in hot water, two idle steps, then a
+# DHW-first both step with a 6-min hot-water leg at M = 10. The leg joins the pump's, of unknown
+# length, so it is not lengthened. Null control: the pump in heating lengthens it.
+_ml_t6c = (_ml_legs([0.0, 0.0, 1.5], [0.0, 0.0, 1.0], dhw=10, before=_ds_legs.DHW),
+           _ml_legs([0.0, 0.0, 1.5], [0.0, 0.0, 1.0], dhw=10, before=_ds_legs.SPACE))
+R.check(
+    "T6c, idle steps between the pump's hot-water leg and step 2's 6-min hot-water leg join the two, so M = 10 "
+    "does not lengthen it; null control, the pump in heating lengthens it to 10",
+    _ml_t6c == (["idle:15", "idle:15", "dhw:6 space:9"], ["idle:15", "idle:15", "dhw:10 space:5"]),
+    str(_ml_t6c),
+)
+
+
+def _ml_short(legs, heat, dhw, before):
+    """Legs on the mode timeline under their minimum: hot-water runs under ``dhw``, heating runs under
+    ``heat`` between hot-water runs, idle continuing the run before it and ``before`` ahead of the plan.
+    A property of the output, not the rule's formula."""
+    runs, code = [], {"dhw": "dhw", "space": "space", "idle": None}
+    for step in legs:
+        for duty, minutes in step:
+            mode = code[duty] or (runs[-1][0] if runs else before)
+            if runs and runs[-1][0] == mode:
+                runs[-1][1] += minutes
+            else:
+                runs.append([mode, minutes])
+    if runs and before is not None and runs[0][0] == before:
+        runs[0][1] = float("inf")  # joined to the leg the pump is in, of unknown length
+    out = [r for r in runs if r[0] == "dhw" and r[1] < dhw - 1e-9]
+    return out + [r for i, r in enumerate(runs[1:-1], 1)
+                  if r[0] == "space" and r[1] < heat - 1e-9 and runs[i - 1][0] == runs[i + 1][0] == "dhw"]
+
+
+_ml_rng = np.random.default_rng(3859)
+_ml_t7 = {"fixed": 0, "off": 0, "plans": 0}
+for _ml_i in range(400):
+    _ml_n = 12
+    _ml_sp = np.where(_ml_rng.random(_ml_n) < 0.7, _ml_rng.uniform(0.5, 4.0, _ml_n), 0.0)
+    _ml_dh = np.where(_ml_rng.random(_ml_n) < 0.5, _ml_rng.uniform(0.5, 4.0, _ml_n), 0.0)
+    _ml_m, _ml_nn = (float(_ml_rng.choice([5, 10, 12, 15])) for _ in range(2))
+    _ml_b = int(_ml_rng.choice([_ds_legs.IDLE, _ds_legs.SPACE, _ds_legs.DHW]))
+    _ml_bn = {_ds_legs.IDLE: None, _ds_legs.SPACE: "space", _ds_legs.DHW: "dhw"}[_ml_b]
+    _ml_t7["plans"] += 1
+    _ml_t7["fixed"] += bool(_ml_short(_ds_legs.plan_legs(_ml_sp, _ml_dh, rule=_ml_rule(_ml_nn, _ml_m, _ml_b)),
+                                      _ml_nn, _ml_m, _ml_bn))
+    _ml_t7["off"] += bool(_ml_short(_ds_legs.plan_legs(_ml_sp, _ml_dh, rule=_ml_rule(0.0, 0.0, _ml_b)),
+                                    _ml_nn, _ml_m, _ml_bn))
+R.check(
+    "T7, 400 seeded random 12-step plans with M and N drawn from {5, 10, 12, 15}: no plan has a leg under its "
+    "minimum; null control, the same plans under the rule with both minimums at 0 have such legs, so the "
+    "generator reaches the case",
+    _ml_t7["fixed"] == 0 and _ml_t7["off"] > 0 and _ml_t7["plans"] == 400,
+    str(_ml_t7),
+)
+# T7b: the default rule is free. Both minimums 0 serve today's legs without running
+# the fixed point, the cost the solve's batch path pays per candidate. A minimum
+# stops at its first pass that changes nothing: one change and one confirming pass.
+_ml_t7b_runs, _ml_t7b_real = [], _ds_legs._mode_runs
+
+
+def _ml_t7b_count(*args, **kwargs):
+    _ml_t7b_runs.append(1)
+    return _ml_t7b_real(*args, **kwargs)
+
+
+_ml_t7b = {}
+_ds_legs._mode_runs = _ml_t7b_count
+try:
+    for _ml_t7b_name, _ml_t7b_rule in (("off", {}), ("heat 10", {"heat": 10.0}), ("dhw 10", {"dhw": 10.0})):
+        _ml_t7b_runs.clear()
+        _ml_legs([1.0, 1.0, 0.0], [0.0, 1.0, 1.0], **_ml_t7b_rule)
+        _ml_t7b[_ml_t7b_name] = len(_ml_t7b_runs)
+finally:
+    _ds_legs._mode_runs = _ml_t7b_real
+R.check(
+    "T7b, a rule with both minimums 0 serves its plan without one run computation, and a heating or a "
+    "hot-water minimum of 10 stops after the pass that changes nothing (2 runs, not the cap's 7); null "
+    "control, each minimum runs the fixed point",
+    _ml_t7b == {"off": 0, "heat 10": 2, "dhw 10": 2},
+    str(_ml_t7b),
+)
+# T8: availability. R1 at M = 10 on a 6-min hot-water share moves 4 heating minutes;
+# R2 removes a step's heating; an untouched plan prices nothing.
+_ml_t8_r1 = _ds_legs.availability(np.array([1.0, 1.5, 1.0]), np.array([0.0, 1.0, 0.0]), 0.0, rule=_ml_rule(dhw=10))
+_ml_t8_r2 = _ds_legs.availability(np.array([0.0, 7.0, 0.0]), np.array([1.0, 8.0, 1.0]), 0.0, rule=_ml_rule(heat=10))
+_ml_t8_clamped = _ds_legs.delivered_space(np.array([0.0, 7.0, 0.0]), np.array([1.0, 8.0, 1.0]), _ml_t8_r2, 1.0)
+_ml_t8_dc = _ds_legs.space_headroom(15.0, np.array([1.0, 8.0, 1.0]), _ml_t8_r2, None)
+_ml_t8_null = [_ds_legs.availability(np.array([1.0, 1.5, 1.0]), np.array([0.0, 1.0, 0.0]), 0.0, rule=r)
+               for r in (_ml_rule(), _ml_rule(heat=10, dhw=6))]
+R.check(
+    "T8, the plan prices what is served: an R1 step's heating availability is 1 - (M - x)/15 (x = 6, M = 10), "
+    "an R2 step delivers no space heat on a clamped install and leaves no space headroom on a duty-cycle one; "
+    "null control, a rule that moves nothing gives None, today's arrays",
+    np.allclose(_ml_t8_r1, [1.0, 1.0 - 4.0 / 15.0, 1.0]) and _ml_t8_clamped[1] == 0.0 and _ml_t8_dc[1] == 0.0
+    and _ml_t8_null == [None, None],
+    f"{_ml_t8_r1} {_ml_t8_r2} {_ml_t8_clamped} {_ml_t8_dc} {_ml_t8_null}",
+)
+# T9: the arbiter serves, minute by minute, the legs the planner's leg_ends reads.
+_ml_t9_plans = {
+    "R2 sandwich": _ds_plan((0, 7.0, 8.0), (900, 0.0, 1.0)),
+    "R1 lengthened": _ds_plan((0, 1.5, 1.0), (900, 1.0, 0.0)),
+    "joined to the pump's hot-water leg": _ds_plan((0, 1.0, 1.0), (900, 1.0, 0.0)),
+}
+
+
+def _ml_t9(plan, before):
+    c = _DsArb(_ML_ON)
+    rec = _ds_mod.record_for(c)
+    rec.loaded, rec.solve_before = True, before
+    served = _ds_split(None, plan, c=c)
+    rule = _ml_rule(10, 10, before)
+    first, last, _two = _ds_legs.leg_ends(plan.power_schedule, plan.dhw_power_schedule, rule=rule)
+    legs = _ds_legs.plan_legs(plan.power_schedule, plan.dhw_power_schedule, rule=rule)[0]
+    timeline = "".join((legs[0][0] if m < legs[0][1] else legs[-1][0])[0] for m in range(15))
+    return served, timeline, (_DS_LEG[served[0]], _DS_LEG[served[-1]]) == (int(first[0]), int(last[0]))
+
+
+_ml_t9_runs = {name: _ml_t9(plan, before) for (name, plan), before in zip(
+    _ml_t9_plans.items(), (_ds_legs.DHW, _ds_legs.SPACE, _ds_legs.DHW))}
+R.check(
+    "T9, arbiter and planner read one rule: the duty served each minute of a both step equals plan_legs' "
+    "timeline and leg_ends' first and last leg, for a merged step, a lengthened one, and a 7.5-min hot-water "
+    "leg joined to the hot-water leg the pump is in, which is today's split",
+    all(served == timeline and ends for served, timeline, ends in _ml_t9_runs.values())
+    and [served for served, _t, _e in _ml_t9_runs.values()] == ["d" * 15, "d" * 10 + "s" * 5, "d" * 8 + "s" * 7],
+    str(_ml_t9_runs),
+)
+
+
+def _ml_hook(what):
+    def hook(c, s):
+        if s != 60:
+            return
+        at = _DS_T0 + timedelta(seconds=s)
+        if what == "block":
+            boost_mod.held_for(c).set(boost_mod.CHANNEL_DHW, True, at, block=True)
+        elif what == "disinfection":
+            c.disinfecting = True
+        elif what == "comfort":
+            c.mode = "comfort"
+        elif what == "boost":
+            boost_mod.held_for(c).set(boost_mod.CHANNEL_SPACE, True, at)
+    return hook
+
+
+_ml_t10 = {what: _ml_writes({0: _ml_dhw2, 60: _ml_space2}, hook=_ml_hook(what), until_s=300)
+           for what in ("none", "boost", "block", "disinfection", "comfort")}
+R.check(
+    "T10, a boost, a hot-water block, a disinfection hold and a mode the plan does not command are never held: "
+    "each writes its own mode at 00:01 over a 1-min hot-water leg; null control, without one the leg is held "
+    "past 00:05",
+    _ml_t10 == {"none": [(0, _ML_D)], "boost": [(0, _ML_D), (60, _ML_H)], "block": [(0, _ML_D), (60, _ML_H)],
+                "disinfection": [(0, _ML_D), (60, _ML_HD)], "comfort": [(0, _ML_D), (60, _ML_HD)]},
+    str(_ml_t10),
+)
+# T11: the options. Absent is 10; out of range or not a number is 10; 0 and 15 are kept.
+_ml_cfg = {repr(v): (_DsConfig.from_mapping({"mode_leg_heat_min_minutes": v}).mode_leg_heat_min_minutes,
+                     _DsConfig.from_mapping({"mode_leg_dhw_min_minutes": v}).mode_leg_dhw_min_minutes)
+           for v in (0, 15, 15.5, -1, "x", None, float("nan"))}
+from heatpump_optimizer import config_flow as _ml_cf, const as _ml_const  # noqa: E402
+from heatpump_optimizer import optimizer as _ml_om  # noqa: E402
+
+_ml_rows = {f.key: (f.step, f.default, f.widget.config["min"], f.widget.config["max"]) for f in _ml_cf._OPTION_FIELDS
+            if f.key in (_ml_const.CONF_MODE_LEG_HEAT_MIN_MINUTES, _ml_const.CONF_MODE_LEG_DHW_MIN_MINUTES)}
+_ml_texts = {name: json.loads((_ds_pkg / name).read_text())["options"]["step"]["entities_pump"]
+             for name in ("strings.json", "translations/en.json", "translations/sv.json", "translations/de.json")}
+_ml_c13 = _DsArb({"mode_leg_heat_min_minutes": 13, "mode_leg_dhw_min_minutes": 12})
+_ml_fields = _ds_mod.planner_fields(_ml_c13, _DsConfig.from_mapping(_ml_c13._config))
+_ml_solve = _ml_om._leg_rule(SimpleNamespace(config=_ml_om.OptimizationConfig(**_ml_fields)))
+_ml_arb = _ds_mod.leg_rule(_ds_mod.record_for(_ml_c13), _DsConfig.from_mapping(_ml_c13._config))
+R.check(
+    "T11, the options: absent reads 10 (DEFAULT_MODE_LEG_MIN_MINUTES); 0 and 15 are kept, and 15.5, -1, text, "
+    "None and NaN read the default; both rows sit on the entities_pump page with default 10 and bounds "
+    "0..LEG_MIN_MAX_MINUTES, labelled and described in strings.json and the three translations; N = 13 and "
+    "M = 12 reach both the solve's rule and the arbiter's",
+    _DsConfig.from_mapping({}).mode_leg_heat_min_minutes == _DsConfig.from_mapping({}).mode_leg_dhw_min_minutes
+    == _ml_const.DEFAULT_MODE_LEG_MIN_MINUTES == 10.0
+    and _ml_cfg == {"0": (0.0, 0.0), "15": (15.0, 15.0), "15.5": (10.0, 10.0), "-1": (10.0, 10.0),
+                    "'x'": (10.0, 10.0), "None": (10.0, 10.0), "nan": (10.0, 10.0)}
+    and set(_ml_rows.values()) == {("entities_pump", 10.0, 0, _ds_legs.LEG_MIN_MAX_MINUTES)} and len(_ml_rows) == 2
+    and _ds_legs.LEG_MIN_MAX_MINUTES == 15
+    and all(key in text[part] for text in _ml_texts.values() for part in ("data", "data_description")
+            for key in _ml_rows)
+    and (_ml_solve.heat_min, _ml_solve.dhw_min) == (_ml_arb.heat_min, _ml_arb.dhw_min) == (13.0, 12.0),
+    f"{_ml_cfg} {_ml_rows} {_ml_solve} {_ml_arb}",
+)
+# The left neighbour: the leg the pump is in as a solve starts is step 0's left in both rules.
+_ml_bc = _DsArb(_ML_ON)
+_ml_brec = _ds_mod.record_for(_ml_bc)
+_ml_brec.leg = (_ML_D, _DS_T0, _ML_H)
+_ml_before = (_ds_mod.planner_fields(_ml_bc, _DsConfig.from_mapping(_ml_bc._config))["duty_leg_before"],
+              _ml_brec.solve_before,
+              _ml_legs([1.5, 1.0], [1.0, 0.0], dhw=10, before=_ds_legs.DHW)[0],
+              _ml_legs([1.5, 1.0], [1.0, 0.0], dhw=10, before=_ds_legs.SPACE)[0])
+R.check(
+    "the leg the pump is in reaches the solve as step 0's left neighbour and the arbiter reads it back: a pump in "
+    "hot water joins step 0's 6-min hot-water leg to it (unchanged); null control, a pump in heating lengthens it",
+    _ml_before == (_ds_legs.DHW, _ds_legs.DHW, "dhw:6 space:9", "dhw:10 space:5"),
+    str(_ml_before),
+)
+# The solve's own rule carries it (#3869 review, block 2): optimizer._leg_rule's
+# legs, priced from OptimizationConfig.duty_leg_before, are the arbiter's. A rule
+# that dropped the neighbour would price a lengthened hot-water leg the arbiter,
+# which reads rec.solve_before, never serves.
+_ml_solve_legs = {
+    before: " ".join(f"{d}:{m:g}" for d, m in _ds_legs.plan_legs(
+        [1.5, 1.0], [1.0, 0.0], rule=_ml_om._leg_rule(SimpleNamespace(config=_ml_om.OptimizationConfig(
+            mode_leg_heat_min_minutes=0.0, mode_leg_dhw_min_minutes=10.0, duty_leg_before=before))))[0])
+    for before in (_ds_legs.DHW, _ds_legs.SPACE)
+}
+R.check(
+    "the solve's leg rule (optimizer._leg_rule) joins step 0's 6-min hot-water leg to a pump in hot water; "
+    "null control, a pump in heating lengthens it to 10",
+    _ml_solve_legs == {_ds_legs.DHW: "dhw:6 space:9", _ds_legs.SPACE: "dhw:10 space:5"},
+    str(_ml_solve_legs),
+)
+# The leg record: heard from every landed mode write, before the store is loaded.
+_ml_rc = _ds_mod._Record(None, None)
+_ds_mod.note_mode_write(_ml_rc, _DS_T0, None, _ML_H, _ds_mod.SwitchContext())
+_ds_mod.note_mode_write(_ml_rc, _DS_T0 + timedelta(minutes=1), _ML_H, _ML_H, _ds_mod.SwitchContext())
+_ml_leg1 = _ml_rc.leg
+_ds_mod.note_mode_write(_ml_rc, _DS_T0 + timedelta(minutes=2), _ML_H, _ML_D, _ds_mod.SwitchContext())
+R.check(
+    "the leg record starts at a mode change and not at a re-send, names the mode before it, and is kept by a "
+    "record whose store is not read (a restart's empty record holds nothing)",
+    _ml_leg1 == (_ML_H, _DS_T0, None) and _ml_rc.leg == (_ML_D, _DS_T0 + timedelta(minutes=2), _ML_H)
+    and not _ml_rc.loaded,
+    f"{_ml_leg1} {_ml_rc.leg}",
+)
+# A leg whose stamp is ahead of now has an unknowable age and holds nothing.
+_ml_fut = _ds_mod._Record(None, None, leg=(_ML_D, _DS_T0 + timedelta(minutes=5), _ML_H))
+_ml_fut_duty = _ds_mod._kept_leg(_ml_fut, "space", _DS_T0, _ml_rule(10, 10),
+                                 _ds_legs.plan_legs([1.0, 1.0], [0.0, 0.0]), _DS_T0)
+_ml_now_duty = _ds_mod._kept_leg(_ds_mod._Record(None, None, leg=(_ML_D, _DS_T0, _ML_H)), "space",
+                                 _DS_T0 + timedelta(minutes=5), _ml_rule(10, 10),
+                                 _ds_legs.plan_legs([1.0, 1.0], [0.0, 0.0]), _DS_T0)
+R.check(
+    "a hot-water leg stamped ahead of the reading clock is not held (its age is unknowable, never 0); null "
+    "control, the same leg 5 min old is held",
+    _ml_fut_duty == "space" and _ml_now_duty == "dhw",
+    f"{_ml_fut_duty} {_ml_now_duty}",
+)
+# The minimum legs keep only a single duty: idle and an unknown duty pass a young
+# hot-water leg through (#3869 review, round 4: each bound below was unpinned).
+_ml_young = _ds_mod._Record(None, None, leg=(_ML_D, _DS_T0, _ML_H))
+_ml_space_plan = _ds_legs.plan_legs([1.0, 1.0], [0.0, 0.0])
+_ml_pass = [_ds_mod._kept_leg(_ml_young, wanted, _DS_T0 + timedelta(minutes=2), _ml_rule(10, 10), _ml_space_plan,
+                              _DS_T0) for wanted in ("idle", None, "space")]
+R.check(
+    "a 2-min hot-water leg under a 10-min minimum passes idle and an unknown duty through unchanged; "
+    "null control, it holds against heating",
+    _ml_pass == ["idle", None, "dhw"],
+    str(_ml_pass),
+)
+# The hot-water minimum's two ends: a leg entered this instant is held, and one
+# exactly the minimum old is not.
+_ml_ends = [_ds_mod._kept_leg(_ml_young, "space", _DS_T0 + timedelta(minutes=m), _ml_rule(0, 10), _ml_space_plan,
+                              _DS_T0) for m in (0, 10)]
+R.check(
+    "a hot-water leg is held from the instant it starts (age 0) and released when exactly its 10-min minimum old",
+    _ml_ends == ["dhw", "space"],
+    str(_ml_ends),
+)
+# Entering heating needs the plan to keep it at least the heating minimum: a
+# space-first step of 10 min heating keeps exactly 10 and is entered; one of 9 is not.
+_ml_old = _ds_mod._Record(None, None, leg=(_ML_D, _DS_T0 - timedelta(minutes=30), _ML_H))
+_ml_enter = [_ds_mod._kept_leg(_ml_old, "space", _DS_T0, _ml_rule(10, 10),
+                               _ds_legs.plan_legs([space], [1.0], rule=_ds_legs.LegRule("space", None)), _DS_T0)
+             for space in (2.0, 1.5)]
+R.check(
+    "a heating leg the plan keeps exactly the 10-min heating minimum is entered; null control, one kept 9 min is "
+    "not, and the 30-min-old hot-water leg stays",
+    _ml_enter == ["space", "dhw"],
+    str(_ml_enter),
+)
+# A heating minimum of 0 keeps nothing: heating is entered even where the plan's
+# step holds hot water, at the step's start and 5 min into it.
+_ml_zero = [_ds_mod._kept_leg(_ml_old, "space", _DS_T0 + timedelta(minutes=m), _ml_rule(0, 10),
+                              _ds_legs.plan_legs([0.0], [1.0]), _DS_T0) for m in (0, 5)]
+R.check(
+    "with a heating minimum of 0, heating is entered from an old hot-water leg though the plan's step holds hot "
+    "water, at the step's start and 5 min into it",
+    _ml_zero == ["space", "space"],
+    str(_ml_zero),
+)
+# Heating's share of a step never goes below 0. Take a step whose heating leg
+# the hot-water minimum shortened from 10 to 5 min, moving 1/3 of it. Charged a
+# stop's lost time of 0.8 of a step, it keeps 0, not -0.13.
+_ml_avail = [float(_ds_legs.availability([2.0], [1.0], lost, rule=_ml_rule(0, 10))[0]) for lost in (0.8, 0.2)]
+R.check(
+    "a step that loses 1/3 to the hot-water minimum and 0.8 to a stop leaves heating a share of 0, never negative; "
+    "null control, a 0.2 stop leaves 1 - 1/3 - 0.2",
+    _ml_avail[0] == 0.0 and abs(_ml_avail[1] - (1.0 - 5.0 / 15.0 - 0.2)) < 1e-12,
+    str(_ml_avail),
+)
+
+# R11-OWNER-MODE-LEGS: a solve prices the heating minutes the minimum legs move
+# to hot water even where no stop is priced; a 7.5-min heating leg between
+# hot-water legs at N = 10 is served as hot water.
+_dsp_ml_opt = _dsp_opt()
+_dsp_ml_opt.config.mode_leg_heat_min_minutes = 10.0
+_dsp_ml = (_dsp_om._stop_availability(_dsp_ml_opt, np.array([0.0, 2.0, 0.0]), np.array([1.0, 2.0, 1.0]), 5.5),
+           _dsp_om._stop_availability(_dsp_opt(), np.array([0.0, 2.0, 0.0]), np.array([1.0, 2.0, 1.0]), 5.5))
+R.check(
+    "a solve with no stop priced reads the minimum legs' availability (half of a merged both step's heating "
+    "minutes gone); null control, the same solve with the options at 0 reads None, today's arrays",
+    _dsp_ml[0] is not None and _dsp_ml[0].tolist() == [1.0, 0.5, 1.0] and _dsp_ml[1] is None,
+    str(_dsp_ml),
+)
+
+# T2f (R11-OWNER-FROST-HOLD's pin, built here as #3869 merges second): a frost hold standing while a hot-water leg
+# younger than its minimum is latched writes the frost row (Heating) at once, and does not keep the hot-water leg.
+# The hold is set by the production writer ``frost_hold.gate`` on the pass's OFF, as the coordinator's supply gate
+# does; with no outdoor reading the latch is set. Every number is invented.
+_ML_FROST = {**_ML_ON, "frost_hold": True, "frost_hold_below_c": 2.0, "heat_pump_switch_entity": "switch.hp"}
+
+
+def _ml_frost_from(second):
+    def hook(c, s):
+        c.hass.states.set("switch.hp", FakeState("on"))
+        if s >= second:
+            _ml_frost_hold.gate(_sa_pa.state_for(c), c.arbiter_inputs, False, _DS_T0 + timedelta(seconds=s))
+    return hook
+
+
+_ml_t2f = {
+    "frost": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FROST, hook=_ml_frost_from(60)),
+    "no frost": _ml_writes({0: _ml_dhw2, 60: _ml_space2}, _ML_FROST, hook=_ml_frost_from(10 ** 6)),
+    "frost, leg already 10.5 min old": _ml_writes({0: _ml_dhw2, 630: _ml_space2}, _ML_FROST, hook=_ml_frost_from(630)),
+}
+R.check(
+    "T2f, a frost hold standing at 00:01 over a hot-water leg 1 min old writes Heating at 00:01, not at 00:10 "
+    "when the leg's minimum ends; null controls, the same re-solve with no hold keeps hot water to 00:10, and "
+    "a hold over a leg already 10.5 min old writes Heating at once",
+    _ml_t2f == {"frost": [(0, _ML_D), (60, _ML_H)], "no frost": [(0, _ML_D), (600, _ML_H)],
+                "frost, leg already 10.5 min old": [(0, _ML_D), (630, _ML_H)]},
+    str(_ml_t2f),
+)
+
+sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index a74899b5a6..32dee23f22 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -67,7 +67,7 @@
 # v10.1.8: timed duty switches no longer buy a solve; DST-correct DHW countdown; one-zone zone-field refusal. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
-config_flow # R11-OWNER-FROST-HOLD (#3855): the entities page gains the frost_hold toggle and the frost_hold_below_c threshold, shown where a power switch is configured, so the seed gains frost_hold and the seeded render gains both rows; every leaf that moves is "present on one side only", ADDED at this head (19 insertions, 0 deletions). Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture actuates a power switch, so every other fixture is byte-identical to the merge base (env_drift.py --all, one environment), which is the null.
+config_flow  # R11-OWNER-MODE-LEGS: two option rows on entities_pump, add-only
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
@@ -796,6 +796,15 @@ config_flow # R11-OWNER-FROST-HOLD (#3855): the entities page gains the frost_ho
 # against the merge base, one environment). Claimed rather than re-recorded, as
 # R10-COP-GATE-D's keys were: the committed files were patched in those three
 # paths alone, each null because a coord fixture holds no plan.
+
+# R11-OWNER-MODE-LEGS (#3859): this branch claims config_flow and nothing else.
+# The entities_pump page gains two option rows, mode_leg_heat_min_minutes and
+# mode_leg_dhw_min_minutes: four leaves, each in the plain and the seeded
+# render, ADD-ONLY. config_flow is float-free, so it is recorded as well as
+# claimed (#547). No plan, schedule or solver fixture moves: OptimizationConfig
+# defaults both minimums to 0, and only the coordinator hands a solve the
+# options.
+
 # R11-SEAM-two-zone-slab (#3713): behind a two-zone valve that feeds the slab,
 # the curve counts the slab in series with the floor circuit, weighs the two
 # floors as the steady two-zone solution weighs them in the room the thermostat
diff --git a/tests/golden/config_flow.json b/tests/golden/config_flow.json
index e6cbf05819..0edd3fed20 100644
--- a/tests/golden/config_flow.json
+++ b/tests/golden/config_flow.json
@@ -2422,6 +2422,30 @@
     "required": "Optional",
     "selector": "EntitySelector"
    },
+   "mode_leg_dhw_min_minutes": {
+    "config": {
+     "max": "15",
+     "min": "0",
+     "mode": "'box'",
+     "step": "'any'",
+     "unit_of_measurement": "'min'"
+    },
+    "default": "10.0",
+    "required": "Optional",
+    "selector": "NumberSelector"
+   },
+   "mode_leg_heat_min_minutes": {
+    "config": {
+     "max": "15",
+     "min": "0",
+     "mode": "'box'",
+     "step": "'any'",
+     "unit_of_measurement": "'min'"
+    },
+    "default": "10.0",
+    "required": "Optional",
+    "selector": "NumberSelector"
+   },
    "pump_duty_mode": {
     "config": {
      "mode": "'dropdown'",
@@ -5177,6 +5201,30 @@
    "required": "Optional",
    "selector": "EntitySelector"
   },
+  "mode_leg_dhw_min_minutes": {
+   "config": {
+    "max": "15",
+    "min": "0",
+    "mode": "'box'",
+    "step": "'any'",
+    "unit_of_measurement": "'min'"
+   },
+   "default": "10.0",
+   "required": "Optional",
+   "selector": "NumberSelector"
+  },
+  "mode_leg_heat_min_minutes": {
+   "config": {
+    "max": "15",
+    "min": "0",
+    "mode": "'box'",
+    "step": "'any'",
+    "unit_of_measurement": "'min'"
+   },
+   "default": "10.0",
+   "required": "Optional",
+   "selector": "NumberSelector"
+  },
   "pump_duty_mode": {
    "config": {
     "mode": "'dropdown'",
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.67752ca1.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.6fc80c0e.json
similarity index 61%
rename from tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.67752ca1.json
rename to tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.6fc80c0e.json
index 1ff31b6214..67f8ed4848 100644
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.67752ca1.json
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._peak_tariff_errors.GUARD_OFF.6fc80c0e.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._peak_tariff_errors GUARD_OFF 67752ca1",
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._peak_tariff_errors GUARD_OFF 6fc80c0e",
   "killed_by": "tests/config_flow_steps.py",
-  "old": "        if not _valid_months_spec(submit.get(CONF_PEAK_TARIFF_MONTHS, \"\")):",
+  "old": "        if not grid_fee.valid_months_spec(submit.get(CONF_PEAK_TARIFF_MONTHS, \"\")):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.GUARD_OFF.0907c89f.json b/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.GUARD_OFF.0907c89f.json
deleted file mode 100644
index 3eed19eb06..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.GUARD_OFF.0907c89f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_valid_months_spec GUARD_OFF 0907c89f",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            if chunk.strip():",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.RETURN_DEL.80a0007e.json b/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.RETURN_DEL.80a0007e.json
deleted file mode 100644
index e572fc9304..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/_valid_months_spec.RETURN_DEL.80a0007e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_valid_months_spec RETURN_DEL 80a0007e",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "    return True",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_legs.RETURN_DEL.74f6f91e.json b/tests/mutation_ledger/killed_by/duty_legs.py/_legs.RETURN_DEL.74f6f91e.json
new file mode 100644
index 0000000000..a544deaf4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_legs.RETURN_DEL.74f6f91e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_legs RETURN_DEL 74f6f91e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return _with_minimums(*_split(space, dhw, floor, step_minutes, rule), rule, step_minutes)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.a4744748.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.a4744748.json
new file mode 100644
index 0000000000..f6ae9dffa4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.a4744748.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CLAMP_DROP a4744748",
+  "killed_by": "tests/features_plan.py",
+  "old": "    right = np.where(e_idx < idx[-1], np.take_along_axis(codes, np.minimum(e_idx + 1, idx[-1]), axis=-1), IDLE)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`right = np.where(e_idx < idx[-1], np.take_along_axis(codes, (e_idx + 1), axis=-1), IDLE)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.5ba171ad.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.5ba171ad.json
new file mode 100644
index 0000000000..435290c58f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.5ba171ad.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CMP_BOUND 5ba171ad",
+  "killed_by": "tests/features_plan.py",
+  "old": "    codes = np.where(known >= 0, np.take_along_axis(codes, np.maximum(known, 0), axis=-1), before)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`codes = np.where(known > 0, np.take_along_axis(codes, np.maximum(known, 0), axis=-1), before)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.66bb4d09.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.66bb4d09.json
new file mode 100644
index 0000000000..a8e8da9a9c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CMP_BOUND.66bb4d09.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CMP_BOUND 66bb4d09",
+  "killed_by": "tests/features_plan.py",
+  "old": "    left = np.where(s_idx > 0, np.take_along_axis(codes, np.maximum(s_idx - 1, 0), axis=-1), before)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`left = np.where(s_idx >= 0, np.take_along_axis(codes, np.maximum(s_idx - 1, 0), axis=-1), before)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json
new file mode 100644
index 0000000000..7cbbfbb8a0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs RETURN_DEL 362cc6b6",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return run, left, right",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.c6cf73a1.json b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.c6cf73a1.json
new file mode 100644
index 0000000000..df8f6b80a8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.c6cf73a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_split CMP_BOUND c6cf73a1",
+  "killed_by": "tests/features_plan.py",
+  "old": "    to_space = both & (dhw_min < SPLIT_MIN_MINUTES)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`to_space = both & (dhw_min <= SPLIT_MIN_MINUTES)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.d90f16a9.json b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.d90f16a9.json
new file mode 100644
index 0000000000..50efbecf82
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.d90f16a9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_split CMP_BOUND d90f16a9",
+  "killed_by": "tests/features_plan.py",
+  "old": "    to_dhw = both & ~to_space & (step_minutes - dhw_min < SPLIT_MIN_MINUTES)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`to_dhw = both & ~to_space & (step_minutes - dhw_min <= SPLIT_MIN_MINUTES)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.3ab3f318.json b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.f3ea0e35.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.3ab3f318.json
rename to tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.f3ea0e35.json
index 4ecc5f9a4c..2f66920375 100644
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.3ab3f318.json
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_split.CMP_BOUND.f3ea0e35.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends CMP_BOUND 3ab3f318",
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_split CMP_BOUND f3ea0e35",
   "killed_by": "tests/features.py",
-  "old": "        whole = split & next_second & (second_min < SPLIT_MIN_MINUTES + extra)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`whole = split & next_second & (second_min <= SPLIT_MIN_MINUTES + extra)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "        whole = split & next_second & (second_min < SPLIT_MIN_MINUTES + rule.extra)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`whole = split & next_second & (second_min <= SPLIT_MIN_MINUTES + rule.extra)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.7944d7be.json b/tests/mutation_ledger/killed_by/duty_legs.py/_split.GUARD_OFF.14025c8a.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.7944d7be.json
rename to tests/mutation_ledger/killed_by/duty_legs.py/_split.GUARD_OFF.14025c8a.json
index 5fe8ddf5cc..379bb05345 100644
--- a/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.7944d7be.json
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_split.GUARD_OFF.14025c8a.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability GUARD_OFF 7944d7be",
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_split GUARD_OFF 14025c8a",
   "killed_by": "tests/features.py",
-  "old": "    if not lost > 0:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "    if rule.extra is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_split.RETURN_DEL.f63c1271.json b/tests/mutation_ledger/killed_by/duty_legs.py/_split.RETURN_DEL.f63c1271.json
new file mode 100644
index 0000000000..89c791a5e4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_split.RETURN_DEL.f63c1271.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_split RETURN_DEL f63c1271",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return np.where(two, lead, single), np.where(two, trail, single), two, first_min",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.4c27fbc3.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.4c27fbc3.json
new file mode 100644
index 0000000000..a32ec1f73a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.4c27fbc3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums CMP_BOUND 4c27fbc3",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not (heat_min > 0 or dhw_min > 0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not (heat_min >= 0 or dhw_min > 0):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.70943e07.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.70943e07.json
new file mode 100644
index 0000000000..36c60cc284
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.70943e07.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums CMP_BOUND 70943e07",
+  "killed_by": "tests/features_plan.py",
+  "old": "        sandwich = two & (space_run < heat_min) & (left[..., s_slot] == DHW) & (right[..., s_slot] == DHW)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`sandwich = two & (space_run <= heat_min) & (left[..., s_slot] == DHW) & (right[..., s_slot] == DHW)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.adec9ba8.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.adec9ba8.json
new file mode 100644
index 0000000000..0e5adc6445
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.CMP_BOUND.adec9ba8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums CMP_BOUND adec9ba8",
+  "killed_by": "tests/features_plan.py",
+  "old": "        whole = (short & (step_minutes - longer < SPLIT_MIN_MINUTES)) | sandwich",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`whole = (short & (step_minutes - longer <= SPLIT_MIN_MINUTES)) | sandwich`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.463d143f.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.463d143f.json
new file mode 100644
index 0000000000..995c2d3af0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.463d143f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums GUARD_OFF 463d143f",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not (whole.any() or lengthen.any()):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.4c27fbc3.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.4c27fbc3.json
new file mode 100644
index 0000000000..05bc965727
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.GUARD_OFF.4c27fbc3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums GUARD_OFF 4c27fbc3",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not (heat_min > 0 or dhw_min > 0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.RETURN_DEL.32b3478f.json b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.RETURN_DEL.32b3478f.json
new file mode 100644
index 0000000000..12451ce5a4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_with_minimums.RETURN_DEL.32b3478f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums RETURN_DEL 32b3478f",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return first, last, two, first_min",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.CLAMP_DROP.b7002cce.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CLAMP_DROP.b7002cce.json
new file mode 100644
index 0000000000..bd9884e099
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CLAMP_DROP.b7002cce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability CLAMP_DROP b7002cce",
+  "killed_by": "tests/features_plan.py",
+  "old": "    avail: np.ndarray = np.clip(1.0 - moved - np.where(charged, lost, 0.0), 0.0, 1.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`avail: np.ndarray = (1.0 - moved - np.where(charged, lost, 0.0))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.29849d37.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.29849d37.json
new file mode 100644
index 0000000000..1b74d39734
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.29849d37.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability CMP_BOUND 29849d37",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not (charged.any() or (moved > 0).any()):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not (charged.any() or (moved >= 0).any()):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.65cdfc68.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.65cdfc68.json
new file mode 100644
index 0000000000..a3bbf6e386
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.65cdfc68.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability CMP_BOUND 65cdfc68",
+  "killed_by": "tests/features_plan.py",
+  "old": "    charged &= lost > 0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`charged &= lost >= 0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.7944d7be.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.7944d7be.json
deleted file mode 100644
index a9bfee0d6f..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/availability.CMP_BOUND.7944d7be.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability CMP_BOUND 7944d7be",
-  "killed_by": "tests/features.py",
-  "old": "    if not lost > 0:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not lost >= 0:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.29849d37.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.29849d37.json
new file mode 100644
index 0000000000..0443d74e38
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.29849d37.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability GUARD_OFF 29849d37",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not (charged.any() or (moved > 0).any()):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.c8a3376c.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.c8a3376c.json
deleted file mode 100644
index 4c0fa43148..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/availability.GUARD_OFF.c8a3376c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability GUARD_OFF c8a3376c",
-  "killed_by": "tests/features.py",
-  "old": "    if not charged.any():",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.1e8a99b4.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.1e8a99b4.json
deleted file mode 100644
index 8b77a58bd7..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.1e8a99b4.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability RETURN_DEL 1e8a99b4",
-  "killed_by": "tests/features.py",
-  "old": "    return np.where(charged, 1.0 - lost, 1.0)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.dc7afe9b.json b/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.dc7afe9b.json
new file mode 100644
index 0000000000..38a554cfcf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/availability.RETURN_DEL.dc7afe9b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:availability RETURN_DEL dc7afe9b",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return avail",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8c5f2676.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8c5f2676.json
deleted file mode 100644
index a486ec72f3..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8c5f2676.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs CMP_BOUND 8c5f2676",
-  "killed_by": "tests/features.py",
-  "old": "    if extra is not None and next_duty in (second, \"both\") and step_minutes - first_min < SPLIT_MIN_MINUTES + extra:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if extra is not None and next_duty in (second, \"both\") and step_minutes - first_min <= SPLIT_MIN_MINUTES + extra:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8cc0b854.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8cc0b854.json
deleted file mode 100644
index 5b9f922606..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.8cc0b854.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs CMP_BOUND 8cc0b854",
-  "killed_by": "tests/features.py",
-  "old": "    if dhw_min < SPLIT_MIN_MINUTES:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if dhw_min <= SPLIT_MIN_MINUTES:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.b7055f00.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.b7055f00.json
deleted file mode 100644
index 281083ad1c..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.CMP_BOUND.b7055f00.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs CMP_BOUND b7055f00",
-  "killed_by": "tests/features.py",
-  "old": "    if step_minutes - dhw_min < SPLIT_MIN_MINUTES:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if step_minutes - dhw_min <= SPLIT_MIN_MINUTES:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8c5f2676.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8c5f2676.json
deleted file mode 100644
index 6c867a0e65..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8c5f2676.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs GUARD_OFF 8c5f2676",
-  "killed_by": "tests/features.py",
-  "old": "    if extra is not None and next_duty in (second, \"both\") and step_minutes - first_min < SPLIT_MIN_MINUTES + extra:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8cc0b854.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8cc0b854.json
deleted file mode 100644
index 8bf42582fa..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.8cc0b854.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs GUARD_OFF 8cc0b854",
-  "killed_by": "tests/features.py",
-  "old": "    if dhw_min < SPLIT_MIN_MINUTES:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.b7055f00.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.b7055f00.json
deleted file mode 100644
index a78fee0176..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.GUARD_OFF.b7055f00.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs GUARD_OFF b7055f00",
-  "killed_by": "tests/features.py",
-  "old": "    if step_minutes - dhw_min < SPLIT_MIN_MINUTES:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.RETURN_DEL.a22518ce.json b/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.RETURN_DEL.a22518ce.json
deleted file mode 100644
index a4d13d0d1c..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/both_step_legs.RETURN_DEL.a22518ce.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:both_step_legs RETURN_DEL a22518ce",
-  "killed_by": "tests/features.py",
-  "old": "    return ((first, first_min), (second, step_minutes - first_min))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.c6cf73a1.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.c6cf73a1.json
deleted file mode 100644
index a4272a0a60..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.c6cf73a1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends CMP_BOUND c6cf73a1",
-  "killed_by": "tests/features.py",
-  "old": "    to_space = both & (dhw_min < SPLIT_MIN_MINUTES)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`to_space = both & (dhw_min <= SPLIT_MIN_MINUTES)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.d90f16a9.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.d90f16a9.json
deleted file mode 100644
index f780f7f6c2..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.CMP_BOUND.d90f16a9.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends CMP_BOUND d90f16a9",
-  "killed_by": "tests/features.py",
-  "old": "    to_dhw = both & ~to_space & (step_minutes - dhw_min < SPLIT_MIN_MINUTES)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`to_dhw = both & ~to_space & (step_minutes - dhw_min <= SPLIT_MIN_MINUTES)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.GUARD_OFF.fe24fd6b.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.GUARD_OFF.fe24fd6b.json
deleted file mode 100644
index 55c4842343..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.GUARD_OFF.fe24fd6b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends GUARD_OFF fe24fd6b",
-  "killed_by": "tests/features.py",
-  "old": "    if extra is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.4932ea42.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.4932ea42.json
deleted file mode 100644
index 7652f8a015..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.4932ea42.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends RETURN_DEL 4932ea42",
-  "killed_by": "tests/features.py",
-  "old": "    return np.where(two, lead, single), np.where(two, trail, single), two",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.e645dc64.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.e645dc64.json
new file mode 100644
index 0000000000..b137b7f99d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/leg_ends.RETURN_DEL.e645dc64.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_ends RETURN_DEL e645dc64",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return first, last, two",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.CLAMP_DROP.4db3f655.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.CLAMP_DROP.4db3f655.json
new file mode 100644
index 0000000000..a3f6109409
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.CLAMP_DROP.4db3f655.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_minimum CLAMP_DROP 4db3f655",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return 0.0 if value is None else min(max(value, 0.0), LEG_MIN_MAX_MINUTES)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return 0.0 if value is None else (max(value, 0.0))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.RETURN_DEL.4db3f655.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.RETURN_DEL.4db3f655.json
new file mode 100644
index 0000000000..0596cbea3b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/leg_minimum.RETURN_DEL.4db3f655.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_minimum RETURN_DEL 4db3f655",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return 0.0 if value is None else min(max(value, 0.0), LEG_MIN_MAX_MINUTES)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.24cb0425.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.24cb0425.json
new file mode 100644
index 0000000000..7f85bac336
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.24cb0425.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_rule RETURN_DEL 24cb0425",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return LegRule(first, off_seconds[into] / 60.0 if stops[into] else None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.3e796948.json b/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.3e796948.json
deleted file mode 100644
index 76abb6147e..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/leg_rule.RETURN_DEL.3e796948.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:leg_rule RETURN_DEL 3e796948",
-  "killed_by": "tests/features.py",
-  "old": "    return first, (off_seconds[into] / 60.0 if stops[into] else None)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_fields.GUARD_OFF.10440db2.json b/tests/mutation_ledger/killed_by/duty_switch.py/_fields.GUARD_OFF.10440db2.json
new file mode 100644
index 0000000000..4d0e2aad39
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_fields.GUARD_OFF.10440db2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_fields GUARD_OFF 10440db2",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if rec is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.CMP_BOUND.e54ba5a2.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.CMP_BOUND.e54ba5a2.json
new file mode 100644
index 0000000000..8280a92413
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.CMP_BOUND.e54ba5a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg CMP_BOUND e54ba5a2",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if 0.0 <= age_min < keep or _kept_minutes(legs, start, now, wanted) < need:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if 0.0 < age_min < keep or _kept_minutes(legs, start, now, wanted) < need:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 3 sites under this anchor was killed. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.31fb802e.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.31fb802e.json
new file mode 100644
index 0000000000..bdb42dbf4d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.31fb802e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg GUARD_OFF 31fb802e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if rec.leg is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.b99e4db9.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.b99e4db9.json
new file mode 100644
index 0000000000..b8996903c7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.b99e4db9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg GUARD_OFF b99e4db9",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if wanted not in (\"space\", \"dhw\") or current is None or current == wanted:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.e54ba5a2.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.e54ba5a2.json
new file mode 100644
index 0000000000..fac01eb33b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.GUARD_OFF.e54ba5a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg GUARD_OFF e54ba5a2",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if 0.0 <= age_min < keep or _kept_minutes(legs, start, now, wanted) < need:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.6d1f537b.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.6d1f537b.json
new file mode 100644
index 0000000000..3c21372353
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_leg.RETURN_DEL.6d1f537b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_leg RETURN_DEL 6d1f537b",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return wanted",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.BOOLOP.c9a79694.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.BOOLOP.c9a79694.json
new file mode 100644
index 0000000000..0aa3697696
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.BOOLOP.c9a79694.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_minutes BOOLOP c9a79694",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if at + minutes > 0.0 and leg not in (duty, \"idle\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if at + minutes > 0.0 or leg not in (duty, \"idle\"):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CLAMP_DROP.c344d965.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CLAMP_DROP.c344d965.json
new file mode 100644
index 0000000000..648a967d6f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CLAMP_DROP.c344d965.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_minutes CLAMP_DROP c344d965",
+  "killed_by": "tests/features_plan.py",
+  "old": "            return max(at, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (at)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CMP_BOUND.c9a79694.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CMP_BOUND.c9a79694.json
new file mode 100644
index 0000000000..28d56ea43d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.CMP_BOUND.c9a79694.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_minutes CMP_BOUND c9a79694",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if at + minutes > 0.0 and leg not in (duty, \"idle\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if at + minutes >= 0.0 and leg not in (duty, \"idle\"):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.GUARD_OFF.c9a79694.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.GUARD_OFF.c9a79694.json
new file mode 100644
index 0000000000..9ff56e8fbc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.GUARD_OFF.c9a79694.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_minutes GUARD_OFF c9a79694",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if at + minutes > 0.0 and leg not in (duty, \"idle\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.RETURN_DEL.1c1d953a.json b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.RETURN_DEL.1c1d953a.json
new file mode 100644
index 0000000000..95a9b682f4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_kept_minutes.RETURN_DEL.1c1d953a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_kept_minutes RETURN_DEL 1c1d953a",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return math.inf",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_plan_legs.RETURN_DEL.f5595c1d.json b/tests/mutation_ledger/killed_by/duty_switch.py/_plan_legs.RETURN_DEL.f5595c1d.json
new file mode 100644
index 0000000000..567beb4c63
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_plan_legs.RETURN_DEL.f5595c1d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_plan_legs RETURN_DEL f5595c1d",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return duty_legs.plan_legs(space, dhw, getattr(result, \"duty_floor_kw\", None), rule, step_min)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.CMP_BOUND.5bea58be.json b/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.CMP_BOUND.5bea58be.json
deleted file mode 100644
index 74e43e4a49..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.CMP_BOUND.5bea58be.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:both_step_duty CMP_BOUND 5bea58be",
-  "killed_by": "tests/features.py",
-  "old": "    return legs[0][0] if now - start < timedelta(minutes=legs[0][1]) else legs[-1][0]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return legs[0][0] if now - start <= timedelta(minutes=legs[0][1]) else legs[-1][0]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.RETURN_DEL.5bea58be.json b/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.RETURN_DEL.5bea58be.json
deleted file mode 100644
index 84168efae5..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.RETURN_DEL.5bea58be.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:both_step_duty RETURN_DEL 5bea58be",
-  "killed_by": "tests/features.py",
-  "old": "    return legs[0][0] if now - start < timedelta(minutes=legs[0][1]) else legs[-1][0]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json
new file mode 100644
index 0000000000..710e072654
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:leg_rule RETURN_DEL b1af03d9",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return duty_legs.entry_rule(split, cfg, rec.solve_before)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/note_mode_write.GUARD_OFF.5fb1e141.json b/tests/mutation_ledger/killed_by/duty_switch.py/note_mode_write.GUARD_OFF.5fb1e141.json
new file mode 100644
index 0000000000..572927bd57
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/note_mode_write.GUARD_OFF.5fb1e141.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:note_mode_write GUARD_OFF 5fb1e141",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if rec.leg is None or rec.leg[0] != new:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.c60f412a.json b/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.c60f412a.json
deleted file mode 100644
index 133b5c0dd5..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.c60f412a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:planner_fields RETURN_DEL c60f412a",
-  "killed_by": "tests/features.py",
-  "old": "    return (rec.learner if rec is not None else DutySwitchLearner()).config_fields()",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.ed8dcb9a.json b/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.ed8dcb9a.json
new file mode 100644
index 0000000000..46eb24acd1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/planner_fields.RETURN_DEL.ed8dcb9a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:planner_fields RETURN_DEL ed8dcb9a",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return _fields(_RECORDS.get(coord), cfg)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.BOOLOP.821919d0.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.BOOLOP.821919d0.json
new file mode 100644
index 0000000000..4f0d2d2df9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.BOOLOP.821919d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg BOOLOP 821919d0",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if rec.order is not None and rec.order[0] == start:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if rec.order is not None or rec.order[0] == start:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.CMP_BOUND.d5548b0f.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.CMP_BOUND.d5548b0f.json
new file mode 100644
index 0000000000..4ef588a5c1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.CMP_BOUND.d5548b0f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg CMP_BOUND d5548b0f",
+  "killed_by": "tests/features_plan.py",
+  "old": "        duty = legs[i][0][0] if now - start < timedelta(minutes=legs[i][0][1]) else legs[i][-1][0]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`duty = legs[i][0][0] if now - start <= timedelta(minutes=legs[i][0][1]) else legs[i][-1][0]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.560bc44e.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.09beccc9.json
similarity index 60%
rename from tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.560bc44e.json
rename to tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.09beccc9.json
index 7daa2286d9..4c78f659c5 100644
--- a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.560bc44e.json
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.09beccc9.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:both_step_duty GUARD_OFF 560bc44e",
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg GUARD_OFF 09beccc9",
   "killed_by": "tests/features.py",
-  "old": "        if rec.order is None or rec.order[0] != start:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "old": "    if duty == \"both\" and rec.loaded and (rec.order is None or rec.order[0] != start):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.fa002675.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.821919d0.json
similarity index 66%
rename from tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.fa002675.json
rename to tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.821919d0.json
index 5a625d6948..13e0dc486f 100644
--- a/tests/mutation_ledger/killed_by/duty_switch.py/both_step_duty.GUARD_OFF.fa002675.json
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.821919d0.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:both_step_duty GUARD_OFF fa002675",
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg GUARD_OFF 821919d0",
   "killed_by": "tests/features.py",
-  "old": "    if rec.loaded:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+  "old": "    if rec.order is not None and rec.order[0] == start:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.c2e70124.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.c2e70124.json
new file mode 100644
index 0000000000..ec2f602c66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.GUARD_OFF.c2e70124.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg GUARD_OFF c2e70124",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if duty == \"both\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=23. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.2b970c16.json b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.2b970c16.json
new file mode 100644
index 0000000000..d559c8cb80
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/served_leg.RETURN_DEL.2b970c16.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:served_leg RETURN_DEL 2b970c16",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return _kept_leg(rec, duty, now, rule, legs[i:], start)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=69. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.BOOLOP.2a3fd227.json b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.BOOLOP.2a3fd227.json
new file mode 100644
index 0000000000..321b39b674
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.BOOLOP.2a3fd227.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entry_config.py:_leg_minutes BOOLOP 2a3fd227",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return minutes if minutes is not None and 0.0 <= minutes <= PLAN_STEP_MINUTES else default",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return minutes if minutes is not None or 0.0 <= minutes <= PLAN_STEP_MINUTES else default`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.CMP_BOUND.2a3fd227.json b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.CMP_BOUND.2a3fd227.json
new file mode 100644
index 0000000000..fc50fba524
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.CMP_BOUND.2a3fd227.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entry_config.py:_leg_minutes CMP_BOUND 2a3fd227",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return minutes if minutes is not None and 0.0 <= minutes <= PLAN_STEP_MINUTES else default",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return minutes if minutes is not None and 0.0 < minutes <= PLAN_STEP_MINUTES else default`) took tests/features.py from rc=0 failed=0 to rc=1 failed=31. Each of the 2 sites under this anchor was killed. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.RETURN_DEL.2a3fd227.json b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.RETURN_DEL.2a3fd227.json
new file mode 100644
index 0000000000..9d41132ba7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entry_config.py/_leg_minutes.RETURN_DEL.2a3fd227.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entry_config.py:_leg_minutes RETURN_DEL 2a3fd227",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return minutes if minutes is not None and 0.0 <= minutes <= PLAN_STEP_MINUTES else default",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
+}
diff --git a/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.GUARD_OFF.0907c89f.json b/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.GUARD_OFF.0907c89f.json
new file mode 100644
index 0000000000..0a8fea4742
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.GUARD_OFF.0907c89f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/grid_fee.py:valid_months_spec GUARD_OFF 0907c89f",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if chunk.strip():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.RETURN_DEL.80a0007e.json b/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.RETURN_DEL.80a0007e.json
new file mode 100644
index 0000000000..07470d0dfa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/grid_fee.py/valid_months_spec.RETURN_DEL.80a0007e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/grid_fee.py:valid_months_spec RETURN_DEL 80a0007e",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return True",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=14."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_stop_availability.GUARD_OFF.1bb04241.json b/tests/mutation_ledger/killed_by/optimizer.py/_stop_availability.GUARD_OFF.1bb04241.json
deleted file mode 100644
index 1c267e14ee..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_stop_availability.GUARD_OFF.1bb04241.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_stop_availability GUARD_OFF 1bb04241",
-  "killed_by": "tests/plan_view.py",
-  "old": "    if stops is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.5ba171ad.json b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.5ba171ad.json
new file mode 100644
index 0000000000..e8838dc8e6
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.5ba171ad.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CLAMP_DROP 5ba171ad",
+  "old": "    codes = np.where(known >= 0, np.take_along_axis(codes, np.maximum(known, 0), axis=-1), before)",
+  "reason": "Equivalent (CLAMP_DROP, `np.maximum(known, 0)` to `known`). `known` is -1 only before the first slot with a mode; there np.take_along_axis reads index -1 (numpy wraps it to the last slot, a valid read) and np.where discards that read for `before` under `known >= 0`. The clamp only keeps the index non-negative for a value no output uses. Measured by the #3869 round-4 fixer: the mutant SURVIVED the R11-OWNER-MODE-LEGS block of tests/features.py (24 checks) beside five killed mutants of the same drive, and a differential probe of plan_legs and availability, original against mutant, over 3000 seeded random plans (1-8 steps, both leg orders, extra None/0.5/2/5, minimums 0-45 min, before IDLE/SPACE/DHW, lost 0/0.1/0.5) found 0 differing outputs.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.66bb4d09.json b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.66bb4d09.json
new file mode 100644
index 0000000000..d2dfb0ad31
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CLAMP_DROP.66bb4d09.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CLAMP_DROP 66bb4d09",
+  "old": "    left = np.where(s_idx > 0, np.take_along_axis(codes, np.maximum(s_idx - 1, 0), axis=-1), before)",
+  "reason": "Equivalent (CLAMP_DROP, `np.maximum(s_idx - 1, 0)` to `s_idx - 1`). `s_idx - 1` is -1 only for a run starting at slot 0; numpy wraps the read to the last slot and np.where discards it for `before` under `s_idx > 0`. The clamp only keeps the index non-negative for a value no output uses. Measured by the #3869 round-4 fixer: the mutant SURVIVED the R11-OWNER-MODE-LEGS block of tests/features.py (24 checks) beside five killed mutants of the same drive, and a differential probe of plan_legs and availability, original against mutant, over 3000 seeded random plans (1-8 steps, both leg orders, extra None/0.5/2/5, minimums 0-45 min, before IDLE/SPACE/DHW, lost 0/0.1/0.5) found 0 differing outputs.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CMP_BOUND.a4744748.json b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CMP_BOUND.a4744748.json
new file mode 100644
index 0000000000..d592de728e
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/duty_legs.py/_mode_runs.CMP_BOUND.a4744748.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CMP_BOUND a4744748",
+  "old": "    right = np.where(e_idx < idx[-1], np.take_along_axis(codes, np.minimum(e_idx + 1, idx[-1]), axis=-1), IDLE)",
+  "reason": "Equivalent (CMP_BOUND, `e_idx < idx[-1]` to `<=`). The mutant gives the plan's last run its own code as its right neighbour instead of IDLE. `right` is read only by R2's sandwich test, `two & ... & (right[..., s_slot] == DHW)`, and the slot it reads there is a split step's heating slot, whose run is SPACE; its own code is never DHW, so the test is false under both, as it is for IDLE. Measured by the #3869 round-4 fixer: the mutant SURVIVED the R11-OWNER-MODE-LEGS block of tests/features.py (24 checks) beside five killed mutants of the same drive, and a differential probe of plan_legs and availability, original against mutant, over 3000 seeded random plans (1-8 steps, both leg orders, extra None/0.5/2/5, minimums 0-45 min, before IDLE/SPACE/DHW, lost 0/0.1/0.5) found 0 differing outputs.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/duty_legs.py/_with_minimums.CMP_BOUND.a257ad19.json b/tests/mutation_ledger/survivor_triage/duty_legs.py/_with_minimums.CMP_BOUND.a257ad19.json
new file mode 100644
index 0000000000..e83ba9f24f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/duty_legs.py/_with_minimums.CMP_BOUND.a257ad19.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_with_minimums CMP_BOUND a257ad19",
+  "old": "        short = two & (dhw_run < dhw_min)",
+  "reason": "Equivalent (CMP_BOUND, `dhw_run < dhw_min` to `<=`). A hot-water run exactly at its minimum becomes `short` with `longer = dhw_leg + 0`: lengthening leaves first_min unchanged, and the whole-step test reads `step_minutes - dhw_leg`, the step's own heating leg, which _split and every lengthening keep at SPLIT_MIN_MINUTES or more in a split step (a shorter one is made whole), so it never fires. The only change is that the loop no longer breaks early and runs to its cap of 2n+1 passes with nothing changing. Measured by the #3869 round-4 fixer: the mutant SURVIVED the R11-OWNER-MODE-LEGS block of tests/features.py (24 checks) beside five killed mutants of the same drive, and a differential probe of plan_legs and availability, original against mutant, over 3000 seeded random plans (1-8 steps, both leg orders, extra None/0.5/2/5, minimums 0-45 min, before IDLE/SPACE/DHW, lost 0/0.1/0.5) found 0 differing outputs.",
+  "verdict": "equivalent"
+}
diff --git a/tests/run.sh b/tests/run.sh
index f5c88083a3..64e8945e26 100755
--- a/tests/run.sh
+++ b/tests/run.sh
@@ -578,6 +578,9 @@ lane_units() {
   # merge aborted every sibling at the first shrink. Cheap, no recording.
   run_always "$PYTHON" tests/closure.py selftest
   run "$PYTHON" tests/features.py
+  # The plan seam's feature checks (R11-OWNER-FEATURES-SPLIT): features.py is
+  # frozen, so a new span whose home is the plan seam runs in its own script.
+  run "$PYTHON" tests/features_plan.py
   run "$PYTHON" tests/entities.py
   # The block-switch mutants, without features.py's solves (R9-SW-5). A
   # selectable script left out of every lane fails the gate twice: unwired
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 2d41e825bb..8b4eec560e 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -16,9 +16,9 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 7,
- "module_excess_loc": 21606,
+ "module_excess_loc": 21598,
  "name_kept_members": 38,
- "recorded_at": "ac9045c223721608e684c8a2213831aa34c1fa4f",
+ "recorded_at": "b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba",
  "seam_cut_total": 413,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
