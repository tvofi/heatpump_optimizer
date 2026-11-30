# Review packet #3930
head: f5f894fba6402012414e2cdeca25744cff23772f
base: 4ef8f59891e589b6e741e78f7e23ea721de3b4e1

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141901295022 success
arch-score / arch-score id=141900850079 success
arm id=141898560688 skipped
budget-raise-gate / budget-raise-gate id=141900850229 failure
cancel-superseded id=141898557200 success
codeql / Analyze (actions) id=141900850236 success
codeql / Analyze (javascript-typescript) id=141900850219 success
codeql / Analyze (python) id=141900850347 success
gate id=141942816757 failure
governance / env-matrix id=141900850536 success
governance / instrument-self-tests id=141900850357 success
governance / policy-docs id=141900850613 success
governance / record id=141900852305 skipped
governance / wave-script id=141900850244 success
hassfest / hassfest id=141900850291 success
kernel-points id=141900851994 skipped
pr-contract / pr-contract id=141940705833 success
prelude id=141898557822 success
sweep-self id=141943662721 skipped
tests / arch-instrument id=141902993579 success
tests / briefs id=141900850108 success
tests / browser id=141902993462 success
tests / ci-ratchet id=141938719598 skipped
tests / claims-autofix id=141928282601 skipped
tests / closure-scope id=141900850080 success
tests / closures id=141902993535 success
tests / closures-autofix id=141938719885 skipped
tests / coverage id=141902993515 success
tests / coverage-ratchet id=141923503708 success
tests / fast (3.14, 1/4) id=141902993642 success
tests / fast (3.14, 2/4) id=141902993622 success
tests / fast (3.14, 3/4) id=141902993632 success
tests / fast (3.14, 4/4) id=141902993717 success
tests / graders-head-copy id=141923503789 success
tests / lane-proofs id=141928278832 success
tests / mutation id=141900850237 success
tests / mutation-autofix id=141940707247 skipped
tests / mutation-pins id=141940705408 skipped
tests / nightly-ha id=141902996271 skipped
tests / nightly-status id=141900850141 failure
tests / replay id=141902993654 success
tests / typing id=141902993602 success
validate / validate-hacs id=141900850037 success

## Refusals
none

## Advisories
approval-owed: required context `gate` concluded failure at f5f894fba6402012414e2cdeca25744cff23772f only on a budget raise's owed approval (merge_train.approval_owed): 2 budget raise(s), first tests/structure_budgets.json: module_excess_loc: 21468 -> 21488 (a cap went up): a raise is the owner's (0013): tvofi's approval is on 27767eda6697, not this head f5f894fba640: an approval covers only the commit it was given on

