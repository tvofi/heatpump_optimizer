# Review packet #4222
head: 70d74875d22fd1da25b7465f2f8214cbe2ee8385
base: cb2072352a6ec1632474f33f0fc38860b1055dea

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=149347167346 success
arch-score / arch-score id=149346821495 success
budget-raise-gate / budget-raise-gate id=149346821569 success
cancel-superseded id=149346254129 success
codeql / Analyze (actions) id=149346821585 success
codeql / Analyze (javascript-typescript) id=149346821640 success
codeql / Analyze (python) id=149346821683 success
governance / env-matrix id=149346821661 success
governance / instrument-self-tests id=149346821735 success
governance / policy-docs id=149346821642 success
governance / record id=149346824481 skipped
governance / wave-script id=149346823022 success
hassfest / hassfest id=149346821579 success
kernel-points id=149346823616 skipped
prelude id=149346254220 success
tests / arch-instrument id=149347394874 success
tests / briefs id=149346821587 success
tests / browser id=149347394911 success
tests / claims-autofix id=149369120379 skipped
tests / closure-scope id=149346821399 success
tests / closures id=149347394803 in_progress
tests / coverage id=149347394800 in_progress
tests / fast (3.14, 1/4) id=149347394859 success
tests / fast (3.14, 2/4) id=149347394783 success
tests / fast (3.14, 3/4) id=149347394906 success
tests / fast (3.14, 4/4) id=149347394969 success
tests / mutation id=149346821633 in_progress
tests / nightly-ha id=149347396615 skipped
tests / nightly-status id=149346821795 failure
tests / replay id=149347394723 failure
tests / typing id=149347394836 success
validate / validate-hacs id=149346821581 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4222's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
head-note: ## Head does not name the dispatched head 70d74875d22fd1da25b7465f2f8214cbe2ee8385 -- repair: the body's ## Head must name 70d74875d22fd1da25b7465f2f8214cbe2ee8385; `tools/audit/seat/update_pr.sh fix/r11-d12-cause-language-policy - <body-file>` (PR branch fix/r11-d12-cause-language-policy)

## Advisories
none

## carry_audit at the head
NOTE body item 707f90bc: R11-SEAM-REASON-TEXT-SPLICE: R11-SEAM-REASON-TEXT-SPLICE resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"
             `tests/closure.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  ok         tests/finite_boundary.py
             `tests/finite_boundary.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  unverified git diff --stat 8155119190 HEAD -- custom_components
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 025e1231ea06937cd3ccfc1f6f82264e136f9465
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  unverified git diff 025e1231 --numstat -- tests/features.py
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 12 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.GUARD_OFF.b7d14477.json b/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.GUARD_OFF.b7d14477.json
new file mode 100644
index 0000000000..722f17e57f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.GUARD_OFF.b7d14477.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:BandViolation.variant GUARD_OFF b7d14477",
+  "killed_by": "tests/entities.py",
+  "old": "        if self.code != \"comfort_outside_band\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.RETURN_DEL.389097bf.json b/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.RETURN_DEL.389097bf.json
new file mode 100644
index 0000000000..1c8a932dc1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.RETURN_DEL.389097bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:BandViolation.variant RETURN_DEL 389097bf",
+  "killed_by": "tests/entities.py",
+  "old": "        return \"day_outside_band\" if self.field in _DAY_FIELDS else \"night_outside_band\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/numbers.RETURN_DEL.88dbb923.json b/tests/mutation_ledger/killed_by/comfort_band.py/numbers.RETURN_DEL.88dbb923.json
new file mode 100644
index 0000000000..5c30226075
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/numbers.RETURN_DEL.88dbb923.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:numbers RETURN_DEL 88dbb923",
+  "killed_by": "tests/entities.py",
+  "old": "    return {**found[0].numbers, \"count\": str(len(found))} if found else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/variant_key.RETURN_DEL.0c311344.json b/tests/mutation_ledger/killed_by/comfort_band.py/variant_key.RETURN_DEL.0c311344.json
new file mode 100644
index 0000000000..358ea00853
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/variant_key.RETURN_DEL.0c311344.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:variant_key RETURN_DEL 0c311344",
+  "killed_by": "tests/entities.py",
+  "old": "    return f\"{family}_{found[0].variant}\" if found else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.3a88c697.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.2ee40fe7.json
similarity index 59%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.3a88c697.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.2ee40fe7.json
index 4b776a2b13..cf9a372a4b 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.3a88c697.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.2ee40fe7.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._tibber_fetch_failed BOOLOP 3a88c697",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._tibber_fetch_failed BOOLOP 2ee40fe7",
   "killed_by": "tests/features.py",
-  "old": "                                        not auth and self._known_prices_for([plan_step_start(dt_util.now())])):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`not auth or self._known_prices_for([plan_step_start(dt_util.now())])):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12."
+  "old": "                                        not auth and self._known_prices_for([plan_step_start(dt_util.now())]),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`not auth or self._known_prices_for([plan_step_start(dt_util.now())]),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_raise_price_failed.GUARD_OFF.a2c5121e.json b/tests/mutation_ledger/killed_by/coordinator.py/_raise_price_failed.GUARD_OFF.a2c5121e.json
new file mode 100644
index 0000000000..68264de904
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_raise_price_failed.GUARD_OFF.a2c5121e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_raise_price_failed GUARD_OFF a2c5121e",
+  "killed_by": "tests/features.py",
+  "old": "    if auth:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.__new__.RETURN_DEL.a8da5bf8.json b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.__new__.RETURN_DEL.a8da5bf8.json
new file mode 100644
index 0000000000..97fd559e53
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.__new__.RETURN_DEL.a8da5bf8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:PriceFailure.__new__ RETURN_DEL a8da5bf8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return self",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.GUARD_OFF.ede4341d.json b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.GUARD_OFF.ede4341d.json
new file mode 100644
index 0000000000..5ee5c59b4b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.GUARD_OFF.ede4341d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:PriceFailure.price_placeholders GUARD_OFF ede4341d",
+  "killed_by": "tests/features.py",
+  "old": "        if self.kind == RAW:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.RETURN_DEL.031b2f98.json b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.RETURN_DEL.031b2f98.json
new file mode 100644
index 0000000000..8839ced346
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.RETURN_DEL.031b2f98.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:PriceFailure.price_placeholders RETURN_DEL 031b2f98",
+  "killed_by": "tests/features.py",
+  "old": "        return {\"status\": self.status} if self.status else {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_suffix.RETURN_DEL.dbff8432.json b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_suffix.RETURN_DEL.dbff8432.json
new file mode 100644
index 0000000000..4732adba2f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_suffix.RETURN_DEL.dbff8432.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:PriceFailure.price_suffix RETURN_DEL dbff8432",
+  "killed_by": "tests/features.py",
+  "old": "        return \"\" if self.kind == RAW else f\"_{self.kind}\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/fetch_error.RETURN_DEL.61e2fa51.json b/tests/mutation_ledger/killed_by/price_model.py/fetch_error.RETURN_DEL.61e2fa51.json
new file mode 100644
index 0000000000..73f07246bb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/fetch_error.RETURN_DEL.61e2fa51.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:fetch_error RETURN_DEL 61e2fa51",
+  "killed_by": "tests/features.py",
+  "old": "    return PriceFailure(detail, NETWORK if network else RAW)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.37dd65b3.json b/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.37dd65b3.json
deleted file mode 100644
index 9727ed15ba..0000000000
--- a/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.37dd65b3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/price_model.py:prices_from_tibber_payload RETURN_DEL 37dd65b3",
-  "killed_by": "tests/features.py",
-  "old": "    return prices or \"Tibber returned no usable price rows\"",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 0570b86e9351dfeda88d630093cfe4d442a6d664: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.4eec64a2.json b/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.4eec64a2.json
new file mode 100644
index 0000000000..3390c4ea38
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.4eec64a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:prices_from_tibber_payload RETURN_DEL 4eec64a2",
+  "killed_by": "tests/features.py",
+  "old": "    return prices or PriceFailure(\"Tibber returned no usable price rows\", NO_PRICES)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.d274116a.json b/tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.290b8245.json
similarity index 62%
rename from tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.d274116a.json
rename to tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.290b8245.json
index a71c7cb1b1..851b290ac7 100644
--- a/tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.d274116a.json
+++ b/tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.290b8245.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/solve_gate.py:async_optimize_now RETURN_DEL d274116a",
+  "anchor": "custom_components/heatpump_optimizer/solve_gate.py:async_optimize_now RETURN_DEL 290b8245",
   "killed_by": "tests/features.py",
-  "old": "    return \"no_prices\" if key == \"tibber_fetch_failed\" else \"solve_failed\"",
+  "old": "    return \"no_prices\" if str(key).startswith(\"tibber_fetch_failed\") else \"solve_failed\"",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
 }


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/comfort_band.py b/custom_components/heatpump_optimizer/comfort_band.py
index 0d1948d4c3..992d23d8f8 100644
--- a/custom_components/heatpump_optimizer/comfort_band.py
+++ b/custom_components/heatpump_optimizer/comfort_band.py
@@ -29,7 +29,7 @@ be imported from anywhere in the integration without dragging the config flow
 from __future__ import annotations
 
 from collections.abc import Callable, Mapping
-from dataclasses import dataclass
+from dataclasses import dataclass, field as _field
 from typing import Any
 
 from .const import (
@@ -75,6 +75,22 @@ class BandViolation:
     code: str
     #: The same finding as a sentence, for callers that raise.
     message: str
+    #: The numbers ``message`` formats, as text, for a translated template
+    #: that holds the sentence in each language (#3798).
+    numbers: dict[str, str] = _field(default_factory=dict, compare=False)
+
+    @property
+    def variant(self) -> str:
+        """``code``, with an out-of-band comfort split into day and night."""
+        if self.code != "comfort_outside_band":
+            return self.code
+        return "day_outside_band" if self.field in _DAY_FIELDS else "night_outside_band"
+
+
+#: The daytime comfort keys, whose out-of-band variant reads "daytime".
+_DAY_FIELDS = frozenset(
+    {CONF_COMFORT_TEMP_DAY, CONF_COMFORT_TEMP_DAY_WEEKEND, CONF_HOLIDAY_COMFORT_DAY}
+)
 
 
 def effective(
@@ -111,6 +127,10 @@ def dhw_deadband(
     return minimum, setpoint, setpoint - DHW_MIN_TEMP_SETPOINT_MARGIN
 
 
+def _band(value: float, minimum: float, maximum: float) -> dict[str, str]:
+    return {"value": f"{value:g}", "minimum": f"{minimum:g}", "maximum": f"{maximum:g}"}
+
+
 def _pair_violations(
     found: list[BandViolation],
     eff: Callable[[str, Any], float],
@@ -143,6 +163,7 @@ def _pair_violations(
                 "night_above_day",
                 f"A night-time comfort temperature of {pair_night:g} °C "
                 f"is above the {pair_day:g} °C daytime one",
+                {"night": f"{pair_night:g}", "day": f"{pair_day:g}"},
             )
         )
     if pair_start >= pair_end:
@@ -152,6 +173,7 @@ def _pair_violations(
                 "day_window_empty",
                 f"The heating day would start at {pair_start}:00 and end "
                 f"at {pair_end}:00, leaving no daytime period at all",
+                {"start": str(pair_start), "end": str(pair_end)},
             )
         )
     if pair_day < minimum or pair_day > maximum:
@@ -161,6 +183,7 @@ def _pair_violations(
                 "comfort_outside_band",
                 f"A daytime comfort temperature of {pair_day:g} °C is "
                 f"outside the {minimum:g}-{maximum:g} °C comfort band",
+                _band(pair_day, minimum, maximum),
             )
         )
     pair_night_low = (
@@ -173,6 +196,7 @@ def _pair_violations(
                 "comfort_outside_band",
                 f"A night-time comfort temperature of {pair_night:g} °C "
                 f"is outside the {minimum:g}-{maximum:g} °C comfort band",
+                _band(pair_night, minimum, maximum),
             )
         )
 
@@ -201,6 +225,7 @@ def violations(
                 "min_above_target",
                 f"A coldest acceptable temperature of {minimum:g} °C is above "
                 f"the {target:g} °C target",
+                {"minimum": f"{minimum:g}", "target": f"{target:g}"},
             )
         )
     if target > maximum:
@@ -210,6 +235,7 @@ def violations(
                 "max_below_target",
                 f"A warmest acceptable temperature of {maximum:g} °C is below "
                 f"the {target:g} °C target",
+                {"maximum": f"{maximum:g}", "target": f"{target:g}"},
             )
         )
     if night > day:
@@ -219,6 +245,7 @@ def violations(
                 "night_above_day",
                 f"A night-time comfort temperature of {night:g} °C is above "
                 f"the {day:g} °C daytime one",
+                {"night": f"{night:g}", "day": f"{day:g}"},
             )
         )
     # get_comfort_temp only returns the day value for start <= hour < end, so
@@ -230,6 +257,7 @@ def violations(
                 "day_window_empty",
                 f"The heating day would start at {start}:00 and end at "
                 f"{end}:00, leaving no daytime period at all",
+                {"start": str(start), "end": str(end)},
             )
         )
     # Day and night comfort must sit inside the band itself: the reported
@@ -250,6 +278,7 @@ def violations(
                 "comfort_outside_band",
                 f"A daytime comfort temperature of {day:g} °C is outside "
                 f"the {minimum:g}-{maximum:g} °C comfort band",
+                _band(day, minimum, maximum),
             )
         )
     night_below_band = night < minimum and minimum <= COMFORT_TEMP_NIGHT_SELECTOR_MAX
@@ -260,6 +289,7 @@ def violations(
                 "comfort_outside_band",
                 f"A night-time comfort temperature of {night:g} °C is "
                 f"outside the {minimum:g}-{maximum:g} °C comfort band",
+                _band(night, minimum, maximum),
             )
         )
 
@@ -306,3 +336,20 @@ def errors(candidate: dict[str, Any], current: dict[str, Any]) -> dict[str, str]
 def describe(found: list[BandViolation]) -> str:
     """The findings as one sentence, for a caller that raises."""
     return "; ".join(v.message for v in found)
+
+
+def numbers(found: list[BandViolation]) -> dict[str, str] | None:
+    """The first finding's numbers plus ``count``, for its variant's template.
+
+    Each variant's template (``comfort_band_<variant>``, and the repair's
+    ``comfort_band_contradiction_<variant>``) holds its sentence in every
+    language, so no English prose reaches a translated message (#3798);
+    ``describe`` stays the message, the log and the trace, which keep every
+    finding. No finding, no numbers.
+    """
+    return {**found[0].numbers, "count": str(len(found))} if found else None
+
+
+def variant_key(found: list[BandViolation], family: str) -> str | None:
+    """``family``'s key for the first finding's variant, or ``None`` with none."""
+    return f"{family}_{found[0].variant}" if found else None
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 032f24323c..1b7e04234d 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -297,6 +297,8 @@ from .price_model import (
     entity_priced,
     extend_price_series,
     price_feed,
+    PriceFailure,
+    fetch_error,
     pull_prices,
 )
 from . import sysid
@@ -4260,13 +4262,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         )
         if found:
             raise ServiceValidationError(
-                comfort_band.describe(found),
-                translation_domain=DOMAIN,
-                translation_key="set_temperature_comfort_band_violation",
-                translation_placeholders={
-                    "violations": comfort_band.describe(found)
-                },
-            )
+                comfort_band.describe(found), translation_domain=DOMAIN,
+                translation_key=f"comfort_band_{found[0].variant}",
+                translation_placeholders=comfort_band.numbers(found))
         CoordinatorContext.publish_config(_ctx_of(self), self, target_temp=temperature)
         self.hass.config_entries.async_update_entry(
             self.entry,
@@ -6746,7 +6744,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
                 session, cfg, _price_entity_state(hass, cfg)
             )
             if verdict != "ok":
-                self._tibber_fetch_failed(str(payload), auth=verdict == "reauth")
+                self._tibber_fetch_failed(payload, auth=verdict == "reauth")
                 return
             self._prices = payload
             self._tibber_fetch_recovered()
@@ -6754,27 +6752,21 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         except (UpdateFailed, ConfigEntryAuthFailed):
             raise
         except aiohttp.ClientError as err:
-            self._tibber_fetch_failed(f"Error fetching Tibber prices: {err}")
+            self._tibber_fetch_failed(fetch_error(err, f"Error fetching Tibber prices: {err}"))
         except Exception as err:
             self._tibber_fetch_failed(
-                f"Unexpected error fetching prices: {err}", exc_info=True
+                fetch_error(err, f"Unexpected error fetching prices: {err}"), exc_info=True
             )
 
-    def _tibber_fetch_failed(self, reason: str, *, exc_info: bool = False, auth: bool = False) -> None:
-        """Record one failed price fetch and raise it as a failed update.
-
-        Last published prices still covering now bridge it instead: a warning
-        and the ``price_feed_stale`` repair; a refused token always fails.
-        Only an outage's first cycle logs above DEBUG (D10-09); a recovered
-        fetch logs the outage's length at INFO.
-        """
+    def _tibber_fetch_failed(self, reason: PriceFailure, *, exc_info: bool = False, auth: bool = False) -> None:
+        """Record a failed price fetch: ``issues.note_price_outage`` logs and bridges it, else its error is raised."""
         self._tibber_outage_cycles += 1
         if not issues.note_price_outage(self.hass, reason, self._tibber_outage_cycles, exc_info,
-                                        not auth and self._known_prices_for([plan_step_start(dt_util.now())])):
+                                        not auth and self._known_prices_for([plan_step_start(dt_util.now())]),
+                                        (f"price_feed_stale{reason.price_suffix}", reason.price_placeholders())):
             if auth:  # D10-s1-03: Home Assistant stops retrying and asks for a token
                 self._tibber_start_reauth()
-                _raise_auth_failed("tibber_auth_failed", reason, error=reason)
-            _raise_update_failed("tibber_fetch_failed", reason, None, error=reason)
+            _raise_price_failed(reason, auth)
 
     def _tibber_fetch_recovered(self) -> None:
         """Clear the outage latch after a successful fetch."""
@@ -7444,8 +7436,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         ctx = getattr(self, "_ctx", self)
         found = comfort_band.violations({}, ctx._config)
         problem = comfort_band.describe(found) if found else None
-        self._config_notices.report(self.hass, "comfort_band_contradiction", problem,
-                                    {"problem": problem} if problem else None)
+        self._config_notices.report(self.hass, "comfort_band_contradiction", problem, comfort_band.numbers(found),
+                                    comfort_band.variant_key(found, "comfort_band_contradiction"))
         mixing_valve.audit_target(self._config_notices, self.hass, ctx._thermal_params)
 
     def _current_grid_fee(self, when: datetime) -> float:
