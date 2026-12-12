# Review packet #4154
head: e78875523b95d679bea36f6c2c8833ebeb428534
base: 34f1196f9e2e5507311b30154e405ac13c212272

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
arch-score / arch-score id=150768353389 queued
budget-raise-gate / budget-raise-gate id=150768353269 queued
cancel-superseded id=150764444238 queued
codeql id=150768354480 skipped
codeql / Analyze (actions) id=150766451715 queued
codeql / Analyze (javascript-typescript) id=150766451688 queued
codeql / Analyze (python) id=150766451731 queued
governance id=150768354517 skipped
governance / env-matrix id=150766451647 queued
governance / instrument-self-tests id=150766451671 queued
governance / policy-docs id=150766451670 queued
governance / record id=150766453065 skipped
governance / wave-script id=150766451665 queued
hassfest id=150768355256 skipped
hassfest / hassfest id=150766451623 queued
kernel-points id=150768354975 skipped
prelude id=150764443844 success
tests id=150768354603 skipped
tests / arch-instrument id=150767682195 queued
tests / briefs id=150766451716 queued
tests / browser id=150767682253 queued
tests / closure-scope id=150766451674 success
tests / closures id=150767682305 queued
tests / coverage id=150767682277 queued
tests / fast (3.14, 1/4) id=150767682294 queued
tests / fast (3.14, 2/4) id=150767682256 queued
tests / fast (3.14, 3/4) id=150767682271 queued
tests / fast (3.14, 4/4) id=150767682347 queued
tests / mutation id=150766451776 queued
tests / nightly-ha (floor) id=150767682263 queued
tests / nightly-ha (stable) id=150767682227 queued
tests / nightly-status id=150766451664 queued
tests / replay id=150767682255 queued
tests / typing id=150767682189 queued
validate id=150768354889 skipped
validate / validate-hacs id=150766451634 queued

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4154's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 150766451671: queued has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item 1af37daf: R11-DOCS-SCREENSHOTS: R11-DOCS-SCREENSHOTS resolved on origin/handoff/audit-r11-roster
NOTE body item 296550d7: R11-DOCS-SCREENSHOTS: R11-DOCS-SCREENSHOTS resolved on origin/handoff/audit-r11-roster
NOTE body item b9616ad9: R11-D12-tank-ambient-entity: R11-D12-tank-ambient-entity resolved on origin/handoff/audit-r11-roster
NOTE body item 536b58e1: dismissed:earlier rounds' evidence records stay as written
NOTE body item 4e9e8110: dismissed:brief wording; CI's closures job is the detector
NOTE body item 305527aa: dismissed:the fire prompt's pin is the later instruction
NOTE body item 44b8a2e1: dismissed:harness limit, not a repository defect
CARRY-AUDIT: 7 finding item(s): 7 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         GATE_SCOPE=auto ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         GOLDEN_MODE=strict GOLDEN_REF=origin/main python3 tests/golden.py --only winter_single_no_dhw
             `tests/golden.py` is in the tree at this head
  ok         GOLDEN_MODE=drift GOLDEN_REF=06ec32cd4eb813ca492a43e1ff22a73c467993b7 python3 tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         python3 tests/env_drift.py --all
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md
             `tools/pr/prepr.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff f6ac703681eb68fc7d03ea01a0b4e97d13dccf40
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff f6ac703681eb68fc7d03ea01a0b4e97d13dccf40
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=f6ac703681eb68fc7d03ea01a0b4e97d13dccf40 ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         HPO_TYPING_PYTHON=/opt/hpo/venv-ha/bin/python python3 tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         tests/validate.py
             `tests/validate.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head

FIGURES: 20 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json
deleted file mode 100644
index a2adff6e64..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._model_corrections GUARD_OFF 6028069f",
-  "killed_by": "tests/features.py",
-  "old": "        if inlet is None:",
-  "reason": "Recorded by hand for R9-EG-B1 (#1736) on the branch worktree, 2026-10-04, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS; green on CI). The drive is mutation_table's own pool, mutant application, driver invocation and kill rule, run with the red baseline kept: a kill is a failing-check count the unmutated baseline does not already have, here against 1913f0dd736cb66b800b5eabfa6973a917459d83: GUARD_OFF (`if False:`) took tests/features.py from rc=1 failed=2 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json
new file mode 100644
index 0000000000..9fbd147202
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net CLAMP_DROP caacc57e",
+  "killed_by": "tests/features_model.py",
+  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.buffer_room_temp)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return heat - q_house - ua_tank * (0.0)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
similarity index 76%
rename from tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json
rename to tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
index 2a79c7c170..29e7475981 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net RETURN_DEL c52b53d0",
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net RETURN_DEL caacc57e",
   "killed_by": "tests/guard_pins.py",
-  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)",
+  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.buffer_room_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json
new file mode 100644
index 0000000000..b68bf08627
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.buffer_room_temp RETURN_DEL 75572884",
+  "killed_by": "tests/features_model.py",
+  "old": "        return self.tank_room_temp if self.buffer_room_current is None else self.buffer_room_current",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json
deleted file mode 100644
index 2e41077496..0000000000
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net CLAMP_DROP c52b53d0",
-  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)",
-  "reason": "Equivalent on every input production can reach, re-anchored at R11-D12-tank-ambient, which replaced the fixed 20 \u00b0C room with ThermalParameters.tank_room_temp. `net` is only evaluated at `hi`, `lo` and bisection midpoints between them, and `lo = max(20.0, cop_flow_reference_temp)`; cop_flow_reference_temp is a dataclass default of 35.0 that no option, service or loader sets (`git grep -n cop_flow_reference_temp custom_components` names only its declaration and two readers), and the options flow bounds tank_room_temperature to -10..35 \u00b0C (a NumberSelector, max 35). So `temp >= 35 >= tank_room_temp` at every call and `max(0.0, x)` is `x`. The clamp binds only on a tank below its room, which needs cop_flow_reference_temp below the room, a value no install can set. The F1.10 measurement this record carried before (#1808: 20736 inputs, 0 ceilings differing) was taken against the fixed 20 \u00b0C room and is superseded by the bound above.",
-  "verdict": "equivalent"
-}


## Review scope: full (no verdict on verdict/<pr> or a probe/rev-<pr>-* ref names the reviewed head 3eff333865ee768be7f4c19164962594814d40dd, so there is no finding to confirm resolved)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index 6bd2a1738b..d4c5a0c322 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -164,6 +164,7 @@ from .const import (
     CONF_UPPER_FLOOR_AREA_RATIO,
     CONF_BUFFER_TANK_VOLUME,
     CONF_TANK_ROOM_TEMP,
+    CONF_BUFFER_ROOM_TEMP_ENTITY,
     COMBI_TANK_CUSTOM,
     COMBI_TANK_PRESETS,
     CONF_COMBI_DHW_EFFECTIVENESS,
@@ -1828,6 +1829,7 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("building", CONF_BUFFER_TANK_VOLUME, DEFAULT_BUFFER_TANK_VOLUME, _number(10, 1500, 5, 'L'), group="buffer"),
     _F("building", CONF_BUFFER_MAX_TEMP, DEFAULT_BUFFER_MAX_TEMP, _number(40, 90, 1, '°C', slider=True), group="buffer"),
     _F("building", CONF_TANK_ROOM_TEMP, DEFAULT_TANK_ROOM_TEMP, _number(-10, 35, 0.5, '°C'), group="plant_room"),
+    _F("building", CONF_BUFFER_ROOM_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="plant_room"),
     _F("building", CONF_DHW_COMBI_TANK_ENABLED, DEFAULT_DHW_COMBI_TANK_ENABLED, selector.BooleanSelector(), group="combi"),
     _F("building", CONF_DHW_COMBI_TANK_TYPE, DEFAULT_DHW_COMBI_TANK_TYPE, _select([*COMBI_TANK_PRESETS, COMBI_TANK_CUSTOM], 'dhw_combi_tank_type'), group="combi"),
     _F("building", CONF_COMBI_DHW_EFFECTIVENESS, DEFAULT_COMBI_DHW_EFFECTIVENESS, _number(0.1, 1.0, 0.01), group="combi"),
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index a39c1ec5c0..0734cf1124 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1011,6 +1011,7 @@ CONF_DHW_INLET_SEASONAL_AMPLITUDE: Final = "dhw_inlet_seasonal_amplitude"
 DEFAULT_DHW_INLET_SEASONAL_AMPLITUDE: Final = 0.0
 CONF_DHW_INLET_ENTITY: Final = "dhw_inlet_entity"  # live sensor wins over model
 CONF_TANK_ROOM_TEMP: Final = "tank_room_temperature"  # °C air every storage tank loses heat to
+CONF_BUFFER_ROOM_TEMP_ENTITY: Final = "buffer_room_temp_entity"  # live air around the buffer wins over the number
 #: Fraction of drain heat a greywater recovery unit returns to the inlet.
 CONF_GREYWATER_RECOVERY: Final = "greywater_recovery_effectiveness"
 DEFAULT_GREYWATER_RECOVERY: Final = 0.0
@@ -1822,6 +1823,7 @@ SERVICE_SET_BOOST: Final = "set_boost"
 # The buffer tank key is defined after the staleness table above, so its age
 # limit is registered here rather than inline.
 INPUT_MAX_AGE_MINUTES[CONF_BUFFER_TANK_TEMP_ENTITY] = QUIET_STORE_MAX_AGE_MINUTES
+INPUT_MAX_AGE_MINUTES[CONF_BUFFER_ROOM_TEMP_ENTITY] = QUIET_STORE_MAX_AGE_MINUTES  # quiet air; stale: the number
 INPUT_MAX_AGE_MINUTES[CONF_PV_PRODUCTION_ENTITY] = 30.0
 # Matches the indoor sensor: it is the same kind of measurement, read on the
 # same cycle. A key missing from this table gets no age limit at all, which
