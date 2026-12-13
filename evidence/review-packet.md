# Review packet #4271
head: 7ed74a6f79430dd70320a05602a2d8526336c9c8
base: a331d3f6988c0b5738ed975c3dce9c477e4c4af2

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=150988297855 success
arch-score / arch-score id=150987964750 in_progress
budget-raise-gate / budget-raise-gate id=150987964721 success
cancel-superseded id=150986938004 success
codeql id=150987965946 skipped
codeql / Analyze (actions) id=150987931134 success
codeql / Analyze (javascript-typescript) id=150987931146 success
codeql / Analyze (python) id=150987931168 success
governance id=150987966798 skipped
governance / env-matrix id=150987931206 in_progress
governance / instrument-self-tests id=150987931144 in_progress
governance / policy-docs id=150987931171 in_progress
governance / record id=150987932759 skipped
governance / wave-script id=150987931188 success
hassfest id=150987966362 skipped
hassfest / hassfest id=150987931083 success
kernel-points id=150987966182 skipped
prelude id=150986937743 success
tests id=150987966124 skipped
tests / arch-instrument id=150988491049 queued
tests / briefs id=150987931213 success
tests / browser id=150988490966 queued
tests / closure-scope id=150987931205 success
tests / closures id=150988490950 in_progress
tests / coverage id=150988490972 in_progress
tests / fast (3.14, 1/4) id=150988491013 in_progress
tests / fast (3.14, 2/4) id=150988490993 queued
tests / fast (3.14, 3/4) id=150988491002 queued
tests / fast (3.14, 4/4) id=150988491010 in_progress
tests / mutation id=150987931194 failure
tests / mutation-pins (1) id=150989010112 queued
tests / mutation-pins (2) id=150989010085 queued
tests / nightly-ha id=150988492114 skipped
tests / nightly-status id=150987931198 success
tests / replay id=150988492595 skipped
tests / typing id=150988490896 in_progress
validate id=150987965972 skipped
validate / validate-hacs id=150987931450 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4271's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 150987931144: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff cf026a6036
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff cf026a6036
             `tests/closure.py` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         GOLDEN_MODE=drift python3 tests/golden.py
             `tests/golden.py` is in the tree at this head

FIGURES: 6 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_finish.RETURN_DEL.02b1d9a3.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_finish.RETURN_DEL.02b1d9a3.json
deleted file mode 100644
index e1ef00120f..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_finish.RETURN_DEL.02b1d9a3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._building_finish RETURN_DEL 02b1d9a3",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        return _combi_preset_fill(self._building_wood_flag(cleaned, merged), self._current)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._page.GUARD_OFF.45af9d64.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._page.GUARD_OFF.45af9d64.json
deleted file mode 100644
index 8a80b59237..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._page.GUARD_OFF.45af9d64.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._page GUARD_OFF 45af9d64",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            if check is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=39."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._thermal_model_page.GUARD_OFF.436f9b6c.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._thermal_model_page.GUARD_OFF.436f9b6c.json
deleted file mode 100644
index 24ebc37ced..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._thermal_model_page.GUARD_OFF.436f9b6c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._thermal_model_page GUARD_OFF 436f9b6c",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        if not isinstance(outcome, tuple):",
-  "reason": "Recorded by hand for R9-EG-A2 (#1874) on an export of the branch, 2026-10-03, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS): a kill is a red run naming a FAIL line or traceback the unmutated baseline does not. GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=0, newly failing ['ValueError: too many values to unpack (expected 2)']."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.980b44df.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.980b44df.json
deleted file mode 100644
index 54f0c35ed4..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.980b44df.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._try_thermal_model_save GUARD_OFF 980b44df",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            if not errors:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.b75e92ec.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.b75e92ec.json
deleted file mode 100644
index fff66d1630..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.b75e92ec.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._try_thermal_model_save GUARD_OFF b75e92ec",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        if user_input is not None:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.973ae01f.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.973ae01f.json
deleted file mode 100644
index 99fdbb3e4e..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.973ae01f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._try_thermal_model_save RETURN_DEL 973ae01f",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "                return await self._save_or_menu(saved)",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.ff6ae6b0.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.ff6ae6b0.json
deleted file mode 100644
index b0070ec2c1..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.ff6ae6b0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._try_thermal_model_save RETURN_DEL ff6ae6b0",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        return errors, current",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b75e92ec.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b75e92ec.json
deleted file mode 100644
index bfdd08ac59..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b75e92ec.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_building_preset GUARD_OFF b75e92ec",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        if user_input is not None:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b7b9894a.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b7b9894a.json
deleted file mode 100644
index 12b9a19393..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b7b9894a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_building_preset GUARD_OFF b7b9894a",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            if saved.get(CONF_BUILDING_PRESET_ENABLED):",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.RETURN_DEL.3f308e55.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.RETURN_DEL.3f308e55.json
deleted file mode 100644
index 57dc192722..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.RETURN_DEL.3f308e55.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_building_preset RETURN_DEL 3f308e55",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            return await self._save_or_menu(saved)",
-  "reason": "Recorded by `mutation_table.py --drain` against 1005e27a6fe2b60ded9fa530e03513c5c35c4ead: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_comfort.RETURN_DEL.a5ae6e26.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_comfort.RETURN_DEL.a5ae6e26.json
deleted file mode 100644
index d6b0588542..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_comfort.RETURN_DEL.a5ae6e26.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_comfort RETURN_DEL a5ae6e26",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        return await self._page(\"comfort\", user_input, clear=True, check=self._comfort_errors)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_heat_curve.RETURN_DEL.a499ad11.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_heat_curve.RETURN_DEL.a499ad11.json
deleted file mode 100644
index 1fd0ba27eb..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_heat_curve.RETURN_DEL.a499ad11.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_heat_curve RETURN_DEL a499ad11",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        return await self._page(\"heat_curve\", user_input, clear=True, check=partial(_heat_curve_errors, self.hass))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_learning.RETURN_DEL.588b3614.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_learning.RETURN_DEL.588b3614.json
deleted file mode 100644
index aae61fd511..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_learning.RETURN_DEL.588b3614.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_learning RETURN_DEL 588b3614",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        return await self._page(\"learning\", user_input)",
-  "reason": "Recorded by hand for R9-EG-A2 (#1874) on an export of the branch, 2026-10-03, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS): a kill is a red run naming a FAIL line or traceback the unmutated baseline does not. RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=0, newly failing [\"AttributeError: 'NoneType' object has no attribute 'get'\"]."
-}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index 4fbbec40bf..2f9295bfeb 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -2022,15 +2022,19 @@ def _section_inner(value: Any) -> vol.Schema | None:
     return inner if isinstance(inner, vol.Schema) else None
 
 
