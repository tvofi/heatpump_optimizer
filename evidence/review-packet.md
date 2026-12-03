# Review packet #4042
head: e57d861c284db319c4f46b6bc90dd36277d0c628
base: 0cb4942b935bb4e13c99bc8e07aaa14f2a326291

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144084019650 success
arch-score / arch-score id=144101212914 success
budget-raise-gate / budget-raise-gate id=144101212979 success
cancel-superseded id=144095364649 success
codeql id=144101215893 skipped
codeql / Analyze (actions) id=144081445427 success
codeql / Analyze (javascript-typescript) id=144081445547 success
codeql / Analyze (python) id=144081445546 success
gate id=144105357252 failure
governance id=144101215436 skipped
governance / env-matrix id=144081445447 success
governance / instrument-self-tests id=144081445335 success
governance / policy-docs id=144081445416 success
governance / record id=144081447086 skipped
governance / wave-script id=144081445493 success
hassfest id=144101214699 skipped
hassfest / hassfest id=144081445340 success
kernel-points id=144101215858 skipped
pr-contract id=144105358644 skipped
prelude id=144095364957 success
sweep-self id=144109885687 skipped
tests id=144101214995 skipped
tests / arch-instrument id=144092363711 success
tests / briefs id=144081445366 success
tests / browser id=144092363720 success
tests / claims-autofix id=144113354988 skipped
tests / closure-scope id=144081445359 success
tests / closures id=144092363900 in_progress
tests / coverage id=144092363699 in_progress
tests / fast (3.14, 1/4) id=144092364002 success
tests / fast (3.14, 2/4) id=144092363843 success
tests / fast (3.14, 3/4) id=144092363802 success
tests / fast (3.14, 4/4) id=144092363800 success
tests / mutation id=144081445520 success
tests / mutation-autofix id=144109558750 skipped
tests / mutation-pins id=144109558509 skipped
tests / nightly-ha id=144092366163 skipped
tests / nightly-status id=144081445343 failure
tests / replay id=144092363912 in_progress
tests / typing id=144092363746 success
validate id=144101215796 skipped
validate / validate-hacs id=144081445376 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at e57d861c284db319c4f46b6bc90dd36277d0c628 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  unverified PYTHONPATH=tests/hastub python3 status_pill_rows.py
             `status_pill_rows.py` does not look like a path in this tree
  ok         PYTHONPATH=tests/hastub python3 tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  unverified git grep -n "active_now" -- custom_components ':!*.md'
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -nE "hvac_action|action_heating" -- custom_components
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c HEAD
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift bash tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head

