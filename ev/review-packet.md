# Review packet #4340
head: 96cb06eb1fb287f4a7e8ecb333de2017b459e58a
base: 99d5cea938fce3eb7836ee9f6c272274def7d642

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=154827951839 success
arch-score / arch-score id=154868171677 success
budget-raise-gate / budget-raise-gate id=154868171645 success
cancel-superseded id=154866556410 success
codeql id=154868173558 skipped
codeql / Analyze (actions) id=154827164689 success
codeql / Analyze (javascript-typescript) id=154827164751 success
codeql / Analyze (python) id=154827164753 success
gate id=154871288471 failure
governance id=154868173424 skipped
governance / env-matrix id=154827164748 success
governance / instrument-self-tests id=154827164770 success
governance / policy-docs id=154827164761 success
governance / record id=154827166920 skipped
governance / wave-script id=154827164757 success
hassfest id=154868174404 skipped
hassfest / hassfest id=154827164759 success
kernel-points id=154868173459 skipped
pr-contract / pr-contract id=154869685128 failure
prelude id=154866555876 success
sweep-self id=154872928415 skipped
tests id=154868174096 skipped
tests / arch-instrument id=154829121483 success
tests / briefs id=154827164741 success
tests / browser id=154829121485 success
tests / ci-ratchet id=154864427746 skipped
tests / claims-autofix id=154843982205 skipped
tests / closure-scope id=154827164890 success
tests / closures id=154829121622 success
tests / closures-autofix id=154850340236 skipped
tests / coverage id=154829121429 success
tests / coverage-ratchet id=154864424525 success
tests / fast (3.14, 1/4) id=154829121496 success
tests / fast (3.14, 2/4) id=154829121577 success
tests / fast (3.14, 3/4) id=154829121596 success
tests / fast (3.14, 4/4) id=154829121587 success
tests / graders-head-copy id=154864424715 success
tests / lane-proofs id=154864424601 success
tests / mutation id=154827164679 success
tests / mutation-autofix id=154856606833 skipped
tests / mutation-pins id=154856606183 skipped
tests / nightly-ha id=154829124670 skipped
tests / nightly-status id=154827164767 failure
tests / replay id=154829121511 failure
tests / typing id=154829121524 success
validate id=154868174247 skipped
validate / validate-hacs id=154827164590 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4340's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `gate` is not named in ## Red checks
red-unanswered: concluded red check `pr-contract / pr-contract` is not named in ## Red checks
required-red: required context `gate` concluded failure at 96cb06eb1fb287f4a7e8ecb333de2017b459e58a (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4340's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item 8068aa8b: dismissed:the role contract assigns the pins to `mutation-autofix`, which covers them on the pull request
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 dev/audit/harnesses/r11_monthly_savings_sensor.py
             `dev/audit/harnesses/r11_monthly_savings_sensor.py` is in the tree at this head
  unverified git archive
             `git archive` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/card_browser.mjs
             `tests/card_browser.mjs` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)
             `tools/audit/archscore/score.py` is in the tree at this head