## carry_audit at the head
NOTE body item 03fb44db: dismissed:of the 22 constant-index sites the census lists, 21 are sample, history or step-timestamp containers and not a series read as now, so a constant-index barrier would need a 21-entry allow-list keyed on container names, which silences any new forecast read that reuses those names (fixer.md step 14)
NOTE body item 365e37dd: dismissed:built in this PR, nothing left to carry. The round's harnesses stay frozen as its evidence, and the two ports are landed under `dev/audit/harnesses/` (see Head)
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 258b090997
             `tests/closure.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  unverified PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/<dimension>/<scope>/<harness>.py
             the path `dev/audit/rounds/round11/<dimension>/<scope>/<harness>.py` is a template or an expansion, not a literal
  ok         dev/audit/harnesses/r11_inputs_freshness_current_weather.py
             `dev/audit/harnesses/r11_inputs_freshness_current_weather.py` is in the tree at this head
  ok         dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py
             `dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 190ffb10c2
             `tests/closure.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         dev/audit/rounds/round11/D14/s2/covering_census.py
             `dev/audit/rounds/round11/D14/s2/covering_census.py` is in the tree at this head
  ok         dev/audit/rounds/round11/D1/s2/consumers.py
             `dev/audit/rounds/round11/D1/s2/consumers.py` is in the tree at this head
  ok         dev/audit/rounds/round11/D1/s2/price_weather.py
             `dev/audit/rounds/round11/D1/s2/price_weather.py` is in the tree at this head
  ok         dev/audit/rounds/round11/D14/s2/staleness_detector.py
             `dev/audit/rounds/round11/D14/s2/staleness_detector.py` is in the tree at this head
  ok         python3 tools/audit/enumerate.py d1-parsers | grep -E '_parse_ecl110_state|parse_bool'
             `tools/audit/enumerate.py` is in the tree at this head
  ok         tests/closure.py select --diff fd93aa3e9b
             `tests/closure.py` is in the tree at this head

FIGURES: 17 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.GUARD_OFF.42f7c174.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.GUARD_OFF.42f7c174.json
deleted file mode 100644
index 8d4a29d3eb..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.GUARD_OFF.42f7c174.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_weather GUARD_OFF 42f7c174",
-  "killed_by": "tests/features.py",
-  "old": "        if self._weather_forecast:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_measured_production.RETURN_DEL.2a0d5eaa.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.804203bb.json
similarity index 56%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_measured_production.RETURN_DEL.2a0d5eaa.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.804203bb.json
index efbc5b1747..5c70ca7f3d 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_measured_production.RETURN_DEL.2a0d5eaa.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.804203bb.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_measured_production RETURN_DEL 2a0d5eaa",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_weather RETURN_DEL 804203bb",
   "killed_by": "tests/features.py",
-  "old": "        return state_power_kw(self.hass.states.get(entity_id), sign=\"clamp\")",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "old": "        return current_weather(self._weather_forecast, now)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=22."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.91fb9859.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.91fb9859.json
deleted file mode 100644
index 92fed45313..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.91fb9859.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_weather RETURN_DEL 91fb9859",
-  "killed_by": "tests/features.py",
-  "old": "        return 0.0, 0.0",
-  "reason": "Recorded by `mutation_table.py --drain` against c77f89dc619c4f13704406e790d2199529105254: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.075aa405.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.075aa405.json
new file mode 100644
index 0000000000..5f522c2000
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.075aa405.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fetch_weather_forecast GUARD_OFF 075aa405",
+  "killed_by": "tests/features.py",
+  "old": "                if problem:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.9d17f34a.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.9d17f34a.json
deleted file mode 100644
index 54b37e8008..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.9d17f34a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fetch_weather_forecast GUARD_OFF 9d17f34a",
-  "killed_by": "tests/features.py",
-  "old": "                if forecast_data:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.f6fd1fa6.json b/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.f6fd1fa6.json
new file mode 100644
index 0000000000..af1399607b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.f6fd1fa6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_parse_ecl110_state GUARD_OFF f6fd1fa6",
+  "killed_by": "tests/features.py",
+  "old": "    elif type(data) in (int, float):  # a JSON bool is a flag (D1-s3-02)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:  # a JSON bool is a flag (D1-s3-02)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.fc15dd51.json b/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.fc15dd51.json
deleted file mode 100644
index 4adc3e5c9a..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.fc15dd51.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_parse_ecl110_state GUARD_OFF fc15dd51",
-  "killed_by": "tests/features.py",
-  "old": "    elif isinstance(data, (int, float)):",
-  "reason": "Recorded by `mutation_table.py --drain` against 59b76606e0190139eecc8496607687a87cb05054: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.1841eddd.json b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.1841eddd.json
new file mode 100644
index 0000000000..8af41375c4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.1841eddd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:covering_forecast_row GUARD_OFF 1841eddd",
+  "killed_by": "tests/features.py",
+  "old": "    if not timed:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.92c09f40.json b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.92c09f40.json
new file mode 100644
index 0000000000..aa385e7779
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.92c09f40.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:covering_forecast_row GUARD_OFF 92c09f40",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "    if not forecast:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.RETURN_DEL.e88c1670.json b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.RETURN_DEL.e88c1670.json
new file mode 100644
index 0000000000..9502596882
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.RETURN_DEL.e88c1670.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:covering_forecast_row RETURN_DEL e88c1670",
+  "killed_by": "tests/features.py",
+  "old": "    return None if index is None else timed[index][1]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=23."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.63e31a1d.json b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.13a35318.json
similarity index 61%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.63e31a1d.json
rename to tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.13a35318.json
index 4636436812..f9a080a3d9 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.63e31a1d.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.13a35318.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_weather CLAMP_DROP 63e31a1d",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:current_weather CLAMP_DROP 13a35318",
   "killed_by": "tests/features.py",
-  "old": "                max(0.0, finite_float(first.get(\"precipitation\"), 0.0)),",
+  "old": "        max(0.0, finite_float(row.get(\"wind_speed\"), 0.0)),",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(0.0),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.621f5ac8.json b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.64403362.json
similarity index 58%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.621f5ac8.json
rename to tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.64403362.json
index abd3c456be..43cc32b59c 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.621f5ac8.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.64403362.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_weather CLAMP_DROP 621f5ac8",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:current_weather CLAMP_DROP 64403362",
   "killed_by": "tests/features.py",
-  "old": "                max(0.0, finite_float(first.get(\"wind_speed\"), 0.0)),",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(0.0),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "old": "        max(0.0, finite_float(row.get(\"precipitation\"), 0.0)),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(0.0),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/current_weather.GUARD_OFF.0911be3f.json b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.GUARD_OFF.0911be3f.json
new file mode 100644
index 0000000000..a4220d2f76
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.GUARD_OFF.0911be3f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:current_weather GUARD_OFF 0911be3f",
+  "killed_by": "tests/features.py",
+  "old": "    if row is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=33."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.366b691e.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.366b691e.json
new file mode 100644
index 0000000000..7974e6ce59
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.366b691e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_outdoor_now GUARD_OFF 366b691e",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "    if entry is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.582cce74.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.582cce74.json
deleted file mode 100644
index 52dfd933cc..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.582cce74.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_outdoor_now GUARD_OFF 582cce74",
-  "killed_by": "tests/features.py",
-  "old": "    if timed:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.92c09f40.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.92c09f40.json
deleted file mode 100644
index 1c7339ee83..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.92c09f40.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_outdoor_now GUARD_OFF 92c09f40",
-  "killed_by": "tests/solar_alignment.py",
-  "old": "    if not forecast:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.d71aac2a.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.d71aac2a.json
deleted file mode 100644
index 3ebcd94c56..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.d71aac2a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_outdoor_now GUARD_OFF d71aac2a",
-  "killed_by": "tests/features.py",
-  "old": "        if index is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 0570b86e9351dfeda88d630093cfe4d442a6d664: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.8296c732.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.8296c732.json
new file mode 100644
index 0000000000..487e8e4141
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.8296c732.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_reply_problem GUARD_OFF 8296c732",
+  "killed_by": "tests/features.py",
+  "old": "    if not rows:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.c98010d8.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.c98010d8.json
new file mode 100644
index 0000000000..a7c82b7100
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.c98010d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_reply_problem GUARD_OFF c98010d8",
+  "killed_by": "tests/features.py",
+  "old": "    if covering_forecast_row(rows, now) is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.6d995d87.json b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.6d995d87.json
deleted file mode 100644
index 47e1c41991..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.6d995d87.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputHealth.details GUARD_OFF 6d995d87",
-  "killed_by": "tests/features.py",
-  "old": "            if reading.entity_id is None or reading.ok:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.94cb30e3.json b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.94cb30e3.json
new file mode 100644
index 0000000000..bd843e8b44
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.94cb30e3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputHealth.details GUARD_OFF 94cb30e3",
+  "killed_by": "tests/features.py",
+  "old": "            if reading.entity_id is None or reading.ok or reading.quiet:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.BOOLOP.491e5ee5.json b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.BOOLOP.491e5ee5.json
new file mode 100644
index 0000000000..e431b15821
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.BOOLOP.491e5ee5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputHealth.live BOOLOP 491e5ee5",
+  "killed_by": "tests/entities.py",
+  "old": "        return reading.value if reading is not None and reading.ok else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return reading.value if reading is not None or reading.ok else None`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.RETURN_DEL.491e5ee5.json b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.RETURN_DEL.491e5ee5.json
new file mode 100644
index 0000000000..b6adac6d1b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.RETURN_DEL.491e5ee5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputHealth.live RETURN_DEL 491e5ee5",
+  "killed_by": "tests/features.py",
+  "old": "        return reading.value if reading is not None and reading.ok else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.stale_keys.BOOLOP.84e37334.json b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.stale_keys.BOOLOP.84e37334.json
new file mode 100644
index 0000000000..964129680a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.stale_keys.BOOLOP.84e37334.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputHealth.stale_keys BOOLOP 84e37334",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        return sorted(k for k, r in self.readings.items() if r.stale and not r.quiet)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return sorted(k for k, r in self.readings.items() if r.stale or not r.quiet)`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.a33cc81f.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.a33cc81f.json
new file mode 100644
index 0000000000..d4adba7c31
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.a33cc81f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader._utcnow RETURN_DEL a33cc81f",
+  "killed_by": "tests/features.py",
+  "old": "        return datetime.now(UTC)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.ba6f0b23.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.ba6f0b23.json
deleted file mode 100644
index 332df5013c..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.ba6f0b23.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader._utcnow RETURN_DEL ba6f0b23",
-  "killed_by": "tests/features.py",
-  "old": "        return utc_now",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.GUARD_OFF.a9753b91.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.GUARD_OFF.a9753b91.json
new file mode 100644
index 0000000000..98d749b169
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.GUARD_OFF.a9753b91.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read_state_power_kw GUARD_OFF a9753b91",
+  "killed_by": "tests/features.py",
+  "old": "        if not self.read(key, entity_id=entity_id).ok:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.RETURN_DEL.3dc489d8.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.RETURN_DEL.3dc489d8.json
new file mode 100644
index 0000000000..242ff2faa1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.RETURN_DEL.3dc489d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read_state_power_kw RETURN_DEL 3dc489d8",
+  "killed_by": "tests/features.py",
+  "old": "        return state_power_kw(self.hass.states.get(entity_id), sign=sign)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.BOOLOP.7c2c87fd.json b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.BOOLOP.7c2c87fd.json
new file mode 100644
index 0000000000..7d5f077604
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.BOOLOP.7c2c87fd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/plan_step.py:hold_current_hour BOOLOP 7c2c87fd",
+  "killed_by": "tests/features.py",
+  "old": "    return [value if i < len(starts) and starts[i].timestamp() < end else v",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return [value if i < len(starts) or starts[i].timestamp() < end else v`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.CMP_BOUND.7c2c87fd.json b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.CMP_BOUND.7c2c87fd.json
new file mode 100644
index 0000000000..f3aa09f1af
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.CMP_BOUND.7c2c87fd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/plan_step.py:hold_current_hour CMP_BOUND 7c2c87fd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return [value if i < len(starts) and starts[i].timestamp() < end else v",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return [value if i <= len(starts) and starts[i].timestamp() < end else v`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.GUARD_OFF.cac248f8.json b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.GUARD_OFF.cac248f8.json
new file mode 100644
index 0000000000..4ab746ce2b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.GUARD_OFF.cac248f8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/plan_step.py:hold_current_hour GUARD_OFF cac248f8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if value is None or not starts:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/forecast_outdoor_now.CMP_BOUND.08c8c646.json b/tests/mutation_ledger/survivor_triage/coordinator.py/covering_forecast_row.CMP_BOUND.ad56f0aa.json
similarity index 76%
rename from tests/mutation_ledger/survivor_triage/coordinator.py/forecast_outdoor_now.CMP_BOUND.08c8c646.json
rename to tests/mutation_ledger/survivor_triage/coordinator.py/covering_forecast_row.CMP_BOUND.ad56f0aa.json
index 60d25ec8b4..e05d7e4d97 100644
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/forecast_outdoor_now.CMP_BOUND.08c8c646.json
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/covering_forecast_row.CMP_BOUND.ad56f0aa.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_outdoor_now CMP_BOUND 08c8c646",
-  "old": "        index = 0 if now < starts[0] else covering_index(starts, now, timedelta(hours=1))",
-  "reason": "Equivalent (CMP_BOUND, `now < starts[0]` -> `now <= starts[0]`): the two differ only at `now == starts[0]` exactly, and there the other arm is taken by both -- `covering_index(starts, starts[0], span)` (plan_step.covering_index since round 11; the coordinator's `_covering_index` before it, the same body) returns 0 (measured: `covering_index([T0, T0+1h, ...], T0, 1h)` is 0, because `bisect_right` lands one past the first start and index 0 passes both of the helper's tests). So at that single instant the mutant's branch and the original's helper return the same index, and every other `now` takes the same branch in both. measured at fba6de8de: a 9-point grid over one forecast -- 2 h before the first entry, 1 min before it, exactly on it, 1 microsecond after it, +30 min, +1 h, the last entry's last minute, the end, and 50 h past -- drives the original and the mutant form to 0 disagreements; the mutant applied to a `git archive` of HEAD and driven under `tests/features.py`'s R10-FEEDS block gives rc=0 (`#2229: the forecast's outdoor 'now' and the open-loop plan seed end with their series` and `fc_before` pass unchanged). The line's other bounds are disposed elsewhere: the head-of-list rule itself is pinned by the `fc_before` arm, and the past-the-end `None` by `fc_past`.",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:covering_forecast_row CMP_BOUND ad56f0aa",
+  "old": "    index = 0 if now < starts[0] else covering_index(starts, now, timedelta(hours=1))",
+  "reason": "Equivalent (CMP_BOUND, `now < starts[0]` -> `now <= starts[0]`): the two differ only at `now == starts[0]` exactly, and there the other arm is taken by both -- `covering_index(starts, starts[0], span)` (plan_step.covering_index since round 11; the coordinator's `_covering_index` before it, the same body) returns 0 (measured: `covering_index([T0, T0+1h, ...], T0, 1h)` is 0, because `bisect_right` lands one past the first start and index 0 passes both of the helper's tests). So at that single instant the mutant's branch and the original's helper return the same index, and every other `now` takes the same branch in both. measured at fba6de8de: a 9-point grid over one forecast -- 2 h before the first entry, 1 min before it, exactly on it, 1 microsecond after it, +30 min, +1 h, the last entry's last minute, the end, and 50 h past -- drives the original and the mutant form to 0 disagreements; the mutant applied to a `git archive` of HEAD and driven under `tests/features.py`'s R10-FEEDS block gives rc=0 (`#2229: the forecast's outdoor 'now' and the open-loop plan seed end with their series` and `fc_before` pass unchanged). The line's other bounds are disposed elsewhere: the head-of-list rule itself is pinned by the `fc_before` arm, and the past-the-end `None` by `fc_past`. Re-keyed in R11-SEAM-inputs-freshness: the line moved unchanged from forecast_outdoor_now's `if timed:` block into covering_forecast_row's body (indentation only), and forecast_outdoor_now now delegates to it, so the same equality argument holds.",
   "verdict": "equivalent"
 }
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/forecast_reply_problem.RETURN_DEL.da9e8e97.json b/tests/mutation_ledger/survivor_triage/coordinator.py/forecast_reply_problem.RETURN_DEL.da9e8e97.json
new file mode 100644
index 0000000000..ea922e8559
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/forecast_reply_problem.RETURN_DEL.da9e8e97.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_reply_problem RETURN_DEL da9e8e97",
+  "old": "    return None",
+  "reason": "Equivalent (RETURN_DEL, `return None` -> `pass`): the statement is forecast_reply_problem's last, reached only when the reply has rows and one covers now, so deleting it lets the function fall off its own end and return None -- the same value, on every input. Its one caller, _fetch_weather_forecast, tests the result for truth (`if problem:`), so it cannot tell the two apart. Measured in R11-SEAM-inputs-freshness: `tools/audit/seat/mutant_run.py --diff 2a2ca2c9...HEAD` under the block `# --- R11-SEAM-inputs-freshness: age and expiry of live inputs ---` reports this mutant SURVIVED, while the block's reason check (`a fetched forecast's failure reason tells an empty reply from one that ended before now, and a reply reaching now has none`) reads None for the reply reaching now in both trees -- the arm is reached, not skipped.",
+  "verdict": "equivalent"
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 5eef556e0d..596bfb57cb 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -98,6 +98,7 @@ from .const import (
     HOUSE_LOSS_MAX_SAMPLE_HOURS,
     DOMAIN,
     CONF_INDOOR_HUMIDITY_ENTITY,
+    CONF_PV_PRODUCTION_ENTITY,
     CONF_INDOOR_TEMP_ENTITY,
     CONF_OUTDOOR_TEMP_ENTITY,
     CONF_SOLAR_RADIATION_ENTITY,
@@ -197,6 +198,7 @@ from .inputs import (
     InputReading,
     InputReturnWatch,
     age_of,
+    entry_reader,
     normalize_price_per_kwh,
     parse_bool,
     read_rooms,
@@ -296,7 +298,7 @@ from .price_model import (
 from . import sysid
 from .sysid import HousePlant, SysIdConfig, SystemIdentification, adoption_decision, step_detached
 from .plan_slots import plan_slots
-from .plan_step import PLAN_STEP_MINUTES, covering_index, plan_step_start
+from .plan_step import PLAN_STEP_MINUTES, covering_index, hold_current_hour, plan_step_start
 from .tariff import CapacityTariff, PeakTracker
 from .grid_fee import (
     GridFeeError,
@@ -549,9 +551,10 @@ def _parse_ecl110_state(
         if displace_raw is None and isinstance(data.get("command"), dict):
             displace_raw = data["command"].get("displace")
         effective_raw = data.get("effective_displace")
-    elif isinstance(data, (int, float)):
+    elif type(data) in (int, float):  # a JSON bool is a flag (D1-s3-02)
         displace_raw = data
-    parsed = [None if raw is None else float(raw) for raw in (displace_raw, effective_raw)]
+    parsed = [None if isinstance(raw, (bool, type(None))) else float(raw)
+              for raw in (displace_raw, effective_raw)]
     if not all(v is None or math.isfinite(v) for v in parsed):
         raise ValueError(f"non-finite value in {parsed!r}")
     if displace_window is not None:
@@ -740,28 +743,14 @@ async def _valve_write_problem(hass: Any, entity_id: str, target: float) -> str
             "number, input_number and climate entities")
 
 
-def forecast_outdoor_now(forecast: list[dict[str, Any]], now: datetime) -> float | None:
-    """The outdoor temperature the solve horizon starts on, °C.
+def covering_forecast_row(
+    forecast: list[dict[str, Any]], now: datetime
+) -> dict[str, Any] | None:
+    """The forecast row covering ``now``, or ``None`` past the last row's hour.
 
-    The plan is solved on the forecast, not on the outdoor thermometer, and
-    without a thermometer `ThermalState.outdoor_temperature` is never
-    overwritten at all -- `_update_current_state` writes it only under
-    ``if outdoor.ok``. So the published "outdoor" 5.0 °C was a dataclass
-    default standing beside a plan made at −5 °C, and the modelled COP that
-    reads it followed (#282). This is the number the plan is actually
-    acting on.
-
-    Matched to ``now`` by the entry's own timestamp, on ``_weather_series``'
-    rule -- each entry holds until the next one begins, and before the first
-    entry the first is the best information there is. Assuming entry 0 is
-    the current hour is what that method's docstring warns about: a stale
-    forecast, or one starting at the next hour, then reads hours out of
-    phase.
-
-    ``None`` with no forecast -- the one branch where the constructor
-    default really is what the horizon gets, and `_weather_series` falls
-    back to the same state -- and ``None`` past the last entry's own hour
-    (#2229): a forecast that stopped updating is not "now" two days later.
+    Matched by the rows' own timestamps: row 0 is the current hour only while
+    the forecast is fresh, and a held one reads hours out of phase (#2229,
+    D14-s2-02). Before the first row, the first is the best information.
     """
     if not forecast:
         return None
@@ -773,20 +762,62 @@ def forecast_outdoor_now(forecast: list[dict[str, Any]], now: datetime) -> float
         ),
         key=lambda item: item[0],
     )
-    if timed:
-        starts = [ts for ts, _ in timed]
-        index = 0 if now < starts[0] else covering_index(starts, now, timedelta(hours=1))
-        if index is None:
-            return None
-        entry = timed[index][1]
-    else:
+    if not timed:
         # No timestamps anywhere: the same positional assumption
         # `_weather_series` falls back to, which starts the series at now.
-        entry = forecast[0]
+        return forecast[0]
+    starts = [ts for ts, _ in timed]
+    index = 0 if now < starts[0] else covering_index(starts, now, timedelta(hours=1))
+    return None if index is None else timed[index][1]
+
+
+def forecast_outdoor_now(forecast: list[dict[str, Any]], now: datetime) -> float | None:
+    """The outdoor temperature the solve horizon starts on, °C.
+
+    The plan is solved on the forecast, not on the outdoor thermometer, and
+    without a thermometer `ThermalState.outdoor_temperature` is never
+    overwritten at all -- `_update_current_state` writes it only under
+    ``if outdoor.ok``. So the published "outdoor" 5.0 °C was a dataclass
+    default standing beside a plan made at −5 °C, and the modelled COP that
+    reads it followed (#282). This is the number the plan is actually
+    acting on. The row is :func:`covering_forecast_row`'s; ``None`` where it
+    has none -- with no forecast the constructor default really is what the
+    horizon gets, and `_weather_series` falls back to the same state.
+    """
+    entry = covering_forecast_row(forecast, now)
+    if entry is None:
+        return None
     temperature = entry.get("temperature")
     return None if temperature is None else finite_float(temperature, 5.0)
 
 
+def forecast_reply_problem(
+    rows: list[dict[str, Any]], now: datetime, entity_id: str
+) -> str | None:
+    """Why a fetched forecast may not replace the held one, or ``None`` when it may.
+
+    The held forecast stays the best data either way, but stale from here on:
+    an empty reply used to keep it forever with no signal (D8-02), and a reply
+    whose rows have all ended is a provider's last answer, not a recovery (D1-s2-03).
+    """
+    if not rows:
+        return f"Empty forecast returned for {entity_id}"
+    if covering_forecast_row(rows, now) is None:
+        return f"Forecast for {entity_id} ends before now"
+    return None
+
+
+def current_weather(forecast: list[dict[str, Any]], now: datetime) -> tuple[float, float]:
+    """Wind (m/s) and precipitation (mm/h) of the row covering ``now``; calm and dry past the last row."""
+    row = covering_forecast_row(forecast, now)
+    if row is None:
+        return 0.0, 0.0
+    return (
+        max(0.0, finite_float(row.get("wind_speed"), 0.0)),
+        max(0.0, finite_float(row.get("precipitation"), 0.0)),
+    )
+
+
 # A failed solve keeps the last good plan published — deliberately, a solver
 # hiccup must not blank the entities — but a plan that keeps failing to
 # refresh eventually describes yesterday's prices and weather, not today's.
@@ -5136,12 +5167,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # The wood-furnace sensors go through the stale-aware reader: a
         # stalled hot probe would look like an indefinite free fire, which is
         # the expensive failure direction, so staleness maps to absence.
-        reader = InputReader(
-            self.hass,
-            ctx._config,
-            enabled=ctx._config.staleness_watchdog_enabled,
-            scale=ctx._config.staleness_max_age_scale,
-        )
+        reader = entry_reader(self.hass, ctx._config, now=dt_util.utcnow)
         outlet = reader.read(CONF_VALVE_OUTLET_TEMP_ENTITY)
         wood_top = reader.read(CONF_WOOD_TANK_TOP_ENTITY)
         wood_bottom = reader.read(CONF_WOOD_TANK_BOTTOM_ENTITY)
@@ -5386,13 +5412,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
 
     def _current_weather(self) -> tuple[float, float]:
         """Current wind speed (m/s) and precipitation (mm/h) for simulation."""
-        if self._weather_forecast:
-            first = self._weather_forecast[0]
-            return (
-                max(0.0, finite_float(first.get("wind_speed"), 0.0)),
-                max(0.0, finite_float(first.get("precipitation"), 0.0)),
-            )
-        return 0.0, 0.0
+        now = dt_util.utcnow()
+        return current_weather(self._weather_forecast, now)
 
     def _buffer_cooling_bounds(self) -> tuple[float, float]:
         """Plausible cooling-rate range for *this* tank, C/h.
@@ -6480,12 +6501,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         that are then persisted.
         """
         ctx = getattr(self, "_ctx", self)
-        reader = InputReader(
-            self.hass,
-            ctx._config,
-            enabled=ctx._config.staleness_watchdog_enabled,
-            scale=ctx._config.staleness_max_age_scale,
-        )
+        reader = entry_reader(self.hass, ctx._config, now=dt_util.utcnow)
         self.currency = figure_currency(self.hass, price_feed(ctx._config), self.currency)
         # Read onto a copy, published whole before the first reader below;
         # ``prior`` is the state the interval started from (the slab seed).
@@ -6849,7 +6865,11 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
                 forecast_data = _plausible_forecast_rows(_forecast_in_model_units(
                     self.hass.states.get(weather_entity),
                     result[weather_entity].get("forecast", [])))
-                if forecast_data:
+                now = dt_util.utcnow()
+                problem = forecast_reply_problem(forecast_data, now, weather_entity)
+                if problem:
+                    self._weather_fetch_failed(problem)
+                else:
                     self._weather_forecast = forecast_data
 
                     # The solar forecast, if present; a non-numeric irradiance is
@@ -6864,14 +6884,6 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
                         "trajectory: temp, wind, rain, solar)",
                         len(forecast_data),
                     )
-                else:
-                    # D8-02's half: an empty result used to keep the
-                    # previous forecast forever with no signal. The
-                    # previous forecast is still the best data -- but it
-                    # is stale data now, and the plan built on it says so.
-                    self._weather_fetch_failed(
-                        f"Empty forecast returned for {weather_entity}"
-                    )
             else:
                 self._weather_fetch_failed(
                     f"No forecast data returned for {weather_entity}"
@@ -7164,6 +7176,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
                     solar.append(irradiance)
                     humidity.append(rh)
 
+        health = getattr(self, "_input_health", None)
+        outdoor = hold_current_hour(
+            outdoor, step_starts, health.live(CONF_OUTDOOR_TEMP_ENTITY) if health else None
+        )
         return outdoor, wind, precipitation, solar, humidity
 
     def _apply_open_meteo(
@@ -8931,9 +8947,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # A frozen sensor holds a raised mold floor forever; with no live
         # reading the floor vanishes instead — the fail-safe direction the
         # inputs module prescribes for every optional sensor.
-        reading = InputReader(self.hass, {}).read(
-            CONF_INDOOR_HUMIDITY_ENTITY, entity_id=entity_id
-        )
+        reading = entry_reader(
+            self.hass, getattr(self, "_ctx", self)._config, now=dt_util.utcnow
+        ).read(CONF_INDOOR_HUMIDITY_ENTITY, entity_id=entity_id)
         value = reading.value if reading.ok else None
         return value if value is not None and 0.0 < value <= 100.0 else None
 
@@ -9556,7 +9572,11 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         entity_id = config.production_entity
         if not entity_id:
             return None
-        return state_power_kw(self.hass.states.get(entity_id), sign="clamp")
+        # Under the age gate (D1-s2-02): a silent or future-stamped meter is
+        # no measurement of step 0, whatever value it last held.
+        return entry_reader(
+            self.hass, getattr(self, "_ctx", self)._config, now=dt_util.utcnow
+        ).read_state_power_kw(CONF_PV_PRODUCTION_ENTITY, entity_id=entity_id, sign="clamp")
 
     def _pv_forecast(
         self, solar_rad: np.ndarray, n_steps: int
diff --git a/custom_components/heatpump_optimizer/inputs.py b/custom_components/heatpump_optimizer/inputs.py
index 04c55392b7..8122f3d91a 100644
--- a/custom_components/heatpump_optimizer/inputs.py
+++ b/custom_components/heatpump_optimizer/inputs.py
@@ -40,13 +40,19 @@ import logging
 import math
 import time
 from dataclasses import dataclass, field
-from datetime import datetime, timedelta
+from datetime import UTC, datetime, timedelta
 from collections.abc import Callable, Collection, Mapping
 from typing import Any, Literal, NamedTuple
 from weakref import WeakKeyDictionary
 
 from .const import (
     ENERGY_UNIT_TO_KWH,
+    CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
+    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
+    CONF_HEAT_PUMP_DEFROST_ENTITY,
+    CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
+    CONF_HEAT_PUMP_FAULT_ENTITY,
+    CONF_HEAT_PUMP_ONLINE_ENTITY,
     FLOW_UNIT_TO_KG_S,
     INPUT_MAX_AGE_MINUTES,
     INPUT_ON_CHANGE_MAX_AGE_MINUTES,
@@ -118,6 +124,9 @@ class InputReading:
     max_age_minutes: float | None = None
     #: ``None`` when the read succeeded, otherwise why it did not.
     problem: str | None = None
+    #: Stale for control, but no Input Problem: a pushed pump flag past its
+    #: limit (:data:`PUSHED_FLAG_KEYS`).
+    quiet: bool = False
 
     @property
     def ok(self) -> bool:
@@ -159,7 +168,12 @@ class InputHealth:
 
     @property
     def stale_keys(self) -> list[str]:
-        return sorted(k for k, r in self.readings.items() if r.stale)
+        return sorted(k for k, r in self.readings.items() if r.stale and not r.quiet)
+
+    def live(self, key: str) -> float | None:
+        """The value ``key`` read this cycle, or ``None`` unless that read is ok."""
+        reading = self.readings.get(key)
+        return reading.value if reading is not None and reading.ok else None
 
     @property
     def missing_keys(self) -> list[str]:
@@ -182,7 +196,7 @@ class InputHealth:
         out: list[InputProblem] = []
         for key in sorted(self.readings):
             reading = self.readings[key]
-            if reading.entity_id is None or reading.ok:
+            if reading.entity_id is None or reading.ok or reading.quiet:
                 continue
             out.append(
                 {
@@ -294,6 +308,18 @@ def _scaled(base_minutes: float, scale: float) -> float:
 _POLLING_SOURCES: WeakKeyDictionary[Any, set[str]] = WeakKeyDictionary()
 
 
+#: Pump flags a source pushes on change, which legitimately hold for days
+#: (defrost off through a mild day, online on). Past their limit such a flag
+#: stays stale, the safe direction for control (a flag latched on yesterday
+#: excludes no COP sample today), but is no Input Problem: publishing it
+#: turned the sensor on for a healthy pump (D14-s2-01).
+PUSHED_FLAG_KEYS: frozenset[str] = frozenset({
+    CONF_HEAT_PUMP_FAULT_ENTITY, CONF_HEAT_PUMP_DEFROST_ENTITY,
+    CONF_HEAT_PUMP_ONLINE_ENTITY, CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
+    CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY, CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
+})
+
+
 def source_polls(owner: Any, entity_id: str, state: Any) -> bool:
     """Whether the source behind ``state`` has been seen re-reporting.
 
@@ -983,6 +1009,23 @@ def parse_bool(raw: Any, *, strict: bool = False) -> bool | None:
     return None if number is None else number != 0.0
 
 
+def entry_reader(
+    hass: Any, config: Any, *, now: Callable[[], datetime] | None = None
+) -> InputReader:
+    """The entity reader under the install's staleness rules: its watchdog switch and age scale.
+
+    The coordinator's place for those two options, as ``pump_arbiter._reader`` is the
+    arbiter's, so neither reads entities with the watchdog's defaults (D1-s2-52).
+    """
+    return InputReader(
+        hass,
+        config,
+        enabled=config.staleness_watchdog_enabled,
+        scale=config.staleness_max_age_scale,
+        now=now,
+    )
+
+
 class InputReader:
     """Reads configured entities, applying the freshness and unit guards."""
 
@@ -1003,12 +1046,12 @@ class InputReader:
         self.health = InputHealth(read_at=self._utcnow())
 
     def _utcnow(self) -> datetime:
+        # The caller's clock (ADR-002 part 2): the coordinator hands in Home
+        # Assistant's through ``entry_reader``, so this module imports nothing
+        # above the pure layer; the fallback is the standard library's.
         if callable(self._now):
             return self._now()
-        from homeassistant.util import dt as dt_util
-
-        utc_now: datetime = dt_util.utcnow()
-        return utc_now
+        return datetime.now(UTC)
 
     def _age_minutes(self, state: Any) -> float | None:
         """Minutes since the sensor last reported, or ``None`` if not knowable.
@@ -1111,6 +1154,9 @@ class InputReader:
             # last known value can still degrade gracefully, but mark it so the
             # default path treats it as absent.
             reading.problem = "stale"
+            reading.quiet = reading.key in PUSHED_FLAG_KEYS and not source_polls(
+                self.hass, reading.entity_id or "", state
+            )
             _LOGGER.debug(
                 "Input %s (%s) is %.0f min old, over its %.0f min limit; "
                 "treating as missing",
@@ -1257,6 +1303,14 @@ class InputReader:
         reading.value = converted
         return reading
 
+    def read_state_power_kw(
+        self, key: str, *, entity_id: str, sign: Literal["signed", "clamp", "positive"]
+    ) -> float | None:
+        """:func:`state_power_kw` of ``entity_id``, or ``None`` where this reader's age gate refuses it."""
+        if not self.read(key, entity_id=entity_id).ok:
+            return None
+        return state_power_kw(self.hass.states.get(entity_id), sign=sign)
+
     def read_flow_kg_s(self, key: str) -> InputReading:
         """Read a water-flow entity and normalise it to kg/s (#2016).
 
diff --git a/custom_components/heatpump_optimizer/plan_step.py b/custom_components/heatpump_optimizer/plan_step.py
index aa224e1f42..5e4a272ee0 100644
--- a/custom_components/heatpump_optimizer/plan_step.py
+++ b/custom_components/heatpump_optimizer/plan_step.py
@@ -89,3 +89,19 @@ def plan_step_index(result: Any, now: datetime) -> int | None:
     """
     stamps = list(getattr(result, "timestamps", None) or [])
     return covering_index(stamps, now, PLAN_STEP, PLAN_STEP)
+
+
+def hold_current_hour(
+    series: list[float], starts: Sequence[datetime], value: float | None
+) -> list[float]:
+    """``series`` with each step of the first step's hour set to ``value``.
+
+    A live outdoor sensor beats the forecast for the hour it is read in, and
+    later hours stay forecast (D17-s2-02). ``None`` leaves the series as is.
+    """
+    if value is None or not starts:
+        return series
+    first = starts[0].timestamp()
+    end = first - first % 3600 + 3600  # absolute seconds: no wall-clock hour
+    return [value if i < len(starts) and starts[i].timestamp() < end else v
+            for i, v in enumerate(series)]
diff --git a/dev/audit/harnesses/r11_inputs_freshness_current_weather.py b/dev/audit/harnesses/r11_inputs_freshness_current_weather.py
new file mode 100644
index 0000000000..a0b64c032c
--- /dev/null
+++ b/dev/audit/harnesses/r11_inputs_freshness_current_weather.py
@@ -0,0 +1,134 @@
+"""PR #3930's port of dev/audit/rounds/round11/D14/s2/current_weather.py (D14-s2-02, D1-s2-03).
+
+The round harness calls ``coordinator._covering_index``; this port calls the
+public ``covering_index`` the coordinator module now carries, and is otherwise
+the round harness line for line. The metric is the round harness's: over a
+weather-fetch outage of H = 1..72 h after the last good fetch, the hours at
+which ``HeatPumpOptimizerCoordinator._current_weather()`` returns a wind other
+than the wind of the row covering now. Also read: the diagnosis record's booked
+``planned.wind_speed`` at H = 30, and the sibling ``forecast_outdoor_now`` over
+the same rows as the null control (its mismatch count is 0 in both trees).
+
+Perturbation: ``--perturb covering`` swaps ``_current_weather`` in memory for
+the same body indexed by ``covering_index``.
+
+Run from a checkout root:
+  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_inputs_freshness_current_weather.py [--perturb covering]
+Recorded on review/3930 (evidence/ports_base_head.txt, commit 013ac5ca4d):
+  at the merge base b34a7a2386: wind_mismatch_hours=72 (of 72),
+    booked_planned_wind_h30=10.0, outdoor_sibling_mismatch_hours=0, h0_match=1;
+  at the PR head: wind_mismatch_hours=0 (of 72), booked_planned_wind_h30=40.0,
+    outdoor_sibling_mismatch_hours=0, h0_match=1.
+"""
+import os
+
+for _threads in (
+    "OMP_NUM_THREADS",
+    "OPENBLAS_NUM_THREADS",
+    "MKL_NUM_THREADS",
+    "NUMEXPR_NUM_THREADS",
+    "VECLIB_MAXIMUM_THREADS",
+):
+    os.environ.setdefault(_threads, "1")
+
+import argparse
+import sys
+import time
+from datetime import timedelta
+
+sys.path.insert(0, "tests")
+import harness  # noqa: E402
+from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
+from heatpump_optimizer import const  # noqa: E402
+from heatpump_optimizer import coordinator as cmod  # noqa: E402
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
+from homeassistant.util import dt as dt_util  # noqa: E402
+
+ROWS = 48
+
+
+def _rows(fetched_at):
+    return [
+        {
+            "datetime": (fetched_at + timedelta(hours=i)).isoformat(),
+            "temperature": -5.0 + i * 0.1,
+            "wind_speed": 10.0 + i,
+            "precipitation": 0.0,
+        }
+        for i in range(ROWS)
+    ]
+
+
+def _covering_wind(rows, now):
+    starts = [cmod._comparable_ts(r["datetime"], now) for r in rows]
+    i = cmod.covering_index(starts, now, timedelta(hours=1))
+    return None if i is None else rows[i]["wind_speed"]
+
+
+def _covering_current_weather(self):
+    # The perturbation: the same body, indexed by the class's helper.
+    if self._weather_forecast:
+        now = dt_util.now()
+        w = _covering_wind(self._weather_forecast, now)
+        return (0.0 if w is None else max(0.0, float(w)), 0.0)
+    return 0.0, 0.0
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--perturb", choices=("none", "covering"), default="none")
+    a = ap.parse_args()
+    if a.perturb == "covering":
+        HeatPumpOptimizerCoordinator._current_weather = _covering_current_weather
+    t0, c0 = time.thread_time(), time.process_time()
+    hass = FakeHass()
+    hass.states.set("sensor.indoor", FakeState("21.0"))
+    hass.states.set("sensor.outdoor", FakeState("-3.0"))
+    coord = HeatPumpOptimizerCoordinator(
+        hass,
+        FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}),
+    )
+    mismatch = sibling_mismatch = 0
+    h0 = None
+    booked_h30 = None
+    for h in range(0, 73):
+        now = dt_util.now()
+        # Half an hour into the hour, so no instant sits on a row boundary.
+        rows = _rows(now - timedelta(hours=h, minutes=30))
+        coord._weather_forecast = rows
+        got = coord._current_weather()[0]
+        want = _covering_wind(rows, now)
+        ok = (got == want) if want is not None else (got == 0.0)
+        out = cmod.forecast_outdoor_now(rows, now)
+        starts = [cmod._comparable_ts(r["datetime"], now) for r in rows]
+        idx = cmod.covering_index(starts, now, timedelta(hours=1))
+        out_want = None if idx is None else rows[idx]["temperature"]
+        if h == 0:
+            h0 = int(ok)
+        else:
+            mismatch += int(not ok)
+            sibling_mismatch += int(out != out_want)
+        if h == 30:
+            try:
+                d = coord._capture_diagnosis_inputs()
+                booked_h30 = None if d is None else d["planned"]["wind_speed"]
+            except Exception as err:  # noqa: BLE001
+                booked_h30 = f"error:{err!r}"
+            print(f"# h=30 covering-row wind {want}, _current_weather {got}")
+    print(f"RESULT h0_match={h0}")
+    print(f"RESULT wind_mismatch_hours={mismatch} hours (of 72)")
+    print(f"RESULT outdoor_sibling_mismatch_hours={sibling_mismatch} hours (of 72)")
+    print(f"RESULT booked_planned_wind_h30={booked_h30} m/s")
+    tf = (time.process_time() - c0) / max(time.thread_time() - t0, 1e-9)
+    print(f"RESULT thread_factor={tf:.3f}")
+    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
+    try:
+        with open("/proc/vmstat") as f:
+            print("RESULT swapins=" + next(l.split()[1] for l in f if l.startswith("pswpin")))
+    except OSError:
+        print("RESULT swapins=unknown")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py b/dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py
new file mode 100644
index 0000000000..772a02b54e
--- /dev/null
+++ b/dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py
@@ -0,0 +1,41 @@
+"""PR #3930's companion to dev/audit/rounds/round11/D17/s2/outdoor_sensor.py (D17-s2-02).
+
+The same arms as the round harness, with the outdoor option set directly on the
+walked entry data, because the rig's expert walk no longer assigns it. Three
+live outdoor readings (-25, -3 and 10 degC) each run one cycle. The metric is
+the spread of the planned outdoor temperature at step 0, the current hour that
+``plan_step.hold_current_hour`` plans at the live reading, and at step 4, a
+forecast hour the reading must not move. The ``unset_`` arms, with no outdoor
+entity configured, are the null control: their spread is 0 at both steps.
+
+This is the reviewer's revision of the fixer's out-of-tree probe (sha1
+594947b9, not kept); both print the same RESULT lines.
+
+Run from a checkout root:
+  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py
+Recorded on review/3930 (evidence/ports_base_head.txt, commit 013ac5ca4d):
+  at the merge base b34a7a2386: step0_outdoor_spread_K=0.000, step4_outdoor_spread_K=0.000;
+  at the PR head: step0_outdoor_spread_K=35.000, step4_outdoor_spread_K=0.000;
+  the unset_ arms read 0.000 in both trees.
+"""
+import os, sys
+for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
+    os.environ.setdefault(_v, "1")
+sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round11/D17/s2"))
+import rig
+from heatpump_optimizer import const
+R = ("-25.0", "-3.0", "10.0")
+def arm(reading, unset=False):
+    d = dict(rig.walk("expert"))
+    if unset: d.pop(const.CONF_OUTDOOR_TEMP_ENTITY, None)
+    else: d[const.CONF_OUTDOOR_TEMP_ENTITY] = "sensor.outdoor"
+    _, _, c = rig.build(d, states={"sensor.outdoor": reading})
+    _, res, _ = rig.cycle(c)
+    return res.outdoor_temps[0], res.outdoor_temps[4]
+for unset in (False, True):
+    rows = [arm(r, unset) for r in R]
+    tag = "unset_" if unset else ""
+    sp = lambda i: max(x[i] for x in rows) - min(x[i] for x in rows)
+    print("rows", tag, rows)
+    print(f"RESULT {tag}step0_outdoor_spread_K={sp(0):.3f}")
+    print(f"RESULT {tag}step4_outdoor_spread_K={sp(1):.3f}")
diff --git a/dev/programme/delivery/3930.md b/dev/programme/delivery/3930.md
new file mode 100644
index 0000000000..bd69b384ae
--- /dev/null
+++ b/dev/programme/delivery/3930.md
@@ -0,0 +1 @@
+- [#3930](https://github.com/tvofi/heatpump_optimizer/pull/3930) — **open**, R11-SEAM-inputs-freshness: age and expiry of live inputs at the input boundary, with the reader arm of D7-s1-05 (ADR-001) and the reader's clock of ADR-002 part 2 (R11-SEAM-inputs-freshness)
diff --git a/docs/architecture.md b/docs/architecture.md
index ee783737c1..38e072487e 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -316,9 +316,8 @@ These modules import `homeassistant` at module level: `__init__`,
 platforms `sensor`, `binary_sensor`, `button`, `climate`, `switch`, `datetime`,
 and the supporting modules `accuracy`, `away`, `boost`, `circulation`, `currency`, `debugger`, `defrost`,
 `dhw_learning`, `diagnostics`, `duty_switch`, `early_cutoff`, `entity`, `fault_log`, `frost_hold`, `heat_curve`, `issues`, `legionella`, `notifier`, `number_restore`, `off_restore`, `pump_arbiter`, `repairs`, `room_record`, `running_signal`, `services`,
-`store`, `supply_hold`. One module outside that set touches it at all: `inputs`
-reaches for `homeassistant.util.dt` inside a function, as the fallback when no
-clock function was injected.
+`store`, `supply_hold`. No module outside that set touches it: `inputs` takes
+its clock from its caller, and falls back to the standard library's UTC now.
 
 Every other module is deliberately free of it, so each can be driven
 directly by `tests/features.py` with no Home Assistant running. That matters
diff --git a/tests/closures.json b/tests/closures.json
index 756b1b4e9b..2d403d8bd9 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -2853,60 +2853,88 @@
    "custom_components/heatpump_optimizer/accuracy.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
+   "custom_components/heatpump_optimizer/battery.py",
    "custom_components/heatpump_optimizer/boost.py",
+   "custom_components/heatpump_optimizer/circulation.py",
    "custom_components/heatpump_optimizer/comfort_band.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/comfort_learning.py",
    "custom_components/heatpump_optimizer/config_flow.py",
    "custom_components/heatpump_optimizer/const.py",
+   "custom_components/heatpump_optimizer/coordinator.py",
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
+   "custom_components/heatpump_optimizer/dhw_learning.py",
    "custom_components/heatpump_optimizer/dhw_planner.py",
    "custom_components/heatpump_optimizer/dhw_schedule.py",
    "custom_components/heatpump_optimizer/dhw_start.py",
+   "custom_components/heatpump_optimizer/diagnosis.py",
+   "custom_components/heatpump_optimizer/disinfection.py",
    "custom_components/heatpump_optimizer/draw_range.py",
    "custom_components/heatpump_optimizer/drift.py",
+   "custom_components/heatpump_optimizer/driving_grade.py",
    "custom_components/heatpump_optimizer/duty_ledger.py",
    "custom_components/heatpump_optimizer/duty_legs.py",
    "custom_components/heatpump_optimizer/duty_switch.py",
+   "custom_components/heatpump_optimizer/early_cutoff.py",
    "custom_components/heatpump_optimizer/entity.py",
    "custom_components/heatpump_optimizer/entry_config.py",
+   "custom_components/heatpump_optimizer/external_heat.py",
+   "custom_components/heatpump_optimizer/fabric_learning.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
+   "custom_components/heatpump_optimizer/flow_meter.py",
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/frost_hold.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
+   "custom_components/heatpump_optimizer/learner_progress.py",
+   "custom_components/heatpump_optimizer/learning_freeze.py",
    "custom_components/heatpump_optimizer/ledger.py",
+   "custom_components/heatpump_optimizer/legionella.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
    "custom_components/heatpump_optimizer/mixing_valve.py",
    "custom_components/heatpump_optimizer/modbus_prefill.py",
    "custom_components/heatpump_optimizer/name_match.py",
+   "custom_components/heatpump_optimizer/narrative.py",
+   "custom_components/heatpump_optimizer/number_restore.py",
    "custom_components/heatpump_optimizer/off_restore.py",
+   "custom_components/heatpump_optimizer/open_meteo.py",
    "custom_components/heatpump_optimizer/optimizer.py",
    "custom_components/heatpump_optimizer/payload.py",
+   "custom_components/heatpump_optimizer/plan_slots.py",
    "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/power_guard.py",
    "custom_components/heatpump_optimizer/prefill_offer.py",
    "custom_components/heatpump_optimizer/presets.py",
    "custom_components/heatpump_optimizer/price_model.py",
    "custom_components/heatpump_optimizer/price_tiles.py",
    "custom_components/heatpump_optimizer/pump_arbiter.py",
    "custom_components/heatpump_optimizer/pump_mode.py",
+   "custom_components/heatpump_optimizer/pump_schedule.py",
+   "custom_components/heatpump_optimizer/pump_signals.py",
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quick_setup.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/room_history.py",
+   "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
    "custom_components/heatpump_optimizer/running_signal.py",
    "custom_components/heatpump_optimizer/runs.py",
+   "custom_components/heatpump_optimizer/setpoint_check.py",
+   "custom_components/heatpump_optimizer/slab_seed.py",
    "custom_components/heatpump_optimizer/slot_drivers.py",
+   "custom_components/heatpump_optimizer/snapshots.py",
+   "custom_components/heatpump_optimizer/solve_gate.py",
    "custom_components/heatpump_optimizer/store.py",
    "custom_components/heatpump_optimizer/strings.json",
    "custom_components/heatpump_optimizer/supply_hold.py",
@@ -2918,11 +2946,14 @@
    "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/translations/sv.json",
    "custom_components/heatpump_optimizer/wear.py",
+   "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/features_plan.py",
    "tests/golden.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
+   "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/mqtt.py",
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
@@ -2931,6 +2962,7 @@
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/aiohttp_client.py",
    "tests/hastub/homeassistant/helpers/config_validation.py",
+   "tests/hastub/homeassistant/helpers/device_registry.py",
    "tests/hastub/homeassistant/helpers/entity.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
    "tests/hastub/homeassistant/helpers/event.py",
@@ -5383,6 +5415,8 @@
    "dev/audit/harnesses/r11_honest_dhw_runs.py",
    "dev/audit/harnesses/r11_honest_starts_runs.py",
    "dev/audit/harnesses/r11_hook_payload_pipe_race.sh",
+   "dev/audit/harnesses/r11_inputs_freshness_current_weather.py",
+   "dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py",
    "dev/audit/harnesses/r11_kernel_step_agree.py",
    "dev/audit/harnesses/r11_main_cancel_mutants.py",
    "dev/audit/harnesses/r11_money_currency_precedence.py",
@@ -6759,7 +6793,7 @@
    "seconds": 29.1
   },
   "tests/entities.py": {
-   "rc": 1,
+   "rc": 0,
    "seconds": 1182.3
   },
   "tests/env_drift.py": {
@@ -6776,7 +6810,7 @@
   },
   "tests/features_surface.py": {
    "rc": 0,
-   "seconds": 2.8
+   "seconds": 1.3
   },
   "tests/finite_boundary.py": {
    "rc": 0,
@@ -6832,7 +6866,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 1736.2
+   "seconds": 798.0
   },
   "tests/structure.py": {
    "rc": 0,
diff --git a/tests/entities.py b/tests/entities.py
index c2efded266..050c9cfb7c 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -1214,9 +1214,8 @@ R.check(
     f"named but not on disk: {sorted(set(_arch_listed) - set(_arch_disk))}",
 )
 
-# The named list ends at its own full stop -- the `inputs` sentence that
-# follows is about a different claim (the one function-level toucher, pinned
-# below), and sweeping it in would make 22 names out of 21 importers.
+# The named list ends at its own full stop -- the sentence that follows is
+# about a different claim (the function-level touchers, pinned below).
 _arch_bound = _re.search(
     r"These modules\s+import `homeassistant` at module level:\s+(.*?)\.",
     _arch, _re.S,
@@ -1235,14 +1234,21 @@ R.check(
     f"the AST walk finds {len(_arch_modlevel)}: {_arch_modlevel}",
 )
 
+# The documented function-level touchers: one named module, or none (since
+# ADR-002 part 2 took `inputs` off Home Assistant's clock).
 _arch_touch = _re.search(
     r"One module outside that set touches it at all:\s+`([a-z_]+)`", _arch
 )
+_arch_documented = (
+    [_arch_touch.group(1)] if _arch_touch
+    else [] if _re.search(r"No module outside that set touches it", _arch)
+    else None
+)
 _arch_touchers = sorted(set(_arch_anywhere) - set(_arch_modlevel))
 R.check(
-    "architecture.md's one function-level toucher is the only one",
-    _arch_touch is not None and _arch_touchers == [_arch_touch.group(1)],
-    f"documented {_arch_touch.group(1) if _arch_touch else '?'}; modules "
+    "architecture.md's function-level touchers are the tree's",
+    _arch_documented == _arch_touchers,
+    f"documented {_arch_documented}; modules "
     f"outside the module-level set that touch homeassistant anywhere: "
     f"{_arch_touchers}",
 )
@@ -1250,15 +1256,16 @@ R.check(
 _arch_free = _re.search(r"Every other module is deliberately free", _arch)
 R.check(
     "architecture.md's HA-free remainder is the tree's: every module but the "
-    "named importers and the one toucher",
+    "named importers and the documented touchers",
     _arch_free is not None
+    and _arch_documented is not None
     and len(_arch_disk) - len(_arch_anywhere)
-    == len(_arch_disk) - len(_arch_modlevel) - 1 > 0,
+    == len(_arch_disk) - len(_arch_modlevel) - len(_arch_documented) > 0,
     f"sentence found={_arch_free is not None}; {len(_arch_disk)} modules less "
     f"{len(_arch_anywhere)} that touch homeassistant anywhere leaves "
     f"{len(_arch_disk) - len(_arch_anywhere)}, against "
-    f"{len(_arch_disk) - len(_arch_modlevel) - 1} outside the named set and "
-    "the toucher",
+    f"{len(_arch_disk) - len(_arch_modlevel) - len(_arch_documented or [])} "
+    f"outside the named set and the documented touchers {_arch_documented}",
 )
 
 _arch_pages = _re.search(
@@ -7732,8 +7739,8 @@ R.check(
 )
 
 # The floor is taken at the forecast the SOLVE used, not at the thermometer:
-# a real solve under a -10 °C forecast with the outdoor thermometer reading
-# +8 °C, a 17 °C room at 65 % RH and a 21 °C target. The expected floor is
+# a real solve under a -10 °C forecast with a stale outdoor thermometer last
+# reading +8 °C, a 17 °C room at 65 % RH and a 21 °C target. The expected floor is
 # the one _mold_floor_series returned to the solve itself, recorded as the
 # solve called it; the floor at the thermometer's +8 °C is lower and would
 # leave the sensor quiet.
@@ -7751,7 +7758,13 @@ try:
     _solve_hass = FakeHass()
     for _eid, _state in {
         "sensor.indoor": FakeState("17.0"),
-        "sensor.outdoor": FakeState("8.0"),
+        # Stale (4 h, past its 180 min limit): a live thermometer now plans
+        # the current hour (D17-s2-02) and would equal the solve's floor, so
+        # the separation this check draws needs the solve on the forecast.
+        "sensor.outdoor": FakeState(
+            "8.0", last_updated=_solve_now - timedelta(hours=4),
+            last_reported=_solve_now - timedelta(hours=4),
+        ),
         "sensor.humidity": FakeState("65.0", last_updated=_solve_now),
     }.items():
         _solve_hass.states.set(_eid, _state)
diff --git a/tests/features.py b/tests/features.py
index ade0e976e4..0e165c77be 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -270,18 +270,18 @@ R.check(
     old_outdoor.read("outdoor_temp_entity").ok,
 )
 
-# Fail closed, not open.
-disabled = reader(
-    {"sensor.indoor": FakeState("21.4", last_updated=minutes_ago(600, NOW))},
-    enabled=False,
+# Fail closed, not open. Both options are the install's, read through entry_reader (D1-s2-52).
+disabled = inputs_mod.entry_reader(FakeHass(
+    {"sensor.indoor": FakeState("21.4", last_updated=minutes_ago(600, NOW))}),
+    EntryConfig.from_mapping({**CONFIG, "staleness_watchdog_enabled": False}), now=lambda: NOW,
 )
 R.check(
     "the watchdog can be switched off entirely",
     disabled.read("indoor_temp_entity").ok,
 )
-scaled = reader(
-    {"sensor.indoor": FakeState("21.4", last_updated=minutes_ago(120, NOW))},
-    scale=4.0,
+scaled = inputs_mod.entry_reader(FakeHass(
+    {"sensor.indoor": FakeState("21.4", last_updated=minutes_ago(600, NOW))}),
+    EntryConfig.from_mapping({**CONFIG, "staleness_max_age_scale": 4.0}), now=lambda: NOW,
 )
 R.check("the age limit can be relaxed", scaled.read("indoor_temp_entity").ok)
 
@@ -924,10 +924,10 @@ _np_wire = Coord(
 
 async def _np_forecast_payload(call):
     return {"weather.home": {"forecast": [
-        {"datetime": "2026-01-15T12:00:00+01:00", "temperature": 1e308,
+        {"datetime": datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0).isoformat(), "temperature": 1e308,
          "wind_speed": 3.0, "precipitation": 0.0, "humidity": 80.0},
         "x",
-        {"datetime": "2026-01-15T13:00:00+01:00", "temperature": -5.0,
+        {"datetime": (datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)).isoformat(), "temperature": -5.0,
          "wind_speed": 3.0, "precipitation": 0.0, "humidity": 80.0},
     ]}}
 
@@ -24980,7 +24980,7 @@ _r10st_same = {
     # Outdoor air moves within its 3 h bound.
     "outdoor_temp_entity": "moves within the bound",
     # Stale is the safe direction: a pump signal demotes to silence, a wood-side
-    # probe or flue reads as no free heat, solar falls back to Open-Meteo.
+    # probe or flue reads as no free heat, solar falls back to Open-Meteo; a stale pushed pump flag is no Input Problem (D14-s2-01).
     "heat_pump_fault_entity": "fails safe",
     "heat_pump_defrost_entity": "fails safe",
     "heat_pump_online_entity": "fails safe",
@@ -24992,8 +24992,8 @@ _r10st_same = {
     "wood_tank_bottom_entity": "fails safe",
     "external_heat_entity": "fails safe",
     "solar_radiation_entity": "fails safe",
-    # No read applies its limit (class P6, not this one).
-    "pv_production_entity": "no reader",
+    # A silent meter leaves step 0 on the PV forecast (D1-s2-02): fails safe.
+    "pv_production_entity": "fails safe",
 }
 _r10st_poll = _r9f41_const.INPUT_MAX_AGE_MINUTES
 _r10st_change = getattr(_r9f41_const, "INPUT_ON_CHANGE_MAX_AGE_MINUTES", {})
@@ -42570,7 +42570,7 @@ _wx_ok = Coord(_FakeHass(), _FakeEntry(data=_wx_cfg))
 
 async def _wx_good_call(domain, service, data=None, **kwargs):
     return {_WX_ENTITY: {"forecast": [
-        {"datetime": "2026-03-28T%02d:00:00Z" % h, "temperature": 1.5,
+        {"datetime": (datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) + timedelta(hours=h)).isoformat(), "temperature": 1.5,
          "wind_speed": 2.0, "precipitation": 0.0, "solar_irradiance": 10.0}
         for h in range(24)
     ]}}
@@ -42663,7 +42663,7 @@ def _wx_hostile_call(irradiance_key):
         rows = []
         for h in range(24):
             row = {
-                "datetime": "2026-03-28T%02d:00:00Z" % h,
+                "datetime": (datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) + timedelta(hours=h)).isoformat(),
                 "temperature": 4.0 - 0.2 * h,
                 "wind_speed": 3.0,
                 "precipitation": 0.0,
@@ -85140,7 +85140,7 @@ class _FdWeather:
 
 _fd_wx = _fd_coord()
 _fd_wx.hass.services = _fd_wx_svc = _FdWeather()
-_fd_wx_svc.rows = [{"datetime": (_FD_T0 + timedelta(hours=h)).isoformat(), "temperature": 3.0}
+_fd_wx_svc.rows = [{"datetime": (datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0) + timedelta(hours=h)).isoformat(), "temperature": 3.0}
                    for h in range(48)]
 _fd_asyncio.run(_fd_wx._fetch_weather_forecast())
 _fd_wx_good = (len(_fd_wx._weather_forecast), _fd_wx._weather_stale_since)
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 5044fdd3ce..2ac1f728e7 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -675,6 +675,260 @@ R.check(
     str(_ml_t2f),
 )
 
+# --- R11-SEAM-inputs-freshness: age and expiry of live inputs ---
+R.section("R11-SEAM-inputs-freshness: the entry's reader, its clock, and live-input expiry")
+# The fixtures this span's checks read from tests/features.py, rebuilt here (a seam script shares no process with the frozen file).
+from datetime import datetime, timedelta, timezone
+from harness import FakeHass, FakeState, Results, UTC, SHIPPED_CATALOGUES, TRANSLATED_LANGS, minutes_ago, with_config
+from heatpump_optimizer import presets, price_tiles, pv
+from heatpump_optimizer.inputs import (
+    InputReader,
+    InputReading,
+    normalize_power_kw,
+    parse_bool,
+    stale_summary,
+)
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
+import ast as _ifr_ast  # noqa: E402
+import asyncio as _ifr_asyncio  # noqa: E402
+from heatpump_optimizer import coordinator as _ifr_cm  # noqa: E402
+from heatpump_optimizer import inputs as _ifr_in  # noqa: E402
+
+from harness import FakeEntry as _ifr_entry  # noqa: E402
+
+_ifr_now = datetime.now(timezone.utc)
+_IFR_PV_ENTITY = "sensor.pv_now"
+_ifr_pv_cfg = pv.PVConfig(production_entity=_IFR_PV_ENTITY)
+
+
+def _ifr_coord(**config):
+    """A live coordinator over the fake bus, with config overrides applied."""
+    return Coord(FakeHass(), _ifr_entry(
+        data=dict({"tibber_token": "x", "weather_entity": "weather.home"}, **config)))
+
+# ADR-002 part 2: inputs.py imports nothing from Home Assistant, and a reader
+# built with no clock reads the standard library's UTC now.
+_ifr_tree = _ifr_ast.parse(open(_ifr_in.__file__, encoding="utf-8").read())
+_ifr_ha = sorted(
+    {a.name for n in _ifr_ast.walk(_ifr_tree) if isinstance(n, _ifr_ast.Import) for a in n.names}
+    | {n.module or "" for n in _ifr_ast.walk(_ifr_tree) if isinstance(n, _ifr_ast.ImportFrom)}
+)
+_ifr_ha = [m for m in _ifr_ha if m.split(".")[0] == "homeassistant"]
+_ifr_clock = _ifr_in.InputReader(FakeHass(), {})._utcnow()
+R.check(
+    "inputs.py imports nothing from Home Assistant; a reader with no clock "
+    "reads the standard library's UTC now (ADR-002 part 2)",
+    not _ifr_ha and abs((_ifr_clock - datetime.now(timezone.utc)).total_seconds()) < 60,
+    f"imports {_ifr_ha}, clock {_ifr_clock}",
+)
+
+
+# D1-s2-52: the humidity read takes the entry's staleness settings, as the
+# other readers do. Aged 10 h: withheld under the default watchdog, delivered
+# with the watchdog off.
+def _ifr_humidity(**cfg):
+    c = _ifr_coord(indoor_humidity_entity="sensor.rh", **cfg)
+    stamp = _ifr_now - timedelta(hours=10)
+    c.hass.states.set("sensor.rh", FakeState("55.0", last_updated=stamp, last_reported=stamp))
+    return c._indoor_humidity_value()
+
+
+_ifr_rh = (_ifr_humidity(), _ifr_humidity(staleness_watchdog_enabled=False))
+R.check(
+    "the humidity read obeys the entry's watchdog switch (D1-s2-52)",
+    _ifr_rh == (None, 55.0),
+    f"default, watchdog off: {_ifr_rh}",
+)
+
+
+# D1-s2-02: the PV meter is read under its age limit; a future stamp is no age.
+def _ifr_pv(age_min):
+    c = _ifr_coord()
+    stamp = _ifr_now - timedelta(minutes=age_min)
+    c.hass.states.set(_IFR_PV_ENTITY, FakeState(
+        "5000", attributes={"unit_of_measurement": "W"},
+        last_updated=stamp, last_reported=stamp))
+    return c._pv_measured_production(_ifr_pv_cfg)
+
+
+_ifr_pv_cells = {age: _ifr_pv(age) for age in (5, 20, 31, 180, 1440, -90)}
+R.check(
+    "a PV meter silent past its limit, or stamped ahead of now, is no "
+    "measurement; a live one still is (D1-s2-02)",
+    _ifr_pv_cells[5] == 5.0 and _ifr_pv_cells[20] == 5.0
+    and all(_ifr_pv_cells[a] is None for a in (31, 180, 1440, -90)),
+    f"{_ifr_pv_cells}",
+)
+
+
+# Hourly rows starting ``start_h`` hours from now; the wind is the row index.
+def _ifr_rows(start_h, n=48):
+    base = _ifr_now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=start_h)
+    return [{"datetime": (base + timedelta(hours=i)).isoformat(),
+             "temperature": 0.7, "wind_speed": float(i), "precipitation": 0.0}
+            for i in range(n)]
+
+
+# D14-s2-02: the row booked as now is the covering one, and none past the end.
+_ifr_wx = _ifr_coord()
+_ifr_wx._weather_forecast = _ifr_rows(-30)
+_ifr_wind_held = _ifr_wx._current_weather()
+_ifr_wx._weather_forecast = _ifr_rows(-60)
+_ifr_wind_past = _ifr_wx._current_weather()
+R.check(
+    "a held forecast books the row covering now, and no wind past its last "
+    "row (D14-s2-02)",
+    _ifr_wind_held == (30.0, 0.0) and _ifr_wind_past == (0.0, 0.0),
+    f"30 h held {_ifr_wind_held}, past the end {_ifr_wind_past}",
+)
+
+
+# D1-s2-03: a reply whose rows all lie in the past is a failed fetch, not a
+# recovery; one reaching now still recovers (the null control).
+def _ifr_fetch(start_h):
+    c = _ifr_coord(weather_entity="weather.home")
+    c.hass.states.set("weather.home", FakeState("cloudy"))
+    rows = _ifr_rows(start_h)
+
+    async def _call(domain, service, data=None, **kwargs):
+        return {"weather.home": {"forecast": [dict(r) for r in rows]}}
+
+    c.hass.services.async_call = _call
+    _ifr_asyncio.run(c._fetch_weather_forecast())
+    return c._weather_stale_since is not None
+
+
+_ifr_stuck = {h: _ifr_fetch(h) for h in (-49, -72, -47, 0)}
+R.check(
+    "a forecast that stopped advancing marks the data stale; one reaching now "
+    "does not (D1-s2-03)",
+    _ifr_stuck == {-49: True, -72: True, -47: False, 0: False},
+    f"start hour -> stale: {_ifr_stuck}",
+)
+
+# The reason the fetch latches names the arm: an empty reply and an all-past
+# one are both failures, but distinct ones; a reply reaching now is none.
+_ifr_reasons = [
+    _ifr_cm.forecast_reply_problem(rows, _ifr_now, "weather.home")
+    for rows in ([], _ifr_rows(-49), _ifr_rows(0))
+]
+R.check(
+    "a fetched forecast's failure reason tells an empty reply from one that "
+    "ended before now, and a reply reaching now has none (D1-s2-03, D8-02)",
+    _ifr_reasons == ["Empty forecast returned for weather.home",
+                     "Forecast for weather.home ends before now", None],
+    f"empty / all past / reaching now: {_ifr_reasons}",
+)
+
+# D14-s2-01: a pushed pump flag quiet for 255 min stays stale for control (a
+# flag latched on yesterday is no evidence today) but is no Input Problem;
+# the same flag polled and silent is one (the null control).
+_ifr_quiet_health = []
+_ifr_polled_health = []
+for _ifr_key in sorted(_ifr_in.PUSHED_FLAG_KEYS):
+    for _ifr_rep, _ifr_out in ((None, _ifr_quiet_health), (254, _ifr_polled_health)):
+        _ifr_r = InputReader(
+            FakeHass({"sensor.x": FakeState(
+                "off", last_updated=minutes_ago(255, _ifr_now),
+                last_reported=None if _ifr_rep is None else minutes_ago(_ifr_rep, _ifr_now))}),
+            {_ifr_key: "sensor.x"}, now=lambda: _ifr_now,
+        )
+        _ifr_reading = _ifr_r.read_bool(_ifr_key)
+        _ifr_out.append((_ifr_reading.stale, _ifr_r.health.stale_keys, len(_ifr_r.health.details())))
+R.check(
+    "the six pushed pump flags quiet 255 min stay stale for control but "
+    "publish no stale input or problem; polled and silent they still do (D14-s2-01)",
+    len(_ifr_quiet_health) == 6
+    and all(st and not keys and not n for st, keys, n in _ifr_quiet_health)
+    and all(st and keys and n for st, keys, n in _ifr_polled_health),
+    f"quiet {_ifr_quiet_health}, polled {_ifr_polled_health}",
+)
+
+
+# D17-s2-02: a live outdoor sensor plans the current hour; later hours stay
+# forecast, and with no live reading the forecast is the whole series.
+def _ifr_outdoor(reading):
+    c = _ifr_coord()
+    c._weather_forecast = [dict(r, temperature=-5.0) for r in _ifr_rows(-1)]
+    if reading is not None:
+        rd = InputReader(FakeHass({"sensor.o": FakeState(
+            reading, last_updated=_ifr_now, last_reported=_ifr_now)}),
+            {"outdoor_temp_entity": "sensor.o"}, now=lambda: _ifr_now)
+        rd.read("outdoor_temp_entity")
+        c._input_health = rd.health
+    hour = _ifr_now.astimezone().replace(minute=0, second=0, microsecond=0)
+    out = c._weather_series(96, hour.replace(hour=0), hour.hour * 4)[0]
+    return out[0], out[3], out[4]
+
+
+_ifr_out_live = _ifr_outdoor("-25.0")
+_ifr_out_none = _ifr_outdoor(None)
+R.check(
+    "a live outdoor sensor plans the current hour, the next hour stays "
+    "forecast (D17-s2-02)",
+    _ifr_out_live == (-25.0, -25.0, -5.0) and _ifr_out_none == (-5.0, -5.0, -5.0),
+    f"live {_ifr_out_live}, none {_ifr_out_none}",
+)
+
+# The covering row's edges: no rows, untimestamped rows (positional), before
+# the first row (row 0), the covering row at zero wind, and the outdoor
+# lookup's own end rule.
+_ifr_fresh = _ifr_rows(1)
+_ifr_wx._weather_forecast = _ifr_rows(0)
+_ifr_edges = (
+    _ifr_cm.covering_forecast_row([], _ifr_now),
+    _ifr_cm.covering_forecast_row([{"temperature": 1.0}, {"temperature": 2.0}], _ifr_now),
+    _ifr_cm.covering_forecast_row(_ifr_fresh, _ifr_now) is _ifr_fresh[0],
+    _ifr_wx._current_weather(),
+    _ifr_cm.forecast_outdoor_now(_ifr_rows(-60), _ifr_now),
+    _ifr_cm.forecast_outdoor_now(_ifr_rows(0), _ifr_now),
+)
+R.check(
+    "the covering row: none for no rows, row 0 untimestamped or before the "
+    "first row, zero wind kept, and no outdoor value past the end",
+    _ifr_edges == (None, {"temperature": 1.0}, True, (0.0, 0.0), None, 0.7),
+    f"{_ifr_edges}",
+)
+
+# An unavailable input stays an Input Problem: the quiet mark is the stale
+# branch's alone.
+_ifr_gone = InputReader(
+    FakeHass({"sensor.x": FakeState("unavailable", last_updated=_ifr_now)}),
+    {"heat_pump_defrost_entity": "sensor.x"}, now=lambda: _ifr_now,
+)
+_ifr_gone.read_bool("heat_pump_defrost_entity")
+R.check(
+    "an unavailable pushed flag is still listed as an input problem",
+    [d["input"] for d in _ifr_gone.health.details()] == ["heat_pump_defrost_entity"],
+    f"{_ifr_gone.health.details()}",
+)
+
+# The cycle's two entry readers: the state read and the external-heat read
+# both run, and the cycle's health hands on the live outdoor value.
+_ifr_cyc = _ifr_coord(outdoor_temp_entity="sensor.o")
+_ifr_cyc.hass.states.set("sensor.o", FakeState(
+    "-3.0", last_updated=_ifr_now, last_reported=_ifr_now))
+_ifr_asyncio.run(_ifr_cyc._update_current_state())
+_ifr_cyc._update_external_heat_detection()
+R.check(
+    "a cycle reads through the entry's reader and its health hands on the "
+    "live outdoor value",
+    _ifr_cyc._current_state.outdoor_temperature == -3.0
+    and _ifr_cyc._input_health.live("outdoor_temp_entity") == -3.0
+    and _ifr_cyc._input_health.live("indoor_temp_entity") is None,
+    f"state {_ifr_cyc._current_state.outdoor_temperature}, live "
+    f"{_ifr_cyc._input_health.live('outdoor_temp_entity')}",
+)
+
+# D1-s3-02: a JSON bool is never an ECL110 displacement; a number still is.
+_ifr_ecl = [_ifr_cm._parse_ecl110_state(p, None)[0]
+            for p in ("true", "false", '{"displace": true}', "7", '{"displace": "3"}')]
+R.check(
+    "the ECL110 parser refuses a JSON bool and keeps a number (D1-s3-02)",
+    _ifr_ecl == [None, None, None, 7.0, 3.0],
+    f"{_ifr_ecl}",
+)
+
 
 # ---------------------------------------------------------------------------
 # R11-OUTSIDE-HONEST-DHW-RUNS (pull request 3529, Bankaifan): hot-water
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 2301856426..6a118c0451 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -1724,7 +1724,29 @@ def _money_pins() -> dict[str, bool]:
         "12cd6ddd quarter seed": _money_safe(_pin_12cd6ddd),
         "a38612ad zero shape renormalised": _money_safe(_pin_a38612ad),
         "b539d450 empty attrs reason": _money_safe(_pin_b539d450),
-    
+
+    }
+
+
+def _hold_hour_pins() -> dict[str, bool]:
+    """plan_step.hold_current_hour's guard and both bounds (D17-s2-02)."""
+    from heatpump_optimizer.plan_step import hold_current_hour as hold
+
+    top = datetime(2026, 1, 5, 10, 0, tzinfo=UTC)
+    starts = [top + timedelta(minutes=15 * i) for i in range(5)]
+
+    def held(series, value, at=starts):
+        return hold(list(series), at, value)
+
+    return {
+        "no live value leaves the series": _money_safe(
+            lambda: held([1.0] * 5, None) == [1.0] * 5),
+        "no step starts leaves the series": _money_safe(
+            lambda: held([1.0] * 3, 9.0, []) == [1.0] * 3),
+        "the next hour's first step stays forecast": _money_safe(
+            lambda: held([1.0] * 5, 9.0) == [9.0] * 4 + [1.0]),
+        "steps past the last start stay forecast": _money_safe(
+            lambda: held([1.0] * 4, 9.0, starts[:2]) == [9.0, 9.0, 1.0, 1.0]),
     }
 
 
@@ -1794,6 +1816,8 @@ def main() -> int:
         R.check(name, ok)
     for name, ok in _money_pins().items():
         R.check(f"R11-D3-PINS-money {name}", ok)
+    for name, ok in _hold_hour_pins().items():
+        R.check(f"R11-SEAM-inputs-freshness hold_current_hour: {name}", ok)
     return R.close("GUARD PIN CHECKS")
 
 
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.GUARD_OFF.42f7c174.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.GUARD_OFF.42f7c174.json
deleted file mode 100644
index 8d4a29d3eb..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.GUARD_OFF.42f7c174.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_weather GUARD_OFF 42f7c174",
-  "killed_by": "tests/features.py",
-  "old": "        if self._weather_forecast:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_measured_production.RETURN_DEL.2a0d5eaa.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.804203bb.json
similarity index 56%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_measured_production.RETURN_DEL.2a0d5eaa.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.804203bb.json
index efbc5b1747..5c70ca7f3d 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._pv_measured_production.RETURN_DEL.2a0d5eaa.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.804203bb.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._pv_measured_production RETURN_DEL 2a0d5eaa",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_weather RETURN_DEL 804203bb",
   "killed_by": "tests/features.py",
-  "old": "        return state_power_kw(self.hass.states.get(entity_id), sign=\"clamp\")",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "old": "        return current_weather(self._weather_forecast, now)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=22."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.91fb9859.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.91fb9859.json
deleted file mode 100644
index 92fed45313..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.RETURN_DEL.91fb9859.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_weather RETURN_DEL 91fb9859",
-  "killed_by": "tests/features.py",
-  "old": "        return 0.0, 0.0",
-  "reason": "Recorded by `mutation_table.py --drain` against c77f89dc619c4f13704406e790d2199529105254: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.075aa405.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.075aa405.json
new file mode 100644
index 0000000000..5f522c2000
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.075aa405.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fetch_weather_forecast GUARD_OFF 075aa405",
+  "killed_by": "tests/features.py",
+  "old": "                if problem:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.9d17f34a.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.9d17f34a.json
deleted file mode 100644
index 54b37e8008..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fetch_weather_forecast.GUARD_OFF.9d17f34a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fetch_weather_forecast GUARD_OFF 9d17f34a",
-  "killed_by": "tests/features.py",
-  "old": "                if forecast_data:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.f6fd1fa6.json b/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.f6fd1fa6.json
new file mode 100644
index 0000000000..af1399607b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.f6fd1fa6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_parse_ecl110_state GUARD_OFF f6fd1fa6",
+  "killed_by": "tests/features.py",
+  "old": "    elif type(data) in (int, float):  # a JSON bool is a flag (D1-s3-02)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:  # a JSON bool is a flag (D1-s3-02)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.fc15dd51.json b/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.fc15dd51.json
deleted file mode 100644
index 4adc3e5c9a..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/_parse_ecl110_state.GUARD_OFF.fc15dd51.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_parse_ecl110_state GUARD_OFF fc15dd51",
-  "killed_by": "tests/features.py",
-  "old": "    elif isinstance(data, (int, float)):",
-  "reason": "Recorded by `mutation_table.py --drain` against 59b76606e0190139eecc8496607687a87cb05054: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.1841eddd.json b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.1841eddd.json
new file mode 100644
index 0000000000..8af41375c4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.1841eddd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:covering_forecast_row GUARD_OFF 1841eddd",
+  "killed_by": "tests/features.py",
+  "old": "    if not timed:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.92c09f40.json b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.92c09f40.json
new file mode 100644
index 0000000000..aa385e7779
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.GUARD_OFF.92c09f40.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:covering_forecast_row GUARD_OFF 92c09f40",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "    if not forecast:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.RETURN_DEL.e88c1670.json b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.RETURN_DEL.e88c1670.json
new file mode 100644
index 0000000000..9502596882
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/covering_forecast_row.RETURN_DEL.e88c1670.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:covering_forecast_row RETURN_DEL e88c1670",
+  "killed_by": "tests/features.py",
+  "old": "    return None if index is None else timed[index][1]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=23."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.63e31a1d.json b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.13a35318.json
similarity index 61%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.63e31a1d.json
rename to tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.13a35318.json
index 4636436812..f9a080a3d9 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.63e31a1d.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.13a35318.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_weather CLAMP_DROP 63e31a1d",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:current_weather CLAMP_DROP 13a35318",
   "killed_by": "tests/features.py",
-  "old": "                max(0.0, finite_float(first.get(\"precipitation\"), 0.0)),",
+  "old": "        max(0.0, finite_float(row.get(\"wind_speed\"), 0.0)),",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(0.0),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.621f5ac8.json b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.64403362.json
similarity index 58%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.621f5ac8.json
rename to tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.64403362.json
index abd3c456be..43cc32b59c 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._current_weather.CLAMP_DROP.621f5ac8.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.CLAMP_DROP.64403362.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_weather CLAMP_DROP 621f5ac8",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:current_weather CLAMP_DROP 64403362",
   "killed_by": "tests/features.py",
-  "old": "                max(0.0, finite_float(first.get(\"wind_speed\"), 0.0)),",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(0.0),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "old": "        max(0.0, finite_float(row.get(\"precipitation\"), 0.0)),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(0.0),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/current_weather.GUARD_OFF.0911be3f.json b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.GUARD_OFF.0911be3f.json
new file mode 100644
index 0000000000..a4220d2f76
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/current_weather.GUARD_OFF.0911be3f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:current_weather GUARD_OFF 0911be3f",
+  "killed_by": "tests/features.py",
+  "old": "    if row is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=33."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.366b691e.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.366b691e.json
new file mode 100644
index 0000000000..7974e6ce59
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.366b691e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_outdoor_now GUARD_OFF 366b691e",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "    if entry is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.582cce74.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.582cce74.json
deleted file mode 100644
index 52dfd933cc..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.582cce74.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_outdoor_now GUARD_OFF 582cce74",
-  "killed_by": "tests/features.py",
-  "old": "    if timed:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.92c09f40.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.92c09f40.json
deleted file mode 100644
index 1c7339ee83..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.92c09f40.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_outdoor_now GUARD_OFF 92c09f40",
-  "killed_by": "tests/solar_alignment.py",
-  "old": "    if not forecast:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.d71aac2a.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.d71aac2a.json
deleted file mode 100644
index 3ebcd94c56..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/forecast_outdoor_now.GUARD_OFF.d71aac2a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_outdoor_now GUARD_OFF d71aac2a",
-  "killed_by": "tests/features.py",
-  "old": "        if index is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 0570b86e9351dfeda88d630093cfe4d442a6d664: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.8296c732.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.8296c732.json
new file mode 100644
index 0000000000..487e8e4141
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.8296c732.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_reply_problem GUARD_OFF 8296c732",
+  "killed_by": "tests/features.py",
+  "old": "    if not rows:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.c98010d8.json b/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.c98010d8.json
new file mode 100644
index 0000000000..a7c82b7100
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/forecast_reply_problem.GUARD_OFF.c98010d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_reply_problem GUARD_OFF c98010d8",
+  "killed_by": "tests/features.py",
+  "old": "    if covering_forecast_row(rows, now) is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.6d995d87.json b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.6d995d87.json
deleted file mode 100644
index 47e1c41991..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.6d995d87.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputHealth.details GUARD_OFF 6d995d87",
-  "killed_by": "tests/features.py",
-  "old": "            if reading.entity_id is None or reading.ok:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.94cb30e3.json b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.94cb30e3.json
new file mode 100644
index 0000000000..bd843e8b44
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.details.GUARD_OFF.94cb30e3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputHealth.details GUARD_OFF 94cb30e3",
+  "killed_by": "tests/features.py",
+  "old": "            if reading.entity_id is None or reading.ok or reading.quiet:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.BOOLOP.491e5ee5.json b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.BOOLOP.491e5ee5.json
new file mode 100644
index 0000000000..e431b15821
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.BOOLOP.491e5ee5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputHealth.live BOOLOP 491e5ee5",
+  "killed_by": "tests/entities.py",
+  "old": "        return reading.value if reading is not None and reading.ok else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return reading.value if reading is not None or reading.ok else None`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.RETURN_DEL.491e5ee5.json b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.RETURN_DEL.491e5ee5.json
new file mode 100644
index 0000000000..b6adac6d1b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.live.RETURN_DEL.491e5ee5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputHealth.live RETURN_DEL 491e5ee5",
+  "killed_by": "tests/features.py",
+  "old": "        return reading.value if reading is not None and reading.ok else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputHealth.stale_keys.BOOLOP.84e37334.json b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.stale_keys.BOOLOP.84e37334.json
new file mode 100644
index 0000000000..964129680a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputHealth.stale_keys.BOOLOP.84e37334.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputHealth.stale_keys BOOLOP 84e37334",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        return sorted(k for k, r in self.readings.items() if r.stale and not r.quiet)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return sorted(k for k, r in self.readings.items() if r.stale or not r.quiet)`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.a33cc81f.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.a33cc81f.json
new file mode 100644
index 0000000000..d4adba7c31
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.a33cc81f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader._utcnow RETURN_DEL a33cc81f",
+  "killed_by": "tests/features.py",
+  "old": "        return datetime.now(UTC)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.ba6f0b23.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.ba6f0b23.json
deleted file mode 100644
index 332df5013c..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/InputReader._utcnow.RETURN_DEL.ba6f0b23.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader._utcnow RETURN_DEL ba6f0b23",
-  "killed_by": "tests/features.py",
-  "old": "        return utc_now",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.GUARD_OFF.a9753b91.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.GUARD_OFF.a9753b91.json
new file mode 100644
index 0000000000..98d749b169
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.GUARD_OFF.a9753b91.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read_state_power_kw GUARD_OFF a9753b91",
+  "killed_by": "tests/features.py",
+  "old": "        if not self.read(key, entity_id=entity_id).ok:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.RETURN_DEL.3dc489d8.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.RETURN_DEL.3dc489d8.json
new file mode 100644
index 0000000000..242ff2faa1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_state_power_kw.RETURN_DEL.3dc489d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read_state_power_kw RETURN_DEL 3dc489d8",
+  "killed_by": "tests/features.py",
+  "old": "        return state_power_kw(self.hass.states.get(entity_id), sign=sign)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.BOOLOP.7c2c87fd.json b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.BOOLOP.7c2c87fd.json
new file mode 100644
index 0000000000..7d5f077604
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.BOOLOP.7c2c87fd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/plan_step.py:hold_current_hour BOOLOP 7c2c87fd",
+  "killed_by": "tests/features.py",
+  "old": "    return [value if i < len(starts) and starts[i].timestamp() < end else v",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return [value if i < len(starts) or starts[i].timestamp() < end else v`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.CMP_BOUND.7c2c87fd.json b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.CMP_BOUND.7c2c87fd.json
new file mode 100644
index 0000000000..f3aa09f1af
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.CMP_BOUND.7c2c87fd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/plan_step.py:hold_current_hour CMP_BOUND 7c2c87fd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return [value if i < len(starts) and starts[i].timestamp() < end else v",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return [value if i <= len(starts) and starts[i].timestamp() < end else v`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.GUARD_OFF.cac248f8.json b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.GUARD_OFF.cac248f8.json
new file mode 100644
index 0000000000..4ab746ce2b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.GUARD_OFF.cac248f8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/plan_step.py:hold_current_hour GUARD_OFF cac248f8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if value is None or not starts:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/forecast_outdoor_now.CMP_BOUND.08c8c646.json b/tests/mutation_ledger/survivor_triage/coordinator.py/covering_forecast_row.CMP_BOUND.ad56f0aa.json
similarity index 76%
rename from tests/mutation_ledger/survivor_triage/coordinator.py/forecast_outdoor_now.CMP_BOUND.08c8c646.json
rename to tests/mutation_ledger/survivor_triage/coordinator.py/covering_forecast_row.CMP_BOUND.ad56f0aa.json
index 60d25ec8b4..e05d7e4d97 100644
--- a/tests/mutation_ledger/survivor_triage/coordinator.py/forecast_outdoor_now.CMP_BOUND.08c8c646.json
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/covering_forecast_row.CMP_BOUND.ad56f0aa.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_outdoor_now CMP_BOUND 08c8c646",
-  "old": "        index = 0 if now < starts[0] else covering_index(starts, now, timedelta(hours=1))",
-  "reason": "Equivalent (CMP_BOUND, `now < starts[0]` -> `now <= starts[0]`): the two differ only at `now == starts[0]` exactly, and there the other arm is taken by both -- `covering_index(starts, starts[0], span)` (plan_step.covering_index since round 11; the coordinator's `_covering_index` before it, the same body) returns 0 (measured: `covering_index([T0, T0+1h, ...], T0, 1h)` is 0, because `bisect_right` lands one past the first start and index 0 passes both of the helper's tests). So at that single instant the mutant's branch and the original's helper return the same index, and every other `now` takes the same branch in both. measured at fba6de8de: a 9-point grid over one forecast -- 2 h before the first entry, 1 min before it, exactly on it, 1 microsecond after it, +30 min, +1 h, the last entry's last minute, the end, and 50 h past -- drives the original and the mutant form to 0 disagreements; the mutant applied to a `git archive` of HEAD and driven under `tests/features.py`'s R10-FEEDS block gives rc=0 (`#2229: the forecast's outdoor 'now' and the open-loop plan seed end with their series` and `fc_before` pass unchanged). The line's other bounds are disposed elsewhere: the head-of-list rule itself is pinned by the `fc_before` arm, and the past-the-end `None` by `fc_past`.",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:covering_forecast_row CMP_BOUND ad56f0aa",
+  "old": "    index = 0 if now < starts[0] else covering_index(starts, now, timedelta(hours=1))",
+  "reason": "Equivalent (CMP_BOUND, `now < starts[0]` -> `now <= starts[0]`): the two differ only at `now == starts[0]` exactly, and there the other arm is taken by both -- `covering_index(starts, starts[0], span)` (plan_step.covering_index since round 11; the coordinator's `_covering_index` before it, the same body) returns 0 (measured: `covering_index([T0, T0+1h, ...], T0, 1h)` is 0, because `bisect_right` lands one past the first start and index 0 passes both of the helper's tests). So at that single instant the mutant's branch and the original's helper return the same index, and every other `now` takes the same branch in both. measured at fba6de8de: a 9-point grid over one forecast -- 2 h before the first entry, 1 min before it, exactly on it, 1 microsecond after it, +30 min, +1 h, the last entry's last minute, the end, and 50 h past -- drives the original and the mutant form to 0 disagreements; the mutant applied to a `git archive` of HEAD and driven under `tests/features.py`'s R10-FEEDS block gives rc=0 (`#2229: the forecast's outdoor 'now' and the open-loop plan seed end with their series` and `fc_before` pass unchanged). The line's other bounds are disposed elsewhere: the head-of-list rule itself is pinned by the `fc_before` arm, and the past-the-end `None` by `fc_past`. Re-keyed in R11-SEAM-inputs-freshness: the line moved unchanged from forecast_outdoor_now's `if timed:` block into covering_forecast_row's body (indentation only), and forecast_outdoor_now now delegates to it, so the same equality argument holds.",
   "verdict": "equivalent"
 }
diff --git a/tests/mutation_ledger/survivor_triage/coordinator.py/forecast_reply_problem.RETURN_DEL.da9e8e97.json b/tests/mutation_ledger/survivor_triage/coordinator.py/forecast_reply_problem.RETURN_DEL.da9e8e97.json
new file mode 100644
index 0000000000..ea922e8559
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/coordinator.py/forecast_reply_problem.RETURN_DEL.da9e8e97.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:forecast_reply_problem RETURN_DEL da9e8e97",
+  "old": "    return None",
+  "reason": "Equivalent (RETURN_DEL, `return None` -> `pass`): the statement is forecast_reply_problem's last, reached only when the reply has rows and one covers now, so deleting it lets the function fall off its own end and return None -- the same value, on every input. Its one caller, _fetch_weather_forecast, tests the result for truth (`if problem:`), so it cannot tell the two apart. Measured in R11-SEAM-inputs-freshness: `tools/audit/seat/mutant_run.py --diff 2a2ca2c9...HEAD` under the block `# --- R11-SEAM-inputs-freshness: age and expiry of live inputs ---` reports this mutant SURVIVED, while the block's reason check (`a fetched forecast's failure reason tells an empty reply from one that ended before now, and a reply reaching now has none`) reads None for the reply reaching now in both trees -- the arm is reached, not skipped.",
+  "verdict": "equivalent"
+}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 1b96fb36cf..118cf3aea0 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 17091,
+ "class_excess_loc": 17081,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 11,
  "max_cc": 44,
- "max_class_loc": 7658,
+ "max_class_loc": 7647,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21468,
+ "module_excess_loc": 21488,
  "name_kept_members": 38,
  "recorded_at": "b34a7a2386fce8a0d095fdcbfb2768c8f36d2356",
- "seam_cut_total": 413,
+ "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