FIGURES: 6 resolved, 3 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.1006c2d6.json b/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.1006c2d6.json
new file mode 100644
index 0000000000..1ceeff482f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.1006c2d6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/climate.py:HeatPumpOptimizerClimate.hvac_action GUARD_OFF 1006c2d6",
+  "killed_by": "tests/entities.py",
+  "old": "            if action_heating(action):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.50ee3ab1.json b/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.50ee3ab1.json
deleted file mode 100644
index c99aebec26..0000000000
--- a/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.50ee3ab1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/climate.py:HeatPumpOptimizerClimate.hvac_action GUARD_OFF 50ee3ab1",
-  "killed_by": "tests/entities.py",
-  "old": "            if power_norm > 0.1 or action.get(\"heat_pump_on\"):",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.cbcbe667.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.cbcbe667.json
deleted file mode 100644
index 9edcea4268..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.cbcbe667.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views BOOLOP cbcbe667",
-  "killed_by": "tests/features.py",
-  "old": "                raw_space and channel_heating_steps(raw_space[:1], raw_dhw[:1])[0]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`raw_space or channel_heating_steps(raw_space[:1], raw_dhw[:1])[0]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.e283ea34.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.e283ea34.json
deleted file mode 100644
index 5ddbae43d4..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.e283ea34.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views BOOLOP e283ea34",
-  "killed_by": "tests/features.py",
-  "old": "                    raw_dhw and channel_heating_steps(raw_dhw[:1], raw_space[:1])[0]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`raw_dhw or channel_heating_steps(raw_dhw[:1], raw_space[:1])[0]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/entity.py/action_heating.CMP_BOUND.35a7a87e.json b/tests/mutation_ledger/killed_by/entity.py/action_heating.CMP_BOUND.35a7a87e.json
new file mode 100644
index 0000000000..4dfd600b0d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entity.py/action_heating.CMP_BOUND.35a7a87e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entity.py:action_heating CMP_BOUND 35a7a87e",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return float(action.get(\"power_normalized\") or 0.0) > 0.1 or bool(action.get(\"heat_pump_on\"))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return float(action.get(\"power_normalized\") or 0.0) >= 0.1 or bool(action.get(\"heat_pump_on\"))`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/entity.py/action_heating.RETURN_DEL.35a7a87e.json b/tests/mutation_ledger/killed_by/entity.py/action_heating.RETURN_DEL.35a7a87e.json
new file mode 100644
index 0000000000..523d1160a3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entity.py/action_heating.RETURN_DEL.35a7a87e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entity.py:action_heating RETURN_DEL 35a7a87e",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return float(action.get(\"power_normalized\") or 0.0) > 0.1 or bool(action.get(\"heat_pump_on\"))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/entity.py/action_heating_channels.RETURN_DEL.b082748b.json b/tests/mutation_ledger/killed_by/entity.py/action_heating_channels.RETURN_DEL.b082748b.json
new file mode 100644
index 0000000000..a0cefbe176
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entity.py/action_heating_channels.RETURN_DEL.b082748b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entity.py:action_heating_channels RETURN_DEL b082748b",
+  "killed_by": "tests/structure.py",
+  "old": "    return channel_heating_steps([space], runs=runs)[0], channel_heating_steps([dhw], runs=runs)[0]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/_PlanSensorBase.extra_state_attributes.BOOLOP.ca8771d0.json b/tests/mutation_ledger/killed_by/sensor.py/_PlanSensorBase.extra_state_attributes.BOOLOP.ca8771d0.json
deleted file mode 100644
index 3a709c1b12..0000000000
--- a/tests/mutation_ledger/killed_by/sensor.py/_PlanSensorBase.extra_state_attributes.BOOLOP.ca8771d0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sensor.py:_PlanSensorBase.extra_state_attributes BOOLOP ca8771d0",
-  "killed_by": "tests/entities.py",
-  "old": "        if not plan.get(\"active_now\") and slots:",
-  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if not plan.get(\"active_now\") or slots:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.BOOLOP.516184f8.json b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.BOOLOP.516184f8.json
new file mode 100644
index 0000000000..61efe95bd6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.BOOLOP.516184f8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:_next_slot_start BOOLOP 516184f8",
+  "killed_by": "tests/entities.py",
+  "old": "    opens = bool(slots) and slots[0].get(\"start\") == (plan.get(\"forecast\") or [{}])[0].get(\"t\")",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`opens = bool(slots) or slots[0].get(\"start\") == (plan.get(\"forecast\") or [{}])[0].get(\"t\")`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.CMP_BOUND.0fff02c6.json b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.CMP_BOUND.0fff02c6.json
new file mode 100644
index 0000000000..29bfdbd86a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.CMP_BOUND.0fff02c6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:_next_slot_start CMP_BOUND 0fff02c6",
+  "killed_by": "tests/entities.py",
+  "old": "    return slots[1 if opens else 0].get(\"start\") if len(slots) > opens else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return slots[1 if opens else 0].get(\"start\") if len(slots) >= opens else None`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.RETURN_DEL.0fff02c6.json b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.RETURN_DEL.0fff02c6.json
new file mode 100644
index 0000000000..386500a33a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.RETURN_DEL.0fff02c6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:_next_slot_start RETURN_DEL 0fff02c6",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return slots[1 if opens else 0].get(\"start\") if len(slots) > opens else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/climate.py b/custom_components/heatpump_optimizer/climate.py
index eb423db1ac..948ab80951 100644
--- a/custom_components/heatpump_optimizer/climate.py
+++ b/custom_components/heatpump_optimizer/climate.py
@@ -31,7 +31,7 @@ from .const import (
     MODE_BOOST,
 )
 from .coordinator import HeatPumpOptimizerConfigEntry, HeatPumpOptimizerCoordinator
-from .entity import HeatPumpOptimizerEntity, commanded_power_kw, publish_then_refresh
+from .entity import HeatPumpOptimizerEntity, action_heating, commanded_power_kw, publish_then_refresh
 from .entity import effective_outdoor, payload_number, zone_setpoint_attributes
 from .entity import PayloadFlagMixin, dhw_split_attributes
 from .entry_config import EntryConfig
@@ -167,7 +167,6 @@ class HeatPumpOptimizerClimate(PayloadFlagMixin, HeatPumpOptimizerEntity, Climat
     def hvac_action(self) -> HVACAction | None:
         if self.coordinator.data:
             action = self.coordinator.data.get("current_action", {})
-            power_norm = action.get("power_normalized", 0)
 
             # The running action first, not the mode alone: a boost overlay
             # (boost.overlay) sets heat_pump_on/power_normalized on the action
@@ -178,7 +177,7 @@ class HeatPumpOptimizerClimate(PayloadFlagMixin, HeatPumpOptimizerEntity, Climat
             # (self.coordinator.data["mode"]), which only catches up once the
             # refresh a mode change asks for has run its solve and used to
             # disagree with hvac_mode above during that window (D8-s2-03).
-            if power_norm > 0.1 or action.get("heat_pump_on"):
+            if action_heating(action):
                 return HVACAction.HEATING
             if self.coordinator.mode == MODE_OFF:
                 return HVACAction.OFF
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 0f82e1ee91..3dc2c95fb0 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -48,6 +48,7 @@ from homeassistant.helpers.device_registry import DeviceEntryType
 from homeassistant.helpers.entity import DeviceInfo
 from homeassistant.helpers.event import async_track_state_change_event
 from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
+from .entity import action_heating_channels
 from .payload import (
     AwayFold,
     Battery,
@@ -4764,8 +4765,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             hi.append(round(float(value) + sigma, 2))
         return lo, hi
 
-    def _build_plan_views(self, result: OptimizationResult) -> PlanViews:
-        """Full-resolution space heating and DHW plans for the plan sensors.
+    def _build_plan_views(self, result: OptimizationResult, action: CurrentAction | None = None) -> PlanViews:
+        """Full-resolution space heating and DHW plans for the plan sensors; ``active_now`` is ``action``'s.
 
         Same horizon as ``schedule`` / ``dhw_schedule`` (those keys used to
         stop at 24 steps / 6 h). Charting the plan needs slots and a
@@ -4881,9 +4882,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             "total_cost": round(
                 sum(p * pr for p, pr in zip(raw_space, raw_prices)) * dt_hours, 2
             ),
-            "active_now": bool(
-                raw_space and channel_heating_steps(raw_space[:1], raw_dhw[:1])[0]
-            ),
+            "active_now": action_heating_channels(action)[0],
         }
         # Only when a hold schedule was adopted (smart_write), so every
         # existing capture of the plan view stays byte-for-byte identical.
@@ -4900,9 +4899,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
                 "total_cost": round(
                     sum(p * pr for p, pr in zip(raw_dhw, raw_prices)) * dt_hours, 2
                 ),
-                "active_now": bool(
-                    raw_dhw and channel_heating_steps(raw_dhw[:1], raw_space[:1])[0]
-                ),
+                "active_now": action_heating_channels(action)[1],
             },
         }
 
@@ -8049,7 +8046,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
 
         if result:
             _apply_result_payload(
-                data, result, self._current_action, self._build_plan_views(result)
+                data, result, self._current_action, self._build_plan_views(result, self._current_action)
             )
         else:
             _apply_unsolved_payload(data)
diff --git a/custom_components/heatpump_optimizer/entity.py b/custom_components/heatpump_optimizer/entity.py
index 24c0d37880..1b72d256ca 100644
--- a/custom_components/heatpump_optimizer/entity.py
+++ b/custom_components/heatpump_optimizer/entity.py
@@ -17,7 +17,7 @@ layer; the coordinator is read through its public names only (#1739).
 from __future__ import annotations
 
 import math
-from collections.abc import Awaitable, Coroutine
+from collections.abc import Awaitable, Coroutine, Mapping
 from typing import TYPE_CHECKING, Any, Callable
 
 import numpy as np
@@ -27,6 +27,7 @@ from homeassistant.helpers.update_coordinator import CoordinatorEntity
 
 from .const import ENTITY_FAMILY_OVERRIDES
 from .payload import Payload
+from .thermal_model import channel_heating_steps
 
 if TYPE_CHECKING:  # coordinator imports this module
     from .coordinator import HeatPumpOptimizerCoordinator
@@ -66,6 +67,28 @@ def commanded_power_kw(action: Any) -> float | None:
     return round(float(space) + float(dhw), 2)
 
 
+def action_heating(action: Mapping[str, Any] | None) -> bool:
+    """Whether the running action heats: its switch, or a power fraction over 0.1."""
+    action = action or {}
+    return float(action.get("power_normalized") or 0.0) > 0.1 or bool(action.get("heat_pump_on"))
+
+
+def action_heating_channels(action: Mapping[str, Any] | None) -> tuple[bool, bool]:
+    """Which channels (space, hot water) the running action heats.
+
+    ``action_heating``, the climate's ``hvac_action`` rule, as the pump's
+    switch to ``channel_heating_steps`` over the action's own draws: the plan
+    views' ``active_now`` reads this, so the card's status pill and the
+    climate cannot disagree. The live action, never the plan's step 0, which
+    boost, the fixed modes and each step re-cut leave behind
+    (R11-OWNER-STATUS-PILL).
+    """
+    action = action or {}
+    space, dhw = (float(action.get(key) or 0.0) for key in ("power", "dhw_power"))
+    runs = [action_heating(action)]
+    return channel_heating_steps([space], runs=runs)[0], channel_heating_steps([dhw], runs=runs)[0]
+
+
 def effective_outdoor(data: Any) -> tuple[float | None, str | None]:
     """The best outdoor temperature available, and where it came from.
 
diff --git a/custom_components/heatpump_optimizer/sensor.py b/custom_components/heatpump_optimizer/sensor.py
index ab1324a768..4e444d43c5 100644
--- a/custom_components/heatpump_optimizer/sensor.py
+++ b/custom_components/heatpump_optimizer/sensor.py
@@ -1509,6 +1509,12 @@ def _dhw_min_ceiling(setpoint: Any) -> float | None:
     return None if value is None else round(value - DHW_MIN_TEMP_SETPOINT_MARGIN, 1)
 
 
+def _next_slot_start(plan: dict[str, Any], slots: list[Any]) -> str | None:
+    """The slot after one opening the plan at its first step: a plan fact, never the action's ``active_now``."""
+    opens = bool(slots) and slots[0].get("start") == (plan.get("forecast") or [{}])[0].get("t")
+    return slots[1 if opens else 0].get("start") if len(slots) > opens else None
+
+
 class _PlanSensorBase(HeatPumpOptimizerSensorBase):
     """Shared behaviour for the two full-horizon plan sensors.
 
@@ -1623,11 +1629,7 @@ class _PlanSensorBase(HeatPumpOptimizerSensorBase):
                 "wood_fuel": (self._data()).get("wood_fuel"),
             }
         slots = plan.get("slots", [])
-        next_slot = None
-        if not plan.get("active_now") and slots:
-            next_slot = slots[0].get("start")
-        elif plan.get("active_now") and len(slots) > 1:
-            next_slot = slots[1].get("start")
+        next_slot = _next_slot_start(plan, slots)
         data = self._data()
         # The resolved per-day schedule the plan was made against (#1260),
         # straight from the optimizer's predictive info -- None whenever no
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index f2892e79de..c4fe9b7d64 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -1237,22 +1237,21 @@ def planned_draws_run(space_kw: Any, dhw_kw: Any = None) -> list[bool]:
 CHANNEL_ACTIVE_KW = 0.05
 
 
-def channel_heating_steps(channel_kw: Any, other_kw: Any = None) -> list[bool]:
+def channel_heating_steps(channel_kw: Any, other_kw: Any = None, runs: Any = None) -> list[bool]:
     """Which plan steps a channel heats at, in the plan's own terms (D8-s1-01).
 
-    Its own draw above :data:`CHANNEL_ACTIVE_KW`, on a step the plan runs the
-    pump at all (``planned_draws_run`` over both channels): a channel is never
-    "heating now" on a step the plan's on schedule calls off. The plan views'
-    ``active_now`` and slot merge and the reason classifiers all read this,
-    so none of them can count a step the on schedule calls off. An ``other``
-    series shorter than ``channel`` draws nothing past its end.
+    Its own draw above :data:`CHANNEL_ACTIVE_KW`, on a step the pump runs:
+    ``runs``, else ``planned_draws_run`` over both channels, so the plan slot
+    merge and the reason classifiers never count a step the on schedule calls
+    off. ``runs`` is a running action's own switch (``entity.action_heating``).
+    An ``other`` series shorter than ``channel`` draws nothing past its end.
     """
     channel = np.asarray(channel_kw, dtype=float)
     other = np.zeros_like(channel)
     if other_kw is not None:
         given = np.asarray(other_kw, dtype=float)[: len(channel)]
         other[: len(given)] = given
-    runs = planned_draws_run(channel, other)
+    runs = planned_draws_run(channel, other) if runs is None else runs
     return [bool(on and kw > CHANNEL_ACTIVE_KW) for kw, on in zip(channel, runs)]
 
 
diff --git a/dev/programme/delivery/4042.md b/dev/programme/delivery/4042.md
new file mode 100644
index 0000000000..0283c1ebcf
--- /dev/null
+++ b/dev/programme/delivery/4042.md
@@ -0,0 +1 @@
+- [#4042](https://github.com/tvofi/heatpump_optimizer/pull/4042) — **open**, card: the status pill reads the live action, not the last solve's step 0 (R11-OWNER-STATUS-PILL)
diff --git a/tests/card.mjs b/tests/card.mjs
index b7e7149544..c7c398b3ec 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -12313,6 +12313,21 @@ check("without an indoor reading the corner now label is absent",
       !!p && p.text === want && p.key === (s || d ? "heating" : "idle") && p.tone === (s || d ? "ok" : "idle"),
       JSON.stringify(p));
   }
+  // R11-OWNER-STATUS-PILL parity. plan_view.py's rows are a real coordinator
+  // republished between solves: a step advance, a boost, a hot-water step and
+  // the fixed comfort mode. Each row carries the climate's hvac_action beside
+  // the two plan sensors' active_now. The card's pill reads heating exactly
+  // where the climate does; its null is the rows where both read idle.
+  const pillRows = plan.status_pill || [];
+  check("OWNER-STATUS-PILL parity: the payload carries heating and idle rows",
+    pillRows.some((r) => r.hvac_action === "heating") && pillRows.some((r) => r.hvac_action === "idle"),
+    JSON.stringify(pillRows));
+  for (const row of pillRows) {
+    const p = pillOf(build(heatOf(row.space, row.dhw)));
+    const want = row.hvac_action === "heating" ? "heating" : "idle";
+    check(`OWNER-STATUS-PILL parity: ${row.case}: the pill reads '${want}' as the climate does`,
+      !!p && p.key === want, JSON.stringify({ row, p }));
+  }
   const EXT_ID = "binary_sensor.heat_pump_optimizer_external_heat_source";
   const withExt = (states, state, attributes = {}) => ({ ...states, [EXT_ID]: { state, attributes } });
   const pExt = pillOf(build(withExt(heatOf(true, false), "on", { suppressing_electric_dhw: true })));
diff --git a/tests/closures.json b/tests/closures.json
index b90a63654e..7a3138690c 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -785,6 +785,7 @@
    "custom_components/heatpump_optimizer/battery.py",
    "custom_components/heatpump_optimizer/boost.py",
    "custom_components/heatpump_optimizer/circulation.py",
+   "custom_components/heatpump_optimizer/climate.py",
    "custom_components/heatpump_optimizer/comfort_band.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/comfort_learning.py",
@@ -885,6 +886,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/climate.py",
    "tests/hastub/homeassistant/components/mqtt.py",
    "tests/hastub/homeassistant/components/repairs.py",
    "tests/hastub/homeassistant/components/sensor.py",
@@ -923,6 +925,7 @@
    "custom_components/heatpump_optimizer/battery.py",
    "custom_components/heatpump_optimizer/boost.py",
    "custom_components/heatpump_optimizer/circulation.py",
+   "custom_components/heatpump_optimizer/climate.py",
    "custom_components/heatpump_optimizer/comfort_band.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/comfort_learning.py",
@@ -1022,6 +1025,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/climate.py",
    "tests/hastub/homeassistant/components/mqtt.py",
    "tests/hastub/homeassistant/components/repairs.py",
    "tests/hastub/homeassistant/components/sensor.py",
@@ -4641,6 +4645,7 @@
    "custom_components/heatpump_optimizer/battery.py",
    "custom_components/heatpump_optimizer/boost.py",
    "custom_components/heatpump_optimizer/circulation.py",
+   "custom_components/heatpump_optimizer/climate.py",
    "custom_components/heatpump_optimizer/comfort_band.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/comfort_learning.py",
@@ -4731,6 +4736,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/climate.py",
    "tests/hastub/homeassistant/components/mqtt.py",
    "tests/hastub/homeassistant/components/repairs.py",
    "tests/hastub/homeassistant/components/sensor.py",
@@ -7169,7 +7175,7 @@
   },
   "tests/edge.py": {
    "rc": 0,
-   "seconds": 29.9
+   "seconds": 67.5
   },
   "tests/entities.py": {
    "rc": 0,
@@ -7189,7 +7195,7 @@
   },
   "tests/features_plan.py": {
    "rc": 0,
-   "seconds": 36.7
+   "seconds": 76.3
   },
   "tests/features_surface.py": {
    "rc": 0,
@@ -7209,7 +7215,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 10.2
+   "seconds": 27.8
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7217,7 +7223,7 @@
   },
   "tests/harness_headers.py": {
    "rc": 0,
-   "seconds": 181.7
+   "seconds": 443.6
   },
   "tests/layout.py": {
    "rc": 0,
@@ -7237,11 +7243,11 @@
   },
   "tests/optimality.py": {
    "rc": 0,
-   "seconds": 145.0
+   "seconds": 387.4
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 1.7
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7253,7 +7259,7 @@
   },
   "tests/structure.py": {
    "rc": 0,
-   "seconds": 23.2
+   "seconds": 66.6
   },
   "tests/typing_ruler.py": {
    "rc": 0,
diff --git a/tests/entities.py b/tests/entities.py
index 7869d3641f..6ed3836520 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -4072,7 +4072,9 @@ def _p2_registry(sources):
                  and any(map(_p2_running_floor, (n.left, n.comparators[0])))),
              owners=["thermal_model.py::planned_draws_run", "thermal_model.py::planned_draw_runs"],
              dispositions={
-                 "climate.py::HeatPumpOptimizerClimate.hvac_action":
+                 # R11-OWNER-STATUS-PILL moved hvac_action's test into the one
+                 # reader it shares with the plan views' active_now.
+                 "entity.py::action_heating":
                      "a fraction of the plan's power range, ORed with the "
                      "action's heat_pump_on, which planned_draws_run set",
                  # R10-START-COUNTER-EDGES moved the over test out of
diff --git a/tests/features.py b/tests/features.py
index 6a6be8bf62..cdc49b15c9 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -40568,12 +40568,12 @@ def _db_band(coord, solve_time=_DB_T0):
 # D8-s1-01 (R10-ARCH-SHAPES): the plan view said "heating now" on a step the
 # plan's own on schedule calls off -- active_now read the channel's draw
 # against 0.05 kW, the running rule reads the step's whole ask against
-# MIN_RUNNING_DRAW_KW. Both channels now ask thermal_model.channel_heating_steps.
+# MIN_RUNNING_DRAW_KW. The view now reads the action a solve at _DB_T0 cuts.
 # Null control: the rows where the step runs keep their verdicts.
 def _ah_active(space0, dhw0):
     plan = _db_plan(_DB_T0)
     plan.power_schedule[0], plan.dhw_power_schedule[0] = space0, dhw0
-    views = _ah_coord._build_plan_views(plan)
+    views = _ah_coord._build_plan_views(plan, _r9f13_omod.HeatPumpOptimizer(_ah_coord._thermal_model, _ah_coord._opt_config).get_current_action(plan, _DB_T0))
     return views["space_plan"]["active_now"], views["dhw_plan"]["active_now"]
 
 
diff --git a/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.1006c2d6.json b/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.1006c2d6.json
new file mode 100644
index 0000000000..1ceeff482f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.1006c2d6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/climate.py:HeatPumpOptimizerClimate.hvac_action GUARD_OFF 1006c2d6",
+  "killed_by": "tests/entities.py",
+  "old": "            if action_heating(action):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.50ee3ab1.json b/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.50ee3ab1.json
deleted file mode 100644
index c99aebec26..0000000000
--- a/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.GUARD_OFF.50ee3ab1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/climate.py:HeatPumpOptimizerClimate.hvac_action GUARD_OFF 50ee3ab1",
-  "killed_by": "tests/entities.py",
-  "old": "            if power_norm > 0.1 or action.get(\"heat_pump_on\"):",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.cbcbe667.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.cbcbe667.json
deleted file mode 100644
index 9edcea4268..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.cbcbe667.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views BOOLOP cbcbe667",
-  "killed_by": "tests/features.py",
-  "old": "                raw_space and channel_heating_steps(raw_space[:1], raw_dhw[:1])[0]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`raw_space or channel_heating_steps(raw_space[:1], raw_dhw[:1])[0]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.e283ea34.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.e283ea34.json
deleted file mode 100644
index 5ddbae43d4..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.BOOLOP.e283ea34.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views BOOLOP e283ea34",
-  "killed_by": "tests/features.py",
-  "old": "                    raw_dhw and channel_heating_steps(raw_dhw[:1], raw_space[:1])[0]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`raw_dhw or channel_heating_steps(raw_dhw[:1], raw_space[:1])[0]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/entity.py/action_heating.CMP_BOUND.35a7a87e.json b/tests/mutation_ledger/killed_by/entity.py/action_heating.CMP_BOUND.35a7a87e.json
new file mode 100644
index 0000000000..4dfd600b0d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entity.py/action_heating.CMP_BOUND.35a7a87e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entity.py:action_heating CMP_BOUND 35a7a87e",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return float(action.get(\"power_normalized\") or 0.0) > 0.1 or bool(action.get(\"heat_pump_on\"))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return float(action.get(\"power_normalized\") or 0.0) >= 0.1 or bool(action.get(\"heat_pump_on\"))`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/entity.py/action_heating.RETURN_DEL.35a7a87e.json b/tests/mutation_ledger/killed_by/entity.py/action_heating.RETURN_DEL.35a7a87e.json
new file mode 100644
index 0000000000..523d1160a3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entity.py/action_heating.RETURN_DEL.35a7a87e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entity.py:action_heating RETURN_DEL 35a7a87e",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return float(action.get(\"power_normalized\") or 0.0) > 0.1 or bool(action.get(\"heat_pump_on\"))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/entity.py/action_heating_channels.RETURN_DEL.b082748b.json b/tests/mutation_ledger/killed_by/entity.py/action_heating_channels.RETURN_DEL.b082748b.json
new file mode 100644
index 0000000000..a0cefbe176
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entity.py/action_heating_channels.RETURN_DEL.b082748b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entity.py:action_heating_channels RETURN_DEL b082748b",
+  "killed_by": "tests/structure.py",
+  "old": "    return channel_heating_steps([space], runs=runs)[0], channel_heating_steps([dhw], runs=runs)[0]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/_PlanSensorBase.extra_state_attributes.BOOLOP.ca8771d0.json b/tests/mutation_ledger/killed_by/sensor.py/_PlanSensorBase.extra_state_attributes.BOOLOP.ca8771d0.json
deleted file mode 100644
index 3a709c1b12..0000000000
--- a/tests/mutation_ledger/killed_by/sensor.py/_PlanSensorBase.extra_state_attributes.BOOLOP.ca8771d0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sensor.py:_PlanSensorBase.extra_state_attributes BOOLOP ca8771d0",
-  "killed_by": "tests/entities.py",
-  "old": "        if not plan.get(\"active_now\") and slots:",
-  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if not plan.get(\"active_now\") or slots:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.BOOLOP.516184f8.json b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.BOOLOP.516184f8.json
new file mode 100644
index 0000000000..61efe95bd6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.BOOLOP.516184f8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:_next_slot_start BOOLOP 516184f8",
+  "killed_by": "tests/entities.py",
+  "old": "    opens = bool(slots) and slots[0].get(\"start\") == (plan.get(\"forecast\") or [{}])[0].get(\"t\")",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`opens = bool(slots) or slots[0].get(\"start\") == (plan.get(\"forecast\") or [{}])[0].get(\"t\")`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.CMP_BOUND.0fff02c6.json b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.CMP_BOUND.0fff02c6.json
new file mode 100644
index 0000000000..29bfdbd86a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.CMP_BOUND.0fff02c6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:_next_slot_start CMP_BOUND 0fff02c6",
+  "killed_by": "tests/entities.py",
+  "old": "    return slots[1 if opens else 0].get(\"start\") if len(slots) > opens else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return slots[1 if opens else 0].get(\"start\") if len(slots) >= opens else None`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.RETURN_DEL.0fff02c6.json b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.RETURN_DEL.0fff02c6.json
new file mode 100644
index 0000000000..386500a33a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/_next_slot_start.RETURN_DEL.0fff02c6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:_next_slot_start RETURN_DEL 0fff02c6",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return slots[1 if opens else 0].get(\"start\") if len(slots) > opens else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/plan_view.py b/tests/plan_view.py
index d8daaf6999..4877ca75cd 100644
--- a/tests/plan_view.py
+++ b/tests/plan_view.py
@@ -56,7 +56,9 @@ class Fake:
     _dhw_accuracy = dhw_acc
     _build_plan_views = Coord._build_plan_views
     _dhw_confidence_band = Coord._dhw_confidence_band
-views = Fake()._build_plan_views(r)
+# The action a solve at START cuts: what the coordinator publishes at the
+# solve instant, so the plan views' active_now is the climate's own reading.
+views = Fake()._build_plan_views(r, opt.get_current_action(r, START))
 
 for key in ("space_plan","dhw_plan"):
     v = views[key]
@@ -164,6 +166,163 @@ views["savings"] = {
     "ledger_rows": _savings_rows,
 }
 
+# R11-OWNER-STATUS-PILL. The card's pill reads the plan sensors' active_now,
+# and the climate entity's hvac_action reads the live action. Between solves
+# the action is re-cut at each step boundary (_cut_action), and boost and the
+# fixed modes rewrite it. So active_now taken from step 0 of the last solve
+# said Idle while the climate said heating. A real coordinator runs a plan
+# [off, on]. It publishes at the solve instant, the null control: no advance
+# and no boost, so the verdict is step 0's either way. It publishes again past
+# the boundary, past the step back off, under a space boost, on a hot-water
+# step and under the fixed comfort mode. Each row compares the pill's two
+# inputs with the climate's own verdict.
+import homeassistant.util.dt as _sp_dt
+from datetime import timedelta, timezone
+from harness import FakeHass, FakeState
+from heatpump_optimizer import boost as _sp_boost
+from heatpump_optimizer.climate import HeatPumpOptimizerClimate
+from heatpump_optimizer.const import MODE_COMFORT
+from heatpump_optimizer.optimizer import OptimizationResult
+
+_SP_T0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
+_sp_space = [0.0, 2.0] + [0.0] * 6
+_sp_dhw = [0.0] * 4 + [2.0] + [0.0] * 3
+_sp_n = len(_sp_space)
+_sp_entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home",
+                            "indoor_temp_entity": "sensor.indoor"})
+_sp_coord = Coord(FakeHass({"sensor.indoor": FakeState("21.0", unit="°C", last_updated=_SP_T0)}), _sp_entry)
+_sp_coord._optimization_result = OptimizationResult(
+    power_schedule=_sp_space, room_temp_trajectory=[21.0] * (_sp_n + 1),
+    slab_temp_trajectory=[22.0] * (_sp_n + 1),
+    timestamps=[_SP_T0 + timedelta(minutes=15 * k) for k in range(_sp_n)], prices=[1.0] * _sp_n,
+    predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
+    optimal_setpoints=[21.0] * _sp_n, status="optimal", dhw_power_schedule=_sp_dhw,
+    dhw_temp_trajectory=[50.0] * (_sp_n + 1),
+    heat_pump_on_schedule=[s + d > 0 for s, d in zip(_sp_space, _sp_dhw)])
+_sp_climate = HeatPumpOptimizerClimate(_sp_coord, _sp_entry)
+
+
+def _sp_publish(minutes, recut=True):
+    """Re-cut the running plan at T0 + ``minutes`` (a fixed mode only re-lays the
+    overlay on its adopted action) and republish without a solve."""
+    real = _sp_dt.now
+    _sp_dt.now = lambda *a, **k: _SP_T0 + timedelta(minutes=minutes)
+    try:
+        _sp_coord._cut_action() if recut else _sp_coord._overlay_boost()
+        _sp_coord.data = _sp_coord._build_data_dict()
+    finally:
+        _sp_dt.now = real
+    data = _sp_coord.data
+    return (str(_sp_climate.hvac_action), data["space_plan"]["active_now"], data["dhw_plan"]["active_now"])
+
+
+_sp_rows = {"solve instant, step 0 off": (_sp_publish(5), ("idle", False, False)),
+            "past the boundary, step 1 on": (_sp_publish(20), ("heating", True, False)),
+            "past the next boundary, off again": (_sp_publish(35), ("idle", False, False))}
+_sp_boost.held_for(_sp_coord).until[_sp_boost.CHANNEL_SPACE] = _SP_T0 + timedelta(hours=3)
+_sp_rows["space boost on an off step"] = (_sp_publish(40), ("heating", True, False))
+_sp_boost.held_for(_sp_coord).until.clear()
+_sp_rows["hot-water step"] = (_sp_publish(65), ("heating", False, True))
+_sp_coord._mode = MODE_COMFORT
+_sp_boost.adopt_plan(_sp_coord, _sp_coord._fixed_mode_action())
+_sp_rows["fixed comfort mode on an off step"] = (_sp_publish(80, recut=False), ("heating", True, False))
+for _sp_name, (_sp_got, _sp_want) in _sp_rows.items():
+    print("status pill:", _sp_name, _sp_got)
+    if _sp_got != _sp_want:
+        issues.append(f"status pill {_sp_name}: (hvac_action, space active_now, dhw active_now) "
+                      f"{_sp_got} != {_sp_want}")
+# card.mjs renders each row's two active_now through the card's own pill and
+# compares it with the row's climate verdict.
+views["status_pill"] = [{"case": _sp_name, "hvac_action": got[0], "space": got[1], "dhw": got[2]}
+                        for _sp_name, (got, _) in _sp_rows.items()]
+
+# The predicate's input domain: every action over a grid straddling each
+# threshold (the 0.1 power fraction, the 0.05 kW channel share, an absent,
+# False or True switch, an absent hot-water share), published through the
+# coordinator to the real climate entity. A channel never heats where the
+# climate is not heating; the climate heats with no channel only where both
+# shares sit at or under CHANNEL_ACTIVE_KW (the residual the body states).
+import itertools
+from heatpump_optimizer.entity import action_heating_channels
+from heatpump_optimizer.thermal_model import CHANNEL_ACTIVE_KW
+_sp_grid = []
+for _on, _norm, _kw, _dkw in itertools.product((None, False, True), (None, 0.0, 0.1, 0.11, 1.0),
+                                               (0.0, 0.05, 0.06, 2.0), (None, 0.0, 0.05, 0.06)):
+    _act = {k: v for k, v in (("heat_pump_on", _on), ("power_normalized", _norm), ("power", _kw),
+                              ("dhw_power", _dkw)) if v is not None}
+    _sp_coord.data = {**_sp_coord.data, "current_action": _act}
+    _heats = str(_sp_climate.hvac_action) == "heating"
+    _ch = action_heating_channels(_act)
+    _sp_grid.append((_act, _heats, _ch))
+_sp_bad = [(a, h, c) for a, h, c in _sp_grid
+           if (any(c) and not h) or (h and not any(c) and (a["power"] > CHANNEL_ACTIVE_KW
+                                                          or (a.get("dhw_power") or 0.0) > CHANNEL_ACTIVE_KW))]
+_sp_resid = sum(1 for _, h, c in _sp_grid if h and not any(c))
+print("status pill grid: actions", len(_sp_grid), "climate heating", sum(h for _, h, _ in _sp_grid),
+      "residual (heating, no channel over the share)", _sp_resid, "parted", len(_sp_bad))
+# The shared rule's own values, since parity alone holds for any rule both
+# sides read: the power-fraction arm (#1683, an action with no switch) heats
+# over 0.1 and not at it; the switch alone heats.
+_sp_val = {(a.get("heat_pump_on"), a.get("power_normalized")): h for a, h, _ in _sp_grid
+           if a["power"] == 2.0 and "dhw_power" not in a}
+if _sp_val != {(on, n): bool(on) or (n or 0.0) > 0.1
+               for on in (None, False, True) for n in (None, 0.0, 0.1, 0.11, 1.0)}:
+    issues.append(f"status pill grid: the climate's heating rule moved: {_sp_val}")
+# A share exactly at CHANNEL_ACTIVE_KW is idle, as channel_heating_steps
+# grades it; no action is no run, as hvac_action reads an empty one.
+from heatpump_optimizer.entity import action_heating
+_sp_edge = (action_heating_channels({"heat_pump_on": True, "power": CHANNEL_ACTIVE_KW,
+                                     "dhw_power": CHANNEL_ACTIVE_KW + 0.01}),
+            action_heating_channels({"heat_pump_on": True, "power": CHANNEL_ACTIVE_KW + 0.01,
+                                     "dhw_power": CHANNEL_ACTIVE_KW}),
+            action_heating(None), action_heating_channels(None))
+if _sp_edge != ((False, True), (True, False), False, (False, False)):
+    issues.append(f"status pill rule at its edges: {_sp_edge}")
+if _sp_bad or not _sp_resid or not any(any(c) for _, _, c in _sp_grid):
+    issues.append(f"status pill grid: climate and channels part on {_sp_bad[:3]}")
+
+# The null control's census: at a solve instant (no step advance, no boost)
+# the fix changes nothing. Every step i of the 24 h solve above is cut at its
+# own start. The rule active_now used to read grades it (step i's draws
+# through channel_heating_steps), and so does the action's rule
+# (action_heating_channels). The two must agree on every step and channel. This is also the step-schedule
+# (heat_pump_on_schedule) versus draw-threshold (planned_draws_run) question:
+# a step where the two on-rules part would show here.
+from heatpump_optimizer.thermal_model import channel_heating_steps
+_sp_old = list(zip(channel_heating_steps(r.power_schedule, r.dhw_power_schedule),
+                   channel_heating_steps(r.dhw_power_schedule, r.power_schedule)))
+_sp_new = [action_heating_channels(opt.get_current_action(r, ts)) for ts in r.timestamps]
+_sp_parted = [i for i, (a, b) in enumerate(zip(_sp_old, _sp_new)) if a != b]
+print("status pill census: steps", len(_sp_new), "heating steps", sum(any(a) for a in _sp_old),
+      "parted", _sp_parted)
+if not _sp_new or not any(any(a) for a in _sp_old) or _sp_parted:
+    issues.append(f"status pill census: the solve-instant rules part at steps {_sp_parted} "
+                  f"of {len(_sp_new)} (or the solve heats nowhere, a vacuous census)")
+
+# next_slot_start used to infer "slot 0 is running" from active_now, which now
+# follows the running action; it reads the plan instead (slot 0 opens at step
+# 0). Checked over the 24 h solve's own space plan, under either active_now.
+# It is slot 1 when slot 0 opens the plan, and the first slot when none does
+# (the same plan with its opening slot dropped). It never moves with active_now.
+from heatpump_optimizer.sensor import SpaceHeatingPlanSensor
+def _sp_next(plan, active):
+    return SpaceHeatingPlanSensor(FakeCoordinator({"space_plan": {**plan, "active_now": active}}),
+                                  FakeEntry()).extra_state_attributes["next_slot_start"]
+_sp_plan = views["space_plan"]
+_sp_late = {**_sp_plan, "slots": _sp_plan["slots"][1:]}
+_sp_one = {**_sp_plan, "slots": _sp_plan["slots"][:1]}
+_sp_none = {**_sp_plan, "slots": []}
+_sp_ns = {(name, a): _sp_next(pl, a) for name, pl in (("opens", _sp_plan), ("late", _sp_late),
+                                                     ("opens alone", _sp_one), ("no slot", _sp_none))
+          for a in (True, False)}
+print("status pill next_slot_start:", _sp_ns)
+_sp_slots = _sp_plan["slots"]
+if not (len(_sp_slots) > 1 and _sp_slots[0]["start"] == _sp_plan["forecast"][0]["t"]
+        and _sp_ns[("opens", True)] == _sp_ns[("opens", False)] == _sp_slots[1]["start"]
+        and _sp_ns[("late", True)] == _sp_ns[("late", False)] == _sp_slots[1]["start"]
+        and {_sp_ns[(k, a)] for k in ("opens alone", "no slot") for a in (True, False)} == {None}):
+    issues.append(f"next_slot_start does not follow the plan's own first slot: {_sp_ns}")
+
 # The rendered-plan payload for card.mjs. The path is shared via HPO_PLANDATA,
 # defaulting to a name derived from this checkout's tests/ directory so a run
 # here can never satisfy (or be satisfied by) a stale file another checkout
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 672ddaefdd..35fd619812 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 17050,
+ "class_excess_loc": 17046,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -8,17 +8,17 @@
  "dead_top_level_symbols": 0,
  "duplication_copies": 3,
  "functions_cc_over_15": 25,
- "functions_cc_over_25": 7,
+ "functions_cc_over_25": 6,
  "import_cycle_modules": 0,
  "in_function_copies": 11,
  "max_cc": 44,
- "max_class_loc": 7634,
+ "max_class_loc": 7630,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21800,
+ "module_excess_loc": 21798,
  "name_kept_members": 38,
- "recorded_at": "95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc",
+ "recorded_at": "b622014654b3fb6772feae63a7d012666e6b9af1",
  "seam_cut_total": 414,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