FIGURES: 12 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.BOOLOP.359e8de0.json b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.BOOLOP.359e8de0.json
new file mode 100644
index 0000000000..bdd28085f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.BOOLOP.359e8de0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_wait_reason BOOLOP 359e8de0",
+  "killed_by": "tests/features.py",
+  "old": "    row = next((r for r in rows if isinstance(r, dict) and r.get(\"estimated\")), None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`row = next((r for r in rows if isinstance(r, dict) or r.get(\"estimated\")), None)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.0911be3f.json b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.0911be3f.json
new file mode 100644
index 0000000000..5dc9f58fae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.0911be3f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_wait_reason GUARD_OFF 0911be3f",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if row is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.8a34b7ed.json b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.8a34b7ed.json
new file mode 100644
index 0000000000..8d902a3875
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.8a34b7ed.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_wait_reason GUARD_OFF 8a34b7ed",
+  "killed_by": "tests/entities.py",
+  "old": "    if row.get(\"old_basis\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.9eeb6602.json b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.9eeb6602.json
new file mode 100644
index 0000000000..7b7e447ce7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.9eeb6602.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_wait_reason GUARD_OFF 9eeb6602",
+  "killed_by": "tests/entities.py",
+  "old": "    if row.get(\"savings_sek\") is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.RETURN_DEL.b8531a7b.json b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.RETURN_DEL.b8531a7b.json
new file mode 100644
index 0000000000..408c348cc7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.RETURN_DEL.b8531a7b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_wait_reason RETURN_DEL b8531a7b",
+  "killed_by": "tests/entities.py",
+  "old": "    return \"below_meter_floor\" if row.get(\"below_meter_floor\") else \"fuel_unpriced\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.GUARD_OFF.fecd4a3e.json b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.GUARD_OFF.fecd4a3e.json
deleted file mode 100644
index f852018eee..0000000000
--- a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.GUARD_OFF.fecd4a3e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sensor.py:MonthlySavingsSensor._waiting_for GUARD_OFF fecd4a3e",
-  "killed_by": "tests/entities.py",
-  "old": "        if self._open_saving() is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.RETURN_DEL.fd57f30a.json b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.RETURN_DEL.fd57f30a.json
deleted file mode 100644
index e5f003620a..0000000000
--- a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.RETURN_DEL.fd57f30a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sensor.py:MonthlySavingsSensor._waiting_for RETURN_DEL fd57f30a",
-  "killed_by": "tests/harness_headers.py",
-  "old": "        return \"open_month_coverage\" if self._rows() else \"settled_savings_month\"",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.available.BOOLOP.364fe825.json b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.available.BOOLOP.364fe825.json
new file mode 100644
index 0000000000..873f3da75a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.available.BOOLOP.364fe825.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:MonthlySavingsSensor.available BOOLOP 364fe825",
+  "killed_by": "tests/entities.py",
+  "old": "        return bool(super().available and self._rows())",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return bool(super().available or self._rows())`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=3."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/README.md b/README.md
index 6ac4a0baac..c651b4288c 100644
--- a/README.md
+++ b/README.md
@@ -629,7 +629,7 @@ every sensor is created on every install regardless of which group it is in.
 | Cost Predicted | CUR | Cost of the optimized 24 h plan | |
 | Cost Baseline | CUR | Cost of the baseline over the same 24 h | |
 | DHW Heating Cost (next 24 h) | CUR | Estimated cost of the planned hot water | On a combi tank, the `dhw_split` attribute says this is counted by use: the tap's share of the heat the plan draws from the tank, with space heat drawn from the tank counted as space heating |
-| Plan Monthly Savings | CUR | Estimated savings for the open month, with the settled and in-progress months in attributes; `saving_includes_wood` is `true` where wood is configured, because the saving then includes wood's heat and not firewood's cost | Unavailable until at least one month row exists |
+| Plan Monthly Savings | CUR | Estimated savings for the open month, with the settled and in-progress months in attributes; `saving_includes_wood` is `true` where wood is configured, because the saving then includes wood's heat and not firewood's cost | Unavailable until at least one month row exists; while the open month states no saving the state is unknown and `waiting_for` names why |
 | Cost Contract Comparison | CUR/kWh | How far below the month's flat-consumer average the shifting landed; the three settled totals — hourly spot, monthly-average spot, fixed price — ride in attributes | Diagnostic; disabled by default; needs a configured contract comparison |
 | Lifetime Space Heating Cost | CUR | Accumulating cost | |
 | DHW Cost (lifetime) | CUR | Accumulating cost | On a combi tank, the `dhw_split` attribute says this is counted by use: the tap's share of the heat the plan draws from the tank, with space heat drawn from the tank counted as space heating |
diff --git a/custom_components/heatpump_optimizer/ledger.py b/custom_components/heatpump_optimizer/ledger.py
index e899587600..e29fc4e159 100644
--- a/custom_components/heatpump_optimizer/ledger.py
+++ b/custom_components/heatpump_optimizer/ledger.py
@@ -22,7 +22,7 @@ import logging
 import math
 from dataclasses import dataclass, field
 from datetime import datetime, timedelta, timezone
-from typing import Any, Callable, Mapping, cast
+from typing import Any, Callable, Mapping, Sequence, cast
 
 import numpy as np
 
@@ -708,6 +708,25 @@ def build_savings_row(
     }
 
 
+def savings_wait_reason(rows: Sequence[Any]) -> str | None:
+    """Why published ``rows`` state no open saving, ``None`` where they do.
+
+    With an open (``estimated``) row, which of ``build_savings_row``'s three
+    causes withholds it: ``old_basis``, ``below_meter_floor``, else
+    ``fuel_unpriced`` (unpriced fuel hours, or a wood or hybrid month booked
+    before its fuel basis). Without one, ``open_month_coverage`` while closed
+    months have rows (``MIN_COVERAGE_HOURS``), ``settled_savings_month`` with none.
+    """
+    row = next((r for r in rows if isinstance(r, dict) and r.get("estimated")), None)
+    if row is None:
+        return "open_month_coverage" if rows else "settled_savings_month"
+    if row.get("savings_sek") is not None:
+        return None
+    if row.get("old_basis"):
+        return "old_basis"
+    return "below_meter_floor" if row.get("below_meter_floor") else "fuel_unpriced"
+
+
 def billed_total(lines: Mapping[str, Mapping[str, float]]) -> tuple[float, list[str]]:
     """(total SEK, the billed lines it adds) of a receipt's published lines."""
     basis = [name for name in BILLED_LINES if name in lines]
diff --git a/custom_components/heatpump_optimizer/sensor.py b/custom_components/heatpump_optimizer/sensor.py
index 884bef1e4a..b8d2021e5e 100644
--- a/custom_components/heatpump_optimizer/sensor.py
+++ b/custom_components/heatpump_optimizer/sensor.py
@@ -55,6 +55,7 @@ from .entity import effective_outdoor, payload_number, zone_setpoint_attributes
 from .entity import PayloadFlagMixin, dhw_split_attributes
 from .entry_config import EntryConfig
 from .payload import Payload
+from .ledger import savings_wait_reason
 from .mixing_valve import is_throttling
 from .thermal_model import dhw_enabled_from_config, feedback_gaps
 from .wood_fuel import saving_includes_wood, saving_wood_cost
@@ -524,7 +525,7 @@ class PredictedSavingsSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
         return {"stat_kind": "predicted_savings"}
 
 
-class MonthlySavingsSensor(_WaitsForEvidenceMixin, HeatPumpOptimizerSensorBase):
+class MonthlySavingsSensor(HeatPumpOptimizerSensorBase):
     _attr_state_class = SensorStateClass.MEASUREMENT
     _attr_suggested_display_precision = 2
     # R9-UX-6: 24 receipts are about 30 KB, over the recorder's 16 KB
@@ -541,21 +542,20 @@ class MonthlySavingsSensor(_WaitsForEvidenceMixin, HeatPumpOptimizerSensorBase):
         return rows if isinstance(rows, list) else []
 
     def _open_saving(self) -> float | None:
-        """The open month's estimated saving: the one number both the state and
-        the availability read (D8-s1-03), ``None`` while the ledger has no open
-        row or withholds its saving (``old_basis``, ``below_meter_floor``)."""
+        """The open month's saving, the one number state and ``_waiting_for`` read
+        (D8-s1-03); ``None`` with no open row or one ``savings_wait_reason`` names."""
         for row in self._rows():
             if isinstance(row, dict) and row.get("estimated"):
                 return payload_number(row.get("savings_sek"))
         return None
 
+    @property
+    def available(self) -> bool:  # HA drops an unavailable entity's rows and receipts
+        return bool(super().available and self._rows())
+
     @property
     def _waiting_for(self) -> str | None:
-        # Closed months and no open saving: the ledger holds the open month
-        # back until it has covered ``ledger.MIN_COVERAGE_HOURS``.
-        if self._open_saving() is not None:
-            return None
-        return "open_month_coverage" if self._rows() else "settled_savings_month"
+        return None if self._open_saving() is not None else savings_wait_reason(self._rows())
 
     @property
     def native_value(self) -> float | None:
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index ac9d5c4cb2..a1e8ed1eb4 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -146,6 +146,10 @@ const STRINGS = {
     "health.input_wood_tank_top_entity": "Wood tank top sensor",
     "health.learn_savings": "Savings this month",
     "health.learn_savings_why": "Waiting for the first month with a booked saving",
+    "health.savings_wait_open_month_coverage": "Waiting for a day of this month to settle",
+    "health.savings_wait_old_basis": "This month began on an earlier saving reference; next month states its saving",
+    "health.savings_wait_below_meter_floor": "This month's reference is under half the metered energy, so no saving is stated",
+    "health.savings_wait_fuel_unpriced": "A heat source's fuel has no price this month, so no saving is stated",
     "health.learn_cop": "Heat pump COP",
     "health.learn_accuracy": "Prediction accuracy",
     "health.learn_accuracy_why": "Waiting for the first scored interval",
@@ -1146,6 +1150,10 @@ const STRINGS = {
     "health.input_wood_tank_top_entity": "Vedtankens toppgivare",
     "health.learn_savings": "Sparande den här månaden",
     "health.learn_savings_why": "Väntar på den första månaden med bokfört sparande",
+    "health.savings_wait_open_month_coverage": "Väntar på att ett dygn av månaden avräknas",
+    "health.savings_wait_old_basis": "Månaden började på en tidigare sparreferens; nästa månad anger sitt sparande",
+    "health.savings_wait_below_meter_floor": "Månadens referens är under halva den uppmätta energin, så inget sparande anges",
+    "health.savings_wait_fuel_unpriced": "En värmekällas bränsle saknar pris denna månad, så inget sparande anges",
     "health.learn_cop": "Värmepumpens COP",
     "health.learn_accuracy": "Prognosträffsäkerhet",
     "health.learn_accuracy_why": "Väntar på det första bedömda intervallet",
@@ -2094,6 +2102,10 @@ const STRINGS = {
     "health.input_wood_tank_top_entity": "Fühler oben am Holzspeicher",
     "health.learn_savings": "Einsparungen diesen Monat",
     "health.learn_savings_why": "Wartet auf den ersten Monat mit verbuchter Einsparung",
+    "health.savings_wait_open_month_coverage": "Wartet, bis ein Tag dieses Monats abgerechnet ist",
+    "health.savings_wait_old_basis": "Der Monat begann mit einer früheren Spar-Referenz; der nächste Monat nennt seine Einsparung",
+    "health.savings_wait_below_meter_floor": "Die Referenz des Monats liegt unter der Hälfte der gemessenen Energie, daher keine Einsparung",
+    "health.savings_wait_fuel_unpriced": "Der Brennstoff einer Wärmequelle hat diesen Monat keinen Preis, daher keine Einsparung",
     "health.learn_cop": "COP der Wärmepumpe",
     "health.learn_accuracy": "Prognosegenauigkeit",
     "health.learn_accuracy_why": "Wartet auf das erste bewertete Intervall",
@@ -2856,6 +2868,10 @@ const STRINGS = {
     "health.input_wood_tank_top_entity": "Puuvaraajan yläanturi",
     "health.learn_savings": "Säästöt tässä kuussa",
     "health.learn_savings_why": "Odotetaan ensimmäistä kuukautta, jolle on kirjattu säästöä",
+    "health.savings_wait_open_month_coverage": "Odotetaan, että kuukaudesta on tilitetty yksi vuorokausi",
+    "health.savings_wait_old_basis": "Kuukausi alkoi aiemmalla säästöviitteellä; seuraava kuukausi ilmoittaa säästönsä",
+    "health.savings_wait_below_meter_floor": "Kuukauden viite on alle puolet mitatusta energiasta, joten säästöä ei ilmoiteta",
+    "health.savings_wait_fuel_unpriced": "Lämmönlähteen polttoaineella ei ole hintaa tässä kuussa, joten säästöä ei ilmoiteta",
     "health.learn_cop": "Lämpöpumpun COP",
     "health.learn_accuracy": "Ennusteen tarkkuus",
     "health.learn_accuracy_why": "Odotetaan ensimmäistä pisteytettyä jaksoa",
@@ -3609,6 +3625,10 @@ const STRINGS = {
     "health.input_wood_tank_top_entity": "Sensor øverst på vedtanken",
     "health.learn_savings": "Besparelse denne måneden",
     "health.learn_savings_why": "Venter på første måned med bokført besparelse",
+    "health.savings_wait_open_month_coverage": "Venter på at et døgn av måneden er avregnet",
+    "health.savings_wait_old_basis": "Måneden begynte på en tidligere sparereferanse; neste måned oppgir sin besparelse",
+    "health.savings_wait_below_meter_floor": "Månedens referanse er under halvparten av målt energi, så ingen besparelse oppgis",
+    "health.savings_wait_fuel_unpriced": "En varmekildes brensel har ingen pris denne måneden, så ingen besparelse oppgis",
     "health.learn_cop": "Varmepumpens COP",
     "health.learn_accuracy": "Prognosenøyaktighet",
     "health.learn_accuracy_why": "Venter på første vurderte intervall",
@@ -4362,6 +4382,10 @@ const STRINGS = {
     "health.input_wood_tank_top_entity": "Sensor øverst i brændetanken",
     "health.learn_savings": "Besparelse denne måned",
     "health.learn_savings_why": "Venter på den første måned med bogført besparelse",
+    "health.savings_wait_open_month_coverage": "Venter på at et døgn af måneden er afregnet",
+    "health.savings_wait_old_basis": "Måneden begyndte på en tidligere sparereference; næste måned oplyser sin besparelse",
+    "health.savings_wait_below_meter_floor": "Månedens reference er under halvdelen af den målte energi, så ingen besparelse oplyses",
+    "health.savings_wait_fuel_unpriced": "En varmekildes brændsel har ingen pris denne måned, så ingen besparelse oplyses",
     "health.learn_cop": "Varmepumpens COP",
     "health.learn_accuracy": "Forudsigelsesnøjagtighed",
     "health.learn_accuracy_why": "Venter på det første bedømte interval",
@@ -13745,6 +13769,8 @@ function healthModelAttrs(plan) {
   return !st || st.state === "unavailable" || st.state === "unknown" ? null : st.attributes || {};
 }
 
+const SAVINGS_WAIT_CODES = ["open_month_coverage", "old_basis", "below_meter_floor", "fuel_unpriced"];
+
 /** Why a waiting sensor waits, in words: the COP from the one COP reading
  * both rows share, the score from its own sensor's code. */
 function healthWaitingWhy(plan, id) {
@@ -13752,6 +13778,11 @@ function healthWaitingWhy(plan, id) {
     const cop = (healthModelAttrs(plan) || {}).cop;
     return cop ? copState(cop).reason : scoreReasonText("cop_watch_learning");
   }
+  if (id === "savings") {
+    // The sensor stays available while it waits and names why (ledger.savings_wait_reason).
+    const code = (((plan.statEntity("_plan_monthly_savings") || {}).attributes) || {}).waiting_for;
+    if (SAVINGS_WAIT_CODES.includes(code)) return L(`health.savings_wait_${code}`);
+  }
   if (id === "score") {
     const st = plan.statEntity("_plan_optimization_score");
     return scoreReasonText((((st && st.attributes) || {}).reasons || {}).overall);
diff --git a/dev/audit/harnesses/r11_monthly_savings_sensor.py b/dev/audit/harnesses/r11_monthly_savings_sensor.py
new file mode 100644
index 0000000000..d62262d52c
--- /dev/null
+++ b/dev/audit/harnesses/r11_monthly_savings_sensor.py
@@ -0,0 +1,74 @@
+#!/usr/bin/env python3
+"""The monthly savings sensor against a synthetic ledger (R11-OWNER-MONTHLY-SAVINGS-UNAVAILABLE).
+
+    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_monthly_savings_sensor.py [CUSTOM_COMPONENTS_DIR]
+
+Runs the block of tests/entities.py between its R11-MONTHLY-SAVINGS markers
+in seconds, against the integration under CUSTOM_COMPONENTS_DIR (default the
+tree's): the rows come from ledger.MonthlyLedger itself, the sensor from
+sensor.MonthlySavingsSensor. Prints each check, then
+
+  RESULT checks=<checks run> failed=<checks failed>
+
+EXPECTED RESULT checks=8
+EXPECTED RESULT failed=0
+
+Perturbation: point CUSTOM_COMPONENTS_DIR at a `git archive` of the merge
+base's custom_components; it exits 1, its checks failing until the
+block reaches ``ledger.savings_wait_reason``, which the base lacks.
+"""
+import os
+import sys
+from datetime import datetime, timedelta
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
+ROOT = str(repo_root(__file__))
+CC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "custom_components")
+sys.path[:0] = [os.path.join(ROOT, "tests", "hastub"), os.path.join(ROOT, "tests"), CC]
+
+from heatpump_optimizer import sensor  # noqa: E402  (before harness, which prepends the tree's)
+from harness import FakeEntry  # noqa: E402
+
+
+class _Results:
+    run = failed = 0
+
+    def check(self, label, cond, msg=""):
+        self.run += 1
+        self.failed += not cond
+        print(("  ok   " if cond else "  FAIL ") + label + ("" if cond else f"  [{str(msg)[:300]}]"))
+
+
+class _Coordinator:
+    def __init__(self, data):
+        self.data, self.last_update_success, self.currency = data, True, "SEK"
+
+
+def main() -> int:
+    with open(os.path.join(ROOT, "tests", "entities.py"), encoding="utf-8") as fh:
+        src = fh.read()
+    start = src.index("# >>> R11-MONTHLY-SAVINGS")
+    block = src[start:src.index("# <<< R11-MONTHLY-SAVINGS", start)]
+    results = _Results()
+    env = {"R": results, "sensor": sensor, "datetime": datetime, "timedelta": timedelta,
+           "DATA": {"ready": True}, "ENTRY": FakeEntry(), "FakeCoordinator": _Coordinator}
+    exec(compile(block, "tests/entities.py:R11-MONTHLY-SAVINGS", "exec"), env)
+    print(f"RESULT checks={results.run} failed={results.failed}")
+    return 1 if results.failed else 0
+
+
+if __name__ == "__main__":
+    sys.exit(main())
diff --git a/dev/programme/delivery/4340.md b/dev/programme/delivery/4340.md
new file mode 100644
index 0000000000..f7fad0991f
--- /dev/null
+++ b/dev/programme/delivery/4340.md
@@ -0,0 +1 @@
+- [#4340](https://github.com/tvofi/heatpump_optimizer/pull/4340) — **open**, fix: monthly savings no longer report unavailable (R11-OWNER-MONTHLY-SAVINGS-UNAVAILABLE)
diff --git a/tests/card.mjs b/tests/card.mjs
index e6e338113c..757443c466 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -13501,6 +13501,17 @@ check("without an indoor reading the corner now label is absent",
     && /Optimization score/.test(page));
   check("a sensor that has evidence is not listed as learning",
     !/Prediction accuracy/.test(page.slice(page.indexOf("health-learning"), page.indexOf("health-support"))));
+  // R11-OWNER-MONTHLY-SAVINGS-UNAVAILABLE: the savings sensor stays available
+  // with closed months' rows while the open saving waits; the row names why.
+  for (const [code, re] of [["fuel_unpriced", /fuel has no price/], ["old_basis", /earlier saving reference/],
+    ["below_meter_floor", /under half the metered energy/], ["open_month_coverage", /a day of this month/]]) {
+    const st = healthStates();
+    st[`${PFX}_plan_monthly_savings`] = { state: "unknown", last_updated: "t1",
+      attributes: { waiting_for: code, savings_months: [{ month: "2026-11", estimated: false, savings_sek: 50 }] } };
+    const learning = pageOf(mkHealth(st).html());
+    check(`the savings learning row names its wait reason (${code})`,
+      re.test(learning) && !/first month with a booked saving/i.test(learning), learning.slice(0, 400));
+  }
   const allDone = healthStates();
   for (const k of ["plan_monthly_savings", "learning_observed_cop", "plan_optimization_score"]) {
     allDone[`${PFX}_${k}`] = { state: "1", last_updated: "t1", attributes: {} };
diff --git a/tests/closures.json b/tests/closures.json
index 37fc5ce9a8..6138682272 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -6979,6 +6979,7 @@
    "dev/audit/harnesses/r11_kernel_step_agree.py",
    "dev/audit/harnesses/r11_main_cancel_mutants.py",
    "dev/audit/harnesses/r11_money_currency_precedence.py",
+   "dev/audit/harnesses/r11_monthly_savings_sensor.py",
    "dev/audit/harnesses/r11_nightly_cold_rank_p2.py",
    "dev/audit/harnesses/r11_nightly_gate_block.py",
    "dev/audit/harnesses/r11_nightly_gate_replay.py",
diff --git a/tests/entities.py b/tests/entities.py
index c621ff883d..3a7a9e4d26 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -14405,23 +14405,112 @@ R.check(
     == _ATTR_RICH["savings_months"],
     repr(_ready_sav.native_value),
 )
-# D8-s1-03: availability and state read the same row. At a month rollover
-# (only the settled month booked) and on an open row whose saving the ledger
-# withholds (old_basis, below_meter_floor: savings_sek None) the sensor was
-# available with state unknown.
-for _sav_label, _sav_rows in (
-    ("rollover: only the settled month", [{"month": "2026-01", "estimated": False, "savings_sek": 80.0}]),
-    ("open row withheld", [{"month": "2026-01", "estimated": False, "savings_sek": 80.0},
-                           {"month": "2026-02", "estimated": True, "savings_sek": None}]),
+# >>> R11-MONTHLY-SAVINGS: dev/audit/harnesses/r11_monthly_savings_sensor.py execs this block.
+# D8-s1-03 made a sensor with no open saving unavailable; Home Assistant then
+# drops every attribute, so the Savings tab lost each closed month's row and
+# receipt while the open month waited, and the withholding reason was
+# unreadable (R11-OWNER-MONTHLY-SAVINGS-UNAVAILABLE). The rows are built by the
+# ledger itself from a synthetic store: a closed month and an open month.
+from heatpump_optimizer import ledger as _sav_ledger_mod  # noqa: E402
+
+
+def _sav_store(*, wood=True, wood_basis=True, priced=True, hybrid_unpriced=False,
+               open_baseline_kw=2.0, open_basis=None, closed_basis=None):
+    """A ledger with 48 settled hours in November and in December 2026."""
+    led = _sav_ledger_mod.MonthlyLedger()
+    pending = {"baseline_kw": 2.0, "power": 1.0, "stored_kw_th": 0.0, "comfort_kw": 0.0,
+               "steady_cop": 3.0, **({"wood_heated": False} if wood else {})}
+    for start in (datetime(2026, 11, 10), datetime(2026, 12, 1)):
+        for hour in range(48):
+            snap = dict(pending)
+            if start.month == 12:
+                snap["baseline_kw"] = open_baseline_kw
+            if wood and not wood_basis and start.month == 12 and hour == 0:
+                snap.pop("wood_heated")  # booked by a release before the fuel basis
+            if not priced and start.month == 12 and hour == 5:
+                snap.update(wood_heated=True, fuel={"wood": [None, None]})
+            if hybrid_unpriced:
+                unpriced = start.month == 12 and hour == 5
+                snap.update(hybrid_basis=True, fuel={"hybrid": [None if unpriced else 0.0, 1.0]})
+            led.observe_spot_and_settle_savings(start + timedelta(hours=hour), 1.0, snap, 1.2, 1.0)
+    for key, basis in (("2026-11", closed_basis), ("2026-12", open_basis)):
+        if basis is not None:
+            led.months[key]["meta"][_sav_ledger_mod.REFERENCE_BASIS_META] = {"sum": float(basis), "count": 1}
+    return led
+
+
+_SAV_NOW = datetime(2026, 12, 3)
+
+
+def _sav_sensor_from(led, wood=True, hybrid=False):
+    rows = led.savings_months(_SAV_NOW, wood_configured=wood, hybrid_configured=hybrid)
+    return rows, sensor.MonthlySavingsSensor(FakeCoordinator({**DATA, "savings_months": rows}), ENTRY)
+
+
+# D12 rows: wood (basis missing, unpriced), a hybrid source unpriced, and no
+# secondary heat (old reference basis, the meter floor).
+for _sav_label, _sav_kwargs, _sav_cfg, _sav_reason in (
+    ("wood: open month booked before its fuel basis", {"wood_basis": False}, {}, "fuel_unpriced"),
+    ("wood: open month with unpriced wood hours", {"priced": False}, {}, "fuel_unpriced"),
+    ("hybrid: open month with unpriced hybrid hours", {"wood": False, "hybrid_unpriced": True},
+     {"wood": False, "hybrid": True}, "fuel_unpriced"),
+    ("no secondary heat: open month on an old reference basis", {"wood": False, "open_basis": 4},
+     {"wood": False}, "old_basis"),
+    ("no secondary heat: open month under the meter floor", {"wood": False, "open_baseline_kw": 0.2},
+     {"wood": False}, "below_meter_floor"),
 ):
-    _sav_w = sensor.MonthlySavingsSensor(FakeCoordinator({**DATA, "savings_months": _sav_rows}), ENTRY)
+    _sav_rows, _sav_w = _sav_sensor_from(_sav_store(**_sav_kwargs), **_sav_cfg)
+    _sav_attrs = _sav_w.extra_state_attributes
     R.check(
-        f"MonthlySavingsSensor is unavailable, never unknown, with no open saving ({_sav_label}; D8-s1-03)",
-        not _sav_w.available and _sav_w.native_value is None
-        and _sav_w.extra_state_attributes.get("waiting_for") == "open_month_coverage",
+        f"MonthlySavingsSensor stays available naming why the open saving is withheld ({_sav_label})",
+        _sav_w.available and _sav_w.native_value is None
+        and _sav_attrs.get("waiting_for") == _sav_reason
+        and [r["month"] for r in _sav_attrs.get("savings_months")] == ["2026-11", "2026-12"]
+        and _sav_attrs["savings_months"][0]["savings_sek"] is not None,
         f"available {_sav_w.available} value {_sav_w.native_value!r} "
-        f"waiting_for {_sav_w.extra_state_attributes.get('waiting_for')!r}",
-    )
+        f"waiting_for {_sav_attrs.get('waiting_for')!r} rows {_sav_rows!r}",
+    )
+
+# Null controls. An unchanged basis states the open saving, identical across a
+# restart (the store round trip). A basis change between months withholds only
+# the old month. A fresh install stays unavailable naming
+# settled_savings_month. A rollover with no open row yet is available too, so
+# the month just closed shows its row and receipt.
+_sav_rows_ok, _sav_ok = _sav_sensor_from(_sav_store())
+_sav_rows_restart, _sav_restart = _sav_sensor_from(
+    _sav_ledger_mod.MonthlyLedger.from_dict(_sav_store().as_dict()))
+_sav_rows_change, _sav_change = _sav_sensor_from(_sav_store(closed_basis=4))
+_sav_rows_plain, _sav_plain = _sav_sensor_from(_sav_store(wood=False), wood=False)
+R.check(
+    "MonthlySavingsSensor states the open saving on an unchanged basis, the same after a restart and a basis change",
+    _sav_ok.available and _sav_ok.native_value is not None and _sav_ok.native_value > 0
+    and _sav_ok.extra_state_attributes.get("waiting_for") is None
+    and _sav_rows_restart == _sav_rows_ok and _sav_restart.native_value == _sav_ok.native_value
+    and _sav_change.native_value == _sav_ok.native_value
+    and _sav_rows_change[0]["old_basis"] and _sav_rows_change[0]["savings_sek"] is None
+    and _sav_plain.native_value is not None and _sav_plain.native_value > 0
+    and _sav_plain.extra_state_attributes.get("waiting_for") is None
+    and _sav_ledger_mod.savings_wait_reason(_sav_rows_ok) is None,
+    f"{_sav_ok.native_value!r} / {_sav_restart.native_value!r} / {_sav_change.native_value!r} "
+    f"/ {_sav_plain.native_value!r}",
+)
+_sav_roll = sensor.MonthlySavingsSensor(FakeCoordinator(
+    {**DATA, "savings_months": [{"month": "2026-01", "estimated": False, "savings_sek": 80.0}]}), ENTRY)
+R.check(
+    "MonthlySavingsSensor stays available with only a closed month, waiting for open_month_coverage",
+    _sav_roll.available and _sav_roll.native_value is None
+    and _sav_roll.extra_state_attributes.get("waiting_for") == "open_month_coverage",
+    repr(_sav_roll.extra_state_attributes.get("waiting_for")),
+)
+
+_sav_fresh = sensor.MonthlySavingsSensor(FakeCoordinator({**DATA, "savings_months": []}), ENTRY)
+R.check(
+    "MonthlySavingsSensor is unavailable on a fresh install, waiting for settled_savings_month",
+    not _sav_fresh.available and _sav_fresh.native_value is None
+    and _sav_fresh.extra_state_attributes.get("waiting_for") == "settled_savings_month",
+    repr(_sav_fresh.extra_state_attributes.get("waiting_for")),
+)
+# <<< R11-MONTHLY-SAVINGS
 
 # The census the fact needs (sweep-P2 F18). Every waits-for-evidence sensor
 # the platform builds is available exactly when it has a value, on the empty,
@@ -48718,7 +48807,8 @@ R.check(
 # The mixin's contract for a subclass that names no precondition: it fails
 # loud on `available` rather than reading as available with no evidence. A
 # subclass is a reachable input (the mixin is a base every waits-for-evidence
-# sensor builds on); every in-tree one overrides `_waiting_for`.
+# sensor builds on); every in-tree one overrides `_waiting_for`. Six since
+# MonthlySavingsSensor left the mixin: it stays available while it waits.
 class _MpNoWaitingFor(sensor._WaitsForEvidenceMixin, sensor.HeatPumpOptimizerSensorBase):
     _key, _attr_translation_key = "mp_no_waiting_for", "plan_narrative"
 
@@ -48734,7 +48824,7 @@ _mp_wfe_inherit = sorted(
 R.check(
     "mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, "
     "and every in-tree subclass overrides it",
-    _mp_bare_available == "NotImplementedError" and len(_wfe_classes) >= 7 and not _mp_wfe_inherit,
+    _mp_bare_available == "NotImplementedError" and len(_wfe_classes) >= 6 and not _mp_wfe_inherit,
     f"{_mp_bare_available!r}; inherit the mixin's: {_mp_wfe_inherit}",
 )
 
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.BOOLOP.359e8de0.json b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.BOOLOP.359e8de0.json
new file mode 100644
index 0000000000..bdd28085f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.BOOLOP.359e8de0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_wait_reason BOOLOP 359e8de0",
+  "killed_by": "tests/features.py",
+  "old": "    row = next((r for r in rows if isinstance(r, dict) and r.get(\"estimated\")), None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`row = next((r for r in rows if isinstance(r, dict) or r.get(\"estimated\")), None)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.0911be3f.json b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.0911be3f.json
new file mode 100644
index 0000000000..5dc9f58fae
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.0911be3f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_wait_reason GUARD_OFF 0911be3f",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if row is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.8a34b7ed.json b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.8a34b7ed.json
new file mode 100644
index 0000000000..8d902a3875
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.8a34b7ed.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_wait_reason GUARD_OFF 8a34b7ed",
+  "killed_by": "tests/entities.py",
+  "old": "    if row.get(\"old_basis\"):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.9eeb6602.json b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.9eeb6602.json
new file mode 100644
index 0000000000..7b7e447ce7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.GUARD_OFF.9eeb6602.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_wait_reason GUARD_OFF 9eeb6602",
+  "killed_by": "tests/entities.py",
+  "old": "    if row.get(\"savings_sek\") is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.RETURN_DEL.b8531a7b.json b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.RETURN_DEL.b8531a7b.json
new file mode 100644
index 0000000000..408c348cc7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_wait_reason.RETURN_DEL.b8531a7b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_wait_reason RETURN_DEL b8531a7b",
+  "killed_by": "tests/entities.py",
+  "old": "    return \"below_meter_floor\" if row.get(\"below_meter_floor\") else \"fuel_unpriced\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.GUARD_OFF.fecd4a3e.json b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.GUARD_OFF.fecd4a3e.json
deleted file mode 100644
index f852018eee..0000000000
--- a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.GUARD_OFF.fecd4a3e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sensor.py:MonthlySavingsSensor._waiting_for GUARD_OFF fecd4a3e",
-  "killed_by": "tests/entities.py",
-  "old": "        if self._open_saving() is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.RETURN_DEL.fd57f30a.json b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.RETURN_DEL.fd57f30a.json
deleted file mode 100644
index e5f003620a..0000000000
--- a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor._waiting_for.RETURN_DEL.fd57f30a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sensor.py:MonthlySavingsSensor._waiting_for RETURN_DEL fd57f30a",
-  "killed_by": "tests/harness_headers.py",
-  "old": "        return \"open_month_coverage\" if self._rows() else \"settled_savings_month\"",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.available.BOOLOP.364fe825.json b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.available.BOOLOP.364fe825.json
new file mode 100644
index 0000000000..873f3da75a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.available.BOOLOP.364fe825.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:MonthlySavingsSensor.available BOOLOP 364fe825",
+  "killed_by": "tests/entities.py",
+  "old": "        return bool(super().available and self._rows())",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return bool(super().available or self._rows())`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=3."
+}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