@@ -1970,6 +1972,7 @@ INPUT_PLAUSIBLE_RANGE_C: Final = {
     CONF_INDOOR_TEMP_ENTITY: ROOM_AIR_RANGE_C,
     CONF_LOWER_FLOOR_TEMP_ENTITY: ROOM_AIR_RANGE_C,
     CONF_OUTDOOR_TEMP_ENTITY: OUTDOOR_AIR_RANGE_C,
+    CONF_BUFFER_ROOM_TEMP_ENTITY: OUTDOOR_AIR_RANGE_C,  # an outdoor buffer's air is outdoor air
     CONF_DHW_TEMP_ENTITY: WATER_RANGE_C,
     CONF_FLOOR_RETURN_TEMP_ENTITY: FLOOR_WATER_RANGE_C,
     CONF_BUFFER_TANK_TEMP_ENTITY: WATER_RANGE_C,
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 3a90ccfc81..ffda86edff 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -105,6 +105,7 @@ from .const import (
     CONF_FLOOR_RETURN_TEMP_ENTITY,
     CONF_LOWER_FLOOR_TEMP_ENTITY,
     CONF_MIXING_VALVE_TARGET_ENTITY,
+    CONF_BUFFER_ROOM_TEMP_ENTITY,
     CONF_DHW_TEMP_ENTITY,
     CONF_DHW_DISINFECTION_SWITCH_ENTITY,
     CONF_DHW_SCHEDULE_ENABLED,
@@ -2919,6 +2920,18 @@ def _dhw_inlet_c(hass: HomeAssistant, entity_id: Any) -> float | None:
     return value if value is not None and -5.0 <= value <= 35.0 else None
 
 
+def _live_sensor_fields(hass: HomeAssistant, config: EntryConfig, params: ThermalParameters, now: datetime) -> dict[str, Any]:
+    """The model's live-sensor corrections, each falling back to its configured value, never a guess.
+
+    The inlet probe wins over the seasonal model (amplitude zero: the configured mean); the
+    buffer-room probe, read under the staleness rules, over ``None`` (``buffer_room_temp``'s tank room).
+    """
+    inlet = _dhw_inlet_c(hass, config.dhw_inlet_entity)
+    room = entry_reader(hass, config, now=dt_util.utcnow).read(CONF_BUFFER_ROOM_TEMP_ENTITY)
+    return {"dhw_inlet_current": params.seasonal_inlet_temp(now.timetuple().tm_yday) if inlet is None else inlet,
+            "buffer_room_current": room.value if room.ok else None}
+
+
 def _unit_scale_of(state: Any, attribute: str, table: dict[Any, float]) -> float:
     """Factor converting a weather entity's ``attribute`` unit to the model's.
 
@@ -4292,11 +4305,6 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         ctx = getattr(self, "_ctx", self)
         aperture_on = ctx._config.solar_aperture_learning_enabled
         gains_on = ctx._config.internal_gains_learning_enabled
-        # The inlet: live sensor wins, then the seasonal model, whose
-        # default amplitude of zero keeps it at the configured mean.
-        inlet = _dhw_inlet_c(self.hass, ctx._config.dhw_inlet_entity)
-        if inlet is None:
-            inlet = ctx._thermal_params.seasonal_inlet_temp(now.timetuple().tm_yday)
         return {
             "solar_aperture_scale": (
                 float(self._solar_aperture["scale"])
@@ -4309,7 +4317,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
                 if gains_on and self._internal_gains_profile is not None
                 else None
             ),
-            "dhw_inlet_current": inlet,
+            **_live_sensor_fields(self.hass, ctx._config, ctx._thermal_params, now),
             # #1067: what a direct plant's priced flow is read against (inert off).
             "flow_curve_bias": self._flow_bias.bias_k,
             "flow_curve_indoor_target": self.target_temperature,
@@ -5565,7 +5573,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0
         fold = fold_buffer_cooling(
             self._buffer_cooling_rate, previous_temp, buffer_temp, dt_h, self._buffer_cooling_bounds(),
-            getattr(self, "_ctx", self)._thermal_params.tank_room_temp)
+            getattr(self, "_ctx", self)._thermal_params.buffer_room_temp)
         if fold is None:
             return
         observed, rate = fold
diff --git a/custom_components/heatpump_optimizer/entry_config.py b/custom_components/heatpump_optimizer/entry_config.py
index 161a604a9d..a9714f6a01 100644
--- a/custom_components/heatpump_optimizer/entry_config.py
+++ b/custom_components/heatpump_optimizer/entry_config.py
@@ -134,6 +134,7 @@ class EntryConfig(Mapping[str, Any]):
     # Entity slots.
     away_presence_entity: str | None = _entity_slot()
     away_return_entity: str | None = _entity_slot()
+    buffer_room_temp_entity: str | None = _entity_slot()
     compressor_freq_entity: str | None = _entity_slot()
     compressor_freq_sensor: str | None = _entity_slot()
     dhw_disinfection_switch_entity: str | None = _entity_slot()
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index cf04002db3..239de78bab 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -1371,7 +1371,7 @@ def _thermostat_demand(
         )
     if p.two_zone_enabled:
         need += p.buffer_tank_heat_loss_coefficient * max(
-            0.0, state.buffer_tank_temperature - p.tank_room_temp
+            0.0, state.buffer_tank_temperature - p.buffer_room_temp
         )
     return need
 
@@ -3841,7 +3841,7 @@ class HeatPumpOptimizer:
             solar_mean,
         )
         return stored_heat_survival(
-            params.buffer_tank_heat_loss_coefficient, float(cap), demand, params.tank_room_temp,
+            params.buffer_tank_heat_loss_coefficient, float(cap), demand, params.buffer_room_temp,
         )
 
     def _terminal_cost(
@@ -6269,7 +6269,7 @@ class HeatPumpOptimizer:
                 out_mean, "buffer", store_temp=temp, humidity=humidity
             )
             heat: float = delivered_heat_kw(p, cop, p.max_electrical_power)
-            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)
+            return heat - q_house - ua_tank * max(0.0, temp - p.buffer_room_temp)
 
         if net(hi) > 0.0:
             return hi
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 630ea2fc56..a70d20d2c8 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -950,10 +950,12 @@
           "plant_room": {
             "name": "Room the tanks stand in",
             "data": {
-              "tank_room_temperature": "Tank room temperature"
+              "tank_room_temperature": "Tank room temperature",
+              "buffer_room_temp_entity": "Buffer room temperature sensor (optional)"
             },
             "data_description": {
-              "tank_room_temperature": "Average air temperature around the storage tanks (hot water, buffer, wood and combi alike), which they lose standing heat to. Keep 20 °C for tanks indoors; set the yearly average of an unheated cellar, garage or outbuilding where yours stand there."
+              "tank_room_temperature": "Average air temperature around the storage tanks (hot water, buffer, wood and combi alike), which they lose standing heat to. Keep 20 °C for tanks indoors; set the yearly average of an unheated cellar, garage or outbuilding where yours stand there.",
+              "buffer_room_temp_entity": "A temperature sensor in the air around the buffer tank, for a buffer outdoors or in an unheated space. When set, its live reading replaces the tank room temperature above for the buffer (and a combi tank, which is the buffer) only; while it is unavailable or stale, the number above is used. Hot water and wood tanks keep the number."
             }
           },
           "combi": {
diff --git a/custom_components/heatpump_optimizer/sysid.py b/custom_components/heatpump_optimizer/sysid.py
index 96e31e12c9..d8da230530 100644
--- a/custom_components/heatpump_optimizer/sysid.py
+++ b/custom_components/heatpump_optimizer/sysid.py
@@ -242,7 +242,7 @@ def _held_state(model: ThermalModel, observed: float, outdoor: float) -> Thermal
                 [0.0, k_slab, -(a_f + k_slab), a_f],
                 [1.0, 0.0, a_f, -(a_r + a_f + k_b)],
             ]),
-            np.array([up_rhs + a_r * observed, lo_rhs, 0.0, -a_r * observed - p.tank_room_temp * k_b]),
+            np.array([up_rhs + a_r * observed, lo_rhs, 0.0, -a_r * observed - p.buffer_room_temp * k_b]),
             rcond=None,
         )
     return ThermalState(
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index b858154305..e0a2bd8911 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -137,10 +137,6 @@ _LOGGER = logging.getLogger(__name__)
 # re-exported here so the many uses below read unchanged.
 WATER_SPECIFIC_HEAT: float = _WATER_SPECIFIC_HEAT
 
-# The storage tanks' room when the entry names none; every standing loss is taken
-# against ``ThermalParameters.tank_room_temp`` (#1741), which defaults to it.
-TANK_ROOM_AMBIENT_TEMP: float = DEFAULT_TANK_ROOM_TEMP
-
 # Physical floor for the thermal-mass stores the per-step model divides by.
 # 0.1 kWh/°C is about 90 litres of water — already implausibly small for a
 # room, a slab or a floor; anything below it is a typo or a bad service
@@ -520,7 +516,8 @@ class ThermalParameters:
     # The cold-water inlet (annual mean): the one default `from_config` and
     # the options flow also read, so moving it moves every site at once.
     dhw_inlet_temp: float = DEFAULT_DHW_INLET_TEMP  # °C
-    tank_room_temp: float = TANK_ROOM_AMBIENT_TEMP  # °C air every tank loses standby heat to
+    tank_room_temp: float = DEFAULT_TANK_ROOM_TEMP  # °C air every tank loses standby heat to (#1741)
+    buffer_room_current: float | None = None  # °C, this cycle's buffer-room probe; read ``buffer_room_temp``
     #: Seasonal swing amplitude, °C; 0 keeps the inlet constant year-round.
     dhw_inlet_seasonal_amplitude: float = 0.0
     #: The inlet the coordinator resolved for "now" (live sensor, or the
@@ -811,6 +808,11 @@ class ThermalParameters:
         self._dhw_ua_cache = (key, value)
         return value
 
+    @property
+    def buffer_room_temp(self) -> float:
+        """The air the buffer (and a combi store, which is it) loses heat to: its probe, else the tank room, °C."""
+        return self.tank_room_temp if self.buffer_room_current is None else self.buffer_room_current
+
     @property
     def dhw_inlet_reference(self) -> float:
         """The cold-water temperature the tank refills at, °C.
@@ -2098,8 +2100,8 @@ class DhwStore:
     effectiveness: float
     inlet_c: float
     combi: bool
-    #: The air the store stands in, °C (``ThermalParameters.tank_room_temp``).
-    ambient_c: float = TANK_ROOM_AMBIENT_TEMP
+    #: The air the store stands in, °C (``tank_room_temp``; a combi store's is ``buffer_room_temp``).
+    ambient_c: float = DEFAULT_TANK_ROOM_TEMP
 
     def store_temp_for_tap(self, tap_c: float) -> float:
         """The store temperature at which the tap delivers ``tap_c``."""
@@ -2147,7 +2149,7 @@ def dhw_store_of(p: ThermalParameters) -> DhwStore:
         buffer_capacity(p), p.buffer_tank_heat_loss_coefficient,
         p.buffer_store_volume, min(p.dhw_max_temp, p.buffer_max_temp),
         min(p.dhw_hard_max_temp, p.buffer_max_temp), eps,
-        p.dhw_inlet_reference, True, p.tank_room_temp,
+        p.dhw_inlet_reference, True, p.buffer_room_temp,
     )
 
 
@@ -3834,7 +3836,7 @@ class ThermalModel:
         rad_fraction = p.radiator_power_fraction
 
         # Buffer tank loss to the room it stands in
-        q_buf_loss = p.buffer_tank_heat_loss_coefficient * (T_buf - p.tank_room_temp)
+        q_buf_loss = p.buffer_tank_heat_loss_coefficient * (T_buf - p.buffer_room_temp)
 
         # A priced second source's share of each circuit (R11-OUTSIDE-HYBRID-SOURCE).
         src_rad = src_floor = 0.0
@@ -4526,7 +4528,7 @@ class ThermalModel:
                 if p.two_zone_enabled:
                     u_upper, u_lower = u_first, u_second
                     q_buf_loss = p.buffer_tank_heat_loss_coefficient * (
-                        T_buf - p.tank_room_temp
+                        T_buf - p.buffer_room_temp
                     )
                     # COP: only the flow-temp correction varies per element
                     # (the scalar law is _batch_cop's); the draws' heat per
diff --git a/custom_components/heatpump_optimizer/translations/da.json b/custom_components/heatpump_optimizer/translations/da.json
index 3e53b47c34..7c2b390ced 100644
--- a/custom_components/heatpump_optimizer/translations/da.json
+++ b/custom_components/heatpump_optimizer/translations/da.json
@@ -950,10 +950,12 @@
           "plant_room": {
             "name": "Rummet, tankene står i",
             "data": {
-              "tank_room_temperature": "Rumtemperatur i tankrummet"
+              "tank_room_temperature": "Rumtemperatur i tankrummet",
+              "buffer_room_temp_entity": "Lufttemperaturføler ved buffertanken (valgfri)"
             },
             "data_description": {
-              "tank_room_temperature": "Gennemsnitlig lufttemperatur omkring lagertankene (varmt vand, buffer, brænde og kombi), som de taber stående varme til. Behold 20 °C for tanke indendørs; sæt årsgennemsnittet for en uopvarmet kælder, garage eller udhus, hvor dine står der."
+              "tank_room_temperature": "Gennemsnitlig lufttemperatur omkring lagertankene (varmt vand, buffer, brænde og kombi), som de taber stående varme til. Behold 20 °C for tanke indendørs; sæt årsgennemsnittet for en uopvarmet kælder, garage eller udhus, hvor dine står der.",
+              "buffer_room_temp_entity": "En temperaturføler i luften omkring buffertanken, til en buffer udendørs eller i et uopvarmet rum. Når den er sat, erstatter dens aktuelle måling tankrummets temperatur ovenfor for bufferen (og en kombitank, som er bufferen) alene; mens den er utilgængelig eller forældet, bruges tallet ovenfor. Varmtvands- og brændetanke beholder tallet."
             }
           },
           "combi": {
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 923bf78d20..0987e08842 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -950,10 +950,12 @@
           "plant_room": {
             "name": "Raum, in dem die Speicher stehen",
             "data": {
-              "tank_room_temperature": "Temperatur im Speicherraum"
+              "tank_room_temperature": "Temperatur im Speicherraum",
+              "buffer_room_temp_entity": "Temperatursensor am Pufferstandort (optional)"
             },
             "data_description": {
-              "tank_room_temperature": "Mittlere Lufttemperatur um die Speicher (Warmwasser, Puffer, Holz und Kombispeicher gleichermaßen), an die sie Stillstandswärme verlieren. Behalte 20 °C für Speicher im Haus; trage den Jahresmittelwert eines unbeheizten Kellers, einer Garage oder eines Nebengebäudes ein, wenn deine dort stehen."
+              "tank_room_temperature": "Mittlere Lufttemperatur um die Speicher (Warmwasser, Puffer, Holz und Kombispeicher gleichermaßen), an die sie Stillstandswärme verlieren. Behalte 20 °C für Speicher im Haus; trage den Jahresmittelwert eines unbeheizten Kellers, einer Garage oder eines Nebengebäudes ein, wenn deine dort stehen.",
+              "buffer_room_temp_entity": "Ein Temperatursensor in der Luft um den Pufferspeicher, für einen Puffer im Freien oder in einem unbeheizten Raum. Wenn gesetzt, ersetzt sein Messwert die obige Speicherraumtemperatur nur für den Puffer (und einen Kombispeicher, der der Puffer ist); solange er nicht verfügbar oder veraltet ist, gilt die obige Zahl. Warmwasser- und Holzspeicher behalten die Zahl."
             }
           },
           "combi": {
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 630ea2fc56..a70d20d2c8 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -950,10 +950,12 @@
           "plant_room": {
             "name": "Room the tanks stand in",
             "data": {
-              "tank_room_temperature": "Tank room temperature"
+              "tank_room_temperature": "Tank room temperature",
+              "buffer_room_temp_entity": "Buffer room temperature sensor (optional)"
             },
             "data_description": {
-              "tank_room_temperature": "Average air temperature around the storage tanks (hot water, buffer, wood and combi alike), which they lose standing heat to. Keep 20 °C for tanks indoors; set the yearly average of an unheated cellar, garage or outbuilding where yours stand there."
+              "tank_room_temperature": "Average air temperature around the storage tanks (hot water, buffer, wood and combi alike), which they lose standing heat to. Keep 20 °C for tanks indoors; set the yearly average of an unheated cellar, garage or outbuilding where yours stand there.",
+              "buffer_room_temp_entity": "A temperature sensor in the air around the buffer tank, for a buffer outdoors or in an unheated space. When set, its live reading replaces the tank room temperature above for the buffer (and a combi tank, which is the buffer) only; while it is unavailable or stale, the number above is used. Hot water and wood tanks keep the number."
             }
           },
           "combi": {
diff --git a/custom_components/heatpump_optimizer/translations/fi.json b/custom_components/heatpump_optimizer/translations/fi.json
index b4de8a7bcf..eea7ad3842 100644
--- a/custom_components/heatpump_optimizer/translations/fi.json
+++ b/custom_components/heatpump_optimizer/translations/fi.json
@@ -950,10 +950,12 @@
           "plant_room": {
             "name": "Huone, jossa varaajat sijaitsevat",
             "data": {
-              "tank_room_temperature": "Varaajahuoneen lämpötila"
+              "tank_room_temperature": "Varaajahuoneen lämpötila",
+              "buffer_room_temp_entity": "Puskurivaraajan ympäristön lämpötila-anturi (valinnainen)"
             },
             "data_description": {
-              "tank_room_temperature": "Varastovaraajien (käyttövesi, puskuri, puu ja yhdistelmä) ympärillä olevan ilman keskilämpötila, johon ne menettävät seisontalämpöä. Pidä 20 °C sisätiloissa oleville varaajille; aseta lämmittämättömän kellarin, autotallin tai ulkorakennuksen vuosikeskiarvo, jos varaajasi ovat siellä."
+              "tank_room_temperature": "Varastovaraajien (käyttövesi, puskuri, puu ja yhdistelmä) ympärillä olevan ilman keskilämpötila, johon ne menettävät seisontalämpöä. Pidä 20 °C sisätiloissa oleville varaajille; aseta lämmittämättömän kellarin, autotallin tai ulkorakennuksen vuosikeskiarvo, jos varaajasi ovat siellä.",
+              "buffer_room_temp_entity": "Lämpötila-anturi puskurivaraajaa ympäröivässä ilmassa, ulkona tai lämmittämättömässä tilassa olevaa puskuria varten. Kun se on asetettu, sen ajantasainen lukema korvaa yllä olevan varaajahuoneen lämpötilan vain puskurille (ja yhdistelmävaraajalle, joka on puskuri); kun lukema ei ole saatavilla tai on vanhentunut, käytetään yllä olevaa lukua. Käyttövesi- ja puuvaraajat käyttävät edelleen lukua."
             }
           },
           "combi": {
diff --git a/custom_components/heatpump_optimizer/translations/nb.json b/custom_components/heatpump_optimizer/translations/nb.json
index 47e79c2d8d..43c4cfe8bc 100644
--- a/custom_components/heatpump_optimizer/translations/nb.json
+++ b/custom_components/heatpump_optimizer/translations/nb.json
@@ -950,10 +950,12 @@
           "plant_room": {
             "name": "Rommet tankene står i",
             "data": {
-              "tank_room_temperature": "Temperatur i tankrommet"
+              "tank_room_temperature": "Temperatur i tankrommet",
+              "buffer_room_temp_entity": "Lufttemperatursensor ved buffertanken (valgfritt)"
             },
             "data_description": {
-              "tank_room_temperature": "Gjennomsnittlig lufttemperatur rundt lagertankene (varmtvann, buffer, ved og kombi), som de taper stående varme til. Behold 20 °C for tanker innendørs; sett årsgjennomsnittet for en uoppvarmet kjeller, garasje eller uthus der dine står."
+              "tank_room_temperature": "Gjennomsnittlig lufttemperatur rundt lagertankene (varmtvann, buffer, ved og kombi), som de taper stående varme til. Behold 20 °C for tanker innendørs; sett årsgjennomsnittet for en uoppvarmet kjeller, garasje eller uthus der dine står.",
+              "buffer_room_temp_entity": "En temperatursensor i luften rundt buffertanken, for en buffer utendørs eller i et uoppvarmet rom. Når den er satt, erstatter den aktuelle målingen tankrommets temperatur ovenfor for bufferen (og en kombitank, som er bufferen) alene; mens den er utilgjengelig eller utdatert, brukes tallet ovenfor. Varmtvanns- og vedtanker beholder tallet."
             }
           },
           "combi": {
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 322c93ce4f..09eec70ba0 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -950,10 +950,12 @@
           "plant_room": {
             "name": "Rummet tankarna står i",
             "data": {
-              "tank_room_temperature": "Temperatur i tankrummet"
+              "tank_room_temperature": "Temperatur i tankrummet",
+              "buffer_room_temp_entity": "Temperaturgivare vid ackumulatortanken (valfritt)"
             },
             "data_description": {
-              "tank_room_temperature": "Medeltemperaturen i luften runt förrådstankarna (varmvatten, ackumulator, ved och kombitank lika), som de förlorar stilleståndsvärme till. Behåll 20 °C för tankar inomhus; ange årsmedelvärdet för en ouppvärmd källare, ett garage eller en uthusbyggnad om dina står där."
+              "tank_room_temperature": "Medeltemperaturen i luften runt förrådstankarna (varmvatten, ackumulator, ved och kombitank lika), som de förlorar stilleståndsvärme till. Behåll 20 °C för tankar inomhus; ange årsmedelvärdet för en ouppvärmd källare, ett garage eller en uthusbyggnad om dina står där.",
+              "buffer_room_temp_entity": "En temperaturgivare i luften runt ackumulatortanken, för en tank utomhus eller i ett ouppvärmt utrymme. Om satt ersätter dess mätvärde tankrummets temperatur ovan för ackumulatortanken (och en kombitank, som är ackumulatortanken) enbart; medan den är otillgänglig eller inaktuell används talet ovan. Varmvatten- och vedtankar behåller talet."
             }
           },
           "combi": {
diff --git a/custom_components/heatpump_optimizer/valve_store.py b/custom_components/heatpump_optimizer/valve_store.py
index f9faa649a0..9b9f91b8cf 100644
--- a/custom_components/heatpump_optimizer/valve_store.py
+++ b/custom_components/heatpump_optimizer/valve_store.py
@@ -118,7 +118,7 @@ def single_valve_rates(
     c_buf = buffer_capacity(p)
     flow_set = valve_flow_set(p, valve_target, outdoor_temp, u_eff, ua)
     q_buf_loss = p.buffer_tank_heat_loss_coefficient * (
-        T_buf - p.tank_room_temp
+        T_buf - p.buffer_room_temp
     )
     source_kw: Any = 0.0
     lifted = source_active(source)
@@ -279,7 +279,7 @@ def valve_charge_demand(
     tank = state.buffer_tank_temperature
     goal = valve_hold_temperature(
         model, state, need_kw, outdoor_temp, wind_speed, precipitation)
-    loss = p.buffer_tank_heat_loss_coefficient * (tank - p.tank_room_temp)
+    loss = p.buffer_tank_heat_loss_coefficient * (tank - p.buffer_room_temp)
     return (
         _circuit_draw(circuits, tank) + loss
         + buffer_capacity(p) * (goal - tank) / dt_hours
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index 9efc91c91e..9897b279c4 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -84,6 +84,7 @@ const STRINGS = {
     "health.steps": "{n} steps",
     "health.solve_time": "{s} s",
     "health.input_away_presence_entity": "Away indicator",
+    "health.input_buffer_room_temp_entity": "Buffer room temperature sensor",
     "health.input_buffer_tank_temp_entity": "Buffer tank temperature sensor",
     "health.input_buffer_tank_temp_entity_system_water": "System water temperature sensor",
     "health.input_compressor_freq_entity": "Compressor frequency entity",
@@ -1038,6 +1039,7 @@ const STRINGS = {
     "health.steps": "{n} steg",
     "health.solve_time": "{s} s",
     "health.input_away_presence_entity": "Indikator för bortavaro",
+    "health.input_buffer_room_temp_entity": "Temperaturgivare vid ackumulatortanken",
     "health.input_buffer_tank_temp_entity": "Temperaturgivare för buffertank",
     "health.input_buffer_tank_temp_entity_system_water": "Temperaturgivare för systemvatten",
     "health.input_compressor_freq_entity": "Entitet för kompressorfrekvens",
@@ -1940,6 +1942,7 @@ const STRINGS = {
     "health.steps": "{n} Schritte",
     "health.solve_time": "{s} s",
     "health.input_away_presence_entity": "Abwesenheitsanzeige",
+    "health.input_buffer_room_temp_entity": "Temperatursensor am Pufferstandort",
     "health.input_buffer_tank_temp_entity": "Temperatursensor Pufferspeicher",
     "health.input_buffer_tank_temp_entity_system_water": "Temperatursensor Systemwasser",
     "health.input_compressor_freq_entity": "Entität der Verdichterfrequenz",
@@ -2656,6 +2659,7 @@ const STRINGS = {
     "health.steps": "{n} vaihetta",
     "health.solve_time": "{s} s",
     "health.input_away_presence_entity": "Poissaolon ilmaisin",
+    "health.input_buffer_room_temp_entity": "Puskurivaraajan ympäristön lämpötila-anturi",
     "health.input_buffer_tank_temp_entity": "Puskurivaraajan lämpötila-anturi",
     "health.input_buffer_tank_temp_entity_system_water": "Järjestelmän veden lämpötila-anturi",
     "health.input_compressor_freq_entity": "Kompressorin taajuusentiteetti",
@@ -3363,6 +3367,7 @@ const STRINGS = {
     "health.steps": "{n} steg",
     "health.solve_time": "{s} s",
     "health.input_away_presence_entity": "Borte-indikator",
+    "health.input_buffer_room_temp_entity": "Lufttemperatursensor ved buffertanken",
     "health.input_buffer_tank_temp_entity": "Temperatursensor for buffertanken",
     "health.input_buffer_tank_temp_entity_system_water": "Temperatursensor for systemvann",
     "health.input_compressor_freq_entity": "Entitet for kompressorfrekvens",
@@ -4070,6 +4075,7 @@ const STRINGS = {
     "health.steps": "{n} trin",
     "health.solve_time": "{s} s",
     "health.input_away_presence_entity": "Indikator for fravær",
+    "health.input_buffer_room_temp_entity": "Lufttemperaturføler ved buffertanken",
     "health.input_buffer_tank_temp_entity": "Sensor for temperatur i buffertanken",
     "health.input_buffer_tank_temp_entity_system_water": "Sensor for temperatur i systemvandet",
     "health.input_compressor_freq_entity": "Entitet for kompressorfrekvens",
diff --git a/dev/audit/harnesses/r10_dhw_charge_settle_p90.py b/dev/audit/harnesses/r10_dhw_charge_settle_p90.py
index ed7f04080d..b45aece1db 100644
--- a/dev/audit/harnesses/r10_dhw_charge_settle_p90.py
+++ b/dev/audit/harnesses/r10_dhw_charge_settle_p90.py
@@ -35,9 +35,9 @@ from datetime import datetime, timedelta
 import numpy as np
 
 from heatpump_optimizer import dhw_learning as dl
-from heatpump_optimizer.const import DHW_COOLING_RATE_MAX
+from heatpump_optimizer.const import DEFAULT_TANK_ROOM_TEMP, DHW_COOLING_RATE_MAX
 from heatpump_optimizer.dhw_draws import labels_for
-from heatpump_optimizer.thermal_model import TANK_ROOM_AMBIENT_TEMP, ThermalParameters
+from heatpump_optimizer.thermal_model import ThermalParameters
 
 STEP_MIN = 5
 DAYS = 28
@@ -103,7 +103,7 @@ def run(
     loop = asyncio.new_event_loop()
     for i in range(DAYS * 24 * 60):
         day, minute = divmod(i, 24 * 60)
-        t_true -= true_rate * (t_true - TANK_ROOM_AMBIENT_TEMP) / 25.0 / 60.0
+        t_true -= true_rate * (t_true - DEFAULT_TANK_ROOM_TEMP) / 25.0 / 60.0
         if draw_min <= minute < draw_min + 15:  # the morning draw, over 15 min
             t_true -= draws_kwh[day] / 15.0 / cap
         since_charge = minute - CHARGE_START_MIN
diff --git a/dev/programme/delivery/4154.md b/dev/programme/delivery/4154.md
new file mode 100644
index 0000000000..4a95cbd8ca
--- /dev/null
+++ b/dev/programme/delivery/4154.md
@@ -0,0 +1 @@
+- [#4154](https://github.com/tvofi/heatpump_optimizer/pull/4154) — **open**, R11-D12-tank-ambient-entity: the tank ambient from a room entity (R11-D12-tank-ambient-entity)
diff --git a/docs/configuration.md b/docs/configuration.md
index 39fe1d69ed..03248d73e9 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -1130,6 +1130,7 @@ catalog below keys off.
 | Buffer tank size | 35 L | 10–1500, 5 steps | The tank between pump and circuits. It is only planned around as a store when a throttling valve exists and the volume is at least 100 L; below that it holds less than one optimizer step of heat. |
 | Maximum buffer tank temperature | 70 °C | 40–90 | A hard ceiling. The tank is never charged above this, however cheap electricity is. |
 | Tank room temperature | 20 °C | −10–35 | The average air temperature around the storage tanks: the hot-water tank, the buffer, the wood tank and a combi store alike lose their standing heat to it. Keep 20 °C for tanks indoors. For tanks in an unheated cellar, garage or outbuilding, enter that room's yearly average: a 55 °C tank in a 10 °C cellar loses heat across 45 °C, not the 35 °C an indoor tank does. A learned cooling rate is kept as it is when you change this. |
+| Buffer room temperature sensor | — | — | Optional. A temperature sensor in the air around the buffer tank, for a buffer outdoors or in an unheated space where a yearly average misprices its standing loss in every season. When set, its live reading takes the place of the tank room temperature for the buffer, and for a combi store, which is the buffer; the hot-water and wood tanks keep the number. While the sensor is unavailable, stale (no report for 6 hours) or reads outside −70–70 °C, the number is used. |
 | Hot water is made from the buffer tank (combi tank) | off | on/off | For one tank of heating water that serves both heating and hot water with no separate hot water tank: a multifunction or hygiene store with an internal coil, a tank-in-tank, or a fresh-water station on the buffer. The buffer and the hot water are then planned as **one** store, so its heat is counted once. Refused unless the buffer is a store (a throttling valve and at least 100 L), hot water is on and no wood coil heats the hot water. Enter the tank's heating-water volume as the buffer size. For the buffer cooling rate, prefer the datasheet's ErP standing loss S in watts at 65 °C: the loss per kelvin is S / 45 K, assuming a 20 °C room. Example: 111 W over 504 L is 2.47 W/K, about 0.106 °C/h at the 25 K reference. One probe is read as the whole tank's mean, so point the buffer sensor at the middle well (with a hot water sensor only, that one is used). A tall, stratified store without a middle well has no single probe that reads its mean, and a top probe alone reads high, so the plan believes the tank holds more heat than it does. Make the buffer temperature entity a template sensor averaging a top and a bottom probe instead. That average is an estimate of the mean, not the mean itself: the temperature between the two probes does not change in a straight line. As an example, not a guarantee: on one user's 600 L store the top and bottom probes differed by a median 24.8 K, and the top probe alone overstated the stored heat by about 9 kWh. Two tanks in one shell, a buffer section under a hot water section, are not a combi tank: set them up as two tanks. While it is on, DHW Heating Cost (next 24 h), DHW Energy (lifetime) and DHW Cost (lifetime) are counted by use. The heat pump's hot-water mode also buys the space heat drawn from the tank, and no meter can split one store by use, so each counts the tap's share of the heat the plan draws from the tank over its day, and the space heat drawn from the tank counts as space heating. Each says so in its `dhw_split` attribute, and so does the climate entity. |
 | How the tank makes hot water | Internal coil | Internal coil / Tank-in-tank / Fresh-water station / Custom | Changing it fills in the two numbers below (coil 0.85 and 30 L, tank-in-tank 0.95 and 150 L, station 0.75 and 0 L); edit them afterwards, or choose Custom. A multifunction store with a 40 L coil is Internal coil with 40 L. |
 | Exchanger effectiveness | 0.85 | 0.1–1 | (tap − cold inlet) / (tank − cold inlet) at your usual draw flow. It moves the tank temperature a tap minimum needs (45 °C at the tap from a 10 °C inlet needs 51.2 °C in the tank at 0.85); the legionella target stays a tank temperature. A station's effectiveness falls with flow (one table: 0.88 at 16 L/min, 0.58 at 38 L/min), so read it at your typical flow; manufacturers recommend at most 60 °C on the primary side. **To measure yours:** charge the tank, then let hot water run at full flow for a few minutes with a thermometer in the stream, until the tap temperature stops changing; read the tank sensor the optimizer uses at the same moment (the ratio belongs to that sensor, wherever it sits in the tank); then let the cold tap run until it settles and enter that reading as *Cold water inlet temperature* (Hot water tank and inlet), or fit a sensor on the cold pipe and set *Cold water inlet sensor*. Divide as above. Do this with a fully charged tank: when the tank is warmer at the top than at the sensor, as after a few showers, the same install read 1.10–1.15 against 0.96 when full. Read the tap value in the stream, not on the pipe, and a hot tank (50 °C and up) gives a larger difference to divide by and so a steadier result than a cool one. |
diff --git a/tests/closures.json b/tests/closures.json
index b66d625c92..ff1f05287f 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -3442,12 +3442,14 @@
    "custom_components/heatpump_optimizer/comfort_band.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/comfort_learning.py",
+   "custom_components/heatpump_optimizer/config_flow.py",
    "custom_components/heatpump_optimizer/const.py",
    "custom_components/heatpump_optimizer/coordinator.py",
    "custom_components/heatpump_optimizer/cop_law.py",
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/device_prefill.py",
    "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
@@ -3489,6 +3491,7 @@
    "custom_components/heatpump_optimizer/manual_plan.py",
    "custom_components/heatpump_optimizer/mixing_valve.py",
    "custom_components/heatpump_optimizer/modbus_prefill.py",
+   "custom_components/heatpump_optimizer/name_match.py",
    "custom_components/heatpump_optimizer/narrative.py",
    "custom_components/heatpump_optimizer/number_restore.py",
    "custom_components/heatpump_optimizer/off_restore.py",
@@ -3498,6 +3501,7 @@
    "custom_components/heatpump_optimizer/plan_slots.py",
    "custom_components/heatpump_optimizer/plan_step.py",
    "custom_components/heatpump_optimizer/power_guard.py",
+   "custom_components/heatpump_optimizer/prefill_offer.py",
    "custom_components/heatpump_optimizer/presets.py",
    "custom_components/heatpump_optimizer/price_model.py",
    "custom_components/heatpump_optimizer/price_tiles.py",
@@ -3507,6 +3511,7 @@
    "custom_components/heatpump_optimizer/pump_schedule.py",
    "custom_components/heatpump_optimizer/pump_signals.py",
    "custom_components/heatpump_optimizer/pv.py",
+   "custom_components/heatpump_optimizer/quick_setup.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
@@ -3538,6 +3543,7 @@
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/data_entry_flow.py",
    "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/aiohttp_client.py",
@@ -3548,7 +3554,9 @@
    "tests/hastub/homeassistant/helpers/entity_registry.py",
    "tests/hastub/homeassistant/helpers/event.py",
    "tests/hastub/homeassistant/helpers/issue_registry.py",
+   "tests/hastub/homeassistant/helpers/selector.py",
    "tests/hastub/homeassistant/helpers/storage.py",
+   "tests/hastub/homeassistant/helpers/translation.py",
    "tests/hastub/homeassistant/helpers/update_coordinator.py",
    "tests/hastub/homeassistant/loader.py",
    "tests/hastub/homeassistant/util/__init__.py",
@@ -7882,7 +7890,7 @@
   },
   "tests/card_drift.mjs": {
    "rc": 0,
-   "seconds": 4.3
+   "seconds": 5.0
   },
   "tests/config_flow_steps.py": {
    "rc": 0,
@@ -7962,7 +7970,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 27.8
+   "seconds": 13.0
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -8014,7 +8022,7 @@
   },
   "tests/validate.py": {
    "rc": 0,
-   "seconds": 22.2
+   "seconds": 45.0
   },
   "tests/wood_advisor.py": {
    "rc": 0,
diff --git a/tests/features.py b/tests/features.py
index 53a81315bc..a99d696995 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -10342,6 +10342,7 @@ runtime_only = {
     "defrost_derate",           # learned per temperature/humidity bucket
     "ambient_humidity",         # current conditions, set per update
     "dhw_inlet_current",        # resolved per solve: live sensor or season
+    "buffer_room_current",      # resolved per refresh: the buffer-room sensor, else None
     "dhw_window_ready_energy",  # learned per-window quantiles, set per solve
     "dhw_legionella_price_ceiling",  # from the price prior, set per solve
     "dhw_ready_margin_c",       # #11 feedback, set per solve from events
@@ -12611,7 +12612,7 @@ _cg_net = (_ct_tm.combi_space_net_kw(_ct_s, [50.0, 50.0], [0.0], 0.0)
 R.check(
     "combi_space_net_kw: a zero-length step books the standing loss and no gain, a finite series",
     _cg_net is not None and bool(np.all(np.isfinite(_cg_net)))
-    and abs(float(_cg_net[0]) - _ct_s.ua_kw_per_c * (50.0 - _ct_tm.TANK_ROOM_AMBIENT_TEMP)) < 1e-12,
+    and abs(float(_cg_net[0]) - _ct_s.ua_kw_per_c * (50.0 - _ct_tm.DEFAULT_TANK_ROOM_TEMP)) < 1e-12,
     f"net {_cg_net}",
 )
 
@@ -24873,6 +24874,7 @@ _r10st_same = {
         "external_heat_entity", "solar_radiation_entity"), "fails safe"),
     # A silent meter leaves step 0 on the PV forecast (D1-s2-02): fails safe.
     "pv_production_entity": "fails safe",
+    "buffer_room_temp_entity": "fails safe",  # stale: the configured tank-room number
 }
 _r10st_poll = _r9f41_const.INPUT_MAX_AGE_MINUTES
 _r10st_change = getattr(_r9f41_const, "INPUT_ON_CHANGE_MAX_AGE_MINUTES", {})
@@ -29957,7 +29959,7 @@ R.check(
 
 # R6-D2-02: the inlet floor must not manufacture heat above the tank's
 # surroundings. The floor is a lower bound, and the tank stands in a room at
-# TANK_ROOM_AMBIENT_TEMP (20 °C); a configured or sensor-supplied inlet reference
+# DEFAULT_TANK_ROOM_TEMP (20 °C); a configured or sensor-supplied inlet reference
 # above that room turns the bound into a source that pins the tank at the
 # inlet and books the fabricated heat on _step_dhw_floor_injected. The floor
 # belongs at min(inlet_reference, ambient), where an unheated tank settles of
@@ -65359,11 +65361,9 @@ R.check(
 # are equivalent are recorded under `survivor_triage` in
 # tests/mutation_budgets.json instead.
 from heatpump_optimizer.const import (  # noqa: E402
+    DEFAULT_TANK_ROOM_TEMP as _R7PIN_AMBIENT,
     DHW_COOLING_REFERENCE_DELTA as _R7PIN_REF_DELTA,
 )
-from heatpump_optimizer.thermal_model import (  # noqa: E402
-    TANK_ROOM_AMBIENT_TEMP as _R7PIN_AMBIENT,
-)
 
 # `async_load_profile` restores a stored pooled profile only when it is a
 # 24-entry list. With that guard forced off, a well-formed store is ignored
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index 7fb1e345f8..bd58cb38fe 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -24,12 +24,22 @@ from harness import FakeHass, FakeState, Results, UTC, minutes_ago
 from plants import _ct_params, _t2_coord
 from profiles import solve_inputs
 
+from heatpump_optimizer import config_flow as _br_cf
+from heatpump_optimizer import const as _br_const
+from heatpump_optimizer import entry_config as _br_ec
+
+
 from homeassistant.util import dt as _wp_dt
 
 from heatpump_optimizer import const as _in_const
 from heatpump_optimizer import external_heat as _wp_eh
 from heatpump_optimizer import flow_meter as _in
 from heatpump_optimizer import heat_energy
+from heatpump_optimizer.coordinator import _live_sensor_fields as _br_live
+from heatpump_optimizer.thermal_model import ThermalParameters as _BrTP
+from homeassistant.util import dt as _br_dt
+
+
 from heatpump_optimizer import pump_mode
 from heatpump_optimizer.external_heat import ExternalHeatConfig, ExternalHeatDetector, ExternalHeatObservation
 from heatpump_optimizer.pump_signals import PumpElectricHeat, PumpSignals
@@ -300,6 +310,25 @@ R.check(
 )
 
 
+R.section("the buffer-room sensor at the edge: options field, entry slot, live read (R11-D12-tank-ambient-entity)")
+
+# The sensor's model effects are tests/features_model.py's section of the same
+# group; here, the options flow offers it, the entry parses it, and the live
+# resolver hands its reading beside the inlet's.
+_br_lf = _br_live(FakeHass({"sensor.r": FakeState("4.0", unit="°C")}), _br_ec.EntryConfig.from_mapping(
+    {_br_const.CONF_BUFFER_ROOM_TEMP_ENTITY: "sensor.r"}), _BrTP(), _br_dt.now())
+R.check("the live-sensor resolver returns the probe beside the inlet's configured mean (10 °C, no inlet probe)",
+        _br_lf == {"dhw_inlet_current": 10.0, "buffer_room_current": 4.0}, f"{_br_lf}")
+_br_slot = (_br_ec.EntryConfig.from_mapping({_br_const.CONF_BUFFER_ROOM_TEMP_ENTITY: "sensor.r"}).buffer_room_temp_entity,
+            _br_ec.EntryConfig.from_mapping({}).buffer_room_temp_entity)
+R.check("the entry parses the sensor as an entity slot: its id, and unset when absent",
+        _br_slot == ("sensor.r", None), f"{_br_slot}")
+_br_rfield = [(f.step, f.group, f.default) for f in _br_cf._OPTION_FIELDS
+              if f.key == _br_const.CONF_BUFFER_ROOM_TEMP_ENTITY]
+R.check("the options flow offers the sensor once, beside the tank-room number on the heat-storage page",
+        _br_rfield == [("building", "plant_room", _br_cf._STORED)], f"{_br_rfield}")
+
+
 # --- R11-D12-no-indoor-house: with no indoor reading, what the house is ------
 # P2-G1 (D12 survey pass 2): with no indoor reading ``state.room_temperature``
 # kept ThermalState's 21.0 default, and the solve's start, the room lift's
diff --git a/tests/features_model.py b/tests/features_model.py
index dd9d1a546c..7af012da80 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -35,7 +35,7 @@ from unittest import mock
 
 import numpy as np
 
-from harness import FakeEntry, FakeHass, Results
+from harness import FakeEntry, FakeHass, FakeState, Results
 
 from heatpump_optimizer import const as _tr_const
 from heatpump_optimizer import config_flow as _tr_cf
@@ -1331,6 +1331,10 @@ _TR_PKG = Path(_cm_law.__file__).parent
 
 
 def _tr_params(room, **fields):
+    """The parameters at ``room``: the number option (None: unset), or ``("probe", °C)``,
+    the buffer-room sensor's live reading over the unset number (R11-D12-tank-ambient-entity)."""
+    if isinstance(room, tuple):
+        return replace(_tr_params(None, **fields), buffer_room_current=room[1])
     config = {} if room is None else {_tr_const.CONF_TANK_ROOM_TEMP: room}
     return replace(_CmTP.from_config(config), **fields)
 
@@ -1346,7 +1350,7 @@ def _tr_readers():
                 if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                     walk(child, scope + (child.name,))
                     continue
-                if isinstance(child, ast.Attribute) and child.attr in ("tank_room_temp", "ambient_c") \
+                if isinstance(child, ast.Attribute) and child.attr in ("tank_room_temp", "ambient_c", "buffer_room_temp") \
                         and isinstance(child.ctx, ast.Load):
                     found.add((path.stem, ".".join(s for s in scope if not s.startswith("<"))))
                 walk(child, scope)
@@ -1364,9 +1368,8 @@ def _tr_fixed_ambients():
     return counts
 
 
-R.check("the fixed ambient names survive only as the default's definition and the two dataclass defaults",
-        _tr_fixed_ambients() == {("const", "DHW_COOLING_REFERENCE_AMBIENT_TEMP"): 3,
-                                 ("thermal_model", "TANK_ROOM_AMBIENT_TEMP"): 3},
+R.check("the fixed ambient name survives only as the default's definition, its delta and its alias",
+        _tr_fixed_ambients() == {("const", "DHW_COOLING_REFERENCE_AMBIENT_TEMP"): 3},
         f"{_tr_fixed_ambients()}")
 
 _tr_p = {r: _tr_params(r) for r in _TR_ROOMS}
@@ -1544,21 +1547,32 @@ def _tr_baseline(room):
                                            np.zeros(n), np.zeros(n), np.zeros(n))[0]
 
 
+def _tr_coord(room, entry_id, probe=None, **options):
+    """A coordinator at ``room`` (as ``_tr_params``), its live corrections read once; ``probe``
+    overrides the buffer-room sensor's state (a ``FakeState``), configured whenever one is given."""
+    hass, opts = FakeHass(), dict(options)
+    if isinstance(room, tuple):
+        room, probe = None, FakeState(str(room[1]), unit="°C")
+    if probe is not None:
+        hass.states.set("sensor.buffer_room", probe)
+        opts[_tr_const.CONF_BUFFER_ROOM_TEMP_ENTITY] = "sensor.buffer_room"
+    if room is not None:
+        opts[_tr_const.CONF_TANK_ROOM_TEMP] = room
+    coord = Coord(hass, FakeEntry(data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"},
+                                  options=opts, entry_id=entry_id))
+    coord._refresh_model_corrections()
+    return coord
+
+
 def _tr_sweep(room):
-    opts = {} if room is None else {_tr_const.CONF_TANK_ROOM_TEMP: room}
-    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor",
-                                              "outdoor_temp_entity": "sensor.outdoor"},
-                                        options=opts, entry_id=f"trs{room}"))
+    coord = _tr_coord(room, f"trs{room}")
     coord._thermal_params.dhw_enabled = True
     coord._prices = [{"total": 1.0}] * 24
     return [c["cost_per_day"] for c in coord._dhw_setpoint_sweep()["candidates"]]
 
 
 def _tr_buffer_learn(room):
-    opts = {} if room is None else {_tr_const.CONF_TANK_ROOM_TEMP: room}
-    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor",
-                                              "outdoor_temp_entity": "sensor.outdoor"},
-                                        options=opts, entry_id=f"trb{room}"))
+    coord = _tr_coord(room, f"trb{room}")
     rates = []
     coord._buffer_cooling_bounds = lambda: (0.0, 1e9)
     coord._apply_buffer_cooling_rate = rates.append
@@ -1582,6 +1596,7 @@ def _tr_buffer_learn(room):
 
 _TR_DRIVERS = {
     # (module, reader): (driver(room), "colder must": "less" | "more" | "differ")
+    ("thermal_model", "ThermalParameters.buffer_room_temp"): (lambda r: _tr_params(r).buffer_room_temp, "less"),
     ("thermal_model", "dhw_store_of"): (lambda r: _tr_tm.dhw_store_of(_tr_params(r)).ambient_c, "less"),
     ("thermal_model", "combi_space_net_kw"): (
         lambda r: _tr_tm.combi_space_net_kw(_tr_combi[r], [50.0, 50.0], [0.0], 0.25)[0], "more"),
@@ -1747,6 +1762,198 @@ for _tr_k, (_tr_d, _tr_way) in _TR_DRIVERS.items():
 R.check("every reader equals the unset option at 20 °C and moves the physical way in an 8 °C room (or is inert)",
         not _tr_bad, f"{_tr_bad}")
 
+R.section("the buffer's room follows an optional sensor, the number its fallback (R11-D12-tank-ambient-entity)")
+
+# One optional entity, ``buffer_room_temp_entity``, reads the air around the
+# buffer tank each refresh (``_live_sensor_fields``); ``buffer_room_temp`` is
+# that reading, else the tank-room number. The buffer and a combi store (which
+# is the buffer) follow it; the separate hot-water tank and the wood tank keep
+# the number. Every reader the AST census enumerates is driven again with the
+# probe live and the number unset: those reading ``buffer_room_temp`` (all but
+# the hot-water, wood and separate-store drivers) move as the number does; the
+# rest are bitwise inert. A probe reading the number's own 20 °C is the null
+# control, bitwise equal to no probe for every reader.
+_TR_PROBE8, _TR_PROBE20 = ("probe", 8.0), ("probe", 20.0)
+_TR_FOLLOWS = {
+    ("thermal_model", "ThermalParameters.buffer_room_temp"),
+    ("thermal_model", "combi_space_net_kw"),
+    ("valve_store", "single_valve_rates"),
+    ("valve_store", "valve_charge_demand"),
+    ("thermal_model", "ThermalModel._simulate_step_two_zone"),
+    ("thermal_model", "ThermalModel.simulate_trajectory_batch"),
+    ("optimizer", "_thermostat_demand"),
+    ("optimizer", "HeatPumpOptimizer._buffer_survival"),
+    ("optimizer", "HeatPumpOptimizer._buffer_charge_ceiling.net"),
+    ("sysid", "_held_state"),
+    ("coordinator", "HeatPumpOptimizerCoordinator._async_learn_buffer_cooling"),
+}
+for _tr_r in (_TR_PROBE8, _TR_PROBE20):
+    _tr_p[_tr_r] = _tr_params(_tr_r)
+    _tr_combi[_tr_r] = _tr_tm.dhw_store_of(_tr_params(_tr_r, **_TR_PLANTS["two zones, valve, combi"]))
+    _tr_walks.update({(_tr_r, k): _tr_walk(_tr_r, k) for k in _TR_PLANTS})
+_tr_pgot = {k: (d(_TR_PROBE20), d(_TR_PROBE8)) for k, (d, _w) in _TR_DRIVERS.items()}
+_tr_pbad = {}
+for _tr_k, (_tr_d, _tr_way) in _TR_DRIVERS.items():
+    _tr_unset, _tr_20, _tr_8 = _tr_got[_tr_k]
+    _tr_p20, _tr_p8 = _tr_pgot[_tr_k]
+    if _tr_k in _TR_FOLLOWS:
+        _tr_ok = {"less": lambda: _tr_p8 < _tr_unset, "more": lambda: _tr_p8 > _tr_unset,
+                  "inert": lambda: np.allclose(_tr_p8, _tr_unset, rtol=1e-12, atol=0.0)}[_tr_way]()
+    else:
+        _tr_ok = _tr_same(_tr_p8, _tr_unset)
+    if not (_tr_ok and _tr_same(_tr_p20, _tr_unset)):
+        _tr_bad_row = (_tr_unset, _tr_p20, _tr_p8)
+        _tr_pbad[_tr_k] = _tr_bad_row
+R.check("a live buffer-room probe moves exactly the buffer's readers the number's way; a 20 °C probe is no probe, bit for bit",
+        not _tr_pbad and set(_TR_FOLLOWS) <= set(_TR_DRIVERS), f"{_tr_pbad} {set(_TR_FOLLOWS) - set(_TR_DRIVERS)}")
+# The follow set is the readers of ``buffer_room_temp`` (and the combi store's
+# ``ambient_c``), never a hand list drifting from the code: each one the AST sees
+# reading the probe's property is in it, and each one in it reads it.
+_tr_buf_readers = set()
+for _tr_path in sorted(_TR_PKG.glob("*.py")):
+    def _tr_bwalk(node, scope, _stem=_tr_path.stem):
+        for child in ast.iter_child_nodes(node):
+            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
+                _tr_bwalk(child, scope + (child.name,))
+                continue
+            if isinstance(child, ast.Attribute) and child.attr in ("buffer_room_temp", "buffer_room_current"):
+                _tr_buf_readers.add((_stem, ".".join(scope)))
+            _tr_bwalk(child, scope)
+    _tr_bwalk(ast.parse(_tr_path.read_text()), ())
+_tr_buf_readers -= {("thermal_model", "dhw_store_of"), ("coordinator", "_live_sensor_fields")}
+R.check("the probe-following readers are the AST's readers of buffer_room_temp, plus the combi store that is the buffer",
+        _tr_buf_readers | {("thermal_model", "combi_space_net_kw")} == _TR_FOLLOWS,
+        f"{sorted(_tr_buf_readers ^ _TR_FOLLOWS)}")
+_tr_stores = [(_tr_tm.dhw_store_of(_tr_params(_TR_PROBE8, **f)).ambient_c) for f in
+              ({}, _TR_PLANTS["two zones, valve, combi"])]
+R.check("the separate hot-water store keeps the 20 °C number under an 8 °C probe; the combi store, the buffer, takes it",
+        _tr_stores == [20.0, 8.0], f"{_tr_stores}")
+
+
+
+def _tr_warm_ceiling(room):
+    """The charge ceiling with no house draw (25 °C out), the pump's heat falling to 0 at 50 °C."""
+    opt = _tr_optimizer(room, buffer_tank_volume=750.0, buffer_max_temp=90.0)
+    p = opt.model.params
+    k = 1.0 / (10.0 * p.max_electrical_power)
+    with mock.patch.object(opt.model, "marginal_cop", lambda *a, store_temp, **kw: k * (50.0 - store_temp)):
+        return opt._buffer_charge_ceiling(25.0)
+
+
+# Air warmer than the buffer gives no standing gain. An outdoor buffer in
+# summer sun has such air, which the probe can report and the 35 °C-capped
+# number cannot. The ceiling closes where the pump's heat alone runs out, at
+# 50 °C; the 20 °C room's loss closes it below.
+_tr_warm = (_tr_warm_ceiling(("probe", 60.0)), _tr_warm_ceiling(None))
+R.check("under 60 °C air the charge ceiling takes no gain from it, closing at the pump's own 50 °C; a 20 °C room's loss closes it lower",
+        abs(_tr_warm[0] - 50.0) < 1e-6 and _tr_warm[1] < 50.0 - 1e-3, f"{_tr_warm}")
+
+# The read itself, at the coordinator's edge: every way a probe can be unusable
+# falls back to the number (12 °C here), never to a guess or a stale value.
+_TR_NOW = _tr_dt.utcnow()
+_TR_READS = {
+    "no sensor configured": (None, 12.0),
+    "a fresh reading": (FakeState("8.5", unit="°C", last_updated=_TR_NOW - timedelta(minutes=5)), 8.5),
+    "an untimestamped reading": (FakeState("-18.0", unit="°C"), -18.0),
+    "a Fahrenheit sensor": (FakeState("50", unit="°F"), 10.0),
+    "a reading above the tank room's option range": (FakeState("38.0", unit="°C"), 38.0),
+    "unavailable": (FakeState("unavailable"), 12.0),
+    "unknown": (FakeState("unknown"), 12.0),
+    "not a number": (FakeState("cold", unit="°C"), 12.0),
+    "a lost one-wire bus (-127 °C)": (FakeState("-127", unit="°C"), 12.0),
+    "stale past the quiet-store limit": (
+        FakeState("8.5", unit="°C", last_updated=_TR_NOW - timedelta(
+            minutes=_tr_const.INPUT_MAX_AGE_MINUTES[_tr_const.CONF_BUFFER_ROOM_TEMP_ENTITY] + 5)), 12.0),
+    "configured but absent from the state machine": ("absent", 12.0),
+}
+
+
+def _tr_read(probe):
+    coord = _tr_coord(12.0, f"trr{id(probe)}", probe=None if probe in (None, "absent") else probe,
+                      **({_tr_const.CONF_BUFFER_ROOM_TEMP_ENTITY: "sensor.gone"} if probe == "absent" else {}))
+    p = coord._thermal_params
+    return (p.buffer_room_temp, p.tank_room_temp, p.dhw_store.ambient_c)
+
+
+_tr_reads = {k: _tr_read(v[0]) for k, v in _TR_READS.items()}
+_tr_rbad = {k: v for k, v in _tr_reads.items() if v != (_TR_READS[k][1], 12.0, 12.0)}
+R.check("the buffer's room is the sensor's usable reading, else the number; the other tanks keep the number throughout",
+        not _tr_rbad, f"{_tr_rbad}")
+_tr_unconf = _tr_coord(None, "trunconf")._thermal_params
+R.check("null control: with no sensor configured the parameters carry no reading and read the 20 °C reference room",
+        (_tr_unconf.buffer_room_current, _tr_unconf.buffer_room_temp) == (None, 20.0),
+        f"{(_tr_unconf.buffer_room_current, _tr_unconf.buffer_room_temp)}")
+# The D12 combination matrix the entity reaches. Every row is driven through
+# the coordinator's own read, over six axes. Buffer: absent (one zone, no
+# valve) or present (two zones with a valve). Probe: absent, live or
+# unavailable. Number: unset or 12 °C. Secondary heat: none or a wood tank.
+# Hot water: none, a separate tank or combi. Season: heating (2 °C air under a
+# 50 °C buffer) or cooling (32 °C air over a 22 °C one). The plan has no
+# cooling duty, so the cooling season is the buffer gaining from warmer air.
+# Each row is compared with its own twin without a probe. A combi option with
+# no modelled buffer is no combi store.
+_TR_MX_BUFFER = {"absent": {}, "present": {"two_zone_enabled": True, "buffer_tank_volume": 300.0,
+                                           "mixing_valve_mode": _tr_mv.MODE_MANUAL}}
+_TR_MX_SECONDARY = {"none": {}, "wood": {"wood_tank_configured": True, "wood_tank_volume": 1000.0}}
+_TR_MX_DHW = {"none": {}, "separate": {"dhw_enabled": True},
+              "combi": {"dhw_enabled": True, "dhw_combi_tank_enabled": True}}
+_TR_MX_SEASON = {"heating": (2.0, 50.0), "cooling": (32.0, 22.0)}
+
+
+def _tr_mx(buffer, probe, number, secondary, dhw, season):
+    air, buf = _TR_MX_SEASON[season]
+    state = {"absent": None, "live": FakeState(str(air), unit="°C"), "unavailable": FakeState("unavailable")}[probe]
+    coord = _tr_coord(number, f"trmx{buffer}{probe}{number}{secondary}{dhw}{season}", probe=state)
+    fields = {**_TR_MX_BUFFER[buffer], **_TR_MX_SECONDARY[secondary], **_TR_MX_DHW[dhw]}
+    model = _CmTM(replace(coord._thermal_params, **fields))
+    st = replace(_tr_state(secondary == "wood"), buffer_tank_temperature=buf)
+    hours = np.arange(_TR_W) * 0.25
+    walks = (model.simulate_trajectory(st, np.zeros(_TR_W), _tr_weather, step_hours=hours),
+             model.simulate_trajectory_batch(st, np.zeros((1, _TR_W)), _tr_weather, step_hours=hours),
+             model.simulate_trajectory_with_dhw(st, np.zeros(_TR_W), np.zeros(_TR_W), _tr_weather,
+                                                step_hours=hours, dhw_draw_rates=np.zeros(_TR_W)))
+    return model.params, walks
+
+
+_TR_MX_ROWS = [(b, pr, n, sc, d, se) for b in _TR_MX_BUFFER for pr in ("absent", "live", "unavailable")
+               for n in (None, 12.0) for sc in _TR_MX_SECONDARY for d in _TR_MX_DHW for se in _TR_MX_SEASON]
+_tr_mx = {row: _tr_mx(*row) for row in _TR_MX_ROWS}
+_tr_mxbad = {}
+for (_b, _pr, _n, _sc, _d, _se), (_tr_mp, _tr_mw) in _tr_mx.items():
+    _tr_twin_p, _tr_twin = _tr_mx[(_b, "absent", _n, _sc, _d, _se)]
+    _tr_number = 20.0 if _n is None else _n
+    _tr_room = _TR_MX_SEASON[_se][0] if _pr == "live" else _tr_number
+    _tr_way = 1.0 if _se == "cooling" else -1.0  # the direction the probe's air pulls the buffer
+    _tr_why = []
+    if (_tr_mp.buffer_room_temp, _tr_mp.tank_room_temp) != (_tr_room, _tr_number):
+        _tr_why.append(f"rooms {(_tr_mp.buffer_room_temp, _tr_mp.tank_room_temp)}")
+    # A combi option is a combi store only where the buffer is modelled (``combi_tank_active``).
+    _tr_cs = _tr_mp.combi_tank_active
+    if _tr_cs != (_d == "combi" and _b == "present"):
+        _tr_why.append(f"combi active {_tr_cs}")
+    if _tr_mp.dhw_store.ambient_c != (_tr_room if _tr_cs else _tr_number):
+        _tr_why.append(f"store {_tr_mp.dhw_store.ambient_c}")
+    if _pr != "live":
+        if not _tr_same(_tr_mw, _tr_twin):
+            _tr_why.append("an unusable or absent probe moved the plan")
+    else:
+        _tr_buf = (_tr_mw[0][4][-1] - _tr_twin[0][4][-1]) * _tr_way
+        _tr_bat = (_tr_mw[1]["buffer"][0][-1] - _tr_twin[1]["buffer"][0][-1]) * _tr_way
+        _tr_hw = (_tr_mw[2][4][-1] - _tr_twin[2][4][-1]) * _tr_way
+        if _b == "present" and not (_tr_buf > 1e-6 and _tr_bat > 1e-6):
+            _tr_why.append(f"buffer moved {_tr_buf}, batch {_tr_bat}")
+        if _b == "absent" and not _tr_same(_tr_mw[:2], _tr_twin[:2]):
+            _tr_why.append("an unmodelled buffer moved")
+        if _tr_cs and not _tr_hw > 1e-6:
+            _tr_why.append(f"the combi store moved {_tr_hw}")
+        if not _tr_cs and _tr_hw != 0.0:
+            _tr_why.append(f"a {_d} hot-water store moved {_tr_hw}")
+    if _tr_why:
+        _tr_mxbad[(_b, _pr, _n, _sc, _d, _se)] = _tr_why
+R.check(f"every one of the {len(_TR_MX_ROWS)} D12 rows: the probe moves the buffer and a combi store its air's way, "
+        "the rest never; no probe or an unusable one is the number, bit for bit",
+        len(_TR_MX_ROWS) == 2 * 3 * 2 * 2 * 3 * 2 and not _tr_mxbad, f"{_tr_mxbad}")
+
 R.section("the diagnosis's finite, no-op and threshold guards (R11-MUTPIN-diagnosis)")
 
 # diagnosis.attribute re-runs one interval through the thermal model, one
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 80184b0693..8ecf725e7c 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -67,6 +67,7 @@
 # v10.4.1: hot-water charge kept after restart, draw learner by heat counter, lower setpoint within max, translated what-if refusals. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
+config_flow # R11-D12-tank-ambient-entity: the heat-storage page's plant_room section gains buffer_room_temp_entity (an optional temperature-sensor EntitySelector, no default), so the seed and the seeded and plain renders each gain one field; every moved leaf (3) is "present on one side only", ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture configures the sensor, so every other fixture is byte-identical to the merge base (env_drift.py --all), which is the null.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
diff --git a/tests/golden/config_flow.json b/tests/golden/config_flow.json
index 33ed189485..47e18cd586 100644
--- a/tests/golden/config_flow.json
+++ b/tests/golden/config_flow.json
@@ -1036,6 +1036,7 @@
  },
  "_seed": {
   "away_presence_entity": "sensor.seed_away_presence_entity",
+  "buffer_room_temp_entity": "sensor.seed_buffer_room_temp_entity",
   "buffer_tank": true,
   "buffer_tank_temp_entity": "sensor.seed_buffer_tank_temp_entity",
   "building_preset_enabled": true,
@@ -1318,6 +1319,14 @@
     },
     "default": null,
     "fields": {
+     "buffer_room_temp_entity": {
+      "config": {
+       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      },
+      "default": "'sensor.seed_buffer_room_temp_entity'",
+      "required": "Optional",
+      "selector": "EntitySelector"
+     },
      "tank_room_temperature": {
       "config": {
        "max": "35",
@@ -4341,6 +4350,14 @@
    },
    "default": null,
    "fields": {
+    "buffer_room_temp_entity": {
+     "config": {
+      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+     },
+     "default": null,
+     "required": "Optional",
+     "selector": "EntitySelector"
+    },
     "tank_room_temperature": {
      "config": {
       "max": "35",
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json
deleted file mode 100644
index a2adff6e64..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._model_corrections GUARD_OFF 6028069f",
-  "killed_by": "tests/features.py",
-  "old": "        if inlet is None:",
-  "reason": "Recorded by hand for R9-EG-B1 (#1736) on the branch worktree, 2026-10-04, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS; green on CI). The drive is mutation_table's own pool, mutant application, driver invocation and kill rule, run with the red baseline kept: a kill is a failing-check count the unmutated baseline does not already have, here against 1913f0dd736cb66b800b5eabfa6973a917459d83: GUARD_OFF (`if False:`) took tests/features.py from rc=1 failed=2 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json
new file mode 100644
index 0000000000..9fbd147202
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net CLAMP_DROP caacc57e",
+  "killed_by": "tests/features_model.py",
+  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.buffer_room_temp)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return heat - q_house - ua_tank * (0.0)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
similarity index 76%
rename from tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json
rename to tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
index 2a79c7c170..29e7475981 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net RETURN_DEL c52b53d0",
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net RETURN_DEL caacc57e",
   "killed_by": "tests/guard_pins.py",
-  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)",
+  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.buffer_room_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json
new file mode 100644
index 0000000000..b68bf08627
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.buffer_room_temp RETURN_DEL 75572884",
+  "killed_by": "tests/features_model.py",
+  "old": "        return self.tank_room_temp if self.buffer_room_current is None else self.buffer_room_current",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json
deleted file mode 100644
index 2e41077496..0000000000
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net CLAMP_DROP c52b53d0",
-  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)",
-  "reason": "Equivalent on every input production can reach, re-anchored at R11-D12-tank-ambient, which replaced the fixed 20 \u00b0C room with ThermalParameters.tank_room_temp. `net` is only evaluated at `hi`, `lo` and bisection midpoints between them, and `lo = max(20.0, cop_flow_reference_temp)`; cop_flow_reference_temp is a dataclass default of 35.0 that no option, service or loader sets (`git grep -n cop_flow_reference_temp custom_components` names only its declaration and two readers), and the options flow bounds tank_room_temperature to -10..35 \u00b0C (a NumberSelector, max 35). So `temp >= 35 >= tank_room_temp` at every call and `max(0.0, x)` is `x`. The clamp binds only on a tank below its room, which needs cop_flow_reference_temp below the room, a value no install can set. The F1.10 measurement this record carried before (#1808: 20736 inputs, 0 ceilings differing) was taken against the fixed 20 \u00b0C room and is superseded by the bound above.",
-  "verdict": "equivalent"
-}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index e68f78708b..57e09b9a9c 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16845,
+ "class_excess_loc": 16846,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,11 +12,11 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7558,
+ "max_class_loc": 7553,
  "max_method_loc": 361,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21577,
+ "module_excess_loc": 21592,
  "name_kept_members": 38,
  "recorded_at": "187d6b2cd1452ae5ebdc946817aab4b64d195fdd",
  "seam_cut_total": 415,

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