-#: A page's refusal: the submit (flattened, cleared rows nulled) and the stored
-#: config in, the per-field errors out (empty to save).
-_PageCheck = Callable[[dict[str, Any], dict[str, Any]], Awaitable[dict[str, str]]]
-#: What a page saves, from the accepted submit and the submit merged over the
-#: stored config (before any cleared row is nulled).
-_PageFinish = Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]
-
-
-def _warn_legionella_ceiling(submit: dict[str, Any], merged: dict[str, Any]) -> dict[str, Any]:
+#: A page's refusal: the flow, the submit (flattened, cleared rows nulled) and
+#: the stored config in, the per-field errors out (empty to save).
+_PageCheck = Callable[[Any, dict[str, Any], dict[str, Any]], Awaitable[dict[str, str]]]
+#: What a page saves, from the accepted submit, the submit merged over the
+#: stored config (before any cleared row is nulled) and the stored config.
+_PageFinish = Callable[[dict[str, Any], dict[str, Any], dict[str, Any]], dict[str, Any]]
+#: One page's save, judged and shaped but never written: ``(flow, step, flat
+#: submit, stored config) -> (errors, what to save)``. On a refusal the second
+#: item is what the re-rendered form shows.
+_Prepare = Callable[[Any, str, dict[str, Any], dict[str, Any]], Awaitable[tuple[dict[str, str], dict[str, Any]]]]
+
+
+def _warn_legionella_ceiling(submit: dict[str, Any], merged: dict[str, Any], _stored: Any) -> dict[str, Any]:
     """Warned, never blocked -- see the setup flow's DHW step."""
     warning = _dhw_legionella_warning(submit, merged)
     if warning is not None:
@@ -2045,7 +2049,7 @@ def _warn_legionella_ceiling(submit: dict[str, Any], merged: dict[str, Any]) ->
     return submit
 
 
-def _peak_window_as_int(submit: dict[str, Any], _merged: dict[str, Any]) -> dict[str, Any]:
+def _peak_window_as_int(submit: dict[str, Any], _merged: dict[str, Any], _stored: Any) -> dict[str, Any]:
     cleaned = dict(submit)
     window = cleaned.get(CONF_PEAK_TARIFF_WINDOW)
     if window is not None:
@@ -2056,7 +2060,7 @@ def _peak_window_as_int(submit: dict[str, Any], _merged: dict[str, Any]) -> dict
     return cleaned
 
 
-def _apply_dso_catalog(cleaned: dict[str, Any], _merged: dict[str, Any]) -> dict[str, Any]:
+def _apply_dso_catalog(cleaned: dict[str, Any], _merged: dict[str, Any], _stored: Any) -> dict[str, Any]:
     applied = grid_fee.apply_catalog(cleaned.get(CONF_DSO_PRODUCT))
     if applied:
         cleaned.update(applied)