@@ -11132,7 +11124,14 @@ def _fail_update_held(coord: Any, err: Exception) -> NoReturn:
     it starts or its text changes (``log_held``), each path's success clears it.
     """
     log_held(coord.entry, _UPDATE_FAILED, True, "Error updating Heat Pump Optimizer: %s", err, exc_info=err)
-    _raise_update_failed("update_failed", f"Error updating data: {err}", err, error=str(err))
+    _raise_update_failed("update_failed", f"Error updating data; technical detail: {err}", err, error=str(err))
+
+
+def _raise_price_failed(failure: PriceFailure, auth: bool) -> NoReturn:
+    """A failed price fetch as its class's translated error (#3798): a refused token, else UpdateFailed."""
+    if auth:
+        _raise_auth_failed("tibber_auth_failed", failure, **failure.price_placeholders())
+    _raise_update_failed(f"tibber_fetch_failed{failure.price_suffix}", failure, None, **failure.price_placeholders())
 
 
 def _raise_update_failed(
diff --git a/custom_components/heatpump_optimizer/issues.py b/custom_components/heatpump_optimizer/issues.py
index 3c4d83452d..559dea5095 100644
--- a/custom_components/heatpump_optimizer/issues.py
+++ b/custom_components/heatpump_optimizer/issues.py
@@ -35,10 +35,12 @@ def set_issue(
     persistent: bool = False,
     placeholders: dict[str, str] | None = None,
     data: dict[str, Any] | None = None,
+    translation_key: str | None = None,
 ) -> None:
     """Raise or clear one repair: the writer every pure finding feeds.
 
-    Its ``translation_key`` is its ``issue_id``, its severity a warning;
+    Its ``translation_key`` is its ``issue_id`` unless one is named (a
+    variant of the issue's text), its severity a warning;
     called each cycle, since creating an existing issue updates it and
     deleting an absent one does nothing.
     """
@@ -48,7 +50,7 @@ def set_issue(
     kwargs: dict[str, Any] = {
         "is_fixable": fixable,
         "severity": ir.IssueSeverity.WARNING,
-        "translation_key": issue_id,
+        "translation_key": translation_key or issue_id,
         "translation_placeholders": placeholders or {},
     }
     if persistent:
@@ -67,7 +69,8 @@ def clear_issue(hass: Any, issue_id: str) -> None:
 
 
 def note_price_outage(
-    hass: Any, reason: str, cycles: int, exc_info: bool, covering: list[float] | bool
+    hass: Any, reason: str, cycles: int, exc_info: bool, covering: list[float] | bool,
+    stale: tuple[str, dict[str, str]] | None = None,
 ) -> bool:
     """Log one failed price fetch, raise its repair, and say whether planning goes on.
 
@@ -75,7 +78,9 @@ def note_price_outage(
     do, or for a refused token). While they do, planning goes on and the failure
     is a warning plus the ``price_feed_stale`` repair; otherwise the update fails
     and it is an error. ``cycles`` counts this one: only an outage's first cycle
-    logs above DEBUG (D10-09).
+    logs above DEBUG (D10-09). ``stale`` is the repair's translation key and
+    placeholders for the failure's class (#3798); without it, the marked
+    ``price_feed_stale`` text shows ``reason``.
     """
     bridged = bool(covering)
     if cycles > 1:
@@ -85,5 +90,6 @@ def note_price_outage(
     else:
         _LOGGER.error("%s", reason, exc_info=exc_info)
     if bridged:  # once raised it stays through the failed update; recovery clears it
-        set_issue(hass, "price_feed_stale", True, placeholders={"error": reason})
+        key, placeholders = stale or ("price_feed_stale", {"error": reason})
+        set_issue(hass, "price_feed_stale", True, placeholders=placeholders, translation_key=key)
     return bridged
diff --git a/custom_components/heatpump_optimizer/price_model.py b/custom_components/heatpump_optimizer/price_model.py
index c31fd7e899..1422566481 100644
--- a/custom_components/heatpump_optimizer/price_model.py
+++ b/custom_components/heatpump_optimizer/price_model.py
@@ -707,6 +707,47 @@ TIBBER_PRICE_QUERY_QUARTER = """
 """
 
 
+#: The failure classes a translated message names in its own sentence; any
+#: other failure is ``RAW``, its English text shown as technical detail (#3798).
+NO_TOKEN, HTTP_STATUS, AUTH, NO_PRICES, NO_HOMES = (
+    "no_token", "http_status", "auth", "no_prices", "no_homes"
+)
+NETWORK, ENTITY_EMPTY, ENTITY_NO_SERIES, RAW = (
+    "network", "entity_empty", "entity_no_series", "raw"
+)
+
+
+class PriceFailure(str):
+    """A failed price fetch: its English text, which the log and the raised
+    message keep byte for byte, plus the class a translation keys on."""
+
+    kind: str
+    status: str
+
+    def __new__(cls, detail: str, kind: str = RAW, status: int | None = None) -> PriceFailure:
+        self = super().__new__(cls, detail)
+        self.kind = kind
+        self.status = "" if status is None else str(int(status))
+        return self
+
+    @property
+    def price_suffix(self) -> str:
+        """A key family's suffix for this class: none for ``RAW``, the family's own key."""
+        return "" if self.kind == RAW else f"_{self.kind}"
+
+    def price_placeholders(self) -> dict[str, str]:
+        """Digits for a known class, the marked English text for ``RAW``."""
+        if self.kind == RAW:
+            return {"error": str(self)}
+        return {"status": self.status} if self.status else {}
+
+
+def fetch_error(err: BaseException, detail: str) -> PriceFailure:
+    """An exception out of a fetch: a network fault or timeout, else ``RAW``."""
+    network = isinstance(err, (aiohttp.ClientError, TimeoutError))
+    return PriceFailure(detail, NETWORK if network else RAW)
+
+
 def tibber_query_body(query: str) -> str:
     return (
         '{"query": "'
@@ -715,15 +756,15 @@ def tibber_query_body(query: str) -> str:
     )
 
 
-def prices_from_tibber_payload(data: dict[str, Any] | None) -> list[dict[str, Any]] | str:
+def prices_from_tibber_payload(data: dict[str, Any] | None) -> list[dict[str, Any]] | PriceFailure:
     """Tibber JSON to `{total, starts_at, level}` rows, or a failure reason."""
     if not isinstance(data, dict):
-        return "Tibber API returned no data"
+        return PriceFailure("Tibber API returned no data", NO_PRICES)
     if "errors" in data:
-        return f"Tibber API errors: {data['errors']}"
+        return PriceFailure(f"Tibber API errors: {data['errors']}")
     homes = data.get("data", {}).get("viewer", {}).get("homes", [])
     if not homes:
-        return "No homes found in Tibber data"
+        return PriceFailure("No homes found in Tibber data", NO_HOMES)
     subscription = homes[0].get("currentSubscription")
     if not subscription:
         # The API answered and the account holds no contract: a successful
@@ -749,7 +790,7 @@ def prices_from_tibber_payload(data: dict[str, Any] | None) -> list[dict[str, An
     # R10 D1-s3-01 (#2233): a subscription with no usable row is a failed
     # fetch, never an empty success -- an HTTP 200 with empty days used to
     # replace a good series.
-    return prices or "Tibber returned no usable price rows"
+    return prices or PriceFailure("Tibber returned no usable price rows", NO_PRICES)
 
 
 def _raw_start(item: dict[str, Any]) -> str | None:
@@ -795,7 +836,7 @@ def prices_from_entity_attributes(
     attrs: dict[str, Any] | None,
     vat: float = 1.0,
     surcharge: float = 0.0,
-) -> list[dict[str, Any]] | str:
+) -> list[dict[str, Any]] | PriceFailure:
     """Nord Pool / ENTSO-E-style `raw_today` / `raw_tomorrow` into price rows.
 
     Each value is read in the entity's own unit (#1513): an öre/kWh or
@@ -803,7 +844,7 @@ def prices_from_entity_attributes(
     the SEK/kWh surcharge are applied to it.
     """
     if not isinstance(attrs, dict) or not attrs:
-        return "Price entity published no today/tomorrow series"
+        return PriceFailure("Price entity published no today/tomorrow series", ENTITY_NO_SERIES)
     scale = normalize_price_per_kwh(1.0, attrs.get("unit_of_measurement")) or 1.0
     rows: list[dict[str, Any]] = []
     for key in ("raw_today", "raw_tomorrow", "today", "tomorrow"):
@@ -821,7 +862,7 @@ def prices_from_entity_attributes(
                 {"total": value * scale, "starts_at": start, "level": "NORMAL"}
             )
     if not rows:
-        return "Price entity published no today/tomorrow series"
+        return PriceFailure("Price entity published no today/tomorrow series", ENTITY_NO_SERIES)
     return apply_price_adjustments(rows, vat, surcharge)
 
 
@@ -829,16 +870,16 @@ def prices_from_entity_state(
     state: Any,
     vat: float = 1.0,
     surcharge: float = 0.0,
-) -> list[dict[str, Any]] | str:
+) -> list[dict[str, Any]] | PriceFailure:
     """Read one HA price sensor. Empty / missing is a failed fetch."""
     if state is None:
-        return "Price entity is empty"
+        return PriceFailure("Price entity is empty", ENTITY_EMPTY)
     raw = str(getattr(state, "state", "")).strip().lower()
     attrs = getattr(state, "attributes", None)
     if raw in {"unknown", "unavailable", ""} and not (
         isinstance(attrs, dict) and attrs
     ):
-        return "Price entity is empty"
+        return PriceFailure("Price entity is empty", ENTITY_EMPTY)
     return prices_from_entity_attributes(
         attrs if isinstance(attrs, dict) else {}, vat, surcharge
     )
@@ -874,10 +915,10 @@ def price_feed(config: Mapping[str, Any]) -> str | None:
 async def pull_prices(
     session: Any, config: Mapping[str, Any], entity_state: Any = None
 ) -> tuple[str, Any]:
-    """`('ok', rows)` / `('fail', reason)` / `('reauth', reason)`."""
+    """`('ok', rows)` / `('fail', failure)` / `('reauth', failure)`, a :class:`PriceFailure`."""
     if entity_priced(config):
         if not config.get(CONF_PRICE_ENTITY):
-            return "fail", "Price entity is empty"
+            return "fail", PriceFailure("Price entity is empty", ENTITY_EMPTY)
         try:
             vat = float(config.get(CONF_PRICE_VAT, DEFAULT_PRICE_VAT) or 1.0)
             extra = float(
@@ -892,30 +933,31 @@ async def pull_prices(
 
     token = config.get(CONF_TIBBER_TOKEN)
     if not token:
-        return "fail", "No Tibber token configured"
+        return "fail", PriceFailure("No Tibber token configured", NO_TOKEN)
     status, payload = await _tibber_post(
         session, token, tibber_query_body(TIBBER_PRICE_QUERY_QUARTER)
     )
     if status in (401, 403):
-        return (
-            "reauth",
+        return "reauth", PriceFailure(
             f"Tibber refused the token (HTTP {status}); reauthentication started",
+            AUTH, status,
         )
     if status != 200:
-        return "fail", f"Tibber API error: {status}"
+        return "fail", PriceFailure(f"Tibber API error: {status}", HTTP_STATUS, status)
     parsed = prices_from_tibber_payload(payload)
     if isinstance(parsed, str):
         status, payload = await _tibber_post(
             session, token, tibber_query_body(TIBBER_PRICE_QUERY)
         )
         if status in (401, 403):
-            return (
-                "reauth",
+            return "reauth", PriceFailure(
                 f"Tibber refused the token (HTTP {status}); "
                 "reauthentication started",
+                AUTH, status,
             )
         if status != 200:
-            return "fail", parsed
+            # The first query's reason stays the text; the class is the status.
+            return "fail", PriceFailure(parsed, HTTP_STATUS, status)
         parsed = prices_from_tibber_payload(payload)
         if isinstance(parsed, str):
             return "fail", parsed
diff --git a/custom_components/heatpump_optimizer/pump_arbiter.py b/custom_components/heatpump_optimizer/pump_arbiter.py
index 671aaa67e4..59fe57a21b 100644
--- a/custom_components/heatpump_optimizer/pump_arbiter.py
+++ b/custom_components/heatpump_optimizer/pump_arbiter.py
@@ -1559,7 +1559,7 @@ def hold(coord: Any, now: datetime) -> None:
         held.misses[slot] = held.misses.get(slot, 0) + 1
         if held.misses[slot] > 1:
             entity = _slot_entity(inp.config, slot)
-            _not_held(coord, held, slot, f"{entity}: {observed} (set by the optimizer: {value})", now)
+            _not_held(coord, held, slot, {"entity": str(entity), "observed": str(observed), "value": str(value)}, now)
 
 
 def _edited(held: ArbiterState, observed: float, now: datetime) -> bool:
@@ -1581,10 +1581,11 @@ def _edited(held: ArbiterState, observed: float, now: datetime) -> bool:
         and not _cut_of(held.feedback, record[0], observed)
 
 
-def _not_held(coord: Any, held: ArbiterState, slot: str, detail: str, now: datetime) -> None:
-    """A rewrite did not hold either: warn, and send it again in a few minutes."""
+def _not_held(coord: Any, held: ArbiterState, slot: str, seen: dict[str, str], now: datetime) -> None:
+    """A rewrite did not hold either: warn, and send it again in a few minutes (#3798: ``seen`` fills the repair)."""
     held.retry[slot] = utc_shift(now, timedelta(minutes=RETRY_MINUTES))
-    _LOGGER.warning("Pump duty: the pump does not hold a write, %s; retrying", detail)
+    _LOGGER.warning("Pump duty: the pump does not hold a write, %s: %s (set by the optimizer: %s); retrying",
+                    seen["entity"], seen["observed"], seen["value"])
     issues.create_issue(
         coord.hass,
         DOMAIN,
@@ -1592,7 +1593,7 @@ def _not_held(coord: Any, held: ArbiterState, slot: str, detail: str, now: datet
         is_fixable=False,
         severity=ir.IssueSeverity.WARNING,
         translation_key=ISSUE_IGNORED,
-        translation_placeholders={"detail": detail},
+        translation_placeholders=seen,
     )
 
 
diff --git a/custom_components/heatpump_optimizer/services.py b/custom_components/heatpump_optimizer/services.py
index 3a200972b3..73bb5edde5 100644
--- a/custom_components/heatpump_optimizer/services.py
+++ b/custom_components/heatpump_optimizer/services.py
@@ -1274,13 +1274,9 @@ async def handle_apply_schedule(hass: HomeAssistant, call: ServiceCall) -> dict[
         ]
         if introduced:
             raise ServiceValidationError(
-                comfort_band.describe(introduced),
-                translation_domain=DOMAIN,
-                translation_key="apply_schedule_comfort_band_violation",
-                translation_placeholders={
-                    "violations": comfort_band.describe(introduced)
-                },
-            )
+                comfort_band.describe(introduced), translation_domain=DOMAIN,
+                translation_key=f"comfort_band_{introduced[0].variant}",
+                translation_placeholders=comfort_band.numbers(introduced))
 
     # The hot water minimum has to clear a deadband below the setpoint, and
     # the setpoint is per entry, so this cannot live in the schema. Check
diff --git a/custom_components/heatpump_optimizer/setpoint_check.py b/custom_components/heatpump_optimizer/setpoint_check.py
index af6b097db1..3e9af1b969 100644
--- a/custom_components/heatpump_optimizer/setpoint_check.py
+++ b/custom_components/heatpump_optimizer/setpoint_check.py
@@ -62,15 +62,23 @@ class ConfigNotices:
         issue_id: str,
         offending: object | None,
         placeholders: dict[str, str] | None = None,
+        translation_key: str | None = None,
     ) -> None:
-        """``offending`` is what is wrong now, or ``None`` when nothing is."""
+        """``offending`` is what is wrong now, or ``None`` when nothing is.
+
+        ``translation_key`` names a variant of the issue's text (default: the
+        issue id); the issue, and so its clearing, stays keyed by the id.
+        """
         if offending is None:
             clear_issue(hass, issue_id)
             self._raised.pop(issue_id, None)
             return
         if self._raised.get(issue_id) == offending:
             return
-        set_issue(hass, issue_id, True, persistent=True, placeholders=placeholders)
+        set_issue(
+            hass, issue_id, True, persistent=True, placeholders=placeholders,
+            translation_key=translation_key,
+        )
         self._raised[issue_id] = offending
 
 
diff --git a/custom_components/heatpump_optimizer/solve_gate.py b/custom_components/heatpump_optimizer/solve_gate.py
index ce54eac7b5..83cb44d1dd 100644
--- a/custom_components/heatpump_optimizer/solve_gate.py
+++ b/custom_components/heatpump_optimizer/solve_gate.py
@@ -193,4 +193,5 @@ async def async_optimize_now(coord: Any) -> str | None:
     if coord.last_update_success:
         return gate.reason
     key = getattr(coord.last_exception, "translation_key", None)
-    return "no_prices" if key == "tibber_fetch_failed" else "solve_failed"
+    # Every price-failure class keys under tibber_fetch_failed (#3798).
+    return "no_prices" if str(key).startswith("tibber_fetch_failed") else "solve_failed"
diff --git a/custom_components/heatpump_optimizer/store.py b/custom_components/heatpump_optimizer/store.py
index cd204c1bc5..addbae7d05 100644
--- a/custom_components/heatpump_optimizer/store.py
+++ b/custom_components/heatpump_optimizer/store.py
@@ -939,7 +939,9 @@ class QuarantiningStore(Store[_StorePayload]):
                 data = _sanitize(await super().async_load())
             except _DOWNGRADE:
                 _NEWER_ON_DISK.add(self._store_key)
-                self._surface_version("it was saved by a newer release than this one")
+                self._surface_version(
+                    "store_version_newer", "it was saved by a newer release than this one"
+                )
                 raise
             where = str(getattr(self, "key", None) or getattr(self, "_key", "store"))
             node = _tries().get(store_name(where) or "", {})
@@ -974,19 +976,19 @@ class QuarantiningStore(Store[_StorePayload]):
             _NEWER_ON_DISK.add(self._store_key)
         if old_major_version != self._major:
             self._surface_version(
-                f"it was saved at version {old_major_version} and this release reads {self._major}"
-            )
+                "store_version", f"it was saved at version {old_major_version} and this release reads "
+                f"{self._major}", stored=str(old_major_version), reads=str(self._major))
         raise NotImplementedError
 
-    def _surface_version(self, detail: str) -> None:
-        """A WARNING and a repair issue naming this store's unreadable version."""
+    def _surface_version(self, key: str, detail: str, **numbers: str) -> None:
+        """A WARNING (``detail``) and a ``key`` repair from ``numbers``, never the prose (#3798)."""
         where = str(getattr(self, "key", None) or getattr(self, "_key", "store"))
         _LOGGER.warning("%s: %s; no migration reads it, so its loader starts afresh", where, detail)
         create_issue(
             self._issue_hass, c.DOMAIN, f"store_version_{where}",
             is_fixable=False, severity=ir.IssueSeverity.WARNING,
-            translation_key="store_version",
-            translation_placeholders={"store": where, "detail": detail},
+            translation_key=key,
+            translation_placeholders={"store": where, **numbers},
         )
 
     async def async_save(self, data: Any) -> None:
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 8598f29147..cc42acd6fa 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -454,8 +454,23 @@
     "windows_empty_range": {
       "message": "Invalid time window: \"{token}\" starts and ends at the same time"
     },
-    "apply_schedule_comfort_band_violation": {
-      "message": "{violations}"
+    "comfort_band_min_above_target": {
+      "message": "A coldest acceptable temperature of {minimum} °C is above the {target} °C target. Contradictions in total: {count}."
+    },
+    "comfort_band_max_below_target": {
+      "message": "A warmest acceptable temperature of {maximum} °C is below the {target} °C target. Contradictions in total: {count}."
+    },
+    "comfort_band_night_above_day": {
+      "message": "A night-time comfort temperature of {night} °C is above the {day} °C daytime one. Contradictions in total: {count}."
+    },
+    "comfort_band_day_window_empty": {
+      "message": "The heating day would start at {start}:00 and end at {end}:00, leaving no daytime period at all. Contradictions in total: {count}."
+    },
+    "comfort_band_day_outside_band": {
+      "message": "A daytime comfort temperature of {value} °C is outside the {minimum}-{maximum} °C comfort band. Contradictions in total: {count}."
+    },
+    "comfort_band_night_outside_band": {
+      "message": "A night-time comfort temperature of {value} °C is outside the {minimum}-{maximum} °C comfort band. Contradictions in total: {count}."
     },
     "apply_schedule_dhw_min_no_deadband": {
       "message": "A hot water minimum of {minimum} °C leaves no deadband below the {setpoint} °C setpoint; it must be at most {ceiling} °C"
@@ -499,9 +514,6 @@
     "manual_plan_slot_beyond_window": {
       "message": "A slot starts at {start}, beyond the manual-plan window ({hours} hours from now)"
     },
-    "set_temperature_comfort_band_violation": {
-      "message": "{violations}"
-    },
     "run_optimization_no_prices": {
       "message": "The optimization did not run for {entry_ids}: fewer than four electricity price steps were available"
     },
@@ -548,13 +560,34 @@
       "message": "The optimization worker failed for {cycles} consecutive cycles; the last plan stays in effect"
     },
     "update_failed": {
-      "message": "Error updating data: {error}"
+      "message": "Error updating data; technical detail: {error}"
     },
     "tibber_auth_failed": {
-      "message": "Tibber refused the configured token; reauthenticate the integration: {error}"
+      "message": "Tibber refused the configured token (HTTP {status}); reauthenticate the integration."
     },
     "tibber_fetch_failed": {
-      "message": "Electricity prices could not be fetched: {error}"
+      "message": "Electricity prices could not be fetched; technical detail: {error}"
+    },
+    "tibber_fetch_failed_no_token": {
+      "message": "Electricity prices could not be fetched: no Tibber token is configured."
+    },
+    "tibber_fetch_failed_http_status": {
+      "message": "Electricity prices could not be fetched: the Tibber API answered with HTTP status {status}."
+    },
+    "tibber_fetch_failed_no_prices": {
+      "message": "Electricity prices could not be fetched: Tibber returned no usable prices."
+    },
+    "tibber_fetch_failed_no_homes": {
+      "message": "Electricity prices could not be fetched: the Tibber account has no home."
+    },
+    "tibber_fetch_failed_network": {
+      "message": "Electricity prices could not be fetched: Tibber could not be reached over the network."
+    },
+    "tibber_fetch_failed_entity_empty": {
+      "message": "Electricity prices could not be fetched: the price entity is empty."
+    },
+    "tibber_fetch_failed_entity_no_series": {
+      "message": "Electricity prices could not be fetched: the price entity publishes no today/tomorrow series."
     },
     "debug_collect_inactive": {
       "message": "No debug collection is running for Heat Pump Optimizer config entry \"{entry_id}\""
@@ -1915,7 +1948,35 @@
   "issues": {
     "price_feed_stale": {
       "title": "Electricity prices are outdated",
-      "description": "The price source did not deliver new prices ({error}). The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+      "description": "The price source did not deliver new prices (technical detail: {error}). The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_no_token": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: no Tibber token is configured. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_http_status": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: the Tibber API answered with HTTP status {status}. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_no_prices": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: Tibber returned no usable prices. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_no_homes": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: the Tibber account has no home. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_network": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: Tibber could not be reached over the network. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_entity_empty": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: the price entity is empty. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_entity_no_series": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: the price entity publishes no today/tomorrow series. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
     },
     "cop_degradation": {
       "title": "Heat pump efficiency has dropped",
@@ -1939,7 +2000,7 @@
     },
     "solve_worker_fallback": {
       "title": "Planning fell back to the slow in-process solver",
-      "description": "The separate solver process could not be used, so the optimization ran inside Home Assistant's own interpreter instead. The plan is correct, but the solve holds the interpreter lock while it runs, so Home Assistant may feel briefly unresponsive on each optimization. The cause reported was: {cause}. Please attach that line and the log to a report. This notice clears once a solve completes in the separate process again."
+      "description": "The separate solver process could not be used, so the optimization ran inside Home Assistant's own interpreter instead. The plan is correct, but the solve holds the interpreter lock while it runs, so Home Assistant may feel briefly unresponsive on each optimization. Reported cause, technical detail: {cause}. Please attach that line and the log to a report. This notice clears once a solve completes in the separate process again."
     },
     "floor_return_silent": {
       "title": "Floor return temperature sensor is not reporting",
@@ -2013,6 +2074,30 @@
       "title": "Your comfort temperatures contradict each other",
       "description": "The stored comfort settings cannot all be satisfied at once: {problem}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
     },
+    "comfort_band_contradiction_min_above_target": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "A coldest acceptable temperature of {minimum} °C is above the {target} °C target. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
+    "comfort_band_contradiction_max_below_target": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "A warmest acceptable temperature of {maximum} °C is below the {target} °C target. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
+    "comfort_band_contradiction_night_above_day": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "A night-time comfort temperature of {night} °C is above the {day} °C daytime one. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
+    "comfort_band_contradiction_day_window_empty": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "The heating day would start at {start}:00 and end at {end}:00, leaving no daytime period at all. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
+    "comfort_band_contradiction_day_outside_band": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "A daytime comfort temperature of {value} °C is outside the {minimum}-{maximum} °C comfort band. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
+    "comfort_band_contradiction_night_outside_band": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "A night-time comfort temperature of {value} °C is outside the {minimum}-{maximum} °C comfort band. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
     "dhw_setpoint_below_disinfection": {
       "title": "The heat pump's hot water set-point is below the configured temperature",
       "fix_flow": {
@@ -2043,11 +2128,15 @@
     },
     "pump_write_ignored": {
       "title": "The heat pump does not hold a setting the optimizer wrote",
-      "description": "The optimizer wrote a value to the heat pump and wrote it again, and the pump still reads something else: {detail}. While Optimizer active is on, the optimizer is the pump's only writer: it sends the value again every five minutes, and this notice clears as soon as the pump holds it. To change the pump by hand, turn Optimizer active off first. If nobody changed it, check that the pump's entity accepts the value (its range, the cloud connection, the local key, write permissions)."
+      "description": "The optimizer wrote a value to the heat pump and wrote it again, and the pump still reads something else: {entity} reads {observed}, set by the optimizer to {value}. While Optimizer active is on, the optimizer is the pump's only writer: it sends the value again every five minutes, and this notice clears as soon as the pump holds it. To change the pump by hand, turn Optimizer active off first. If nobody changed it, check that the pump's entity accepts the value (its range, the cloud connection, the local key, write permissions)."
     },
     "store_version": {
       "title": "Stored learning could not be read",
-      "description": "The optimizer's stored data {store} cannot be read: {detail}. This release has no migration for it, so that part of what it had learned starts again from defaults. This happens after installing an older version over a newer one, or a newer one that changed how the data is stored. Nothing needs to be done for the optimizer to keep running. If the data was saved by a newer version, it is left as it is and this version saves nothing over it: reinstall the newer version to get it back, or, to keep this version, delete the file {store} in the .storage folder and restart."
+      "description": "The optimizer's stored data {store} cannot be read: it was saved at version {stored} and this release reads {reads}. This release has no migration for it, so that part of what it had learned starts again from defaults. This happens after installing an older version over a newer one, or a newer one that changed how the data is stored. Nothing needs to be done for the optimizer to keep running. If the data was saved by a newer version, it is left as it is and this version saves nothing over it: reinstall the newer version to get it back, or, to keep this version, delete the file {store} in the .storage folder and restart."
+    },
+    "store_version_newer": {
+      "title": "Stored learning could not be read",
+      "description": "The optimizer's stored data {store} cannot be read: it was saved by a newer release than this one. This release has no migration for it, so that part of what it had learned starts again from defaults. This happens after installing an older version over a newer one, or a newer one that changed how the data is stored. Nothing needs to be done for the optimizer to keep running. If the data was saved by a newer version, it is left as it is and this version saves nothing over it: reinstall the newer version to get it back, or, to keep this version, delete the file {store} in the .storage folder and restart."
     },
     "quiet_silent_not_enforced": {
       "title": "Silent windows are not enforced",
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 03a6c92ffe..d06c42093a 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -454,8 +454,23 @@
     "windows_empty_range": {
       "message": "Ungültiges Zeitfenster: „{token}“ beginnt und endet zur selben Zeit"
     },
-    "apply_schedule_comfort_band_violation": {
-      "message": "{violations}"
+    "comfort_band_min_above_target": {
+      "message": "Eine kälteste zulässige Temperatur von {minimum} °C liegt über dem Zielwert von {target} °C. Widersprüche insgesamt: {count}."
+    },
+    "comfort_band_max_below_target": {
+      "message": "Eine wärmste zulässige Temperatur von {maximum} °C liegt unter dem Zielwert von {target} °C. Widersprüche insgesamt: {count}."
+    },
+    "comfort_band_night_above_day": {
+      "message": "Eine nächtliche Komforttemperatur von {night} °C liegt über der Tagestemperatur von {day} °C. Widersprüche insgesamt: {count}."
+    },
+    "comfort_band_day_window_empty": {
+      "message": "Der Heiztag würde um {start}:00 beginnen und um {end}:00 enden, sodass kein Tageszeitraum bleibt. Widersprüche insgesamt: {count}."
+    },
+    "comfort_band_day_outside_band": {
+      "message": "Eine Tages-Komforttemperatur von {value} °C liegt außerhalb des Komfortbereichs von {minimum}-{maximum} °C. Widersprüche insgesamt: {count}."
+    },
+    "comfort_band_night_outside_band": {
+      "message": "Eine nächtliche Komforttemperatur von {value} °C liegt außerhalb des Komfortbereichs von {minimum}-{maximum} °C. Widersprüche insgesamt: {count}."
     },
     "apply_schedule_dhw_min_no_deadband": {
       "message": "Ein Warmwasser-Minimum von {minimum} °C lässt keine Hysterese unterhalb des Sollwerts von {setpoint} °C; es darf höchstens {ceiling} °C betragen"
@@ -499,9 +514,6 @@
     "manual_plan_slot_beyond_window": {
       "message": "Ein Zeitfenster beginnt um {start}, jenseits des Fensters des manuellen Plans ({hours} Stunden ab jetzt)"
     },
-    "set_temperature_comfort_band_violation": {
-      "message": "{violations}"
-    },
     "run_optimization_no_prices": {
       "message": "Die Optimierung wurde für {entry_ids} nicht ausgeführt: Es waren weniger als vier Strompreisintervalle verfügbar"
     },
@@ -548,13 +560,34 @@
       "message": "Der Optimierungs-Worker ist in {cycles} aufeinanderfolgenden Zyklen fehlgeschlagen; der letzte Plan bleibt in Kraft"
     },
     "update_failed": {
-      "message": "Fehler beim Aktualisieren der Daten: {error}"
+      "message": "Fehler beim Aktualisieren der Daten; technisches Detail: {error}"
     },
     "tibber_auth_failed": {
-      "message": "Tibber hat das konfigurierte Token abgelehnt; authentifiziere die Integration erneut: {error}"
+      "message": "Tibber hat das konfigurierte Token abgelehnt (HTTP {status}); authentifiziere die Integration erneut."
     },
     "tibber_fetch_failed": {
-      "message": "Die Strompreise konnten nicht abgerufen werden: {error}"
+      "message": "Die Strompreise konnten nicht abgerufen werden; technisches Detail: {error}"
+    },
+    "tibber_fetch_failed_no_token": {
+      "message": "Die Strompreise konnten nicht abgerufen werden: Es ist kein Tibber-Token konfiguriert."
+    },
+    "tibber_fetch_failed_http_status": {
+      "message": "Die Strompreise konnten nicht abgerufen werden: Die Tibber-API antwortete mit HTTP-Status {status}."
+    },
+    "tibber_fetch_failed_no_prices": {
+      "message": "Die Strompreise konnten nicht abgerufen werden: Tibber hat keine verwendbaren Preise geliefert."
+    },
+    "tibber_fetch_failed_no_homes": {
+      "message": "Die Strompreise konnten nicht abgerufen werden: Das Tibber-Konto enthält kein Zuhause."
+    },
+    "tibber_fetch_failed_network": {
+      "message": "Die Strompreise konnten nicht abgerufen werden: Tibber war über das Netzwerk nicht erreichbar."
+    },
+    "tibber_fetch_failed_entity_empty": {
+      "message": "Die Strompreise konnten nicht abgerufen werden: Die Preis-Entität ist leer."
+    },
+    "tibber_fetch_failed_entity_no_series": {
+      "message": "Die Strompreise konnten nicht abgerufen werden: Die Preis-Entität veröffentlicht keine Reihe für heute oder morgen."
     },
     "debug_collect_inactive": {
       "message": "Für den Konfigurationseintrag „{entry_id}“ von Heat Pump Optimizer läuft keine Debug-Erfassung"
@@ -1915,7 +1948,35 @@
   "issues": {
     "price_feed_stale": {
       "title": "Strompreise sind veraltet",
-      "description": "Die Preisquelle hat keine neuen Preise geliefert ({error}). Der Optimierer plant mit den zuletzt veröffentlichten Preisen weiter, die den aktuellen Zeitpunkt noch abdecken. Sind sie aufgebraucht, wird der Optimierer nicht verfügbar, bis wieder Preise ankommen. Dieser Hinweis verschwindet von selbst, sobald ein Abruf gelingt."
+      "description": "Die Preisquelle hat keine neuen Preise geliefert (technisches Detail: {error}). Der Optimierer plant mit den zuletzt veröffentlichten Preisen weiter, die den aktuellen Zeitpunkt noch abdecken. Sind sie aufgebraucht, wird der Optimierer nicht verfügbar, bis wieder Preise ankommen. Dieser Hinweis verschwindet von selbst, sobald ein Abruf gelingt."
+    },
+    "price_feed_stale_no_token": {
+      "title": "Strompreise sind veraltet",
+      "description": "Die Preisquelle hat keine neuen Preise geliefert: Es ist kein Tibber-Token konfiguriert. Der Optimierer plant mit den zuletzt veröffentlichten Preisen weiter, die den aktuellen Zeitpunkt noch abdecken. Sind sie aufgebraucht, wird der Optimierer nicht verfügbar, bis wieder Preise ankommen. Dieser Hinweis verschwindet von selbst, sobald ein Abruf gelingt."
+    },
+    "price_feed_stale_http_status": {
+      "title": "Strompreise sind veraltet",
+      "description": "Die Preisquelle hat keine neuen Preise geliefert: Die Tibber-API antwortete mit HTTP-Status {status}. Der Optimierer plant mit den zuletzt veröffentlichten Preisen weiter, die den aktuellen Zeitpunkt noch abdecken. Sind sie aufgebraucht, wird der Optimierer nicht verfügbar, bis wieder Preise ankommen. Dieser Hinweis verschwindet von selbst, sobald ein Abruf gelingt."
+    },
+    "price_feed_stale_no_prices": {
+      "title": "Strompreise sind veraltet",
+      "description": "Die Preisquelle hat keine neuen Preise geliefert: Tibber hat keine verwendbaren Preise geliefert. Der Optimierer plant mit den zuletzt veröffentlichten Preisen weiter, die den aktuellen Zeitpunkt noch abdecken. Sind sie aufgebraucht, wird der Optimierer nicht verfügbar, bis wieder Preise ankommen. Dieser Hinweis verschwindet von selbst, sobald ein Abruf gelingt."
+    },
+    "price_feed_stale_no_homes": {
+      "title": "Strompreise sind veraltet",
+      "description": "Die Preisquelle hat keine neuen Preise geliefert: Das Tibber-Konto enthält kein Zuhause. Der Optimierer plant mit den zuletzt veröffentlichten Preisen weiter, die den aktuellen Zeitpunkt noch abdecken. Sind sie aufgebraucht, wird der Optimierer nicht verfügbar, bis wieder Preise ankommen. Dieser Hinweis verschwindet von selbst, sobald ein Abruf gelingt."
+    },
+    "price_feed_stale_network": {
+      "title": "Strompreise sind veraltet",
+      "description": "Die Preisquelle hat keine neuen Preise geliefert: Tibber war über das Netzwerk nicht erreichbar. Der Optimierer plant mit den zuletzt veröffentlichten Preisen weiter, die den aktuellen Zeitpunkt noch abdecken. Sind sie aufgebraucht, wird der Optimierer nicht verfügbar, bis wieder Preise ankommen. Dieser Hinweis verschwindet von selbst, sobald ein Abruf gelingt."
+    },
+    "price_feed_stale_entity_empty": {
+      "title": "Strompreise sind veraltet",
+      "description": "Die Preisquelle hat keine neuen Preise geliefert: Die Preis-Entität ist leer. Der Optimierer plant mit den zuletzt veröffentlichten Preisen weiter, die den aktuellen Zeitpunkt noch abdecken. Sind sie aufgebraucht, wird der Optimierer nicht verfügbar, bis wieder Preise ankommen. Dieser Hinweis verschwindet von selbst, sobald ein Abruf gelingt."
+    },
+    "price_feed_stale_entity_no_series": {
+      "title": "Strompreise sind veraltet",
+      "description": "Die Preisquelle hat keine neuen Preise geliefert: Die Preis-Entität veröffentlicht keine Reihe für heute oder morgen. Der Optimierer plant mit den zuletzt veröffentlichten Preisen weiter, die den aktuellen Zeitpunkt noch abdecken. Sind sie aufgebraucht, wird der Optimierer nicht verfügbar, bis wieder Preise ankommen. Dieser Hinweis verschwindet von selbst, sobald ein Abruf gelingt."
     },
     "cop_degradation": {
       "title": "Effizienz der Wärmepumpe ist gesunken",
@@ -1939,7 +2000,7 @@
     },
     "solve_worker_fallback": {
       "title": "Die Planung ist auf den langsamen prozessinternen Solver zurückgefallen",
-      "description": "Der separate Solver-Prozess konnte nicht verwendet werden, daher lief die Optimierung stattdessen im eigenen Interpreter von Home Assistant. Der Plan ist korrekt, aber die Berechnung hält während ihrer Laufzeit die Interpreter-Sperre, sodass Home Assistant bei jeder Optimierung kurz träge wirken kann. Als Ursache wurde gemeldet: {cause}. Bitte füge diese Zeile und das Protokoll einem Bericht bei. Dieser Hinweis verschwindet, sobald eine Berechnung wieder im separaten Prozess abgeschlossen wird."
+      "description": "Der separate Solver-Prozess konnte nicht verwendet werden, daher lief die Optimierung stattdessen im eigenen Interpreter von Home Assistant. Der Plan ist korrekt, aber die Berechnung hält während ihrer Laufzeit die Interpreter-Sperre, sodass Home Assistant bei jeder Optimierung kurz träge wirken kann. Gemeldete Ursache, technisches Detail: {cause}. Bitte füge diese Zeile und das Protokoll einem Bericht bei. Dieser Hinweis verschwindet, sobald eine Berechnung wieder im separaten Prozess abgeschlossen wird."
     },
     "floor_return_silent": {
       "title": "Der Sensor für die Fußboden-Rücklauftemperatur meldet nichts",
@@ -2013,6 +2074,30 @@
       "title": "Deine Komforttemperaturen widersprechen sich",
       "description": "Die gespeicherten Komforteinstellungen lassen sich nicht alle gleichzeitig erfüllen: {problem}. Bis Version 5.1.7 reichte der Temperaturregler der Thermostatkarte ein Grad über die wärmste zulässige Temperatur hinaus und speicherte, was er bekam, sodass ein einziger Tipp auf die oberste Stufe einen Zielwert über der Obergrenze ablegen konnte. Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, nur in dauerhafter leichter Verletzung eines Bereichs, den er nie erfüllen kann. Auch wurde nichts für dich geändert: Welcher der beiden Werte falsch ist, musst du entscheiden. Korrigiere sie in den Temperaturoptionen, dann verschwindet dieser Hinweis im nächsten Zyklus."
     },
+    "comfort_band_contradiction_min_above_target": {
+      "title": "Deine Komforttemperaturen widersprechen sich",
+      "description": "Eine kälteste zulässige Temperatur von {minimum} °C liegt über dem Zielwert von {target} °C. Widersprüche insgesamt: {count}. Bis Version 5.1.7 reichte der Temperaturregler der Thermostatkarte ein Grad über die wärmste zulässige Temperatur hinaus und speicherte, was er bekam, sodass ein einziger Tipp auf die oberste Stufe einen Zielwert über der Obergrenze ablegen konnte. Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, nur in dauerhafter leichter Verletzung eines Bereichs, den er nie erfüllen kann. Auch wurde nichts für dich geändert: Welcher der beiden Werte falsch ist, musst du entscheiden. Korrigiere sie in den Temperaturoptionen, dann verschwindet dieser Hinweis im nächsten Zyklus."
+    },
+    "comfort_band_contradiction_max_below_target": {
+      "title": "Deine Komforttemperaturen widersprechen sich",
+      "description": "Eine wärmste zulässige Temperatur von {maximum} °C liegt unter dem Zielwert von {target} °C. Widersprüche insgesamt: {count}. Bis Version 5.1.7 reichte der Temperaturregler der Thermostatkarte ein Grad über die wärmste zulässige Temperatur hinaus und speicherte, was er bekam, sodass ein einziger Tipp auf die oberste Stufe einen Zielwert über der Obergrenze ablegen konnte. Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, nur in dauerhafter leichter Verletzung eines Bereichs, den er nie erfüllen kann. Auch wurde nichts für dich geändert: Welcher der beiden Werte falsch ist, musst du entscheiden. Korrigiere sie in den Temperaturoptionen, dann verschwindet dieser Hinweis im nächsten Zyklus."
+    },
+    "comfort_band_contradiction_night_above_day": {
+      "title": "Deine Komforttemperaturen widersprechen sich",
+      "description": "Eine nächtliche Komforttemperatur von {night} °C liegt über der Tagestemperatur von {day} °C. Widersprüche insgesamt: {count}. Bis Version 5.1.7 reichte der Temperaturregler der Thermostatkarte ein Grad über die wärmste zulässige Temperatur hinaus und speicherte, was er bekam, sodass ein einziger Tipp auf die oberste Stufe einen Zielwert über der Obergrenze ablegen konnte. Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, nur in dauerhafter leichter Verletzung eines Bereichs, den er nie erfüllen kann. Auch wurde nichts für dich geändert: Welcher der beiden Werte falsch ist, musst du entscheiden. Korrigiere sie in den Temperaturoptionen, dann verschwindet dieser Hinweis im nächsten Zyklus."
+    },
+    "comfort_band_contradiction_day_window_empty": {
+      "title": "Deine Komforttemperaturen widersprechen sich",
+      "description": "Der Heiztag würde um {start}:00 beginnen und um {end}:00 enden, sodass kein Tageszeitraum bleibt. Widersprüche insgesamt: {count}. Bis Version 5.1.7 reichte der Temperaturregler der Thermostatkarte ein Grad über die wärmste zulässige Temperatur hinaus und speicherte, was er bekam, sodass ein einziger Tipp auf die oberste Stufe einen Zielwert über der Obergrenze ablegen konnte. Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, nur in dauerhafter leichter Verletzung eines Bereichs, den er nie erfüllen kann. Auch wurde nichts für dich geändert: Welcher der beiden Werte falsch ist, musst du entscheiden. Korrigiere sie in den Temperaturoptionen, dann verschwindet dieser Hinweis im nächsten Zyklus."
+    },
+    "comfort_band_contradiction_day_outside_band": {
+      "title": "Deine Komforttemperaturen widersprechen sich",
+      "description": "Eine Tages-Komforttemperatur von {value} °C liegt außerhalb des Komfortbereichs von {minimum}-{maximum} °C. Widersprüche insgesamt: {count}. Bis Version 5.1.7 reichte der Temperaturregler der Thermostatkarte ein Grad über die wärmste zulässige Temperatur hinaus und speicherte, was er bekam, sodass ein einziger Tipp auf die oberste Stufe einen Zielwert über der Obergrenze ablegen konnte. Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, nur in dauerhafter leichter Verletzung eines Bereichs, den er nie erfüllen kann. Auch wurde nichts für dich geändert: Welcher der beiden Werte falsch ist, musst du entscheiden. Korrigiere sie in den Temperaturoptionen, dann verschwindet dieser Hinweis im nächsten Zyklus."
+    },
+    "comfort_band_contradiction_night_outside_band": {
+      "title": "Deine Komforttemperaturen widersprechen sich",
+      "description": "Eine nächtliche Komforttemperatur von {value} °C liegt außerhalb des Komfortbereichs von {minimum}-{maximum} °C. Widersprüche insgesamt: {count}. Bis Version 5.1.7 reichte der Temperaturregler der Thermostatkarte ein Grad über die wärmste zulässige Temperatur hinaus und speicherte, was er bekam, sodass ein einziger Tipp auf die oberste Stufe einen Zielwert über der Obergrenze ablegen konnte. Nichts ist kaputt – der Optimierer bepreist diese Grenzen, statt sie zu erzwingen, der Plan läuft also weiter, nur in dauerhafter leichter Verletzung eines Bereichs, den er nie erfüllen kann. Auch wurde nichts für dich geändert: Welcher der beiden Werte falsch ist, musst du entscheiden. Korrigiere sie in den Temperaturoptionen, dann verschwindet dieser Hinweis im nächsten Zyklus."
+    },
     "dhw_setpoint_below_disinfection": {
       "title": "Der Warmwasser-Sollwert der Wärmepumpe liegt unter der konfigurierten Temperatur",
       "fix_flow": {
@@ -2043,11 +2128,15 @@
     },
     "pump_write_ignored": {
       "title": "Die Wärmepumpe behält eine vom Optimierer geschriebene Einstellung nicht bei",
-      "description": "Der Optimierer hat einen Wert in die Wärmepumpe geschrieben und ein weiteres Mal geschrieben, doch die Pumpe zeigt weiterhin etwas anderes an: {detail}. Solange „Optimierer aktiv“ eingeschaltet ist, ist der Optimierer der einzige Schreiber der Pumpe: Er sendet den Wert alle fünf Minuten erneut, und dieser Hinweis verschwindet, sobald die Pumpe ihn hält. Um die Pumpe von Hand zu ändern, schalte zuerst „Optimierer aktiv“ aus. Hat niemand etwas geändert, prüfe, ob die Entität der Pumpe den Wert akzeptiert (Bereich, Cloud-Verbindung, lokaler Schlüssel, Schreibrechte)."
+      "description": "Der Optimierer hat einen Wert in die Wärmepumpe geschrieben und ein weiteres Mal geschrieben, doch die Pumpe zeigt weiterhin etwas anderes an: {entity} zeigt {observed}, vom Optimierer gesetzt: {value}. Solange „Optimierer aktiv“ eingeschaltet ist, ist der Optimierer der einzige Schreiber der Pumpe: Er sendet den Wert alle fünf Minuten erneut, und dieser Hinweis verschwindet, sobald die Pumpe ihn hält. Um die Pumpe von Hand zu ändern, schalte zuerst „Optimierer aktiv“ aus. Hat niemand etwas geändert, prüfe, ob die Entität der Pumpe den Wert akzeptiert (Bereich, Cloud-Verbindung, lokaler Schlüssel, Schreibrechte)."
     },
     "store_version": {
       "title": "Gespeicherte Lerndaten konnten nicht gelesen werden",
-      "description": "Die gespeicherten Daten {store} des Optimierers können nicht gelesen werden: {detail}. Diese Version hat dafür keine Migration, daher beginnt dieser Teil des Gelernten wieder bei den Standardwerten. Das passiert, wenn eine ältere Version über eine neuere installiert wird oder eine neuere, die das Speicherformat geändert hat. Damit der Optimierer weiterläuft, ist nichts zu tun. Wurden die Daten von einer neueren Version gespeichert, bleiben sie unverändert und diese Version überschreibt nichts: Installiere die neuere Version erneut, um sie zurückzubekommen, oder lösche, um diese Version zu behalten, die Datei {store} im Ordner .storage und starte neu."
+      "description": "Die gespeicherten Daten {store} des Optimierers können nicht gelesen werden: Sie wurden in Version {stored} gespeichert, und diese Version liest {reads}. Diese Version hat dafür keine Migration, daher beginnt dieser Teil des Gelernten wieder bei den Standardwerten. Das passiert, wenn eine ältere Version über eine neuere installiert wird oder eine neuere, die das Speicherformat geändert hat. Damit der Optimierer weiterläuft, ist nichts zu tun. Wurden die Daten von einer neueren Version gespeichert, bleiben sie unverändert und diese Version überschreibt nichts: Installiere die neuere Version erneut, um sie zurückzubekommen, oder lösche, um diese Version zu behalten, die Datei {store} im Ordner .storage und starte neu."
+    },
+    "store_version_newer": {
+      "title": "Gespeicherte Lerndaten konnten nicht gelesen werden",
+      "description": "Die gespeicherten Daten {store} des Optimierers können nicht gelesen werden: Sie wurden von einer neueren Version als dieser gespeichert. Diese Version hat dafür keine Migration, daher beginnt dieser Teil des Gelernten wieder bei den Standardwerten. Das passiert, wenn eine ältere Version über eine neuere installiert wird oder eine neuere, die das Speicherformat geändert hat. Damit der Optimierer weiterläuft, ist nichts zu tun. Wurden die Daten von einer neueren Version gespeichert, bleiben sie unverändert und diese Version überschreibt nichts: Installiere die neuere Version erneut, um sie zurückzubekommen, oder lösche, um diese Version zu behalten, die Datei {store} im Ordner .storage und starte neu."
     },
     "quiet_silent_not_enforced": {
       "title": "Ruhezeiten werden nicht durchgesetzt",
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 8598f29147..cc42acd6fa 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -454,8 +454,23 @@
     "windows_empty_range": {
       "message": "Invalid time window: \"{token}\" starts and ends at the same time"
     },
-    "apply_schedule_comfort_band_violation": {
-      "message": "{violations}"
+    "comfort_band_min_above_target": {
+      "message": "A coldest acceptable temperature of {minimum} °C is above the {target} °C target. Contradictions in total: {count}."
+    },
+    "comfort_band_max_below_target": {
+      "message": "A warmest acceptable temperature of {maximum} °C is below the {target} °C target. Contradictions in total: {count}."
+    },
+    "comfort_band_night_above_day": {
+      "message": "A night-time comfort temperature of {night} °C is above the {day} °C daytime one. Contradictions in total: {count}."
+    },
+    "comfort_band_day_window_empty": {
+      "message": "The heating day would start at {start}:00 and end at {end}:00, leaving no daytime period at all. Contradictions in total: {count}."
+    },
+    "comfort_band_day_outside_band": {
+      "message": "A daytime comfort temperature of {value} °C is outside the {minimum}-{maximum} °C comfort band. Contradictions in total: {count}."
+    },
+    "comfort_band_night_outside_band": {
+      "message": "A night-time comfort temperature of {value} °C is outside the {minimum}-{maximum} °C comfort band. Contradictions in total: {count}."
     },
     "apply_schedule_dhw_min_no_deadband": {
       "message": "A hot water minimum of {minimum} °C leaves no deadband below the {setpoint} °C setpoint; it must be at most {ceiling} °C"
@@ -499,9 +514,6 @@
     "manual_plan_slot_beyond_window": {
       "message": "A slot starts at {start}, beyond the manual-plan window ({hours} hours from now)"
     },
-    "set_temperature_comfort_band_violation": {
-      "message": "{violations}"
-    },
     "run_optimization_no_prices": {
       "message": "The optimization did not run for {entry_ids}: fewer than four electricity price steps were available"
     },
@@ -548,13 +560,34 @@
       "message": "The optimization worker failed for {cycles} consecutive cycles; the last plan stays in effect"
     },
     "update_failed": {
-      "message": "Error updating data: {error}"
+      "message": "Error updating data; technical detail: {error}"
     },
     "tibber_auth_failed": {
-      "message": "Tibber refused the configured token; reauthenticate the integration: {error}"
+      "message": "Tibber refused the configured token (HTTP {status}); reauthenticate the integration."
     },
     "tibber_fetch_failed": {
-      "message": "Electricity prices could not be fetched: {error}"
+      "message": "Electricity prices could not be fetched; technical detail: {error}"
+    },
+    "tibber_fetch_failed_no_token": {
+      "message": "Electricity prices could not be fetched: no Tibber token is configured."
+    },
+    "tibber_fetch_failed_http_status": {
+      "message": "Electricity prices could not be fetched: the Tibber API answered with HTTP status {status}."
+    },
+    "tibber_fetch_failed_no_prices": {
+      "message": "Electricity prices could not be fetched: Tibber returned no usable prices."
+    },
+    "tibber_fetch_failed_no_homes": {
+      "message": "Electricity prices could not be fetched: the Tibber account has no home."
+    },
+    "tibber_fetch_failed_network": {
+      "message": "Electricity prices could not be fetched: Tibber could not be reached over the network."
+    },
+    "tibber_fetch_failed_entity_empty": {
+      "message": "Electricity prices could not be fetched: the price entity is empty."
+    },
+    "tibber_fetch_failed_entity_no_series": {
+      "message": "Electricity prices could not be fetched: the price entity publishes no today/tomorrow series."
     },
     "debug_collect_inactive": {
       "message": "No debug collection is running for Heat Pump Optimizer config entry \"{entry_id}\""
@@ -1915,7 +1948,35 @@
   "issues": {
     "price_feed_stale": {
       "title": "Electricity prices are outdated",
-      "description": "The price source did not deliver new prices ({error}). The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+      "description": "The price source did not deliver new prices (technical detail: {error}). The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_no_token": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: no Tibber token is configured. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_http_status": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: the Tibber API answered with HTTP status {status}. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_no_prices": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: Tibber returned no usable prices. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_no_homes": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: the Tibber account has no home. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_network": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: Tibber could not be reached over the network. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_entity_empty": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: the price entity is empty. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
+    },
+    "price_feed_stale_entity_no_series": {
+      "title": "Electricity prices are outdated",
+      "description": "The price source did not deliver new prices: the price entity publishes no today/tomorrow series. The optimizer keeps planning on the last published prices, which still cover the current time. Once they run out, the optimizer becomes unavailable until prices arrive again. This notice clears itself as soon as a fetch succeeds."
     },
     "cop_degradation": {
       "title": "Heat pump efficiency has dropped",
@@ -1939,7 +2000,7 @@
     },
     "solve_worker_fallback": {
       "title": "Planning fell back to the slow in-process solver",
-      "description": "The separate solver process could not be used, so the optimization ran inside Home Assistant's own interpreter instead. The plan is correct, but the solve holds the interpreter lock while it runs, so Home Assistant may feel briefly unresponsive on each optimization. The cause reported was: {cause}. Please attach that line and the log to a report. This notice clears once a solve completes in the separate process again."
+      "description": "The separate solver process could not be used, so the optimization ran inside Home Assistant's own interpreter instead. The plan is correct, but the solve holds the interpreter lock while it runs, so Home Assistant may feel briefly unresponsive on each optimization. Reported cause, technical detail: {cause}. Please attach that line and the log to a report. This notice clears once a solve completes in the separate process again."
     },
     "floor_return_silent": {
       "title": "Floor return temperature sensor is not reporting",
@@ -2013,6 +2074,30 @@
       "title": "Your comfort temperatures contradict each other",
       "description": "The stored comfort settings cannot all be satisfied at once: {problem}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
     },
+    "comfort_band_contradiction_min_above_target": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "A coldest acceptable temperature of {minimum} °C is above the {target} °C target. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
+    "comfort_band_contradiction_max_below_target": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "A warmest acceptable temperature of {maximum} °C is below the {target} °C target. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
+    "comfort_band_contradiction_night_above_day": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "A night-time comfort temperature of {night} °C is above the {day} °C daytime one. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
+    "comfort_band_contradiction_day_window_empty": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "The heating day would start at {start}:00 and end at {end}:00, leaving no daytime period at all. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
+    "comfort_band_contradiction_day_outside_band": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "A daytime comfort temperature of {value} °C is outside the {minimum}-{maximum} °C comfort band. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
+    "comfort_band_contradiction_night_outside_band": {
+      "title": "Your comfort temperatures contradict each other",
+      "description": "A night-time comfort temperature of {value} °C is outside the {minimum}-{maximum} °C comfort band. Contradictions in total: {count}. Until version 5.1.7 the thermostat card's temperature slider ran one degree past the warmest acceptable temperature and saved whatever it was given, so a single tap on its top notch could store a target above the ceiling. Nothing is broken — the optimizer prices these bounds rather than enforcing them, so the plan keeps running, just in permanent slight violation of a band it can never satisfy. Nothing has been changed for you either: which of the two numbers is the wrong one is yours to say. Correct them under the temperature options and this notice clears on the next cycle."
+    },
     "dhw_setpoint_below_disinfection": {
       "title": "The heat pump's hot water set-point is below the configured temperature",
       "fix_flow": {
@@ -2043,11 +2128,15 @@
     },
     "pump_write_ignored": {
       "title": "The heat pump does not hold a setting the optimizer wrote",
-      "description": "The optimizer wrote a value to the heat pump and wrote it again, and the pump still reads something else: {detail}. While Optimizer active is on, the optimizer is the pump's only writer: it sends the value again every five minutes, and this notice clears as soon as the pump holds it. To change the pump by hand, turn Optimizer active off first. If nobody changed it, check that the pump's entity accepts the value (its range, the cloud connection, the local key, write permissions)."
+      "description": "The optimizer wrote a value to the heat pump and wrote it again, and the pump still reads something else: {entity} reads {observed}, set by the optimizer to {value}. While Optimizer active is on, the optimizer is the pump's only writer: it sends the value again every five minutes, and this notice clears as soon as the pump holds it. To change the pump by hand, turn Optimizer active off first. If nobody changed it, check that the pump's entity accepts the value (its range, the cloud connection, the local key, write permissions)."
     },
     "store_version": {
       "title": "Stored learning could not be read",
-      "description": "The optimizer's stored data {store} cannot be read: {detail}. This release has no migration for it, so that part of what it had learned starts again from defaults. This happens after installing an older version over a newer one, or a newer one that changed how the data is stored. Nothing needs to be done for the optimizer to keep running. If the data was saved by a newer version, it is left as it is and this version saves nothing over it: reinstall the newer version to get it back, or, to keep this version, delete the file {store} in the .storage folder and restart."
+      "description": "The optimizer's stored data {store} cannot be read: it was saved at version {stored} and this release reads {reads}. This release has no migration for it, so that part of what it had learned starts again from defaults. This happens after installing an older version over a newer one, or a newer one that changed how the data is stored. Nothing needs to be done for the optimizer to keep running. If the data was saved by a newer version, it is left as it is and this version saves nothing over it: reinstall the newer version to get it back, or, to keep this version, delete the file {store} in the .storage folder and restart."
+    },
+    "store_version_newer": {
+      "title": "Stored learning could not be read",
+      "description": "The optimizer's stored data {store} cannot be read: it was saved by a newer release than this one. This release has no migration for it, so that part of what it had learned starts again from defaults. This happens after installing an older version over a newer one, or a newer one that changed how the data is stored. Nothing needs to be done for the optimizer to keep running. If the data was saved by a newer version, it is left as it is and this version saves nothing over it: reinstall the newer version to get it back, or, to keep this version, delete the file {store} in the .storage folder and restart."
     },
     "quiet_silent_not_enforced": {
       "title": "Silent windows are not enforced",
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index b4a6040213..8fe1f3531a 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -454,8 +454,23 @@
     "windows_empty_range": {
       "message": "Ogiltigt tidsfönster: \"{token}\" börjar och slutar på samma tid"
     },
-    "apply_schedule_comfort_band_violation": {
-      "message": "{violations}"
+    "comfort_band_min_above_target": {
+      "message": "En lägsta acceptabla temperatur på {minimum} °C ligger över måltemperaturen {target} °C. Motsägelser totalt: {count}."
+    },
+    "comfort_band_max_below_target": {
+      "message": "En högsta acceptabla temperatur på {maximum} °C ligger under måltemperaturen {target} °C. Motsägelser totalt: {count}."
+    },
+    "comfort_band_night_above_day": {
+      "message": "En nattkomforttemperatur på {night} °C ligger över dagtemperaturen {day} °C. Motsägelser totalt: {count}."
+    },
+    "comfort_band_day_window_empty": {
+      "message": "Uppvärmningsdagen skulle börja {start}:00 och sluta {end}:00, vilket inte lämnar någon dagperiod alls. Motsägelser totalt: {count}."
+    },
+    "comfort_band_day_outside_band": {
+      "message": "En dagkomforttemperatur på {value} °C ligger utanför komfortintervallet {minimum}-{maximum} °C. Motsägelser totalt: {count}."
+    },
+    "comfort_band_night_outside_band": {
+      "message": "En nattkomforttemperatur på {value} °C ligger utanför komfortintervallet {minimum}-{maximum} °C. Motsägelser totalt: {count}."
     },
     "apply_schedule_dhw_min_no_deadband": {
       "message": "Ett varmvattenminimum på {minimum} °C lämnar inget arbetsband under börvärdet {setpoint} °C; det måste vara högst {ceiling} °C"
@@ -499,9 +514,6 @@
     "manual_plan_slot_beyond_window": {
       "message": "Ett pass börjar {start}, bortom den manuella planens fönster ({hours} timmar från nu)"
     },
-    "set_temperature_comfort_band_violation": {
-      "message": "{violations}"
-    },
     "run_optimization_no_prices": {
       "message": "Optimeringen kördes inte för {entry_ids}: det fanns färre än fyra elprissteg tillgängliga"
     },
@@ -548,13 +560,34 @@
       "message": "Optimeringsprocessen misslyckades {cycles} cykler i rad; den senaste planen gäller fortfarande"
     },
     "update_failed": {
-      "message": "Fel vid uppdatering av data: {error}"
+      "message": "Fel vid uppdatering av data; teknisk detalj: {error}"
     },
     "tibber_auth_failed": {
-      "message": "Tibber avvisade den konfigurerade token; autentisera integrationen igen: {error}"
+      "message": "Tibber avvisade den konfigurerade token (HTTP {status}); autentisera integrationen igen."
     },
     "tibber_fetch_failed": {
-      "message": "Elpriserna kunde inte hämtas: {error}"
+      "message": "Elpriserna kunde inte hämtas; teknisk detalj: {error}"
+    },
+    "tibber_fetch_failed_no_token": {
+      "message": "Elpriserna kunde inte hämtas: ingen Tibber-token är konfigurerad."
+    },
+    "tibber_fetch_failed_http_status": {
+      "message": "Elpriserna kunde inte hämtas: Tibbers API svarade med HTTP-status {status}."
+    },
+    "tibber_fetch_failed_no_prices": {
+      "message": "Elpriserna kunde inte hämtas: Tibber returnerade inga användbara priser."
+    },
+    "tibber_fetch_failed_no_homes": {
+      "message": "Elpriserna kunde inte hämtas: Tibberkontot har inget hem."
+    },
+    "tibber_fetch_failed_network": {
+      "message": "Elpriserna kunde inte hämtas: Tibber kunde inte nås över nätverket."
+    },
+    "tibber_fetch_failed_entity_empty": {
+      "message": "Elpriserna kunde inte hämtas: prisentiteten är tom."
+    },
+    "tibber_fetch_failed_entity_no_series": {
+      "message": "Elpriserna kunde inte hämtas: prisentiteten publicerar ingen serie för i dag eller i morgon."
     },
     "debug_collect_inactive": {
       "message": "Ingen felsökningsinsamling pågår för konfigurationsposten \"{entry_id}\" för Heat Pump Optimizer"
@@ -1915,7 +1948,35 @@
   "issues": {
     "price_feed_stale": {
       "title": "Elpriserna är inaktuella",
-      "description": "Priskällan levererade inga nya priser ({error}). Optimeraren fortsätter planera med de senast publicerade priserna, som fortfarande täcker nuvarande tid. När de tar slut blir optimeraren otillgänglig tills priser kommer igen. Den här notisen försvinner av sig själv när en hämtning lyckas."
+      "description": "Priskällan levererade inga nya priser (teknisk detalj: {error}). Optimeraren fortsätter planera med de senast publicerade priserna, som fortfarande täcker nuvarande tid. När de tar slut blir optimeraren otillgänglig tills priser kommer igen. Den här notisen försvinner av sig själv när en hämtning lyckas."
+    },
+    "price_feed_stale_no_token": {
+      "title": "Elpriserna är inaktuella",
+      "description": "Priskällan levererade inga nya priser: ingen Tibber-token är konfigurerad. Optimeraren fortsätter planera med de senast publicerade priserna, som fortfarande täcker nuvarande tid. När de tar slut blir optimeraren otillgänglig tills priser kommer igen. Den här notisen försvinner av sig själv när en hämtning lyckas."
+    },
+    "price_feed_stale_http_status": {
+      "title": "Elpriserna är inaktuella",
+      "description": "Priskällan levererade inga nya priser: Tibbers API svarade med HTTP-status {status}. Optimeraren fortsätter planera med de senast publicerade priserna, som fortfarande täcker nuvarande tid. När de tar slut blir optimeraren otillgänglig tills priser kommer igen. Den här notisen försvinner av sig själv när en hämtning lyckas."
+    },
+    "price_feed_stale_no_prices": {
+      "title": "Elpriserna är inaktuella",
+      "description": "Priskällan levererade inga nya priser: Tibber returnerade inga användbara priser. Optimeraren fortsätter planera med de senast publicerade priserna, som fortfarande täcker nuvarande tid. När de tar slut blir optimeraren otillgänglig tills priser kommer igen. Den här notisen försvinner av sig själv när en hämtning lyckas."
+    },
+    "price_feed_stale_no_homes": {
+      "title": "Elpriserna är inaktuella",
+      "description": "Priskällan levererade inga nya priser: Tibberkontot har inget hem. Optimeraren fortsätter planera med de senast publicerade priserna, som fortfarande täcker nuvarande tid. När de tar slut blir optimeraren otillgänglig tills priser kommer igen. Den här notisen försvinner av sig själv när en hämtning lyckas."
+    },
+    "price_feed_stale_network": {
+      "title": "Elpriserna är inaktuella",
+      "description": "Priskällan levererade inga nya priser: Tibber kunde inte nås över nätverket. Optimeraren fortsätter planera med de senast publicerade priserna, som fortfarande täcker nuvarande tid. När de tar slut blir optimeraren otillgänglig tills priser kommer igen. Den här notisen försvinner av sig själv när en hämtning lyckas."
+    },
+    "price_feed_stale_entity_empty": {
+      "title": "Elpriserna är inaktuella",
+      "description": "Priskällan levererade inga nya priser: prisentiteten är tom. Optimeraren fortsätter planera med de senast publicerade priserna, som fortfarande täcker nuvarande tid. När de tar slut blir optimeraren otillgänglig tills priser kommer igen. Den här notisen försvinner av sig själv när en hämtning lyckas."
+    },
+    "price_feed_stale_entity_no_series": {
+      "title": "Elpriserna är inaktuella",
+      "description": "Priskällan levererade inga nya priser: prisentiteten publicerar ingen serie för i dag eller i morgon. Optimeraren fortsätter planera med de senast publicerade priserna, som fortfarande täcker nuvarande tid. När de tar slut blir optimeraren otillgänglig tills priser kommer igen. Den här notisen försvinner av sig själv när en hämtning lyckas."
     },
     "cop_degradation": {
       "title": "Värmepumpens verkningsgrad har sjunkit",
@@ -1939,7 +2000,7 @@
     },
     "solve_worker_fallback": {
       "title": "Planeringen föll tillbaka på den långsamma lösaren i samma process",
-      "description": "Den separata lösarprocessen kunde inte användas, så optimeringen kördes i Home Assistants egen tolk i stället. Planen är korrekt, men lösningen håller tolklåset medan den körs, så Home Assistant kan kännas kortvarigt trögt vid varje optimering. Orsaken som rapporterades var: {cause}. Bifoga gärna den raden och loggen i en rapport. Meddelandet försvinner när en lösning åter slutförs i den separata processen."
+      "description": "Den separata lösarprocessen kunde inte användas, så optimeringen kördes i Home Assistants egen tolk i stället. Planen är korrekt, men lösningen håller tolklåset medan den körs, så Home Assistant kan kännas kortvarigt trögt vid varje optimering. Rapporterad orsak, teknisk detalj: {cause}. Bifoga gärna den raden och loggen i en rapport. Meddelandet försvinner när en lösning åter slutförs i den separata processen."
     },
     "floor_return_silent": {
       "title": "Givaren för golvvärmens returtemperatur rapporterar inte",
@@ -2013,6 +2074,30 @@
       "title": "Dina komforttemperaturer motsäger varandra",
       "description": "De sparade komfortinställningarna kan inte uppfyllas samtidigt: {problem}. Fram till version 5.1.7 gick kortets temperaturreglage en grad förbi den varmaste acceptabla temperaturen och sparade det värde det fick, så ett enda tryck på det översta steget kunde spara en önskad temperatur ovanför den övre gränsen. Ingenting är trasigt — optimeringen prissätter de här gränserna i stället för att tvinga fram dem, så planen fortsätter att köras, bara i ständigt litet brott mot ett intervall den aldrig kan uppfylla. Ingenting har heller ändrats åt dig: vilket av de två värdena som är fel är ditt att avgöra. Rätta dem under temperaturalternativen så försvinner meddelandet vid nästa cykel."
     },
+    "comfort_band_contradiction_min_above_target": {
+      "title": "Dina komforttemperaturer motsäger varandra",
+      "description": "En lägsta acceptabla temperatur på {minimum} °C ligger över måltemperaturen {target} °C. Motsägelser totalt: {count}. Fram till version 5.1.7 gick kortets temperaturreglage en grad förbi den varmaste acceptabla temperaturen och sparade det värde det fick, så ett enda tryck på det översta steget kunde spara en önskad temperatur ovanför den övre gränsen. Ingenting är trasigt — optimeringen prissätter de här gränserna i stället för att tvinga fram dem, så planen fortsätter att köras, bara i ständigt litet brott mot ett intervall den aldrig kan uppfylla. Ingenting har heller ändrats åt dig: vilket av de två värdena som är fel är ditt att avgöra. Rätta dem under temperaturalternativen så försvinner meddelandet vid nästa cykel."
+    },
+    "comfort_band_contradiction_max_below_target": {
+      "title": "Dina komforttemperaturer motsäger varandra",
+      "description": "En högsta acceptabla temperatur på {maximum} °C ligger under måltemperaturen {target} °C. Motsägelser totalt: {count}. Fram till version 5.1.7 gick kortets temperaturreglage en grad förbi den varmaste acceptabla temperaturen och sparade det värde det fick, så ett enda tryck på det översta steget kunde spara en önskad temperatur ovanför den övre gränsen. Ingenting är trasigt — optimeringen prissätter de här gränserna i stället för att tvinga fram dem, så planen fortsätter att köras, bara i ständigt litet brott mot ett intervall den aldrig kan uppfylla. Ingenting har heller ändrats åt dig: vilket av de två värdena som är fel är ditt att avgöra. Rätta dem under temperaturalternativen så försvinner meddelandet vid nästa cykel."
+    },
+    "comfort_band_contradiction_night_above_day": {
+      "title": "Dina komforttemperaturer motsäger varandra",
+      "description": "En nattkomforttemperatur på {night} °C ligger över dagtemperaturen {day} °C. Motsägelser totalt: {count}. Fram till version 5.1.7 gick kortets temperaturreglage en grad förbi den varmaste acceptabla temperaturen och sparade det värde det fick, så ett enda tryck på det översta steget kunde spara en önskad temperatur ovanför den övre gränsen. Ingenting är trasigt — optimeringen prissätter de här gränserna i stället för att tvinga fram dem, så planen fortsätter att köras, bara i ständigt litet brott mot ett intervall den aldrig kan uppfylla. Ingenting har heller ändrats åt dig: vilket av de två värdena som är fel är ditt att avgöra. Rätta dem under temperaturalternativen så försvinner meddelandet vid nästa cykel."
+    },
+    "comfort_band_contradiction_day_window_empty": {
+      "title": "Dina komforttemperaturer motsäger varandra",
+      "description": "Uppvärmningsdagen skulle börja {start}:00 och sluta {end}:00, vilket inte lämnar någon dagperiod alls. Motsägelser totalt: {count}. Fram till version 5.1.7 gick kortets temperaturreglage en grad förbi den varmaste acceptabla temperaturen och sparade det värde det fick, så ett enda tryck på det översta steget kunde spara en önskad temperatur ovanför den övre gränsen. Ingenting är trasigt — optimeringen prissätter de här gränserna i stället för att tvinga fram dem, så planen fortsätter att köras, bara i ständigt litet brott mot ett intervall den aldrig kan uppfylla. Ingenting har heller ändrats åt dig: vilket av de två värdena som är fel är ditt att avgöra. Rätta dem under temperaturalternativen så försvinner meddelandet vid nästa cykel."
+    },
+    "comfort_band_contradiction_day_outside_band": {
+      "title": "Dina komforttemperaturer motsäger varandra",
+      "description": "En dagkomforttemperatur på {value} °C ligger utanför komfortintervallet {minimum}-{maximum} °C. Motsägelser totalt: {count}. Fram till version 5.1.7 gick kortets temperaturreglage en grad förbi den varmaste acceptabla temperaturen och sparade det värde det fick, så ett enda tryck på det översta steget kunde spara en önskad temperatur ovanför den övre gränsen. Ingenting är trasigt — optimeringen prissätter de här gränserna i stället för att tvinga fram dem, så planen fortsätter att köras, bara i ständigt litet brott mot ett intervall den aldrig kan uppfylla. Ingenting har heller ändrats åt dig: vilket av de två värdena som är fel är ditt att avgöra. Rätta dem under temperaturalternativen så försvinner meddelandet vid nästa cykel."
+    },
+    "comfort_band_contradiction_night_outside_band": {
+      "title": "Dina komforttemperaturer motsäger varandra",
+      "description": "En nattkomforttemperatur på {value} °C ligger utanför komfortintervallet {minimum}-{maximum} °C. Motsägelser totalt: {count}. Fram till version 5.1.7 gick kortets temperaturreglage en grad förbi den varmaste acceptabla temperaturen och sparade det värde det fick, så ett enda tryck på det översta steget kunde spara en önskad temperatur ovanför den övre gränsen. Ingenting är trasigt — optimeringen prissätter de här gränserna i stället för att tvinga fram dem, så planen fortsätter att köras, bara i ständigt litet brott mot ett intervall den aldrig kan uppfylla. Ingenting har heller ändrats åt dig: vilket av de två värdena som är fel är ditt att avgöra. Rätta dem under temperaturalternativen så försvinner meddelandet vid nästa cykel."
+    },
     "dhw_setpoint_below_disinfection": {
       "title": "Värmepumpens börvärde för varmvatten ligger under den konfigurerade temperaturen",
       "fix_flow": {
@@ -2043,11 +2128,15 @@
     },
     "pump_write_ignored": {
       "title": "Värmepumpen behåller inte en inställning som optimeraren skrev",
-      "description": "Optimeraren skrev ett värde till värmepumpen och skrev det igen, men pumpen visar fortfarande något annat: {detail}. Så länge Optimerare aktiv är på är optimeraren den enda som skriver till pumpen: den skickar värdet igen var femte minut, och meddelandet försvinner så snart pumpen behåller det. Stäng av Optimerare aktiv först om du vill ändra pumpen för hand. Om ingen ändrade det, kontrollera att pumpens entitet tar emot värdet (dess intervall, molnanslutningen, den lokala nyckeln, skrivbehörigheten)."
+      "description": "Optimeraren skrev ett värde till värmepumpen och skrev det igen, men pumpen visar fortfarande något annat: {entity} visar {observed}, optimeraren satte {value}. Så länge Optimerare aktiv är på är optimeraren den enda som skriver till pumpen: den skickar värdet igen var femte minut, och meddelandet försvinner så snart pumpen behåller det. Stäng av Optimerare aktiv först om du vill ändra pumpen för hand. Om ingen ändrade det, kontrollera att pumpens entitet tar emot värdet (dess intervall, molnanslutningen, den lokala nyckeln, skrivbehörigheten)."
     },
     "store_version": {
       "title": "Sparad inlärning kunde inte läsas",
-      "description": "Optimerarens sparade data {store} kan inte läsas: {detail}. Den här versionen kan inte flytta över den, så den delen av det inlärda börjar om från standardvärden. Det händer när en äldre version installeras över en nyare, eller en nyare som ändrade hur datan sparas. Inget behöver göras för att optimeraren ska fortsätta köras. Om datan sparades av en nyare version lämnas den orörd och den här versionen sparar inget över den: installera den nyare versionen igen för att få tillbaka den, eller, för att behålla den här versionen, radera filen {store} i mappen .storage och starta om."
+      "description": "Optimerarens sparade data {store} kan inte läsas: den sparades i version {stored} och den här versionen läser {reads}. Den här versionen kan inte flytta över den, så den delen av det inlärda börjar om från standardvärden. Det händer när en äldre version installeras över en nyare, eller en nyare som ändrade hur datan sparas. Inget behöver göras för att optimeraren ska fortsätta köras. Om datan sparades av en nyare version lämnas den orörd och den här versionen sparar inget över den: installera den nyare versionen igen för att få tillbaka den, eller, för att behålla den här versionen, radera filen {store} i mappen .storage och starta om."
+    },
+    "store_version_newer": {
+      "title": "Sparad inlärning kunde inte läsas",
+      "description": "Optimerarens sparade data {store} kan inte läsas: den sparades av en nyare version än den här. Den här versionen kan inte flytta över den, så den delen av det inlärda börjar om från standardvärden. Det händer när en äldre version installeras över en nyare, eller en nyare som ändrade hur datan sparas. Inget behöver göras för att optimeraren ska fortsätta köras. Om datan sparades av en nyare version lämnas den orörd och den här versionen sparar inget över den: installera den nyare versionen igen för att få tillbaka den, eller, för att behålla den här versionen, radera filen {store} i mappen .storage och starta om."
     },
     "quiet_silent_not_enforced": {
       "title": "Tysta fönster genomförs inte",
diff --git a/dev/programme/delivery/4222.md b/dev/programme/delivery/4222.md
new file mode 100644
index 0000000000..20778a1ba6
--- /dev/null
+++ b/dev/programme/delivery/4222.md
@@ -0,0 +1 @@
+- [#4222](https://github.com/tvofi/heatpump_optimizer/pull/4222) — **open**, Translate known failure causes instead of splicing English prose (#3798) (R11-D12-CAUSE-LANGUAGE-POLICY)
diff --git a/tests/closures.json b/tests/closures.json
index edea213c79..e2f398469b 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -3663,6 +3663,7 @@
    "custom_components/heatpump_optimizer/cop_law.py",
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
@@ -3685,11 +3686,13 @@
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
    "custom_components/heatpump_optimizer/fault_hold.py",
+   "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
    "custom_components/heatpump_optimizer/flow_meter.py",
    "custom_components/heatpump_optimizer/freq_control.py",
+   "custom_components/heatpump_optimizer/frontend.py",
    "custom_components/heatpump_optimizer/frost_hold.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
@@ -3706,6 +3709,7 @@
    "custom_components/heatpump_optimizer/modbus_prefill.py",
    "custom_components/heatpump_optimizer/name_match.py",
    "custom_components/heatpump_optimizer/narrative.py",
+   "custom_components/heatpump_optimizer/notifier.py",
    "custom_components/heatpump_optimizer/number_restore.py",
    "custom_components/heatpump_optimizer/off_restore.py",
    "custom_components/heatpump_optimizer/open_meteo.py",
@@ -3726,12 +3730,14 @@
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quick_setup.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
    "custom_components/heatpump_optimizer/running_signal.py",
    "custom_components/heatpump_optimizer/runs.py",
    "custom_components/heatpump_optimizer/sensor.py",
+   "custom_components/heatpump_optimizer/services.py",
    "custom_components/heatpump_optimizer/setpoint_check.py",
    "custom_components/heatpump_optimizer/silent_mode.py",
    "custom_components/heatpump_optimizer/slab_seed.py",
@@ -3758,6 +3764,8 @@
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
    "tests/hastub/homeassistant/components/mqtt.py",
+   "tests/hastub/homeassistant/components/recorder/__init__.py",
+   "tests/hastub/homeassistant/components/recorder/history.py",
    "tests/hastub/homeassistant/components/sensor.py",
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
@@ -3775,6 +3783,7 @@
    "tests/hastub/homeassistant/helpers/event.py",
    "tests/hastub/homeassistant/helpers/issue_registry.py",
    "tests/hastub/homeassistant/helpers/selector.py",
+   "tests/hastub/homeassistant/helpers/service.py",
    "tests/hastub/homeassistant/helpers/storage.py",
    "tests/hastub/homeassistant/helpers/translation.py",
    "tests/hastub/homeassistant/helpers/update_coordinator.py",
@@ -7782,7 +7791,7 @@
    "seconds": 67.5
   },
   "tests/entities.py": {
-   "rc": 1,
+   "rc": 0,
    "seconds": 2481.5
   },
   "tests/env_drift.py": {
@@ -7807,7 +7816,7 @@
   },
   "tests/features_model.py": {
    "rc": 0,
-   "seconds": 6.1
+   "seconds": 2.8
   },
   "tests/features_plan.py": {
    "rc": 0,
@@ -7827,11 +7836,11 @@
   },
   "tests/golden.py": {
    "rc": 0,
-   "seconds": 1.1
+   "seconds": 0.5
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 29.9
+   "seconds": 11.1
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7847,7 +7856,7 @@
   },
   "tests/manual_plan.py": {
    "rc": 0,
-   "seconds": 15.5
+   "seconds": 6.1
   },
   "tests/md_tables.mjs": {
    "rc": 0,
@@ -7863,7 +7872,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 2.3
+   "seconds": 0.9
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7875,11 +7884,11 @@
   },
   "tests/structure.py": {
    "rc": 0,
-   "seconds": 66.5
+   "seconds": 31.0
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 0.3
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/dst_checks.py b/tests/dst_checks.py
index f59483d40a..a98cbef4b2 100644
--- a/tests/dst_checks.py
+++ b/tests/dst_checks.py
@@ -1718,7 +1718,7 @@ for _label, _l, _n in (
 _arb_held = _arbiter.ArbiterState()
 _real_issues = _arbiter.issues
 _arbiter.issues = SimpleNamespace(create_issue=lambda *a, **k: None)
-_arbiter._not_held(SimpleNamespace(hass=None), _arb_held, "mode", "x", _FOLD_LAST)
+_arbiter._not_held(SimpleNamespace(hass=None), _arb_held, "mode", {"entity": "x", "observed": "x", "value": "x"}, _FOLD_LAST)
 _arbiter.issues = _real_issues
 _retry_min = (_arb_held.retry["mode"].astimezone(UTC) - _FOLD_LAST_S).total_seconds() / 60.0
 R.check(
diff --git a/tests/entities.py b/tests/entities.py
index c4452ecfe3..2ea52e18f4 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -11948,7 +11948,7 @@ _ut_planted["services.py"] = _UT_PY["services.py"].replace(
 _ut_planted["debugger.py"] = _UT_PY["debugger.py"].replace('translation_key="debug_collect_inactive"',
                                                            'translation_key="planted_unknown_key"')
 _ut_planted["coordinator.py"] = _UT_PY["coordinator.py"].replace(
-    '_raise_update_failed("update_failed", f"Error updating data: {err}"',
+    '_raise_update_failed("update_failed", f"Error updating data; technical detail: {err}"',
     '_raise_update_failed("update_failed", f"Planted: nothing was changed: {err}"', 1)
 R.check("null control: the factory reset's merge-base fallback ('nothing was changed'), a key the catalogue lacks and "
         "a planted message passed through _raise_update_failed are three findings",
@@ -17540,8 +17540,9 @@ _band_issues = [
 R.check(
     "a stored contradiction raises a repair issue instead",
     len(_band_issues) == 1
-    and _band_issues[0][2].get("translation_key") == "comfort_band_contradiction"
-    and "23" in _band_issues[0][2]["translation_placeholders"]["problem"],
+    # #3798: the first contradiction's own variant, its numbers as digits.
+    and _band_issues[0][2].get("translation_key") == "comfort_band_contradiction_max_below_target"
+    and _band_issues[0][2]["translation_placeholders"].get("maximum") == "23",
     str(_band_issues),
 )
 # Same reload shape as the lower-floor notice: correcting the band writes
diff --git a/tests/features.py b/tests/features.py
index ff0de4fea2..51d164e26d 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -31113,7 +31113,7 @@ R.check(
         type(e).__name__ == "UpdateFailed"
         and (e.translation_domain, e.translation_key) == ("heatpump_optimizer", "update_failed")
         and e.translation_placeholders == {"error": "boom"}
-        and str(e) == "Error updating data: boom"
+        and str(e) == "Error updating data; technical detail: boom"
         for e in _fr_wrapped
     ),
     repr([(type(e).__name__, getattr(e, "translation_key", None)) for e in _fr_wrapped]),
@@ -31268,7 +31268,7 @@ R.check(
 )
 _tib._tibber_outage_cycles = 0
 _tib._prices = _pf_rows((-1, 0, 1, 2))
-_pf_raised = _pf_fetch("reauth", "token refused")
+_pf_raised = _pf_fetch("reauth", _pf_mod.PriceFailure("token refused", "auth", 401))
 R.check(
     "null control: a refused token fails the update although prices still cover now, and raises no price_feed_stale repair",
     type(_pf_raised).__name__ == "ConfigEntryAuthFailed" and "price_feed_stale" not in _pf_issue_ids(),
@@ -31499,7 +31499,7 @@ R.check(
         and _cauth[c][4] >= 1
         for c in (401, 403)
     )
-    and _cauth[500] == (None, False, "UpdateFailed", "tibber_fetch_failed", 0),
+    and _cauth[500] == (None, False, "UpdateFailed", "tibber_fetch_failed_http_status", 0),
     f"{_cauth}",
 )
 _cauth_first = _outage_cycle_coord()
@@ -42755,7 +42755,8 @@ _ET_KEYS = {
                                            "selector_without_range", "invalid_range", "empty_range")},
     # #1910 (SW-1), #3798: the overlap refusal, one key per window kind.
     **{f"quiet_windows_overlap_{k}": {"window", "other", "day"} for k in ("hot_water", "silent")},
-    "apply_schedule_comfort_band_violation": {"violations"},
+    **{f"comfort_band_{v}": {*ph, "count"} for v, ph in (  # #3798: the first contradiction's variant, digits, count
+        ("min_above_target", ("minimum", "target")), ("max_below_target", ("maximum", "target")), ("night_above_day", ("night", "day")), ("day_window_empty", ("start", "end")), ("day_outside_band", ("value", "minimum", "maximum")), ("night_outside_band", ("value", "minimum", "maximum")))},
     "apply_schedule_dhw_min_no_deadband": {"minimum", "setpoint", "ceiling"},
     "manual_plan_invalid_expires_at": {"expires_at"},
     # #3798: ManualPlanError's reasons, filled from the caller's own values.
@@ -42776,15 +42777,14 @@ _ET_KEYS = {
     "simulate_plan_invalid_wood_slots": {"entry_ids"}, "simulate_plan_wood_fuel_not_ready": {"entry_ids"},
     "simulate_plan_failed": {"entry_ids"}, "diagnose_interval_failed": {"entry_ids"},
     "restore_learned_snapshot_no_snapshot": {"entry_ids"}, "restore_learned_snapshot_no_refit": {"entry_ids"},
-    "set_temperature_comfort_band_violation": {"violations"},
     # #1546: the coordinator's UpdateFailed raises, through _raise_update_failed.
     "process_worker_unusable": {"cycles"},
     # The worker read deadline (a silent worker is reaped, not waited on).
     "process_worker_timeout": {"minutes"},
     "update_failed": {"error"},
-    "tibber_fetch_failed": {"error"},
+    "tibber_fetch_failed": {"error"}, "tibber_fetch_failed_http_status": {"status"}, **{f"tibber_fetch_failed_{k}": set() for k in ("no_token", "no_prices", "no_homes", "network", "entity_empty", "entity_no_series")},  # #3798
     # D10-s1-03: the refused token, through _raise_auth_failed.
-    "tibber_auth_failed": {"error"},
+    "tibber_auth_failed": {"status"},
     "debug_collect_inactive": {"entry_id"},
     # R10-FACTORY-RESET: an unload Home Assistant refuses.
     "factory_reset_not_applied": {"entry_id"},
@@ -42970,7 +42970,7 @@ _et_check(
     _et_call(
         _et_hass, "apply_schedule", {"day_start_hour": 22, "day_end_hour": 6}
     ),
-    "apply_schedule_comfort_band_violation",
+    "comfort_band_day_window_empty",
 )
 _et_check(
     "apply_schedule with a deadband-less hot water minimum raises a translatable error",
@@ -43221,7 +43221,7 @@ except _ET_HAE as err:
 _et_check(
     "climate.set_temperature outside the comfort band raises a translatable error",
     _et_err,
-    "set_temperature_comfort_band_violation",
+    "comfort_band_max_below_target",
 )
 
 # The translations themselves: same key set in every file, each message
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 4c5ef72bcc..dde4a21862 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -18,6 +18,10 @@ The spans here:
 - R11-OUTSIDE-START-APPROACH (#3907): a run's first steps draw what the
   pump draws (``approach``, ``runs.received``, ``draw_range``).
 
+- R11-D12-CAUSE-LANGUAGE-POLICY (#3798): each failure class's translation key
+  and placeholder values, through ``price_model``, ``comfort_band`` and
+  ``solve_gate`` (with the store's and the pump arbiter's repairs).
+
 The span 'R11 seam actuation writes' (#3897) drives each write rail the step
 tick added, at its own branch, through ``pump_arbiter`` and ``freq_control``.
 """
@@ -4122,4 +4126,443 @@ R.check(
     f"_best_runs {_orr_best_calls}, re-solve None {_orr_rr_none}",
 )
 
+R.section("R11-D12-CAUSE-LANGUAGE-POLICY: each failure class keys its own sentence, digits only (#3798)")
+# Every known failure class driven through its producer and read for its key
+# and placeholder VALUES in every catalogue; tests/features_surface.py's #3798
+# span holds the barrier over the marked templates. Fixtures built here.
+import string as _cl_string  # noqa: E402
+import re as _cl_re  # noqa: E402
+from pathlib import Path as _ClPath  # noqa: E402
+import heatpump_optimizer as _cl_integ  # noqa: E402
+from harness import ha_setup_entry as _cl_setup_entry  # noqa: E402
+
+_CL_PKG = _ClPath("custom_components/heatpump_optimizer")
+_CL_DOCS = {_p.name: json.loads(_p.read_text(encoding="utf-8"))
+            for _p in [_CL_PKG / "strings.json", *sorted((_CL_PKG / "translations").glob("*.json"))]}
+_CL_MARK = {"strings.json": "technical detail", "en.json": "technical detail",
+            "sv.json": "teknisk detalj", "de.json": "technisches Detail"}
+
+
+def _cl_fields(message):
+    return {f for _, f, _, _ in _cl_string.Formatter().parse(message) if f}
+
+
+def _cl_templates(docs):
+    """{key: {file: text}} over every exception message and issue description."""
+    out = {}
+    for name, doc in docs.items():
+        for sec, field in (("exceptions", "message"), ("issues", "description")):
+            for key, v in (doc.get(sec) or {}).items():
+                if isinstance(v, dict) and isinstance(v.get(field), str):
+                    out.setdefault(key, {})[name] = v[field]
+    return out
+
+
+def _cl_marked(key, slot):
+    """Whether every catalogue writes '<its mark>: {slot}' in ``key``'s text."""
+    texts = _CL_TPL.get(key, {})
+    return len(texts) == len(_CL_DOCS) and all(f"{_CL_MARK[n]}: {{{slot}}}" in t for n, t in texts.items())
+
+
+def _cl_seed_prices(hass, entity_id="sensor.prices", hours=48, base=0.5):
+    """A Nord-Pool-style sensor with ``hours`` fresh hourly rows."""
+    now = _sa_dt.now().replace(minute=0, second=0, microsecond=0)
+    hass.states.set(entity_id, FakeState(str(base), attributes={"raw_today": [
+        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(base + 0.1 * (h % 4), 3)}
+        for h in range(hours)]}))
+
+# -- R11-D12-CAUSE-LANGUAGE-POLICY (#3798, option A): every known failure class
+# is driven through its producer and read for its key and placeholder VALUES.
+# A key that exists, filled with English, passes a check of names alone, so a
+# known class's values must hold no letter (an entity id and the pump's two
+# state values excepted); the raw fallback's slot must be marked.
+import aiohttp as _cl_aiohttp  # noqa: E402
+import logging as _cl_logging  # noqa: E402
+from datetime import timezone as _cl_tz  # noqa: E402
+from heatpump_optimizer import comfort_band as _cl_band, const as _cl_const  # noqa: E402
+from heatpump_optimizer import price_model as _cl_pm, pump_arbiter as _cl_pump  # noqa: E402
+from heatpump_optimizer import solve_gate as _cl_gate, store as _cl_store  # noqa: E402
+from heatpump_optimizer import coordinator as _cl_cmod  # noqa: E402
+
+_CL_TPL = _cl_templates(_CL_DOCS)
+_CL_LETTER = _cl_re.compile(r"[^\W\d_]")
+
+
+def _cl_rendered(key, ph):
+    """Why ``key`` filled with ``ph`` is not one placeholder set in every catalogue ("" when it is)."""
+    texts = _CL_TPL.get(key, {})
+    if set(texts) != set(_CL_DOCS):
+        return f"{key} in {sorted(texts)}"
+    bad = [n for n, t in texts.items() if _cl_fields(t) != set(ph)]
+    return f"{key}: {bad} name {[sorted(_cl_fields(texts[n])) for n in bad]}, given {sorted(ph)}" if bad else ""
+
+
+class _ClResp:
+    def __init__(self, status, payload):
+        self.status, self._payload = status, payload
+
+    async def __aenter__(self):
+        return self
+
+    async def __aexit__(self, *exc):
+        return False
+
+    async def json(self):
+        return self._payload
+
+
+class _ClSession:
+    def __init__(self, *replies):
+        self.replies = list(replies)
+
+    def post(self, *args, **kwargs):
+        return _ClResp(*self.replies.pop(0))
+
+
+_CL_TIB = {_cl_const.CONF_TIBBER_TOKEN: "t"}
+_CL_ENT = {_cl_const.CONF_PRICE_SOURCE: _cl_const.PRICE_SOURCE_ENTITY, _cl_const.CONF_PRICE_ENTITY: "sensor.p"}
+_cl_err = {"errors": [{"message": "x"}]}
+_cl_nohome = {"data": {"viewer": {"homes": []}}}
+_CL_CASES = (
+    # (label, config, session replies, entity state, verdict, class, placeholders, the English text byte for byte)
+    ("no token", {}, (), None, "fail", "no_token", {}, "No Tibber token configured"),
+    ("401", _CL_TIB, ((401, None),), None, "reauth", "auth", {"status": "401"},
+     "Tibber refused the token (HTTP 401); reauthentication started"),
+    ("403 on the fallback query", _CL_TIB, ((200, None), (403, None)), None, "reauth", "auth", {"status": "403"},
+     "Tibber refused the token (HTTP 403); reauthentication started"),
+    ("500", _CL_TIB, ((500, None),), None, "fail", "http_status", {"status": "500"}, "Tibber API error: 500"),
+    ("503 on the fallback query", _CL_TIB, ((200, _cl_nohome), (503, None)), None, "fail", "http_status",
+     {"status": "503"}, "No homes found in Tibber data"),
+    ("no data", _CL_TIB, ((200, None), (200, None)), None, "fail", "no_prices", {}, "Tibber API returned no data"),
+    ("no homes", _CL_TIB, ((200, _cl_nohome), (200, _cl_nohome)), None, "fail", "no_homes", {},
+     "No homes found in Tibber data"),
+    ("no usable rows", _CL_TIB, ((200, {"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
+        "today": [{"total": "x"}]}}}]}}}),) * 2, None, "fail", "no_prices", {}, "Tibber returned no usable price rows"),
+    ("API errors", _CL_TIB, ((200, _cl_err), (200, _cl_err)), None, "fail", "raw",
+     {"error": "Tibber API errors: [{'message': 'x'}]"}, "Tibber API errors: [{'message': 'x'}]"),
+    ("entity unconfigured", {_cl_const.CONF_PRICE_SOURCE: _cl_const.PRICE_SOURCE_ENTITY}, (), None, "fail",
+     "entity_empty", {}, "Price entity is empty"),
+    ("entity empty", _CL_ENT, (), None, "fail", "entity_empty", {}, "Price entity is empty"),
+    ("entity unavailable", _CL_ENT, (), FakeState("unavailable", attributes={}), "fail", "entity_empty", {},
+     "Price entity is empty"),
+    ("entity state, no attributes", _CL_ENT, (), FakeState("1.0", attributes={}), "fail",
+     "entity_no_series", {}, "Price entity published no today/tomorrow series"),
+    ("entity no series", _CL_ENT, (), FakeState("1.0", attributes={"unit_of_measurement": "SEK/kWh"}), "fail",
+     "entity_no_series", {}, "Price entity published no today/tomorrow series"),
+    ("entity no usable row", _CL_ENT, (), FakeState("1.0", attributes={"raw_today": [{"value": "x"}]}), "fail",
+     "entity_no_series", {}, "Price entity published no today/tomorrow series"),
+)
+_cl_price_bad = []
+for _cl_label, _cl_cfg, _cl_replies, _cl_state, _cl_verdict, _cl_kind, _cl_ph, _cl_text in _CL_CASES:
+    _cl_v, _cl_f = _asyncio.run(_cl_pm.pull_prices(_ClSession(*_cl_replies), _cl_cfg, _cl_state))
+    _cl_key = "tibber_auth_failed" if _cl_kind == "auth" else f"tibber_fetch_failed{_cl_f.price_suffix}"
+    _cl_got = (_cl_v, _cl_f.kind, _cl_f.price_placeholders(), str(_cl_f))
+    _cl_why = [w for w in (
+        "" if _cl_got == (_cl_verdict, _cl_kind, _cl_ph, _cl_text) else f"got {_cl_got!r}",
+        _cl_rendered(_cl_key, _cl_ph),
+        "" if _cl_kind == "auth" else _cl_rendered(f"price_feed_stale{_cl_f.price_suffix}", _cl_ph),
+        "" if _cl_kind == "raw" or not any(_CL_LETTER.search(v) for v in _cl_ph.values())
+        else f"letters in {_cl_ph}",
+    ) if w]
+    if _cl_why:
+        _cl_price_bad.append(f"{_cl_label}: {'; '.join(_cl_why)}")
+R.check(
+    "every price failure class keys its own sentence in every language, digits only, its English kept "
+    f"byte for byte for the log ({len(_CL_CASES)} producers, Tibber and entity) (#3798)",
+    not _cl_price_bad and len({c[5] for c in _CL_CASES}) == 8,  # network: driven below
+    "; ".join(_cl_price_bad),
+)
+_cl_net = [(type(e).__name__, _cl_pm.fetch_error(e, "d").kind) for e in (
+    _cl_aiohttp.ClientConnectionError("x"), TimeoutError(), _cl_aiohttp.ServerTimeoutError("x"), ValueError("x"))]
+R.check(
+    "a network fault and a timeout are the network class; any other exception stays raw, its text marked",
+    _cl_net == [("ClientConnectionError", "network"), ("TimeoutError", "network"),
+                ("ServerTimeoutError", "network"), ("ValueError", "raw")]
+    and not _cl_rendered("tibber_fetch_failed_network", {})
+    and _cl_marked("tibber_fetch_failed", "error") and _cl_marked("price_feed_stale", "error"),
+    f"{_cl_net}",
+)
+
+# The coordinator's latch: a class reaches the raised UpdateFailed and, while
+# the last prices still cover now, the bridged repair under the same issue id.
+_cl_ehass = FakeHass()
+_cl_seed_prices(_cl_ehass)
+_cl_entry = _DsFakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices",
+                               "weather_entity": "weather.home"})
+_asyncio.run(_cl_setup_entry(_cl_integ, _cl_ehass, _cl_entry))
+_cl_coord = _cl_entry.runtime_data
+
+
+def _cl_latch(failure, *, covered, auth=False):
+    _cl_ehass.issues = []
+    _cl_coord._tibber_outage_cycles = 0
+    _cl_saved = _cl_coord._known_prices_for
+    _cl_coord._known_prices_for = lambda steps: [1.0] if covered else []
+    try:
+        _cl_coord._tibber_fetch_failed(failure, auth=auth)
+        raised = None
+    except Exception as err:  # noqa: BLE001 - the raised error is the reading
+        raised = err
+    finally:
+        _cl_coord._known_prices_for = _cl_saved
+        _cl_coord._tibber_reauth_started = True  # no reauth flow from the probe
+    stale = [i[2] for i in _cl_ehass.issues if i[1] == "price_feed_stale"]
+    return (type(raised).__name__ if raised else None, getattr(raised, "translation_key", None),
+            dict(getattr(raised, "translation_placeholders", None) or {}), str(raised) if raised else None,
+            [(k.get("translation_key"), k.get("translation_placeholders")) for k in stale])
+
+
+_cl_homes = _cl_pm.PriceFailure("No homes found in Tibber data", _cl_pm.NO_HOMES)
+_cl_raw = _cl_pm.PriceFailure("Tibber API errors: x")
+_cl_auth = _cl_pm.PriceFailure("Tibber refused the token (HTTP 401); reauthentication started", _cl_pm.AUTH, 401)
+_cl_latched = {
+    "uncovered": _cl_latch(_cl_homes, covered=False),
+    "covered": _cl_latch(_cl_homes, covered=True),
+    "raw uncovered": _cl_latch(_cl_raw, covered=False),
+    "raw covered": _cl_latch(_cl_raw, covered=True),
+    "auth": _cl_latch(_cl_auth, covered=True, auth=True),
+}
+R.check(
+    "the outage latch raises a known class under its own key with no prose, bridges it under its own "
+    "repair key, and keeps the raw text only in the marked fallback; a refused token raises {status} (#3798)",
+    _cl_latched == {
+        "uncovered": ("UpdateFailed", "tibber_fetch_failed_no_homes", {}, "No homes found in Tibber data", []),
+        "covered": (None, None, {}, None, [("price_feed_stale_no_homes", {})]),
+        "raw uncovered": ("UpdateFailed", "tibber_fetch_failed", {"error": "Tibber API errors: x"},
+                          "Tibber API errors: x", []),
+        "raw covered": (None, None, {}, None, [("price_feed_stale", {"error": "Tibber API errors: x"})]),
+        "auth": ("ConfigEntryAuthFailed", "tibber_auth_failed", {"status": "401"},
+                 "Tibber refused the token (HTTP 401); reauthentication started", []),
+    },
+    f"{_cl_latched}",
+)
+
+
+async def _cl_fetch_raising(err):
+    _cl_saved = _cl_cmod.pull_prices
+
+    async def _raise(*args, **kwargs):
+        if isinstance(err, tuple):  # a scripted verdict, not an exception
+            return err
+        raise err
+    _cl_cmod.pull_prices = _raise
+    try:
+        return _cl_latch_async(await _cl_try(_cl_coord._fetch_tibber_prices()))
+    finally:
+        _cl_cmod.pull_prices = _cl_saved
+
+
+async def _cl_try(coro):
+    try:
+        await coro
+    except Exception as err:  # noqa: BLE001 - the raised error is the reading
+        return err
+    return None
+
+
+def _cl_latch_async(err):
+    return (type(err).__name__ if err else None, getattr(err, "translation_key", None),
+            dict(getattr(err, "translation_placeholders", None) or {}))
+
+
+_cl_coord._tibber_outage_cycles = 0
+_cl_saved_known = _cl_coord._known_prices_for
+_cl_coord._known_prices_for = lambda steps: []
+try:
+    _cl_fetched = {name: _asyncio.run(_cl_fetch_raising(err)) for name, err in (
+        ("timeout", TimeoutError()), ("client", _cl_aiohttp.ClientConnectionError("refused")),
+        ("other", RuntimeError("boom")), ("fail", ("fail", _cl_homes)), ("reauth", ("reauth", _cl_auth)))}
+finally:
+    _cl_coord._known_prices_for = _cl_saved_known
+    _cl_coord._tibber_outage_cycles = 0
+R.check(
+    "a timeout or a client error out of the fetch raises the network sentence; another exception the "
+    "marked raw text; a failed or refused pull reaches the latch with its class (#3798)",
+    _cl_fetched == {
+        "timeout": ("UpdateFailed", "tibber_fetch_failed_network", {}),
+        "client": ("UpdateFailed", "tibber_fetch_failed_network", {}),
+        "other": ("UpdateFailed", "tibber_fetch_failed", {"error": "Unexpected error fetching prices: boom"}),
+        "fail": ("UpdateFailed", "tibber_fetch_failed_no_homes", {}),
+        "reauth": ("ConfigEntryAuthFailed", "tibber_auth_failed", {"status": "401"}),
+    },
+    f"{_cl_fetched}",
+)
+
+
+class _ClGateCoord:
+    """What async_optimize_now reads of a coordinator whose refresh failed with ``key``."""
+
+    mode = _cl_const.MODE_AUTO
+    last_update_success = False
+
+    def __init__(self, key):
+        self.last_exception = type("E", (Exception,), {"translation_key": key})()
+
+    async def async_refresh(self):
+        return None
+
+
+_cl_gated = {k: _asyncio.run(_cl_gate.async_optimize_now(_ClGateCoord(k))) for k in (
+    "tibber_fetch_failed", "tibber_fetch_failed_no_homes", "tibber_fetch_failed_network", "update_failed", None)}
+R.check(
+    "every price failure class reads as no prices to Optimize now, any other failure as a failed solve (#3798)",
+    _cl_gated == {"tibber_fetch_failed": "no_prices", "tibber_fetch_failed_no_homes": "no_prices",
+                  "tibber_fetch_failed_network": "no_prices", "update_failed": "solve_failed",
+                  None: "solve_failed"},
+    f"{_cl_gated}",
+)
+
+# The store's two producers and the pump's unheld write: digits, an entity id
+# and two state values in the repair; the log line keeps its bytes.
+_cl_hass = FakeHass()
+_cl_hass.issues = []
+_cl_records = []
+
+
+class _ClTap(_cl_logging.Handler):
+    def emit(self, record):
+        _cl_records.append(record.getMessage())
+
+
+_cl_tap = _ClTap()
+for _cl_log in (_cl_store._LOGGER, _cl_pump._LOGGER):
+    _cl_log.addHandler(_cl_tap)
+
+
+class _ClStore:
+    key = "heatpump_optimizer_x"
+    _issue_hass = _cl_hass
+
+
+class _ClStoreY(_ClStore):
+    key = _store_key = "heatpump_optimizer_y"
+    _major = 1
+    _surface_version = _cl_store.QuarantiningStore._surface_version
+
+
+try:
+    _cl_store.QuarantiningStore._surface_version(_ClStore(), "store_version_newer",
+                                                 "it was saved by a newer release than this one")
+    try:  # the mismatch through its producer, the migration hook
+        _asyncio.run(_cl_store.QuarantiningStore._async_migrate_func(_ClStoreY(), 3, 0, {}))
+    except NotImplementedError:
+        pass
+    finally:
+        _cl_store._NEWER_ON_DISK.discard(_ClStoreY._store_key)
+
+    # The second miss of a space write, through ``hold``: the reading helpers are
+    # stubbed so only the miss bookkeeping and the repair's placeholders run.
+    _cl_t0 = datetime(2026, 1, 5, tzinfo=_cl_tz.utc)
+
+    class _ClPumpCoord:
+        hass = _cl_hass
+
+        def arbiter_inputs(self):
+            return SimpleNamespace(config={})
+
+    _cl_pc = _ClPumpCoord()
+    _cl_held = _cl_pump.state_for(_cl_pc)
+    _cl_held.written, _cl_held.misses = {"space_setpoint": (23.0, _cl_t0)}, {"space_setpoint": 1}
+    _cl_saved_pump = (_cl_pump._observed, _cl_pump._slot_entity, _cl_pump._differs, _cl_pump._clamp_cut)
+    _cl_pump._observed = lambda inp, slot: 21.5
+    _cl_pump._slot_entity = lambda config, slot: "number.pump_space"
+    _cl_pump._differs = lambda slot, observed, value: True
+    _cl_pump._clamp_cut = lambda *args: False
+    try:
+        _cl_pump.hold(_cl_pc, _cl_t0 + timedelta(hours=1))
+    finally:
+        _cl_pump._observed, _cl_pump._slot_entity, _cl_pump._differs, _cl_pump._clamp_cut = _cl_saved_pump
+finally:
+    for _cl_log in (_cl_store._LOGGER, _cl_pump._LOGGER):
+        _cl_log.removeHandler(_cl_tap)
+_cl_repairs = [(i[1], i[2].get("translation_key"), i[2].get("translation_placeholders")) for i in _cl_hass.issues]
+R.check(
+    "a newer store and a version mismatch each key their own sentence with digits; an unheld pump write "
+    "fills the entity id and its two values; every log line keeps its English (#3798)",
+    _cl_repairs == [
+        ("store_version_heatpump_optimizer_x", "store_version_newer", {"store": "heatpump_optimizer_x"}),
+        ("store_version_heatpump_optimizer_y", "store_version",
+         {"store": "heatpump_optimizer_y", "stored": "3", "reads": "1"}),
+        ("pump_write_ignored", "pump_write_ignored",
+         {"entity": "number.pump_space", "observed": "21.5", "value": "23.0"}),
+    ]
+    and not any(_cl_rendered(k, ph) for _, k, ph in _cl_repairs)
+    and _cl_records == [
+        "heatpump_optimizer_x: it was saved by a newer release than this one; no migration reads it, so its "
+        "loader starts afresh",
+        "heatpump_optimizer_y: it was saved at version 3 and this release reads 1; no migration reads it, so its "
+        "loader starts afresh",
+        "Pump duty: the pump does not hold a write, number.pump_space: 21.5 (set by the optimizer: 23.0); retrying",
+    ],
+    f"{_cl_repairs} {[_cl_rendered(k, ph) for _, k, ph in _cl_repairs]} {_cl_records}",
+)
+
+# The comfort band: each of the six variants, on the weekday band and on a
+# configured weekend and holiday pair; an absent pair adds nothing (null).
+_CL_BASE = {"target_temperature": 21.0, "min_temperature": 19.0, "max_temperature": 23.0,
+            "comfort_temp_day": 21.0, "comfort_temp_night": 19.0, "day_start_hour": 6, "day_end_hour": 22}
+_cl_wk = {_cl_const.CONF_COMFORT_TEMP_DAY_WEEKEND: 25.0, _cl_const.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 26.0,
+          _cl_const.CONF_DAY_START_HOUR_WEEKEND: 9, _cl_const.CONF_DAY_END_HOUR_WEEKEND: 8}
+_cl_hol = {_cl_const.CONF_HOLIDAY_COMFORT_DAY: 18.0, _cl_const.CONF_HOLIDAY_COMFORT_NIGHT: 17.0,
+           _cl_const.CONF_HOLIDAY_DAY_START_HOUR: 7, _cl_const.CONF_HOLIDAY_DAY_END_HOUR: 21}
+_CL_BAND_CASES = (
+    ("weekday min above target", {"min_temperature": 22.0}, ("min_above_target", {"minimum": "22", "target": "21"})),
+    ("weekday max below target", {"target_temperature": 24.5}, ("max_below_target", {"maximum": "23", "target": "24.5"})),
+    ("weekday night above day", {"comfort_temp_night": 22.0}, ("night_above_day", {"night": "22", "day": "21"})),
+    ("weekday empty day", {"day_start_hour": 22, "day_end_hour": 6}, ("day_window_empty", {"start": "22", "end": "6"})),
+    ("weekday day outside", {"comfort_temp_day": 23.5},
+     ("day_outside_band", {"value": "23.5", "minimum": "19", "maximum": "23"})),
+    ("weekday night outside", {"comfort_temp_night": 18.0, "min_temperature": 18.5, "target_temperature": 21.0},
+     ("night_outside_band", {"value": "18", "minimum": "18.5", "maximum": "23"})),
+    ("weekend pair", _cl_wk, ("night_above_day", {"night": "26", "day": "25"})),
+    ("holiday pair", _cl_hol, ("day_outside_band", {"value": "18", "minimum": "19", "maximum": "23"})),
+)
+_cl_band_bad, _cl_band_counts = [], {}
+for _cl_label, _cl_upd, (_cl_var, _cl_nums) in _CL_BAND_CASES:
+    _cl_found = _cl_band.violations(_cl_upd, _CL_BASE)
+    _cl_ph = _cl_band.numbers(_cl_found)
+    _cl_band_counts[_cl_label] = len(_cl_found)
+    _cl_want = {**_cl_nums, "count": str(len(_cl_found))}
+    for _cl_family in ("comfort_band", "comfort_band_contradiction"):
+        _cl_k = _cl_band.variant_key(_cl_found, _cl_family)
+        _cl_why = [w for w in (
+            "" if (_cl_k, _cl_ph) == (f"{_cl_family}_{_cl_var}", _cl_want) else f"got {(_cl_k, _cl_ph)!r}",
+            _cl_rendered(_cl_k, _cl_ph or {}),
+            "" if not any(_CL_LETTER.search(v) for v in (_cl_ph or {}).values()) else "letters",
+        ) if w]
+        if _cl_why:
+            _cl_band_bad.append(f"{_cl_label}/{_cl_family}: {'; '.join(_cl_why)}")
+R.check(
+    "each comfort contradiction, on the weekday band and a weekend and holiday pair, keys its variant in "
+    "both families with digits and the count; the log message keeps every finding (#3798)",
+    not _cl_band_bad and {c[2][0] for c in _CL_BAND_CASES} == {
+        "min_above_target", "max_below_target", "night_above_day", "day_window_empty", "day_outside_band",
+        "night_outside_band"}
+    and _cl_band_counts["weekend pair"] == 4
+    and _cl_band.describe(_cl_band.violations(_cl_wk, _CL_BASE)).count("; ") == 3,
+    f"{_cl_band_bad} counts {_cl_band_counts}",
+)
+_cl_real_violations = _cl_band.violations
+_cl_band.violations = lambda candidate, current: _cl_real_violations({"target_temperature": 24.5}, _CL_BASE)
+try:
+    _cl_ehass.issues = []
+    _cl_coord._config_notices._raised.clear()
+    _cl_coord._audit_comfort_band()
+finally:
+    _cl_band.violations = _cl_real_violations
+_cl_contra = [(i[2].get("translation_key"), i[2].get("translation_placeholders")) for i in _cl_ehass.issues
+              if i[1] == "comfort_band_contradiction"]
+R.check(
+    "a stored contradiction raises its variant's repair under the one issue id, digits and the count (#3798)",
+    _cl_contra == [("comfort_band_contradiction_max_below_target", {"maximum": "23", "target": "24.5", "count": "1"})],
+    f"{_cl_contra}",
+)
+R.check(
+    "null control: a consistent band, and absent weekend and holiday pairs, raise no variant and no numbers",
+    _cl_band.violations({}, _CL_BASE) == [] and _cl_band.numbers([]) is None
+    and _cl_band.variant_key([], "comfort_band") is None,
+    f"{_cl_band.violations({}, _CL_BASE)}",
+)
+
+
 sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/features_surface.py b/tests/features_surface.py
index 6297e58e24..5a6b76abe0 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -3000,6 +3000,7 @@ R.section("R11-SEAM-product-text: a refusal carries no English text (#3798)")
 # placeholder from an exception's text.
 import ast as _sp_ast  # noqa: E402
 import string as _sp_string  # noqa: E402
+import re as _sp_re  # noqa: E402
 
 from heatpump_optimizer.services import WOOD_SLOT_ERRORS as _sp_wood  # noqa: E402
 
@@ -3095,20 +3096,142 @@ R.check(
     and not _sp_exception_reads(_sp_ast.parse(
         "try:\n    f()\nexcept E as err:\n    raise X(translation_placeholders=err.placeholders)\n")),
 )
-# The coordinator's update-cycle failures keep their cause in the message:
-# tests/features.py pins that a core step's error reaches the user ("a core
-# step raising becomes UpdateFailed, in the entity layer's own language").
-# Those three, raised through the coordinator's two helpers, are the only
-# {error} slots left; every service and button refusal has none.
-_SP_CAUSE_KEPT = {"update_failed", "tibber_auth_failed", "tibber_fetch_failed"}
-_sp_helper_keys = {
-    node.args[0].value
-    for node in _sp_ast.walk(_sp_ast.parse((_SP_PKG / "coordinator.py").read_text(encoding="utf-8")))
-    if isinstance(node, _sp_ast.Call) and isinstance(node.func, _sp_ast.Name)
-    and node.func.id in ("_raise_update_failed", "_raise_auth_failed")
-    and node.args and isinstance(node.args[0], _sp_ast.Constant)
-    and any(k.arg == "error" for k in node.keywords)
-}
+# #3798 (R11-D12-CAUSE-LANGUAGE-POLICY, owner decision option A): untranslated
+# cause text reaches a template only through a slot every language marks with
+# a fixed phrase right before it, "<mark>: {slot}". The (key, slot) pairs
+# allowed a cause are derived from the marked templates, never listed; the
+# coordinator's update-cycle failures keep their cause that way, as
+# tests/features.py pins ("a core step raising becomes UpdateFailed, in the
+# entity layer's own language").
+_SP_MARK = {"strings.json": "technical detail", "en.json": "technical detail",
+            "sv.json": "teknisk detalj", "de.json": "technisches Detail"}
+_SP_DOCS = {_p.name: _fl_json.loads(_p.read_text(encoding="utf-8"))
+            for _p in [_SP_PKG / "strings.json", *sorted((_SP_PKG / "translations").glob("*.json"))]}
+
+
+def _sp_templates(docs):
+    """{key: {file: text}} over every exception message and issue description."""
+    out = {}
+    for name, doc in docs.items():
+        for sec, field in (("exceptions", "message"), ("issues", "description")):
+            for key, v in (doc.get(sec) or {}).items():
+                if isinstance(v, dict) and isinstance(v.get(field), str):
+                    out.setdefault(key, {})[name] = v[field]
+    return out
+
+
+def _sp_marked(docs):
+    """(key, slot) pairs every file marks: '<its mark>: {slot}' in each text."""
+    return {(key, slot) for key, texts in _sp_templates(docs).items() if len(texts) == len(docs)
+            for slot in set.union(*(_sp_fields(t) for t in texts.values()))
+            if all(f"{_SP_MARK[n]}: {{{slot}}}" in t for n, t in texts.items())}
+
+
+_SP_EXC = ("Exception", "BaseException", "Error", "ProcessWorkerUnavailable")
+
+
+def _sp_cause_slots(tree):
+    """(line, key, slot) for every placeholder value made from an exception's text.
+
+    A value is str()/repr() of, or an f-string over, a name bound by ``except
+    ... as`` or a parameter annotated as an exception, directly or through one
+    assignment in the same function. Placeholders are the dict passed as
+    ``translation_placeholders=`` / ``placeholders=`` beside a constant key, or
+    the keywords of ``_raise_update_failed`` / ``_raise_auth_failed``. A cause
+    passed through a further call (``_tibber_fetch_failed``'s ``reason``) is
+    beyond one hop: the class drive in the plan seam script covers it.
+    """
+    out = []
+    for fn in _sp_ast.walk(tree):
+        if not isinstance(fn, (_sp_ast.FunctionDef, _sp_ast.AsyncFunctionDef)):
+            continue
+        bound = {a.arg for a in fn.args.args + fn.args.kwonlyargs
+                 if a.annotation is not None and any(e in _sp_ast.unparse(a.annotation) for e in _SP_EXC)}
+        bound |= {h.name for h in _sp_ast.walk(fn) if isinstance(h, _sp_ast.ExceptHandler) and h.name}
+
+        def raw(v, names):
+            if isinstance(v, _sp_ast.Call) and isinstance(v.func, _sp_ast.Name) and v.func.id in ("str", "repr"):
+                return any(isinstance(n, _sp_ast.Name) and n.id in names for a in v.args for n in _sp_ast.walk(a))
+            if isinstance(v, _sp_ast.JoinedStr):
+                return any(isinstance(n, _sp_ast.Name) and n.id in names
+                           for fv in v.values if isinstance(fv, _sp_ast.FormattedValue)
+                           for n in _sp_ast.walk(fv.value))
+            return False
+
+        hop = {t.id for a in _sp_ast.walk(fn) if isinstance(a, _sp_ast.Assign) and raw(a.value, bound)
+               for t in a.targets if isinstance(t, _sp_ast.Name)}
+
+        def tainted(v):
+            return raw(v, bound) or (isinstance(v, _sp_ast.Name) and v.id in hop)
+
+        for call in _sp_ast.walk(fn):
+            if not isinstance(call, _sp_ast.Call):
+                continue
+            kw = {k.arg: k.value for k in call.keywords if k.arg}
+            name = call.func.id if isinstance(call.func, _sp_ast.Name) else getattr(call.func, "attr", "")
+            if name in ("_raise_update_failed", "_raise_auth_failed") and call.args \
+                    and isinstance(call.args[0], _sp_ast.Constant):
+                key, slots = call.args[0].value, [(k, v) for k, v in kw.items()]
+            else:
+                ph = kw.get("translation_placeholders", kw.get("placeholders"))
+                consts = [a.value for a in call.args if isinstance(a, _sp_ast.Constant) and isinstance(a.value, str)]
+                key = kw["translation_key"].value if isinstance(kw.get("translation_key"), _sp_ast.Constant) \
+                    else (consts[0] if consts else None)
+                slots = [(k.value, v) for k, v in zip(ph.keys, ph.values) if isinstance(k, _sp_ast.Constant)] \
+                    if isinstance(ph, _sp_ast.Dict) else []
+            out += [(v.lineno, key, slot) for slot, v in slots if tainted(v)]
+    return out
+
+
+def _sp_cause_refusals(sources, docs):
+    marked = _sp_marked(docs)
+    return sorted(f"{name}:{line} {key}:{{{slot}}}" for name, src in sources.items()
+                  for line, key, slot in _sp_cause_slots(_sp_ast.parse(src)) if (key, slot) not in marked)
+
+
+_SP_SOURCES = {_p.name: _p.read_text(encoding="utf-8") for _p in sorted(_SP_PKG.glob("*.py"))}
+_sp_cause_seen = sorted({(k, s) for src in _SP_SOURCES.values() for _, k, s in _sp_cause_slots(_sp_ast.parse(src))})
+R.check(
+    "every exception's text spliced into a translation lands in a slot each language marks "
+    "as technical detail (#3798)",
+    not _sp_cause_refusals(_SP_SOURCES, _SP_DOCS)
+    and {("update_failed", "error"), ("solve_worker_fallback", "cause")} <= set(_sp_cause_seen),
+    f"refused {_sp_cause_refusals(_SP_SOURCES, _SP_DOCS)}; seen {_sp_cause_seen}",
+)
+_sp_unmarked = _fl_json.loads(_fl_json.dumps(_SP_DOCS))
+_sp_unmarked["sv.json"]["exceptions"]["update_failed"]["message"] = "Fel vid uppdatering av data: {error}"
+R.check(
+    "null control: the cause rule refuses update_failed once sv drops its mark, and an "
+    "unmarked splice of an except-bound name",
+    any(" update_failed:{error}" in r for r in _sp_cause_refusals(_SP_SOURCES, _sp_unmarked))
+    and _sp_cause_refusals({"x.py": "def f():\n    try:\n        g()\n    except E as err:\n"
+                                    "        why = repr(err)\n"
+                                    "        h(translation_key='k', translation_placeholders={'w': why})\n"}, _SP_DOCS)
+    == ["x.py:6 k:{w}"],
+)
+_SP_ONLY_SLOTS = _sp_re.compile(r"^[\s\W]*(\{\w+\}[\s\W]*)+$")
+
+
+def _sp_bare_templates(docs):
+    """sv/de templates holding nothing but placeholders, whose key no language marks."""
+    marked = {k for k, _ in _sp_marked(docs)}
+    return sorted(f"{n}:{k}" for k, texts in _sp_templates(docs).items() if k not in marked
+                  for n, t in texts.items() if n in ("sv.json", "de.json") and _SP_ONLY_SLOTS.match(t))
+
+
+R.check(
+    "no sv or de template is only placeholders, prose spliced whole into it (#3798)",
+    not _sp_bare_templates(_SP_DOCS),
+    f"{_sp_bare_templates(_SP_DOCS)}",
+)
+_sp_bare = _fl_json.loads(_fl_json.dumps(_SP_DOCS))
+_sp_bare["de.json"]["exceptions"].setdefault("comfort_band_min_above_target", {})["message"] = "{violations}"
+R.check(
+    "null control: the bare-template rule refuses a restored {violations} template",
+    "de.json:comfort_band_min_above_target" in _sp_bare_templates(_sp_bare),
+    f"{_sp_bare_templates(_sp_bare)}",
+)
+_SP_CAUSE_KEPT = {k for k, slot in _sp_marked(_SP_DOCS) if slot == "error"}
 
 
 def _sp_error_slots(cats):
@@ -3117,10 +3240,11 @@ def _sp_error_slots(cats):
 
 
 R.check(
-    "no exception message keeps an {error} slot for English text but the "
-    "coordinator's three update-cycle causes (#3798)",
-    not _sp_error_slots(_SP_CATS) and _sp_helper_keys == _SP_CAUSE_KEPT,
-    f"{_sp_error_slots(_SP_CATS)}; coordinator keys passing error=: {sorted(_sp_helper_keys)}",
+    "no exception message keeps an {error} slot for English text but the marked "
+    "update_failed and tibber_fetch_failed (#3798)",
+    not _sp_error_slots(_SP_CATS) and _SP_CAUSE_KEPT >= {"update_failed", "tibber_fetch_failed"}
+    and "tibber_auth_failed" not in _SP_CAUSE_KEPT,
+    f"{_sp_error_slots(_SP_CATS)}; marked error slots {sorted(_SP_CAUSE_KEPT)}",
 )
 R.check(
     "the {error}-slot rule reads a service key that regains the slot",
@@ -3130,6 +3254,7 @@ R.check(
 
 
 
+
 # #3798, review of 906ea2f3: each window refusal, overlap kind and wood code
 # is driven through its service and read for its key AND its placeholder
 # values. A wrong key that exists in the catalogue, or English spliced into a
diff --git a/tests/finite_boundary.py b/tests/finite_boundary.py
index 8b62e14e1c..da1e20686c 100644
--- a/tests/finite_boundary.py
+++ b/tests/finite_boundary.py
@@ -3023,10 +3023,11 @@ def _version_arm(by_name) -> None:
         reads.append(self)
         return await real_load(self)
 
-    def _surfaced(coord, key: str) -> tuple[bool, bool]:
+    def _surfaced(coord, key: str, newer: bool) -> tuple[bool, bool]:
         warned = any(lvl >= logging.WARNING and key in msg for lvl, msg in seen)
         issued = any(
-            kw.get("translation_key") == "store_version"
+            # #3798: a newer document's sentence is its own key; an older one keeps store_version.
+            kw.get("translation_key") == ("store_version_newer" if newer else "store_version")
             and kw.get("translation_placeholders", {}).get("store") == key
             for _d, _i, kw in getattr(coord.hass, "issues", None) or []
         )
@@ -3089,7 +3090,7 @@ def _version_arm(by_name) -> None:
                     asyncio.run(st.async_save(healthy))
                     if key not in _storage._DISK:
                         overwritten.append(f"{name}@reload:unsaved")
-                warned, issued = _surfaced(coord, key)
+                warned, issued = _surfaced(coord, key, lag < 0)
                 # One below a store with its own migration is that migration's,
                 # no mismatch: it surfaces nothing. features.py pins what it migrates to.
                 migrated = lag == 1 and type(stores[key])._async_migrate_func is not (
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.GUARD_OFF.b7d14477.json b/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.GUARD_OFF.b7d14477.json
new file mode 100644
index 0000000000..722f17e57f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.GUARD_OFF.b7d14477.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:BandViolation.variant GUARD_OFF b7d14477",
+  "killed_by": "tests/entities.py",
+  "old": "        if self.code != \"comfort_outside_band\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.RETURN_DEL.389097bf.json b/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.RETURN_DEL.389097bf.json
new file mode 100644
index 0000000000..1c8a932dc1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/BandViolation.variant.RETURN_DEL.389097bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:BandViolation.variant RETURN_DEL 389097bf",
+  "killed_by": "tests/entities.py",
+  "old": "        return \"day_outside_band\" if self.field in _DAY_FIELDS else \"night_outside_band\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/numbers.RETURN_DEL.88dbb923.json b/tests/mutation_ledger/killed_by/comfort_band.py/numbers.RETURN_DEL.88dbb923.json
new file mode 100644
index 0000000000..5c30226075
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/numbers.RETURN_DEL.88dbb923.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:numbers RETURN_DEL 88dbb923",
+  "killed_by": "tests/entities.py",
+  "old": "    return {**found[0].numbers, \"count\": str(len(found))} if found else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/variant_key.RETURN_DEL.0c311344.json b/tests/mutation_ledger/killed_by/comfort_band.py/variant_key.RETURN_DEL.0c311344.json
new file mode 100644
index 0000000000..358ea00853
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/variant_key.RETURN_DEL.0c311344.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:variant_key RETURN_DEL 0c311344",
+  "killed_by": "tests/entities.py",
+  "old": "    return f\"{family}_{found[0].variant}\" if found else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.3a88c697.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.2ee40fe7.json
similarity index 59%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.3a88c697.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.2ee40fe7.json
index 4b776a2b13..cf9a372a4b 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.3a88c697.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._tibber_fetch_failed.BOOLOP.2ee40fe7.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._tibber_fetch_failed BOOLOP 3a88c697",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._tibber_fetch_failed BOOLOP 2ee40fe7",
   "killed_by": "tests/features.py",
-  "old": "                                        not auth and self._known_prices_for([plan_step_start(dt_util.now())])):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`not auth or self._known_prices_for([plan_step_start(dt_util.now())])):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12."
+  "old": "                                        not auth and self._known_prices_for([plan_step_start(dt_util.now())]),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`not auth or self._known_prices_for([plan_step_start(dt_util.now())]),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_raise_price_failed.GUARD_OFF.a2c5121e.json b/tests/mutation_ledger/killed_by/coordinator.py/_raise_price_failed.GUARD_OFF.a2c5121e.json
new file mode 100644
index 0000000000..68264de904
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_raise_price_failed.GUARD_OFF.a2c5121e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_raise_price_failed GUARD_OFF a2c5121e",
+  "killed_by": "tests/features.py",
+  "old": "    if auth:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.__new__.RETURN_DEL.a8da5bf8.json b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.__new__.RETURN_DEL.a8da5bf8.json
new file mode 100644
index 0000000000..97fd559e53
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.__new__.RETURN_DEL.a8da5bf8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:PriceFailure.__new__ RETURN_DEL a8da5bf8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return self",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.GUARD_OFF.ede4341d.json b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.GUARD_OFF.ede4341d.json
new file mode 100644
index 0000000000..5ee5c59b4b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.GUARD_OFF.ede4341d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:PriceFailure.price_placeholders GUARD_OFF ede4341d",
+  "killed_by": "tests/features.py",
+  "old": "        if self.kind == RAW:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.RETURN_DEL.031b2f98.json b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.RETURN_DEL.031b2f98.json
new file mode 100644
index 0000000000..8839ced346
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_placeholders.RETURN_DEL.031b2f98.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:PriceFailure.price_placeholders RETURN_DEL 031b2f98",
+  "killed_by": "tests/features.py",
+  "old": "        return {\"status\": self.status} if self.status else {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_suffix.RETURN_DEL.dbff8432.json b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_suffix.RETURN_DEL.dbff8432.json
new file mode 100644
index 0000000000..4732adba2f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/PriceFailure.price_suffix.RETURN_DEL.dbff8432.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:PriceFailure.price_suffix RETURN_DEL dbff8432",
+  "killed_by": "tests/features.py",
+  "old": "        return \"\" if self.kind == RAW else f\"_{self.kind}\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/fetch_error.RETURN_DEL.61e2fa51.json b/tests/mutation_ledger/killed_by/price_model.py/fetch_error.RETURN_DEL.61e2fa51.json
new file mode 100644
index 0000000000..73f07246bb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/fetch_error.RETURN_DEL.61e2fa51.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:fetch_error RETURN_DEL 61e2fa51",
+  "killed_by": "tests/features.py",
+  "old": "    return PriceFailure(detail, NETWORK if network else RAW)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.37dd65b3.json b/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.37dd65b3.json
deleted file mode 100644
index 9727ed15ba..0000000000
--- a/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.37dd65b3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/price_model.py:prices_from_tibber_payload RETURN_DEL 37dd65b3",
-  "killed_by": "tests/features.py",
-  "old": "    return prices or \"Tibber returned no usable price rows\"",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 0570b86e9351dfeda88d630093cfe4d442a6d664: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.4eec64a2.json b/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.4eec64a2.json
new file mode 100644
index 0000000000..3390c4ea38
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/prices_from_tibber_payload.RETURN_DEL.4eec64a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:prices_from_tibber_payload RETURN_DEL 4eec64a2",
+  "killed_by": "tests/features.py",
+  "old": "    return prices or PriceFailure(\"Tibber returned no usable price rows\", NO_PRICES)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.d274116a.json b/tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.290b8245.json
similarity index 62%
rename from tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.d274116a.json
rename to tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.290b8245.json
index a71c7cb1b1..851b290ac7 100644
--- a/tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.d274116a.json
+++ b/tests/mutation_ledger/killed_by/solve_gate.py/async_optimize_now.RETURN_DEL.290b8245.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/solve_gate.py:async_optimize_now RETURN_DEL d274116a",
+  "anchor": "custom_components/heatpump_optimizer/solve_gate.py:async_optimize_now RETURN_DEL 290b8245",
   "killed_by": "tests/features.py",
-  "old": "    return \"no_prices\" if key == \"tibber_fetch_failed\" else \"solve_failed\"",
+  "old": "    return \"no_prices\" if str(key).startswith(\"tibber_fetch_failed\") else \"solve_failed\"",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 030633602f..3d415f0c07 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 17002,
+ "class_excess_loc": 16992,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7587,
+ "max_class_loc": 7577,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
  "module_excess_loc": 21568,
  "name_kept_members": 38,
- "recorded_at": "53a7d0b2c4377239a35341e4a17fb4f36a944d29",
+ "recorded_at": "025e1231ea06937cd3ccfc1f6f82264e136f9465",
  "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