@@ -2615,18 +2619,56 @@ def _clear_absent(
     return cleaned
 
 
-async def _fault_text_errors(submit: dict[str, Any], _current: dict[str, Any]) -> dict[str, str]:
+async def _fault_text_errors(_flow: Any, submit: dict[str, Any], _current: dict[str, Any]) -> dict[str, str]:
     """A fault-text list is at most ``FAULT_TEXT_ENTITIES_MAX`` entities: the selector caps nothing."""
     too_many = len(submit.get(CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES) or ()) > FAULT_TEXT_ENTITIES_MAX
     return {CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: "too_many_fault_text_entities"} if too_many else {}
 
 
-async def _room_list_errors(submit: dict[str, Any], _current: dict[str, Any]) -> dict[str, str]:
+async def _room_list_errors(_flow: Any, submit: dict[str, Any], _current: dict[str, Any]) -> dict[str, str]:
     """A room list is at most ``rooms.ROOMS_MAX`` entities."""
     too_many = len(submit.get(CONF_ROOM_TEMPERATURE_ENTITIES) or ()) > rooms.ROOMS_MAX
     return {CONF_ROOM_TEMPERATURE_ENTITIES: "too_many_rooms"} if too_many else {}
 
 
+async def _registry_save(flow: Any, step: str, flat: dict[str, Any], stored: dict[str, Any], *,
+                         check: _PageCheck | None = None, finish: _PageFinish | None = None
+                         ) -> tuple[dict[str, str], dict[str, Any]]:
+    """Sequence (a), a registry page's (#597): null the stored entity rows the
+    user emptied (``_clear_absent``, judged over the submit merged onto the
+    stored config, so a block the same submit turns off still clears its own
+    slots; a page with no ``_STORED`` row has nothing to null), refuse with
+    ``check`` and the three shared refusals, shape what is saved with ``finish``."""
+    merged = {**stored, **flat}
+    cleaned = _clear_absent(flat, step, merged)
+    errors = await check(flow, cleaned, stored) if check is not None else {}
+    if errors := errors or _written_entity_collision(merged) or needs_probes(cleaned, stored) or house_meter_refusal(
+            cleaned, stored):
+        return errors, cleaned
+    return {}, house_meter_page(cleaned if finish is None else finish(cleaned, merged, stored), stored)
+
+
+async def _thermal_save(_flow: Any, _step: str, flat: dict[str, Any], stored: dict[str, Any]
+                        ) -> tuple[dict[str, str], dict[str, Any]]:
+    """Sequence (b), the two thermal pages': power, part-load and COP-map
+    refusals, then a hand-edited derived value disarms the questionnaire."""
+    if errors := _power_errors(flat, stored) or _partload_errors(flat, stored) or cop_law.map_errors(
+            flat.get(CONF_COP_MAP), CONF_COP_MAP):
+        return errors, flat
+    saved = dict(flat)
+    _disarm_preset_on_derived_edit(saved, stored)
+    return {}, saved
+
+
+async def _preset_save(_flow: Any, _step: str, flat: dict[str, Any], stored: dict[str, Any]
+                       ) -> tuple[dict[str, str], dict[str, Any]]:
+    """Sequence (c), the questionnaire's: switched on, it derives the physics."""
+    saved = dict(flat)
+    if saved.get(CONF_BUILDING_PRESET_ENABLED):
+        saved.update(_derive_preset(saved, stored))
+    return {}, saved
+
+
 def _setup_overview_form(
     flow: _ShowFormParent,
     data: Mapping[str, Any],
@@ -3347,19 +3389,17 @@ class HeatPumpOptimizerConfigFlow(
 
 
 def _registry_step(
-    step_id: str, check: _PageCheck | None = None
+    step_id: str, placeholders: Callable[[HomeAssistant, dict[str, Any]], Mapping[str, str]] | None = None
 ) -> Callable[[HeatPumpOptimizerOptionsFlow, dict[str, Any] | None], Awaitable[ConfigFlowResult]]:
-    """The step method of a page that is ``_page`` alone: no check bound to
-    the flow, nothing shaping what is saved. What the page shows and says is
-    the registry's (``_OPTION_PAGES``, ``_OPTION_FIELDS``) and its translations',
-    and so is whether a save clears: only a page with a ``_STORED`` row has a
-    slot to null (``_page``)."""
-    clear = any(row.default is _STORED for row in _OPTION_FIELDS if row.step == step_id)
+    """The step method of a page that is ``_page`` alone. What the page shows
+    and says is the registry's (``_OPTION_PAGES``, ``_OPTION_FIELDS``), its
+    translations' and ``placeholders``' (from ``hass`` and the stored config);
+    how it saves is its row of ``_SAVES``."""
 
     async def step(
         flow: HeatPumpOptimizerOptionsFlow, user_input: dict[str, Any] | None = None
     ) -> ConfigFlowResult:
-        return await flow._page(step_id, user_input, clear=clear, check=check)
+        return await flow._page(step_id, user_input, placeholders=placeholders and placeholders(flow.hass, flow._current))
 
     return step
 
@@ -3463,43 +3503,21 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
         return await self.async_step_init()
 
     async def _page(
-        self,
-        step_id: str,
-        user_input: dict[str, Any] | None,
-        *,
-        clear: bool = False,
-        check: _PageCheck | None = None,
-        finish: _PageFinish | None = None,
-        placeholders: Mapping[str, str] | None = None,
+        self, step_id: str, user_input: dict[str, Any] | None, *, placeholders: Mapping[str, str] | None = None
     ) -> ConfigFlowResult:
-        """One registry page (#597): save the submit, or show the form.
-
-        Every options page is this one sequence: lift the ``section()``
-        groups, null the stored entity rows the user emptied (``clear``),
-        refuse the submit with ``check``'s errors, shape what is saved with
-        ``finish``, and otherwise re-render the rejected form with what was
-        typed rather than with the stored values the user was changing.
-
-        ``clear`` hands the submit to ``_clear_absent``, judged over the
-        SUBMISSION merged onto the stored config, so a block the same submit
-        turns off still clears its own slots. A page with no ``_STORED`` row
-        passes ``clear=False``: there is nothing to null.
+        """One options page: save the submit, or show the form.
+
+        The submit, ``section()`` groups lifted, runs the page's row of
+        ``_SAVES``; a refusal re-renders the form with what was typed rather
+        than with the stored values the user was changing.
         """
         errors: dict[str, str] = {}
         current = self._current
         if user_input is not None:
-            flat = _flatten_section_input(user_input)
-            merged = {**current, **flat}
-            cleaned = _clear_absent(flat, step_id, merged) if clear else flat
-            if check is not None:
-                errors = await check(cleaned, current)
-            errors = errors or _written_entity_collision(merged) or needs_probes(cleaned, current) or house_meter_refusal(
-                cleaned, current)
+            errors, saved = await _SAVES[step_id](self, step_id, _flatten_section_input(user_input), current)
             if not errors:
-                return await self._save_or_menu(
-                    house_meter_page(finish(cleaned, merged) if finish is not None else cleaned, current)
-                )
-            current = {**current, **cleaned}
+                return await self._save_or_menu(saved)
+            current = {**current, **saved}
         return self.async_show_form(
             step_id=step_id,
             errors=errors,
@@ -3510,36 +3528,11 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
     async def _thermal_model_page(
         self, step_id: str, user_input: dict[str, Any] | None
     ) -> ConfigFlowResult:
-        """One of the split thermal_model pages: save through the shared
-        submit path, or show the form with the building-preset warning."""
-        outcome = await self._try_thermal_model_save(user_input)
-        if not isinstance(outcome, tuple):
-            return outcome
-        errors, current = outcome
-        return self.async_show_form(
-            step_id=step_id,
-            errors=errors,
-            description_placeholders={
-                "preset_warning": _building_preset_warning(self.hass, current)
-            },
-            data_schema=_page_schema(step_id, current, self.hass),
-        )
-
-    async def _try_thermal_model_save(
-        self, user_input: dict[str, Any] | None
-    ) -> ConfigFlowResult | tuple[dict[str, str], dict[str, Any]]:
-        """Shared submit path for the split thermal_model pages."""
-        errors: dict[str, str] = {}
-        current = self._current
-        if user_input is not None:
-            user_input = _flatten_section_input(user_input)
-            errors = _power_errors(user_input, current) or _partload_errors(user_input, current) or cop_law.map_errors(user_input.get(CONF_COP_MAP), CONF_COP_MAP)
-            if not errors:
-                saved = dict(user_input)
-                _disarm_preset_on_derived_edit(saved, self._current)
-                return await self._save_or_menu(saved)
-            current = {**current, **user_input}
-        return errors, current
+        """One of the split thermal_model pages, with the building-preset
+        warning; neither page carries the questionnaire's switch, so the
+        stored config answers it."""
+        return await self._page(step_id, user_input, placeholders={
+            "preset_warning": _building_preset_warning(self.hass, self._current)})
 
     async def _menu(self, step_id: str, steps: tuple[str, ...], **extra: str) -> ConfigFlowResult:
         """One of the two menus over ``_OPTION_PAGES``, labels translated."""
@@ -3685,13 +3678,8 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
             ),
         )
 
-    async def async_step_entities(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """Change which Home Assistant entities the optimizer reads."""
-        return await self._page(
-            "entities", user_input, clear=True, check=self._entities_errors
-        )
+    # Which Home Assistant entities the optimizer reads.
+    async_step_entities = _registry_step("entities")
 
     async def _entities_errors(
         self, submit: dict[str, Any], current: dict[str, Any]
@@ -3722,13 +3710,8 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
                 errors[CONF_TIBBER_TOKEN] = "cannot_connect"
         return errors
 
-    async def async_step_entities_metering(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """Solar, power and compressor frequency sensors."""
-        return await self._page(
-            "entities_metering", user_input, clear=True, check=self._metering_errors
-        )
+    # Solar, power and compressor frequency sensors.
+    async_step_entities_metering = _registry_step("entities_metering")
 
     async def _metering_errors(
         self, submit: dict[str, Any], _current: dict[str, Any]
@@ -3739,33 +3722,20 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
             errors[CONF_FREQ_CONTROL_MODE] = "freq_control_needs_number"
         return errors
 
-    async_step_entities_pump = _registry_step("entities_pump", _fault_text_errors)
+    async_step_entities_pump = _registry_step("entities_pump")
 
-    async_step_rooms = _registry_step("rooms", _room_list_errors)
+    async_step_rooms = _registry_step("rooms")
 
-    async def async_step_comfort(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """How warm the house should be, and when."""
-        return await self._page("comfort", user_input, clear=True, check=self._comfort_errors)
+    # How warm the house should be, and when.
+    async_step_comfort = _registry_step("comfort")
 
     async def _comfort_errors(
         self, submit: dict[str, Any], current: dict[str, Any]
     ) -> dict[str, str]:
         return _band_errors(submit, current)
 
-    async def async_step_hot_water(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """When hot water is needed and how hot it has to be."""
-        return await self._page(
-            "hot_water",
-            user_input,
-            clear=True,
-            check=self._hot_water_errors,
-            finish=_warn_legionella_ceiling,
-            placeholders=_WINDOW_PLACEHOLDERS,
-        )
+    # When hot water is needed and how hot it has to be.
+    async_step_hot_water = _registry_step("hot_water", lambda _hass, _stored: _WINDOW_PLACEHOLDERS)
 
     async def _hot_water_errors(
         self, submit: dict[str, Any], current: dict[str, Any]
@@ -3786,13 +3756,8 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
             errors[CONF_DHW_MIN_TEMP] = "dhw_min_too_close"
         return errors
 
-    async def async_step_hot_water_tank(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """Tank size, inlet water, advanced DHW learning and the pump's switch."""
-        return await self._page(
-            "hot_water_tank", user_input, clear=True, check=self._disinfection_errors
-        )
+    # Tank size, inlet water, advanced DHW learning and the pump's switch.
+    async_step_hot_water_tank = _registry_step("hot_water_tank")
 
     async def _disinfection_errors(
         self, submit: dict[str, Any], current: dict[str, Any]
@@ -3810,34 +3775,19 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
 
     async_step_hot_water_pumps = _registry_step("hot_water_pumps")
 
-    async def async_step_building(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """The heating system's plumbing: valve, tanks, and the heat split.
-
-        One page for everything between the heat sources and the emitters —
-        the mixing valve, the buffer tank as a store, and the wood-furnace
-        tank with its probes. The purely structural properties (windows, wind and rain) live on
-        *Building type and emitters* instead.
-
-        The write-target kind (#398) is validated here rather than trusted:
-        "flow" asks for the same flow curve `_command_valve_target` reuses
-        from the two-zone model, so selecting it without that model
-        configured is caught as an error instead of being saved and
-        silently skipped every write cycle.
-        """
-        return await self._page(
-            "building",
-            user_input,
-            clear=True,
-            check=self._plumbing_errors,
-            finish=self._building_finish,
-        )
+    # The heating system's plumbing: everything between the heat sources and
+    # the emitters -- the mixing valve, the buffer tank as a store, and the
+    # wood-furnace tank with its probes. Windows, wind and rain live on
+    # *Building type and emitters* instead.
+    async_step_building = _registry_step("building")
 
     async def _plumbing_errors(
         self, submit: dict[str, Any], current: dict[str, Any]
     ) -> dict[str, str]:
-        """The write-target kind (#398) and the flow-curve lift (#1067), validated."""
+        """The write-target kind (#398) and the flow-curve lift (#1067), validated
+        rather than trusted: "flow" asks for the flow curve `_command_valve_target`
+        reuses from the two-zone model, so selecting it without that model is an
+        error instead of a save silently skipped every write cycle."""
         errors: dict[str, str] = {}
         merged = {**current, **submit}
         params = ThermalParameters.from_config(merged)
@@ -3858,9 +3808,10 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
             errors[CONF_DHW_COMBI_TANK_ENABLED] = "combi_needs_store"
         return errors
 
-    def _building_finish(self, cleaned: dict[str, Any], merged: dict[str, Any]) -> dict[str, Any]:
+    @staticmethod
+    def _building_finish(cleaned: dict[str, Any], merged: dict[str, Any], stored: dict[str, Any]) -> dict[str, Any]:
         """The wood flag, then the combi type's pre-fill of its two numbers."""
-        return _combi_preset_fill(self._building_wood_flag(cleaned, merged), self._current)
+        return _combi_preset_fill(HeatPumpOptimizerOptionsFlow._building_wood_flag(cleaned, merged), stored)
 
     @staticmethod
     def _building_wood_flag(cleaned: dict[str, Any], merged: dict[str, Any]) -> dict[str, Any]:
@@ -3902,46 +3853,18 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
 
     async_step_tuning = _registry_step("tuning")
 
-    async def async_step_heat_curve(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """Heat-curve offset control: ECL110 over MQTT, or a number entity."""
-        return await self._page("heat_curve", user_input, clear=True, check=partial(_heat_curve_errors, self.hass))
+    # Heat-curve offset control: ECL110 over MQTT, or a number entity.
+    async_step_heat_curve = _registry_step("heat_curve")
 
-    async def async_step_building_preset(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """Describe the building in terms a homeowner can actually answer.
+    # The building in terms a homeowner can answer: what the house is made of,
+    # roughly when it was built and what the heat comes out of, from which
+    # ``_preset_save`` derives the kWh/°C nobody knows. Enabled, it overwrites
+    # the numbers on *House and heating system*, which stays available for
+    # anyone with a real energy declaration.
+    async_step_building_preset = _registry_step("building_preset")
 
-        The numeric thermal page asks for kWh/°C, which nobody knows. This page
-        asks what the house is made of, roughly when it was built and what the
-        heat comes out of, then derives the physics. Enabling it overwrites the
-        numeric values on the *House and heating system* page, which stays
-        available for anyone with a real energy declaration.
-        """
-        current = self._current
-        if user_input is not None:
-            user_input = _flatten_section_input(user_input)
-            saved = dict(user_input)
-            if saved.get(CONF_BUILDING_PRESET_ENABLED):
-                saved.update(_derive_preset(saved, current))
-            return await self._save_or_menu(saved)
-        return self.async_show_form(
-            step_id="building_preset",
-            data_schema=_page_schema("building_preset", current, self.hass),
-        )
-
-    async def async_step_grid(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """Peak capacity tariff hours and pricing."""
-        return await self._page(
-            "grid",
-            user_input,
-            check=self._peak_tariff_errors,
-            finish=_peak_window_as_int,
-            placeholders=_fee_placeholders(self.hass, self._current),
-        )
+    # Peak capacity tariff hours and pricing.
+    async_step_grid = _registry_step("grid", _fee_placeholders)
 
     async def _peak_tariff_errors(
         self, submit: dict[str, Any], _current: dict[str, Any]
@@ -3962,7 +3885,6 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
             # A cleared text field is absent, and options merge over setup
             # data, so an absent window would silently keep the old one.
             None if user_input is None else {CONF_SILENT_MODE_WINDOWS: "", **user_input},
-            check=self._silent_window_errors,
             placeholders=_WINDOW_PLACEHOLDERS,
         )
 
@@ -3974,18 +3896,8 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
             problem = "silent_mode_window_too_short"
         return {} if problem is None else {CONF_SILENT_MODE_WINDOWS: problem}
 
-    async def async_step_grid_fees(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """Transfer fees and contract shadow price."""
-        return await self._page(
-            "grid_fees",
-            user_input,
-            clear=True,
-            check=self._grid_fee_errors,
-            finish=_apply_dso_catalog,
-            placeholders=_fee_placeholders(self.hass, self._current),
-        )
+    # Transfer fees and contract shadow price.
+    async_step_grid_fees = _registry_step("grid_fees", _fee_placeholders)
 
     async def _grid_fee_errors(
         self, submit: dict[str, Any], _current: dict[str, Any]
@@ -4002,19 +3914,11 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
 
     async_step_away = _registry_step("away")
 
-    async def async_step_learning(
-        self, user_input: dict[str, Any] | None = None
-    ) -> ConfigFlowResult:
-        """Watchdogs and the opt-in learning features.
-
-        Nothing is cleaned here, and nothing can be: this page declares no
-        ``_STORED`` row, so ``_clear_absent`` would have nothing to null.
-        External-heat detection moved to ``async_step_building``, which owns
-        clearing its own entity; a clearing loop left behind on this page
-        wrote ``None`` over whatever that page had stored, on every save
-        (#542).
-        """
-        return await self._page("learning", user_input)
+    # Watchdogs and the opt-in learning features. This page declares no
+    # ``_STORED`` row, so ``_clear_absent`` nulls nothing here: a clearing loop
+    # once left on it wrote ``None`` over the building page's external-heat
+    # entity on every save (#542).
+    async_step_learning = _registry_step("learning")
 
     async_step_learning_features = _registry_step("learning_features")
 
@@ -4135,3 +4039,32 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
         if matched_prefix is not None:
             saved[CONF_MODBUS_PREFILL_PREFIX] = matched_prefix
         return await self._save_or_menu(saved)
+
+
+#: Every option page's save sequence (``_Prepare``): the registry sequence
+#: with the page's own check and finish, the two thermal pages', the
+#: questionnaire's. A page's save runs through its row here and nothing else;
+#: ``HeatPumpOptimizerOptionsFlow._page`` reads it.
+_SAVES: Final[dict[str, _Prepare]] = {
+    "entities": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._entities_errors),
+    "entities_metering": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._metering_errors),
+    "entities_pump": partial(_registry_save, check=_fault_text_errors),
+    "rooms": partial(_registry_save, check=_room_list_errors),
+    "comfort": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._comfort_errors),
+    "hot_water": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._hot_water_errors, finish=_warn_legionella_ceiling),
+    "hot_water_tank": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._disinfection_errors),
+    "hot_water_pumps": _registry_save,
+    "building": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._plumbing_errors, finish=HeatPumpOptimizerOptionsFlow._building_finish),
+    "thermal_model": _thermal_save,
+    "thermal_model_zones": _thermal_save,
+    "tuning": _registry_save,
+    "heat_curve": partial(_registry_save, check=lambda flow, submit, stored: _heat_curve_errors(flow.hass, submit, stored)),
+    "building_preset": _preset_save,
+    "grid": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._peak_tariff_errors, finish=_peak_window_as_int),
+    "grid_connection": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._silent_window_errors),
+    "grid_fees": partial(_registry_save, check=HeatPumpOptimizerOptionsFlow._grid_fee_errors, finish=_apply_dso_catalog),
+    "solar_pv": _registry_save,
+    "away": _registry_save,
+    "learning": _registry_save,
+    "learning_features": _registry_save,
+}
diff --git a/dev/programme/delivery/4271.md b/dev/programme/delivery/4271.md
new file mode 100644
index 0000000000..c4a035e3b0
--- /dev/null
+++ b/dev/programme/delivery/4271.md
@@ -0,0 +1 @@
+- [#4271](https://github.com/tvofi/heatpump_optimizer/pull/4271) — **open**, R11-AI-SETUP-ASSISTANT part 1: the page save table (R11-AI-SETUP-ASSISTANT)
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index 367092b764..5a16853e8d 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -101,6 +101,8 @@ import logging  # noqa: E402
 import pathlib  # noqa: E402
 import re  # noqa: E402
 import sys  # noqa: E402
+from functools import partial  # noqa: E402
+from unittest.mock import patch  # noqa: E402
 
 sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
 sys.path.insert(
@@ -1846,6 +1848,43 @@ async def options_fault_text_list():
     )
 
 
+async def page_save_table():
+    """Every options page saves through its one row of ``_SAVES``, and a page
+    writes what that row returns, nothing else (R11-AI-SETUP-ASSISTANT p1)."""
+    R.section("options: every page's save is one row of the save table")
+    saves = config_flow._SAVES
+    pages = {row.step for row in config_flow._OPTION_FIELDS} - {"modbus_prefill"}
+    R.check("the save table holds one row per registry page but the pre-fill page's own sequence",
+            set(saves) == pages, f"extra={sorted(set(saves) - pages)} missing={sorted(pages - set(saves))}")
+    calls = []
+
+    async def row(_flow, step, flat, stored, *, refuse=False):
+        calls.append((step, dict(flat), dict(stored)))
+        return ({"base": "probe"}, {const.CONF_PRICE_WEIGHT: 9.0}) if refuse else ({}, {**flat, const.CONF_PRICE_WEIGHT: 7.0})
+
+    for refuse in (False, True):
+        flow, entry, _ = fresh_options()
+        before = dict(entry.options)
+        with patch.dict(saves, {"tuning": partial(row, refuse=refuse)}):
+            result = await flow.async_step_tuning({"weights": {const.CONF_PRICE_WEIGHT: 3.0}})
+        step, flat, stored = calls[-1]
+        R.check("the page hands its row the step, the flattened submit and the stored config",
+                step == "tuning" and flat == {const.CONF_PRICE_WEIGHT: 3.0} and stored == {**entry.data, **before},
+                f"{calls[-1]!r}")
+        if refuse:
+            R.check("a refusing row writes nothing and re-renders its own second item with its errors",
+                    dict(entry.options) == before and result.get("errors") == {"base": "probe"}
+                    and schema_default(result, const.CONF_PRICE_WEIGHT) == 9.0, f"{result.get('errors')!r}")
+            with patch.dict(saves, {"tuning": row}):  # the same flow, recovered (the census below)
+                closed = await flow.async_step_tuning({"weights": {const.CONF_PRICE_WEIGHT: 3.0},
+                                                       config_flow.CONF_AFTER_SAVE: config_flow.AFTER_SAVE_CLOSE})
+            R.check("the refused flow saves once its row accepts",
+                    (closed.get("data") or {}).get(const.CONF_PRICE_WEIGHT) == 7.0, f"{closed!r}"[:300])
+        else:
+            R.check("an accepting row's output is what the page saves",
+                    entry.options.get(const.CONF_PRICE_WEIGHT) == 7.0, f"{dict(entry.options)!r}")
+
+
 async def options_menus():
     R.section("options: the two menus")
     flow, entry, _ = fresh_options()
@@ -6772,7 +6811,7 @@ async def nightly_a5_after_migration_fits_every_page():
     R.check(
         "the migration stores the window as the whole number the grid page's save stores",
         type(current.get(window)) is int and current.get(window) == config_flow._peak_window_as_int(
-            {window: before.get(window)}, {})[window],
+            {window: before.get(window)}, {}, {})[window],
         f"stored {current.get(window)!r}",
     )
     shown_pages = []
@@ -9795,6 +9834,7 @@ async def main() -> int:
     comfort_band_edges()
     await reauth_round_trip()
     await seam_config_one_place()
+    await page_save_table()
     await options_menus()
     await options_walk()
     await options_advanced_pages()
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_finish.RETURN_DEL.02b1d9a3.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_finish.RETURN_DEL.02b1d9a3.json
deleted file mode 100644
index e1ef00120f..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_finish.RETURN_DEL.02b1d9a3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._building_finish RETURN_DEL 02b1d9a3",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        return _combi_preset_fill(self._building_wood_flag(cleaned, merged), self._current)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._page.GUARD_OFF.45af9d64.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._page.GUARD_OFF.45af9d64.json
deleted file mode 100644
index 8a80b59237..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._page.GUARD_OFF.45af9d64.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._page GUARD_OFF 45af9d64",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            if check is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=39."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._thermal_model_page.GUARD_OFF.436f9b6c.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._thermal_model_page.GUARD_OFF.436f9b6c.json
deleted file mode 100644
index 24ebc37ced..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._thermal_model_page.GUARD_OFF.436f9b6c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._thermal_model_page GUARD_OFF 436f9b6c",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        if not isinstance(outcome, tuple):",
-  "reason": "Recorded by hand for R9-EG-A2 (#1874) on an export of the branch, 2026-10-03, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS): a kill is a red run naming a FAIL line or traceback the unmutated baseline does not. GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=0, newly failing ['ValueError: too many values to unpack (expected 2)']."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.980b44df.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.980b44df.json
deleted file mode 100644
index 54f0c35ed4..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.980b44df.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._try_thermal_model_save GUARD_OFF 980b44df",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            if not errors:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.b75e92ec.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.b75e92ec.json
deleted file mode 100644
index fff66d1630..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.GUARD_OFF.b75e92ec.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._try_thermal_model_save GUARD_OFF b75e92ec",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        if user_input is not None:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.973ae01f.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.973ae01f.json
deleted file mode 100644
index 99fdbb3e4e..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.973ae01f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._try_thermal_model_save RETURN_DEL 973ae01f",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "                return await self._save_or_menu(saved)",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.ff6ae6b0.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.ff6ae6b0.json
deleted file mode 100644
index b0070ec2c1..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._try_thermal_model_save.RETURN_DEL.ff6ae6b0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._try_thermal_model_save RETURN_DEL ff6ae6b0",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        return errors, current",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b75e92ec.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b75e92ec.json
deleted file mode 100644
index bfdd08ac59..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b75e92ec.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_building_preset GUARD_OFF b75e92ec",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        if user_input is not None:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b7b9894a.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b7b9894a.json
deleted file mode 100644
index 12b9a19393..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.GUARD_OFF.b7b9894a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_building_preset GUARD_OFF b7b9894a",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            if saved.get(CONF_BUILDING_PRESET_ENABLED):",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.RETURN_DEL.3f308e55.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.RETURN_DEL.3f308e55.json
deleted file mode 100644
index 57dc192722..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_building_preset.RETURN_DEL.3f308e55.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_building_preset RETURN_DEL 3f308e55",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "            return await self._save_or_menu(saved)",
-  "reason": "Recorded by `mutation_table.py --drain` against 1005e27a6fe2b60ded9fa530e03513c5c35c4ead: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_comfort.RETURN_DEL.a5ae6e26.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_comfort.RETURN_DEL.a5ae6e26.json
deleted file mode 100644
index d6b0588542..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_comfort.RETURN_DEL.a5ae6e26.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_comfort RETURN_DEL a5ae6e26",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        return await self._page(\"comfort\", user_input, clear=True, check=self._comfort_errors)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_heat_curve.RETURN_DEL.a499ad11.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_heat_curve.RETURN_DEL.a499ad11.json
deleted file mode 100644
index 1fd0ba27eb..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_heat_curve.RETURN_DEL.a499ad11.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_heat_curve RETURN_DEL a499ad11",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        return await self._page(\"heat_curve\", user_input, clear=True, check=partial(_heat_curve_errors, self.hass))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_learning.RETURN_DEL.588b3614.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_learning.RETURN_DEL.588b3614.json
deleted file mode 100644
index aae61fd511..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_learning.RETURN_DEL.588b3614.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_learning RETURN_DEL 588b3614",
-  "killed_by": "tests/config_flow_steps.py",
-  "old": "        return await self._page(\"learning\", user_input)",
-  "reason": "Recorded by hand for R9-EG-A2 (#1874) on an export of the branch, 2026-10-03, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS): a kill is a red run naming a FAIL line or traceback the unmutated baseline does not. RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=0, newly failing [\"AttributeError: 'NoneType' object has no attribute 'get'\"]."
-}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index e41b430837..10f3dec7ca 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16814,
+ "class_excess_loc": 16675,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,9 +16,9 @@
  "max_method_loc": 361,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21530,
+ "module_excess_loc": 21463,
  "name_kept_members": 38,
- "recorded_at": "884ac91c80b41cb9b7d40d73830bf97e43f94684",
+ "recorded_at": "cf026a6036ad478fb278d07a6069dfb5e679d285",
  "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
