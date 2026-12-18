# Review packet #4347
head: e45f735d36fc095ebfae5601c12d128e686007ac
base: 88f91c73b84722dd7296e08ee3b7695c35e15279

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=155298450221 success
arch-score / arch-score id=155340252912 success
budget-raise-gate / budget-raise-gate id=155340275556 success
cancel-superseded id=155340275140 success
codeql id=155340191632 skipped
codeql / Analyze (actions) id=155297844076 success
codeql / Analyze (javascript-typescript) id=155297844113 success
codeql / Analyze (python) id=155297844068 success
gate id=155340190414 success
governance id=155340191546 skipped
governance / env-matrix id=155297844271 success
governance / instrument-self-tests id=155297845024 success
governance / policy-docs id=155297843926 success
governance / record id=155297847190 skipped
governance / wave-script id=155297844108 success
hassfest id=155340269313 skipped
hassfest / hassfest id=155297843846 success
kernel-points id=155340280262 skipped
pr-contract id=155340193239 skipped
pr-contract / pr-contract id=155337685151 success
prelude id=155340284607 success
sweep-self id=155341056216 skipped
tests id=155340189796 skipped
tests / arch-instrument id=155298577572 success
tests / briefs id=155297844352 success
tests / browser id=155298577576 success
tests / ci-ratchet id=155337685889 skipped
tests / claims-autofix id=155312473031 skipped
tests / closure-scope id=155297844139 success
tests / closures id=155298577692 success
tests / closures-autofix id=155337685265 skipped
tests / coverage id=155298577620 success
tests / coverage-ratchet id=155335918050 success
tests / fast (3.14, 1/4) id=155298577779 success
tests / fast (3.14, 2/4) id=155298577746 success
tests / fast (3.14, 3/4) id=155298577721 success
tests / fast (3.14, 4/4) id=155298577782 success
tests / graders-head-copy id=155335917932 success
tests / lane-proofs id=155335918955 success
tests / mutation id=155297844215 success
tests / mutation-autofix id=155322983105 skipped
tests / mutation-pins id=155322980837 skipped
tests / nightly-ha (floor) id=155298578056 failure
tests / nightly-ha (stable) id=155298578282 failure
tests / nightly-status id=155297844445 failure
tests / replay id=155298581432 skipped
tests / typing id=155298577736 success
validate id=155340190927 skipped
validate / validate-hacs id=155297844178 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4347's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item c89353ad: dismissed:the measured condition for building it is absent
NOTE body item 467673d2: dismissed:built in this pull request
NOTE body item 44196c0d: dismissed:a record of an earlier decision which nothing here changes
NOTE body item e75f8021: dismissed:duplicate of R11-DOCS-TRUTH-AUDIT carry 0 (item e428384f), the same setup and card screenshot refresh, built at 7117eabb91 on handoff/r11-docs-truth-audit-p2 (orchestrator ruling 2026-12-18)
CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tools/audit/enumerate.py d1-inputs
             `tools/audit/enumerate.py` is in the tree at this head
  ok         python3 -I tools/audit/enumerate.py --self-test
             `tools/audit/enumerate.py` is in the tree at this head
  ok         bash tools/pr/prepr.sh --self-test
             `tools/pr/prepr.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         GOLDEN_MODE=drift python3 tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head
  ok         tests/closure.py select --diff 88962284
             `tests/closure.py` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh
             `tools/pr/prepr.sh` is in the tree at this head
  unverified git diff --shortstat 2f8bf998 -- custom_components/
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         tests/closure.py select --diff 2f8bf998
             `tests/closure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 2f8bf998816f4b9902052054afa004facd88423a
             `tools/audit/archscore/score.py` is in the tree at this head

FIGURES: 11 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.1cfc7b18.json b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.1cfc7b18.json
new file mode 100644
index 0000000000..4da1b9dd60
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.1cfc7b18.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_entity_of BOOLOP 1cfc7b18",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if device_class is not None and classed:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if device_class is not None or classed:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.382e4467.json b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.382e4467.json
new file mode 100644
index 0000000000..10896dc53a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.382e4467.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_entity_of BOOLOP 382e4467",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    config = selector.EntitySelectorConfig(filter=filters + ([{\"domain\": plain}] if plain and classed else []))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`config = selector.EntitySelectorConfig(filter=filters + ([{\"domain\": plain}] if plain or classed else []))`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.9220ae54.json b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.9220ae54.json
new file mode 100644
index 0000000000..ad101bf6e9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.9220ae54.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_entity_of BOOLOP 9220ae54",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    plain = [d for d in domains if device_class is not None and d not in _DEVICE_CLASS_DOMAINS]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`plain = [d for d in domains if device_class is not None or d not in _DEVICE_CLASS_DOMAINS]`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.1cfc7b18.json b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.1cfc7b18.json
new file mode 100644
index 0000000000..9e0a5ddb2e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.1cfc7b18.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_entity_of GUARD_OFF 1cfc7b18",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if device_class is not None and classed:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.f46cba29.json b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.f46cba29.json
deleted file mode 100644
index 39ebb539da..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.f46cba29.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_entity_of GUARD_OFF f46cba29",
-  "killed_by": "tests/entities.py",
-  "old": "    if device_class is not None:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
-}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index e2a41ad391..240a10ef5a 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -1016,10 +1016,15 @@ def _dhw_legionella_warning(
     }
 
 
+#: The picked domains that may carry a device class; ``input_*`` and ``climate`` carry none.
+_DEVICE_CLASS_DOMAINS: Final = frozenset({"sensor", "binary_sensor", "number", "switch"})
+
+
 def _entity_of(
     domain: str | list[str], device_class: str | None = None, *, multiple: bool = False
 ) -> selector.EntitySelector:
-    """An entity picker, optionally narrowed to a device class.
+    """An entity picker; a device class narrows only ``_DEVICE_CLASS_DOMAINS``,
+    any other domain is offered in a second filter, unnarrowed.
 
     The filter is expressed under ``filter`` rather than as top-level
     ``domain``/``device_class`` keys. Those top-level keys are the legacy form:
@@ -1029,26 +1034,16 @@ def _entity_of(
     resolve a single helper domain, and submits the creation without a name —
     which surfaces to the user as "required key not provided @ data['name']".
     """
-    entity_filter: selector.EntityWithDeviceFilterSelectorConfig = {
-        "domain": [domain] if isinstance(domain, str) else list(domain)
-    }
-    if device_class is not None:
-        entity_filter["device_class"] = [device_class]
-    config = selector.EntitySelectorConfig(filter=[entity_filter])
+    domains = [domain] if isinstance(domain, str) else list(domain)
+    plain = [d for d in domains if device_class is not None and d not in _DEVICE_CLASS_DOMAINS]
+    classed = [d for d in domains if d not in plain]
+    filters: list[selector.EntityWithDeviceFilterSelectorConfig] = [{"domain": classed or plain}]
+    if device_class is not None and classed:
+        filters[0]["device_class"] = [device_class]
+    config = selector.EntitySelectorConfig(filter=filters + ([{"domain": plain}] if plain and classed else []))
     return selector.EntitySelector({**config, "multiple": True} if multiple else config)
 
 
-def _room_thermometers() -> selector.EntitySelector:
-    """A list of room thermometers (#3616): room thermostats, or temperature
-    sensors. ``_entity_of``'s ``filter`` form, two filters, any number picked."""
-    return selector.EntitySelector(
-        selector.EntitySelectorConfig(
-            filter=[{"domain": ["climate"]}, {"domain": ["sensor"], "device_class": ["temperature"]}],
-            multiple=True,
-        )
-    )
-
-
 def _multiline_text() -> selector.TextSelector:
     """A free-text field of several lines: the grid-fee rules, the performance map."""
     return selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT, multiline=True))
@@ -1593,13 +1588,13 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("entities", CONF_PRICE_VAT, DEFAULT_PRICE_VAT, _number(0.0, 2.0, 0.01), group="credentials"),
     _F("entities", CONF_PRICE_SURCHARGE, DEFAULT_PRICE_SURCHARGE, _number(0.0, 2.0, 0.01), group="credentials"),
     _F("entities", CONF_WEATHER_ENTITY, '', _entity_of('weather'), required=True, group="credentials"),
-    _F("entities", CONF_INDOOR_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="indoor"),
-    _F("entities", CONF_OUTDOOR_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="indoor"),
-    _F("entities", CONF_HEAT_PUMP_SWITCH_ENTITY, _STORED, _entity_of('switch'), group="plant"),
-    _F("entities", CONF_DHW_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="plant"),
-    _F("entities", CONF_BUFFER_TANK_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="plant"),
-    _F("entities", CONF_FLOOR_RETURN_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="plant"),
-    _F("entities", CONF_LOWER_FLOOR_TEMP_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="plant"),
+    _F("entities", CONF_INDOOR_TEMP_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_INDOOR_TEMP_ENTITY]), 'temperature'), group="indoor"),
+    _F("entities", CONF_OUTDOOR_TEMP_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_OUTDOOR_TEMP_ENTITY]), 'temperature'), group="indoor"),
+    _F("entities", CONF_HEAT_PUMP_SWITCH_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_SWITCH_ENTITY])), group="plant"),
+    _F("entities", CONF_DHW_TEMP_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_DHW_TEMP_ENTITY]), 'temperature'), group="plant"),
+    _F("entities", CONF_BUFFER_TANK_TEMP_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_BUFFER_TANK_TEMP_ENTITY]), 'temperature'), group="plant"),
+    _F("entities", CONF_FLOOR_RETURN_TEMP_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_FLOOR_RETURN_TEMP_ENTITY]), 'temperature'), group="plant"),
+    _F("entities", CONF_LOWER_FLOOR_TEMP_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_LOWER_FLOOR_TEMP_ENTITY]), 'temperature'), group="plant"),
     _F("entities", CONF_SPACE_SETPOINT_ENTITY, _STORED, _entity_of(['number', 'input_number', 'climate']), group="indoor"),
     _F("entities", CONF_SPACE_SETPOINT_UNIT, DEFAULT_SPACE_SETPOINT_UNIT, _select(list(SPACE_SETPOINT_UNITS), 'space_setpoint_unit'), group="indoor"),
     # The two ends of the heating flow the arbiter writes (#1955,
@@ -1622,22 +1617,22 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("entities", CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY, _STORED, _entity_of('sensor', 'temperature'), when=_water_space_setpoint, group="indoor"),
     _F("entities", CONF_SPACE_SETPOINT_HIGH_LIMIT_C, _STORED, _WATER_LIMIT_C, when=_water_space_setpoint, group="indoor"),
     # -- entities_metering
-    _F("entities_metering", CONF_SOLAR_RADIATION_ENTITY, _STORED, _entity_of('sensor'), group="solar"),
+    _F("entities_metering", CONF_SOLAR_RADIATION_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_SOLAR_RADIATION_ENTITY])), group="solar"),
     # An explicit source, never "Open-Meteo when no sensor": an external call is the user's decision.
     _F("entities_metering", CONF_SOLAR_FORECAST_SOURCE, DEFAULT_SOLAR_FORECAST_SOURCE, _select(list(SOLAR_SOURCES), "solar_forecast_source"), group="solar"),
     _F("entities_metering", CONF_SOLAR_LOCATION, _Computed(lambda cur, hass: _default_location(hass, cur)), _solar_location_selector(), group="solar"),
-    _F("entities_metering", CONF_POWER_ENTITY, _STORED, _entity_of('sensor', 'power'), group="meters"),
+    _F("entities_metering", CONF_POWER_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_POWER_ENTITY]), 'power'), group="meters"),
     # Meter, vendor estimate, or read from the entity's id (R10-HOTFIX-COP-UNMEASURED).
     _F("entities_metering", CONF_POWER_SOURCE, DEFAULT_METER_SOURCE, _select(_METER_SOURCES, "meter_source"), group="meters"),
     _F("entities_metering", CONF_THERMAL_POWER_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_THERMAL_POWER_ENTITY]), 'power'), group="meters"),
     _F("entities_metering", CONF_THERMAL_POWER_SOURCE, DEFAULT_METER_SOURCE, _select(_METER_SOURCES, "meter_source"), group="meters"),
-    _F("entities_metering", CONF_ENERGY_ENTITY, _STORED, _entity_of('sensor', 'energy'), group="meters"),
+    _F("entities_metering", CONF_ENERGY_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_ENERGY_ENTITY]), 'energy'), group="meters"),
     _F("entities_metering", CONF_HEAT_ENERGY_ENTITY, _STORED, _entity_of('sensor', 'energy'), group="meters"),
     _F("entities_metering", CONF_HEAT_METER_SEES_DHW, DEFAULT_HEAT_METER_SEES_DHW, selector.BooleanSelector(), group="meters"),
     _F("entities_metering", CONF_COP_ENTITY, _STORED, _entity_of('sensor'), group="meters"),  # #4002: the COP evidence alone
     _F("entities_metering", CONF_COP_SOURCE, DEFAULT_METER_SOURCE, _select(_METER_SOURCES, "meter_source"), when=lambda c: bool(c.get(CONF_COP_ENTITY)), group="meters"),
     _F("entities_metering", CONF_COP_SEES_DHW, _Computed(lambda cur, hass: cur.get(CONF_HEAT_METER_SEES_DHW, DEFAULT_HEAT_METER_SEES_DHW)), selector.BooleanSelector(), when=lambda c: bool(c.get(CONF_COP_ENTITY)), group="meters"),
-    _F("entities_metering", CONF_HOUSE_POWER_ENTITY, _STORED, _entity_of('sensor', 'power'), group="meters"),
+    _F("entities_metering", CONF_HOUSE_POWER_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_HOUSE_POWER_ENTITY]), 'power'), group="meters"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_ENTITY, _STORED, _entity_of('number'), group="compressor"),
     _F("entities_metering", CONF_COMPRESSOR_FREQ_SENSOR, _STORED, _entity_of('sensor', 'frequency'), group="compressor"),
     _F("entities_metering", CONF_FLOW_METER_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_FLOW_METER_ENTITY])), group="compressor"),
@@ -1681,7 +1676,7 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("entities_pump", CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY]), 'temperature')),
     _F("entities_pump", CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_HEAT_PUMP_RETURN_TEMP_ENTITY]), 'temperature')),
     # -- rooms: a list, cleared to None like an entity slot when emptied.
-    _F("rooms", CONF_ROOM_TEMPERATURE_ENTITIES, _STORED, _room_thermometers()),
+    _F("rooms", CONF_ROOM_TEMPERATURE_ENTITIES, _STORED, _entity_of(["sensor", "climate"], "temperature", multiple=True)),  # #3616
     _F("rooms", CONF_ROOM_LIFT_ENABLED, DEFAULT_ROOM_LIFT_ENABLED, bool),
     # -- comfort
     _F("comfort", CONF_TARGET_TEMP, DEFAULT_TARGET_TEMP, _number(15, 28, 0.5, '°C', slider=True), required=True, group="band"),
@@ -1745,7 +1740,7 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     # -- building
     _F("building", CONF_MIXING_VALVE_MODE, mixing_valve.MODE_NONE, _select(list(mixing_valve.SELECTABLE_MODES), 'mixing_valve_mode'), group="valve"),
     _F("building", CONF_MIXING_VALVE_TARGET, DEFAULT_MIXING_VALVE_TARGET, _number(0, 30, 0.5, '°C'), group="valve"),
-    _F("building", CONF_MIXING_VALVE_TARGET_ENTITY, _STORED, _entity_of('sensor', 'temperature'), group="valve"),
+    _F("building", CONF_MIXING_VALVE_TARGET_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_MIXING_VALVE_TARGET_ENTITY]), 'temperature'), group="valve"),
     _F("building", CONF_MIXING_VALVE_WRITE_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_MIXING_VALVE_WRITE_ENTITY])), group="valve"),
     _F("building", CONF_MIXING_VALVE_WRITE_TARGET_KIND, DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND, _select(list(mixing_valve.WRITE_TARGET_KINDS), 'mixing_valve_write_target_kind'), group="valve"),
     _F("building", CONF_FLOW_CURVE_COP_ENABLED, DEFAULT_FLOW_CURVE_COP_ENABLED, selector.BooleanSelector(), group="valve", suggest=True),
@@ -1759,9 +1754,9 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("building", CONF_COMBI_POTABLE_VOLUME_L, DEFAULT_COMBI_POTABLE_VOLUME_L, _number(0, 500, 1, 'L'), group="combi"),
     _F("building", CONF_DHW_COMBI_LEGIONELLA_FORCE, DEFAULT_DHW_COMBI_LEGIONELLA_FORCE, selector.BooleanSelector(), group="combi"),
     _F("building", CONF_WOOD_FURNACE_ENABLED, _Computed(lambda cur, hass: wood_furnace_on(cur)), bool, group="wood"),
-    _F("building", CONF_VALVE_OUTLET_TEMP_ENTITY, _STORED, _entity_of(['sensor']), when=wood_furnace_on, group="wood"),
-    _F("building", CONF_WOOD_TANK_TOP_ENTITY, _STORED, _entity_of(['sensor']), when=wood_furnace_on, group="wood"),
-    _F("building", CONF_WOOD_TANK_BOTTOM_ENTITY, _STORED, _entity_of(['sensor']), when=wood_furnace_on, group="wood"),
+    _F("building", CONF_VALVE_OUTLET_TEMP_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_VALVE_OUTLET_TEMP_ENTITY])), when=wood_furnace_on, group="wood"),
+    _F("building", CONF_WOOD_TANK_TOP_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_WOOD_TANK_TOP_ENTITY])), when=wood_furnace_on, group="wood"),
+    _F("building", CONF_WOOD_TANK_BOTTOM_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_WOOD_TANK_BOTTOM_ENTITY])), when=wood_furnace_on, group="wood"),
     _F("building", CONF_WOOD_TANK_VOLUME, DEFAULT_WOOD_TANK_VOLUME, _number(50, 3000, 50, 'L', slider=True), when=wood_furnace_on, group="wood"),
     _F("building", CONF_DHW_WOOD_COIL_ENABLED, DEFAULT_DHW_WOOD_COIL_ENABLED, bool, when=wood_furnace_on, group="wood"),
     _F("building", CONF_EXTERNAL_HEAT_ENABLED, DEFAULT_EXTERNAL_HEAT_ENABLED, bool, when=wood_furnace_on, group="wood"),
@@ -1887,7 +1882,7 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("solar_pv", CONF_PV_EFFICIENCY, DEFAULT_PV_EFFICIENCY, _number(0.3, 1.0, 0.01, slider=True), suggest=True),
     _F("solar_pv", CONF_PV_EXPORT_PRICE, DEFAULT_PV_EXPORT_PRICE, _number(0, 10, 0.01)),
     _F("solar_pv", CONF_PV_EXPORT_PRICE_ENTITY, _STORED, _entity_of('sensor')),
-    _F("solar_pv", CONF_PV_PRODUCTION_ENTITY, _STORED, _entity_of('sensor', 'power')),
+    _F("solar_pv", CONF_PV_PRODUCTION_ENTITY, _STORED, _entity_of(list(topology.ASSIGNABLE_KEYS[CONF_PV_PRODUCTION_ENTITY]), 'power')),
     _F("solar_pv", CONF_PV_FORECAST_ENTITIES, _STORED, _entity_of('sensor', multiple=True)),
     # -- away
     _F("away", CONF_AWAY_PRESENCE_ENTITY, _STORED, _entity_of(['person', 'device_tracker', 'calendar', 'binary_sensor'])),
diff --git a/dev/programme/delivery/4347.md b/dev/programme/delivery/4347.md
new file mode 100644
index 0000000000..46aa568787
--- /dev/null
+++ b/dev/programme/delivery/4347.md
@@ -0,0 +1 @@
+- [#4347](https://github.com/tvofi/heatpump_optimizer/pull/4347) — **open**, options: each role slot's picker offers the domains topology.ASSIGNABLE_KEYS gives it (R11-OWNER-ROLE-SLOT-PICKERS)
diff --git a/docs/configuration.md b/docs/configuration.md
index 84fd4a1c85..4779e1e387 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -83,7 +83,7 @@ Every picker on this second screen is optional; skip any you do not have. Withou
 |---|---|---|
 | Indoor temperature sensor | none | The real room temperature. Without it the optimizer trusts its own model, which drifts over time — this is the sensor worth finding first. |
 | Outdoor temperature sensor | none | A local thermometer beats the forecast for the current hour. |
-| Heat pump on/off switch | none | A `switch` the optimizer may turn off during expensive hours. In *auto* and *economy* mode it is never switched off less than 10 minutes after it came on, nor on less than 10 minutes after it went off, and a run the plan would end within 10 minutes is not started unless the step heats the tank and the tank needs heat now (below its minimum, or a disinfection hold); a held switch is retried every minute and changes once its 10 minutes have passed. The age is the switch's own, whoever switched it; after a Home Assistant restart it counts from the restart. A boost, the other modes and the measurement experiment are not held. Without it — and without the heat-curve or frequency-control paths — the plan is published on sensors for your own automations to act on ([worked examples](automations.md)). |
+| Heat pump on/off switch | none | A `switch`, `input_boolean` or `climate` the optimizer may turn off during expensive hours. In *auto* and *economy* mode it is never switched off less than 10 minutes after it came on, nor on less than 10 minutes after it went off, and a run the plan would end within 10 minutes is not started unless the step heats the tank and the tank needs heat now (below its minimum, or a disinfection hold); a held switch is retried every minute and changes once its 10 minutes have passed. The age is the switch's own, whoever switched it; after a Home Assistant restart it counts from the restart. A boost, the other modes and the measurement experiment are not held. Without it — and without the heat-curve or frequency-control paths — the plan is published on sensors for your own automations to act on ([worked examples](automations.md)). |
 | Solar radiation sensor | none | Irradiance in W/m², the sun on the house now, which the learners read. The plan's later steps take the sun from the weather forecast; the sensor's reading stands in for the whole horizon only when no forecast is available. |
 | Solar irradiance source | Weather entity | `Weather entity` reads irradiance from your weather integration, which often does not publish any. `Open-Meteo` fetches a free forecast for the location below; no account needed. |
 | Solar irradiance location | your Home Assistant home location | The coordinate Open-Meteo is asked about. Only used when the source is Open-Meteo. |
@@ -688,13 +688,13 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 | VAT multiplier | 1.0 | 0–2, 0.01 steps | Applied to entity-sourced prices as value × VAT + surcharge. 1.0 leaves the values unchanged; Tibber prices are used as delivered. |
 | Surcharge per kWh | 0 | 0–2, 0.01 steps | Added on top after the multiplier, in the same currency as your prices. 0 leaves the values unchanged. |
 | Weather forecast | — (the setup value) | required | The forecast source. |
-| Indoor temperature sensor | the setup value | a temperature sensor | As on [Optional sensors](#2--optional-sensors). Clearing it leaves the plan on its own model. |
-| Outdoor temperature sensor | the setup value | a temperature sensor | As on Optional sensors. |
-| Hot water tank temperature sensor | the setup value | a temperature sensor | As on Optional sensors. |
-| Buffer tank temperature sensor | the setup value | a temperature sensor | As on Optional sensors. |
-| Floor or radiator loop return temperature sensor | the setup value | a temperature sensor | As on Optional sensors. |
-| Lower floor temperature sensor | the setup value | a temperature sensor | As on Optional sensors. Two-zone houses only. |
-| Heat pump on/off switch | the setup value | a `switch` | As on Optional sensors. |
+| Indoor temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on [Optional sensors](#2--optional-sensors). Clearing it leaves the plan on its own model. |
+| Outdoor temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on Optional sensors. |
+| Hot water tank temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on Optional sensors. |
+| Buffer tank temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on Optional sensors. |
+| Floor or radiator loop return temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on Optional sensors. |
+| Lower floor temperature sensor | the setup value | a temperature `sensor` or `number`, or an `input_number` | As on Optional sensors. Two-zone houses only. |
+| Heat pump on/off switch | the setup value | a `switch`, `input_boolean` or `climate` | As on Optional sensors. |
 | Space-heating set-point entity | none | `number` / `input_number` / `climate` | Optional. Used to notice when the entity cannot be read. Written only with **Pump duty control** at Control, and then with the plan's own number, or during a space boost or Boost mode on a flow or return set-point the entity's own maximum (see below), never a recommended optimum. |
 | What that set-point entity expects | Indoor temperature | Indoor temperature / Flow temperature / Return temperature | A declaration, not a write. Pointing an indoor target at a flow entity would command roughly 21 °C to something expecting 35–45 °C. *Return temperature* is a controller that takes the number as its return-water target (see [Pump duty control](#pump-duty-control)). |
 | Minimum lift above the inlet water (`flow_min_lift_k`) | 5 K | 0.5–15 K, 0.5 steps | Shown when the unit above is *Flow* or *Return temperature*. The heating value at the plan's lowest power is the measured inlet water plus this (see [Pump duty control](#pump-duty-control)). |
@@ -710,20 +710,20 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 
 | Setting | Default | Range | What it means |
 |---|---|---|---|
-| Solar radiation sensor | the setup value | an irradiance sensor | As on [Optional sensors](#2--optional-sensors). |
+| Solar radiation sensor | the setup value | an irradiance `sensor`, `number` or `input_number` | As on [Optional sensors](#2--optional-sensors). |
 | Solar irradiance source | Weather entity | Weather entity / Open-Meteo | As on Optional sensors. |
 | Solar irradiance location | your Home Assistant home location | a coordinate | As on Optional sensors. Only used with Open-Meteo. |
-| Heat pump power meter | none | a `power` sensor | Actual electrical draw. A figure the pump estimates for itself trains the learners the same way as a meter, so prefer a real one ([why](how-it-works.md#the-house-heat-loss-coefficient)); it never makes a measured COP (the next row). With it, predicted cost gets a real counterpart, predicted cost gets a real counterpart, and a wood fire is detected reliably. Several sensors stay unavailable without it. |
+| Heat pump power meter | none | a `power` `sensor` or `number`, or an `input_number` | Actual electrical draw. A figure the pump estimates for itself trains the learners the same way as a meter, so prefer a real one ([why](how-it-works.md#the-house-heat-loss-coefficient)); it never makes a measured COP (the next row). With it, predicted cost gets a real counterpart, predicted cost gets a real counterpart, and a wood fire is detected reliably. Several sensors stay unavailable without it. |
 | Heat pump thermal power meter | none | a `power` sensor in W or kW | The heat the pump delivers, from a heat meter. Published as `measured_heat_output_kw` on the Recommended Power sensor. With the power meter, COP is measured (heat over electricity) rather than inferred from the commanded draw, and the efficiency scale is judged at the supply temperature the pump actually ran at when a supply sensor is mapped, so it stops absorbing weather-driven lift as wear. The house heat-loss and lower-floor learners replay the measured heat for a space-heating interval, and the capacity curve takes it at every load as a floor (it may raise a bucket; only near-nameplate intervals count towards capping). When set it replaces the water flow sensor's estimate, also in a cycle where its own reading is unusable, and an unusable reading pauses the learners that read it. |
 | Heat pump power meter: meter or estimate (`heat_pump_power_source`) | auto | auto, meter or estimate | Whether the power meter measures or is the pump's own estimate (an "Estimated Power Draw" sensor). Auto reads an entity whose id contains `estimat` as an estimate. An estimate trains every learner as a meter does, but heat over estimated power is the vendor model's COP, so no COP is shown as measured and the heat pump is not graded. |
 | Heat pump thermal power meter: meter or estimate (`heat_pump_thermal_power_source`) | auto | auto, meter or estimate | The same answer for the thermal power meter (an "Estimated Heating Output" sensor is an estimate). |
 | Heat pump energy meter | none | an `energy` sensor | A cumulative kWh meter of the pump's electricity: the electricity side of the efficiency measured with the heat energy meter, and the `energy_meter` attribute of the Measured Power sensor. On its own it changes no plan. |
-| Heat pump heat energy meter | none | an `energy` sensor in Wh, kWh or MWh | A cumulative kWh meter of the heat the pump delivers. It is read over each span of about an hour, so short compressor runs count, and when set it is used instead of the thermal power meter and the water flow sensor. With the energy meter on the same read instants, efficiency is measured as heat over electricity for the span; the house heat-loss learner replays the heat that was delivered. A span whose counter went backwards (a meter reset), jumped past the pump's nameplate, or whose counter resolution is too coarse for the heat expected in it is not learned from. A meter that also counts hot water is split by the operating mode entity, by the time the pump spent in each mode; without that entity, or in a combined mode, the split falls back to the plan's, and an hour that heated the tank is not read as space heating. |
+| Heat pump heat energy meter | none | an `energy` `sensor` or `number`, or an `input_number`, in Wh, kWh or MWh | A cumulative kWh meter of the heat the pump delivers. It is read over each span of about an hour, so short compressor runs count, and when set it is used instead of the thermal power meter and the water flow sensor. With the energy meter on the same read instants, efficiency is measured as heat over electricity for the span; the house heat-loss learner replays the heat that was delivered. A span whose counter went backwards (a meter reset), jumped past the pump's nameplate, or whose counter resolution is too coarse for the heat expected in it is not learned from. A meter that also counts hot water is split by the operating mode entity, by the time the pump spent in each mode; without that entity, or in a combined mode, the split falls back to the plan's, and an hour that heated the tank is not read as space heating. |
 | Heat reading (meter or flow sensor) covers hot water (`heat_meter_sees_dhw`) | off | on or off | Turn on only if the heat reading also measures the heat sent to the hot-water tank: the heat energy meter, else the thermal power meter, else the water flow sensor, placed ahead of the diverter valve. Off, a hot-water interval records no measured COP. A measured COP, and the heat pump grade, need metered heat over metered power; without a heat reading at all the Health tab says COP cannot be measured on this install. |
 | Heat pump COP sensor (`heat_pump_cop_entity`) | empty (off) | any sensor | A sensor carrying the pump's instantaneous COP, such as a helper dividing a heat meter by a power meter. It must be the COP right now, not a daily or cumulative figure. See [COP sensor](#cop-sensor) below. |
 | Heat pump COP sensor: meter or estimate (`heat_pump_cop_source`) | auto | auto, meter or estimate | Shown with a COP sensor set. Whether its figure comes from real meters or is the pump's own estimate; an estimate still trains the COP correction but is not graded as a measured COP. |
 | COP sensor covers hot water (`heat_pump_cop_sees_dhw`) | the heat reading's setting | on or off | Shown with a COP sensor set. Turn on only if its figure also covers hot-water runs; off, a hot-water interval records no measured COP. |
-| Whole-house power meter | none | a `power` sensor | A capacity tariff is billed on the whole house, so without this the peak being avoided is only part of the real one. |
+| Whole-house power meter | none | a `power` `sensor` or `number`, or an `input_number` | A capacity tariff is billed on the whole house, so without this the peak being avoided is only part of the real one. |
 | Compressor frequency entity | none | a `number` entity | Typically from Modbus or ESPHome. With it the optimizer learns a kW-per-Hz map and recommends a frequency. |
 | Actual frequency sensor | none | a `frequency` sensor | Many number entities are setpoint registers that echo the last written value. Read from an echo, the watchdog can never see divergence. Leave empty only if the number entity genuinely tracks the machine. Without a number entity, this sensor alone is enough to observe. |
 | Water flow sensor | none | a `sensor` in L/min, L/s, m³/h or kg/s | The water flow in the heat pump's own loop: the same water as the heat pump's supply and return temperature sensors, upstream of any mixing valve, buffer-to-house circuit or wood tank. Both of those sensors are required; saving the flow sensor without them is refused. With a hot-water diverter valve there are two valid places: after the valve on the space-heating side (recommended; it never sees hot water, and *Heat reading (meter or flow sensor) covers hot water* stays off), or on the common leg before the valve, with *Heat reading (meter or flow sensor) covers hot water* on. It gives the measured heat the pump delivers (flow × the water's heat capacity × the drop), published as `measured_heat_output_kw` on the Recommended Power sensor, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it. While the compressor is stopped the reading is 0 kW at any circulation; while it runs on a duty the sensor sees, a flow under 1.2 L/min (0.02 kg/s) is reported on the Health tab as *no flow while the compressor runs* (pump off, air lock or a dead sensor) and the reading is skipped; a hot-water run past a space-side sensor is skipped without a report. An unavailable, negative or unknown-unit reading is ignored. It is the heat the two interval learners replay the elapsed period with — the house heat-loss scale and the lower-floor ratio — for an interval the plan gave to space heating alone; a hot-water interval carries no usable space figure, so that replay falls back to the commanded draw. |
@@ -1237,7 +1237,7 @@ catalog below keys off.
 |---|---|---|---|
 | Mixing valve | No mixing valve | No mixing valve · Set by hand · Read from a sensor · Commanded by the optimizer | *Set by hand* is a valve you set yourself and tell the integration about. *Read from a sensor* means it can see the target but not change it. *Commanded* writes the recommended target through the control entity below. |
 | Room temperature the mixing circuit holds | 0 °C | 0–30, 0.5 steps | This is the indoor temperature, not a water temperature: never enter a flow temperature here. A value above the top of your comfort band raises a repair notice (it can be deliberate, for example slab charging, so nothing is refused or changed). **0 means "use the top of your comfort band"**, which is the recommended setting: the building charges first at no efficiency cost, and the tank takes only the surplus. |
-| Valve target sensor | none | a temperature sensor | Reads the valve's target instead of using the fixed value above. |
+| Valve target sensor | none | a temperature `sensor` or `number`, or an `input_number` | Reads the valve's target instead of using the fixed value above. |
 | Valve control entity | none | `number`, `input_number` or `climate` | Required for *Commanded by the optimizer*. Written after each planning cycle, and only when the answer changes. |
 | What the control entity expects | Indoor temperature | Indoor temperature / Flow temperature | A declaration, not a write. *Indoor temperature* — a room set-point — is what has always been written, and the safe default. *Flow temperature* is for a valve or heat-pump controller whose set-point is a water temperature, derived from the same flow curve the model already uses for a dumb valve. Choosing *Flow temperature* requires the two-zone model; *Indoor temperature* works with one zone or two. Pointing an indoor target at a flow entity would command roughly 21 °C to something expecting 35–45 °C. |
 | Price the supply temperature lift (no mixing valve) | off | on/off | For a plant with **no** mixing valve, where the pump feeds the emitters directly. When on, every plan and cost accounts for the pump working harder to make hotter water: the supply temperature is the model's own weather curve plus the offset learned from the *Supply (flow) water temperature* sensor, if you set one. With that sensor the efficiency health watch also judges the pump at a common water temperature, so a hotter supply is not reported as a failing compressor, and it skips any interval where the sensor has no fresh reading — **so while that sensor is dead the watch does not judge space heating at all**. Readings judged this way keep their own baseline, so switching the option or the sensor on or off starts that baseline afresh rather than comparing unlike numbers. **The learned offset lowers the supply at most 15 K below the modelled curve and raises it at most to a 75 °C supply**; a reading above 75 °C is not learned from. The lift is only charged above a 35 °C supply. Refused together with a throttling valve, whose tank temperature already sets the price. |
@@ -1250,9 +1250,9 @@ catalog below keys off.
 | Exchanger effectiveness | 0.85 | 0.1–1 | (tap − cold inlet) / (tank − cold inlet) at your usual draw flow. It moves the tank temperature a tap minimum needs (45 °C at the tap from a 10 °C inlet needs 51.2 °C in the tank at 0.85); the legionella target stays a tank temperature. A station's effectiveness falls with flow (one table: 0.88 at 16 L/min, 0.58 at 38 L/min), so read it at your typical flow; manufacturers recommend at most 60 °C on the primary side. **To measure yours:** charge the tank, then let hot water run at full flow for a few minutes with a thermometer in the stream, until the tap temperature stops changing; read the tank sensor the optimizer uses at the same moment (the ratio belongs to that sensor, wherever it sits in the tank); then let the cold tap run until it settles and enter that reading as *Cold water inlet temperature* (Hot water tank and inlet), or fit a sensor on the cold pipe and set *Cold water inlet sensor*. Divide as above. Do this with a fully charged tank: when the tank is warmer at the top than at the sensor, as after a few showers, the same install read 1.10–1.15 against 0.96 when full. Read the tap value in the stream, not on the pipe, and a hot tank (50 °C and up) gives a larger difference to divide by and so a steadier result than a cool one. |
 | Drinking water held inside the tank | 30 L | 0–500 | The coil's content or the inner tank (about 100–250 L); 0 for a station. It adds to the store's heat capacity. |
 | Run the legionella cycle anyway | off | on/off | With 3 L or less of drinking water in the tank there is none standing to disinfect, so the cycle defaults off there; this forces it on. Whether a tank this small needs the cycle follows local guidance; ask your installer. |
-| Temperature after the wood/heat-pump mixing valve | none | a sensor | With the tank sensors, this says how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. |
-| Wood tank top sensor | none | a sensor | Either wood tank sensor, top or bottom, switches the two-tank model on behind a throttling valve with two zones. Together with the bottom sensor it says how much a fire has left: a hot top over a cold bottom means the charge is nearly spent. |
-| Wood tank bottom sensor | none | a sensor | With the top sensor the two are averaged for the remaining-energy estimate; the top alone is read as 5 °C colder than it shows, and the bottom alone gives no estimate. |
+| Temperature after the wood/heat-pump mixing valve | none | a `sensor`, `number` or `input_number` | With the tank sensors, this says how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. |
+| Wood tank top sensor | none | a `sensor`, `number` or `input_number` | Either wood tank sensor, top or bottom, switches the two-tank model on behind a throttling valve with two zones. Together with the bottom sensor it says how much a fire has left: a hot top over a cold bottom means the charge is nearly spent. |
+| Wood tank bottom sensor | none | a `sensor`, `number` or `input_number` | With the top sensor the two are averaged for the remaining-energy estimate; the top alone is read as 5 °C colder than it shows, and the bottom alone gives no estimate. |
 | Wood tank volume | 500 L | 50–3000, 50 steps | Bounds how much free heat a fire can still deliver. The Quick setup question **Wood buffer tank** answers this with one toggle. |
 | Hot water refilled through the wood tank | off | on/off | The hot water tank's cold inlet passes through a coil in the wood tank, so refill water arrives preheated. Only takes effect when the wood tank is modelled as its own store. |
 | Wood furnace | off, unless a wood tank, coil or flue sensor is already set | on/off | Off hides the wood probes, detection and the four fuel-price fields; stored values are kept. A lone 500 L tank volume does not turn this on. |
@@ -1525,7 +1525,7 @@ what consuming actually costs you.
 | Overall system efficiency | 0.80 | 0.3–1.0, 0.01 steps | Everything between sunlight and the meter: inverter losses, panel temperature, dirt, orientation. |
 | Export compensation per kWh | 0.0 | 0–10, 0.01 steps | What you are paid for an exported kWh. While you have surplus, that is what an extra kWh of heating really costs. |
 | Export compensation entity | none | a sensor | Use this instead if your compensation follows the spot price. |
-| Solar production sensor | none | a `power` sensor | Replaces the forecast's current step with what the roof delivers now, capped at the installed capacity; later steps stay modelled. |
+| Solar production sensor | none | a `power` `sensor` or `number`, or an `input_number` | Replaces the forecast's current step with what the roof delivers now, capped at the installed capacity; later steps stay modelled. |
 | Solar production forecast sensors | none | up to 8 sensors | Replaces the built-in irradiance forecast on covered steps with your own production forecast. State-only sensors are refused; missing, stale (over 1440 min) or uncovered steps fall back to the built-in model. *Overall system efficiency* and roof-snow damping apply only to modelled steps. House passive solar gain still needs solar irradiance from your weather entity or Open-Meteo. |
 
 Accepted attribute shapes per sensor (first that parses wins; earlier sensor in the list wins overlapping steps):
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index 068af9652f..6534203575 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -10548,6 +10548,101 @@ async def scenario_savings_flow_checks():
     )
 
 
+#: The setups the topology describes (R11-OWNER-ROLE-SLOT-PICKERS D12 rows),
+#: driven beside every install of ``d12_installs``.
+_SLOT_PICKER_SETUPS = {
+    "single source, no tanks, valve off": {},
+    "hybrid source": {const.CONF_HYBRID_SOURCE_ENABLED: True},
+    "wood heater": {const.CONF_WOOD_FURNACE_ENABLED: True},
+    "two tanks (buffer and hot water)": {const.CONF_DHW_ENABLED: True,
+                                         const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer"},
+    "mixing valve on": {const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve"},
+}
+
+
+def _picker_domains(widget):
+    """(every domain the picker offers, the domains a device-class filter
+    narrows, the filters that offer nothing or narrow to no device class)."""
+    filters = (getattr(widget, "config", None) or {}).get("filter") or []
+    offered = {d for f in filters for d in f.get("domain", [])}
+    narrowed = {d for f in filters if f.get("device_class") for d in f.get("domain", [])}
+    malformed = [f for f in filters if not f.get("domain") or None in (f.get("device_class") or [])]
+    return offered, narrowed, malformed
+
+
+async def options_slot_pickers_offer_slot_domains():
+    """A role slot's options picker offers exactly the domains the diagram may
+    assign it (``topology.ASSIGNABLE_KEYS``), on every page of every install,
+    and a device class never hides a domain that cannot carry one. The census
+    asserts its precondition: every slot was rendered somewhere."""
+    R.section("options: each role slot's picker offers the slot's domains (R11-OWNER-ROLE-SLOT-PICKERS, D12)")
+    installs = {**d12_installs(), **{f"setup {k}": v for k, v in _SLOT_PICKER_SETUPS.items()}}
+    pages = sorted({r.step for r in config_flow._OPTION_FIELDS if r.key in topology.ASSIGNABLE_KEYS})
+    seen, wrong, hidden, broken, raised = set(), {}, {}, {}, []
+    for name, cfg in [*installs.items(), ("bare_options", None)]:
+        flow = bare_options() if cfg is None else fresh_options(pre_options=cfg)[0]
+        for page in pages:
+            try:
+                result = await getattr(flow, f"async_step_{page}")(None)
+            except Exception as err:  # noqa: BLE001 - the row under test is "no install raises"
+                raised.append(f"{name}/{page}: {err!r}")
+                continue
+            for marker, widget in _presented_fields(result.get("data_schema")):
+                key = str(getattr(marker, "schema", marker))
+                if key not in topology.ASSIGNABLE_KEYS:
+                    continue
+                seen.add(key)
+                offered, narrowed, malformed = _picker_domains(widget)
+                if malformed:
+                    broken[key] = malformed
+                if offered != set(topology.ASSIGNABLE_KEYS[key]):
+                    wrong[key] = (sorted(offered), sorted(topology.ASSIGNABLE_KEYS[key]))
+                if narrowed - config_flow._DEVICE_CLASS_DOMAINS:
+                    hidden[key] = sorted(narrowed - config_flow._DEVICE_CLASS_DOMAINS)
+    check("opt_slot_pickers", "happy", "every role slot is rendered on some options page of some install",
+          seen == set(topology.ASSIGNABLE_KEYS) and not raised,
+          f"unrendered={sorted(set(topology.ASSIGNABLE_KEYS) - seen)} {raised}")
+    check("opt_slot_pickers", "happy",
+          f"over {len(installs) + 1} installs, every slot picker offers exactly the slot's domains",
+          not wrong and bool(seen), str(wrong))
+    check("opt_slot_pickers", "happy", "no device-class filter covers a domain that cannot carry a device class",
+          not hidden and bool(seen), str(hidden))
+
+    check("opt_slot_pickers", "happy", "no slot picker filter is empty or narrows to a missing device class",
+          not broken and bool(seen), str(broken))
+
+    # The split itself, by literal: the class stays on the domains that can
+    # carry one, and a domain list with none of them is offered unnarrowed.
+    split = {
+        ("sensor", "number", "input_number"): [{"domain": ["sensor", "number"], "device_class": ["temperature"]},
+                                               {"domain": ["input_number"]}],
+        ("sensor",): [{"domain": ["sensor"], "device_class": ["temperature"]}],
+        ("input_number",): [{"domain": ["input_number"]}],
+    }
+    off = {d: config_flow._entity_of(list(d), "temperature").config["filter"] for d in split}
+    check("opt_slot_pickers", "happy", "a device class narrows exactly the domains that can carry one",
+          all(off[d] == split[d] for d in split), str(off))
+
+    # Null control: an entry holding every slot, each in its slot's last
+    # domain, reads back unchanged after each page is saved untouched.
+    stored = {key: f"{domains[-1]}.slot_{i}" for i, (key, domains) in enumerate(sorted(topology.ASSIGNABLE_KEYS.items()))}
+    base = {const.CONF_WOOD_FURNACE_ENABLED: True, **stored}
+    moved = {}
+    for page in pages:
+        flow, entry, _hass = fresh_options(pre_options=base)
+        form = await getattr(flow, f"async_step_{page}")(None)
+        answers = {str(getattr(m, "schema", m)): (getattr(m, "description", None) or {}).get("suggested_value")
+                   for m, _w in _presented_fields(form.get("data_schema"))}
+        answers = {k: v for k, v in answers.items() if v is not None}
+        result = await submit(flow, page, {**answers, **SAVE_CLOSE})
+        after = {**base, **entry.options}
+        moved.update({f"{page}/{k}": after.get(k) for k in stored if after.get(k) != stored[k]})
+        if result.get("errors"):
+            moved[f"{page}/errors"] = result.get("errors")
+    check("opt_slot_pickers", "happy", "every stored slot reads back unchanged after each slot page saves untouched",
+          not moved, str(moved))
+
+
 async def main() -> int:
     if "--self-check" in sys.argv:
         return await self_check()
@@ -10615,6 +10710,7 @@ async def main() -> int:
     await options_settings_index_perturbed()
     await options_settings_text_layout()
     await options_settings_index_optional_slots()
+    await options_slot_pickers_offer_slot_domains()
     await scenario_savings_flow_checks()
     stored_options_of_the_wrong_type()
     await helper_boundaries()
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 4cf9d8f804..6f3cb38b1a 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -1,7 +1,6 @@
-# R11-OWNER-SETUP-PROCESS-VIEW P1: ADD-ONLY, base -> head. setup_topology gains
-# the `plant` key (describe_setup's parts, ports and pipes), config-derived, on
-# both plan sensors' copies of the same six coordinator captures; spliced into
-# the committed files with every pre-existing leaf unchanged (0 moved).
+# R11-OWNER-ROLE-SLOT-PICKERS: config_flow moves 45 `filter` leaves, float-free:
+# 43 of the 16 widened role-slot pickers, 2 of room_temperature_entities (its
+# two filters swap order, same entities offered). No other fixture moves.
 # Scenarios this branch deliberately moves, one name per line, reason after
 # the hash. env_drift.py prints their diffs but does not fail on them; a
 # stale claim (a listed scenario that did not move) DOES fail, so entries
@@ -71,15 +70,9 @@
 # v10.4.16: scenario savings, topology role slots and a faster start-up. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
-coord_all_features  # setup_topology.plant added
-coord_dhw  # setup_topology.plant added
-coord_grid_fee  # setup_topology.plant added
-coord_minimal  # setup_topology.plant added
-coord_pv_forecast_sensor  # setup_topology.plant added
-coord_two_zone  # setup_topology.plant added
+config_flow  # role-slot pickers widened to the slot's domains; room thermometer filters reordered
 legionella_due  # R11 legionella block: dhw_reasons[0] dhw_preheat -> legionella, the cycle's run-up carries its reason
 legionella_due_low_setpoint  # R11 legionella block: dhw_reasons[0] dhw_preheat -> legionella, the cycle's run-up carries its reason
-config_flow  # R11-OUTSIDE-WOOD-MASONRY-HEATER (#4244, joonas141): building room_source section & find_setting options; R11-OPTIONS-FLOW-CONSOLIDATION: _menu is init (7 entries) plus 9 submenus ending in back, advanced removed; find_setting options reordered to the tree's page order, same set
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
diff --git a/tests/golden/config_flow.json b/tests/golden/config_flow.json
index 8a795a2d7e..2a27783b63 100644
--- a/tests/golden/config_flow.json
+++ b/tests/golden/config_flow.json
@@ -360,7 +360,7 @@
    },
    "wood_tank_bottom_entity": {
     "config": {
-     "filter": "[{'domain': ['sensor']}]"
+     "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
     },
     "default": null,
     "required": "Optional",
@@ -368,7 +368,7 @@
    },
    "wood_tank_top_entity": {
     "config": {
-     "filter": "[{'domain': ['sensor']}]"
+     "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
     },
     "default": null,
     "required": "Optional",
@@ -636,7 +636,7 @@
     "fields": {
      "indoor_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": null,
       "required": "Optional",
@@ -644,7 +644,7 @@
      },
      "outdoor_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": null,
       "required": "Optional",
@@ -662,7 +662,7 @@
     "fields": {
      "buffer_tank_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": null,
       "required": "Optional",
@@ -670,7 +670,7 @@
      },
      "dhw_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": null,
       "required": "Optional",
@@ -678,7 +678,7 @@
      },
      "floor_return_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": null,
       "required": "Optional",
@@ -718,7 +718,7 @@
      },
      "heat_pump_switch_entity": {
       "config": {
-       "filter": "[{'domain': ['switch']}]"
+       "filter": "[{'domain': ['switch', 'input_boolean', 'climate']}]"
       },
       "default": null,
       "required": "Optional",
@@ -726,7 +726,7 @@
      },
      "lower_floor_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": null,
       "required": "Optional",
@@ -762,7 +762,7 @@
      },
      "solar_radiation_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor']}]"
+       "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
       },
       "default": null,
       "required": "Optional",
@@ -1627,7 +1627,7 @@
      },
      "mixing_valve_target_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": "'sensor.seed_mixing_valve_target_entity'",
       "required": "Optional",
@@ -1707,7 +1707,7 @@
      },
      "valve_outlet_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor']}]"
+       "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
       },
       "default": "'sensor.seed_valve_outlet_temp_entity'",
       "required": "Optional",
@@ -1767,7 +1767,7 @@
      },
      "wood_tank_bottom_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor']}]"
+       "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
       },
       "default": "'sensor.seed_wood_tank_bottom_entity'",
       "required": "Optional",
@@ -1775,7 +1775,7 @@
      },
      "wood_tank_top_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor']}]"
+       "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
       },
       "default": "'sensor.seed_wood_tank_top_entity'",
       "required": "Optional",
@@ -2339,7 +2339,7 @@
      },
      "indoor_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": "'sensor.seed_indoor_temp_entity'",
       "required": "Optional",
@@ -2347,7 +2347,7 @@
      },
      "outdoor_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": "'sensor.seed_outdoor_temp_entity'",
       "required": "Optional",
@@ -2383,7 +2383,7 @@
     "fields": {
      "buffer_tank_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": "'sensor.seed_buffer_tank_temp_entity'",
       "required": "Optional",
@@ -2391,7 +2391,7 @@
      },
      "dhw_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": "'sensor.seed_dhw_temp_entity'",
       "required": "Optional",
@@ -2399,7 +2399,7 @@
      },
      "floor_return_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": "'sensor.seed_floor_return_temp_entity'",
       "required": "Optional",
@@ -2407,7 +2407,7 @@
      },
      "heat_pump_switch_entity": {
       "config": {
-       "filter": "[{'domain': ['switch']}]"
+       "filter": "[{'domain': ['switch', 'input_boolean', 'climate']}]"
       },
       "default": "'sensor.seed_heat_pump_switch_entity'",
       "required": "Optional",
@@ -2415,7 +2415,7 @@
      },
      "lower_floor_temp_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
       },
       "default": "'sensor.seed_lower_floor_temp_entity'",
       "required": "Optional",
@@ -2567,7 +2567,7 @@
      },
      "heat_pump_energy_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['energy']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['energy']}, {'domain': ['input_number']}]"
       },
       "default": "'sensor.seed_heat_pump_energy_entity'",
       "required": "Optional",
@@ -2583,7 +2583,7 @@
      },
      "heat_pump_power_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['power']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['power']}, {'domain': ['input_number']}]"
       },
       "default": "'sensor.seed_heat_pump_power_entity'",
       "required": "Optional",
@@ -2619,7 +2619,7 @@
      },
      "house_power_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor'], 'device_class': ['power']}]"
+       "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['power']}, {'domain': ['input_number']}]"
       },
       "default": "'sensor.seed_house_power_entity'",
       "required": "Optional",
@@ -2655,7 +2655,7 @@
      },
      "solar_radiation_entity": {
       "config": {
-       "filter": "[{'domain': ['sensor']}]"
+       "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
       },
       "default": "'sensor.seed_solar_radiation_entity'",
       "required": "Optional",
@@ -3931,7 +3931,7 @@
    },
    "wood_tank_bottom_entity": {
     "config": {
-     "filter": "[{'domain': ['sensor']}]"
+     "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
     },
     "default": "'sensor.seed_wood_tank_bottom_entity'",
     "required": "Optional",
@@ -3939,7 +3939,7 @@
    },
    "wood_tank_top_entity": {
     "config": {
-     "filter": "[{'domain': ['sensor']}]"
+     "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
     },
     "default": "'sensor.seed_wood_tank_top_entity'",
     "required": "Optional",
@@ -3965,7 +3965,7 @@
    },
    "room_temperature_entities": {
     "config": {
-     "filter": "[{'domain': ['climate']}, {'domain': ['sensor'], 'device_class': ['temperature']}]",
+     "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}, {'domain': ['climate']}]",
      "multiple": "True"
     },
     "default": "'sensor.seed_room_temperature_entities'",
@@ -4125,7 +4125,7 @@
    },
    "pv_production_entity": {
     "config": {
-     "filter": "[{'domain': ['sensor'], 'device_class': ['power']}]"
+     "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['power']}, {'domain': ['input_number']}]"
     },
     "default": "'sensor.seed_pv_production_entity'",
     "required": "Optional",
@@ -4859,7 +4859,7 @@
     },
     "mixing_valve_target_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5417,7 +5417,7 @@
    "fields": {
     "indoor_temp_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5425,7 +5425,7 @@
     },
     "outdoor_temp_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5461,7 +5461,7 @@
    "fields": {
     "buffer_tank_temp_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5469,7 +5469,7 @@
     },
     "dhw_temp_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5477,7 +5477,7 @@
     },
     "floor_return_temp_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5485,7 +5485,7 @@
     },
     "heat_pump_switch_entity": {
      "config": {
-      "filter": "[{'domain': ['switch']}]"
+      "filter": "[{'domain': ['switch', 'input_boolean', 'climate']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5493,7 +5493,7 @@
     },
     "lower_floor_temp_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}]"
+      "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['temperature']}, {'domain': ['input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5629,7 +5629,7 @@
     },
     "heat_pump_energy_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor'], 'device_class': ['energy']}]"
+      "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['energy']}, {'domain': ['input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5645,7 +5645,7 @@
     },
     "heat_pump_power_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor'], 'device_class': ['power']}]"
+      "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['power']}, {'domain': ['input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5681,7 +5681,7 @@
     },
     "house_power_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor'], 'device_class': ['power']}]"
+      "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['power']}, {'domain': ['input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -5717,7 +5717,7 @@
     },
     "solar_radiation_entity": {
      "config": {
-      "filter": "[{'domain': ['sensor']}]"
+      "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
      },
      "default": null,
      "required": "Optional",
@@ -6897,7 +6897,7 @@
   },
   "wood_tank_bottom_entity": {
    "config": {
-    "filter": "[{'domain': ['sensor']}]"
+    "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
    },
    "default": null,
    "required": "Optional",
@@ -6905,7 +6905,7 @@
   },
   "wood_tank_top_entity": {
    "config": {
-    "filter": "[{'domain': ['sensor']}]"
+    "filter": "[{'domain': ['sensor', 'number', 'input_number']}]"
    },
    "default": null,
    "required": "Optional",
@@ -6931,7 +6931,7 @@
   },
   "room_temperature_entities": {
    "config": {
-    "filter": "[{'domain': ['climate']}, {'domain': ['sensor'], 'device_class': ['temperature']}]",
+    "filter": "[{'domain': ['sensor'], 'device_class': ['temperature']}, {'domain': ['climate']}]",
     "multiple": "True"
    },
    "default": null,
@@ -7091,7 +7091,7 @@
   },
   "pv_production_entity": {
    "config": {
-    "filter": "[{'domain': ['sensor'], 'device_class': ['power']}]"
+    "filter": "[{'domain': ['sensor', 'number'], 'device_class': ['power']}, {'domain': ['input_number']}]"
    },
    "default": null,
    "required": "Optional",
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.1cfc7b18.json b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.1cfc7b18.json
new file mode 100644
index 0000000000..4da1b9dd60
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.1cfc7b18.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_entity_of BOOLOP 1cfc7b18",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if device_class is not None and classed:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if device_class is not None or classed:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.382e4467.json b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.382e4467.json
new file mode 100644
index 0000000000..10896dc53a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.382e4467.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_entity_of BOOLOP 382e4467",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    config = selector.EntitySelectorConfig(filter=filters + ([{\"domain\": plain}] if plain and classed else []))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`config = selector.EntitySelectorConfig(filter=filters + ([{\"domain\": plain}] if plain or classed else []))`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.9220ae54.json b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.9220ae54.json
new file mode 100644
index 0000000000..ad101bf6e9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.BOOLOP.9220ae54.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_entity_of BOOLOP 9220ae54",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    plain = [d for d in domains if device_class is not None and d not in _DEVICE_CLASS_DOMAINS]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`plain = [d for d in domains if device_class is not None or d not in _DEVICE_CLASS_DOMAINS]`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.1cfc7b18.json b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.1cfc7b18.json
new file mode 100644
index 0000000000..9e0a5ddb2e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.1cfc7b18.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_entity_of GUARD_OFF 1cfc7b18",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if device_class is not None and classed:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.f46cba29.json b/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.f46cba29.json
deleted file mode 100644
index 39ebb539da..0000000000
--- a/tests/mutation_ledger/killed_by/config_flow.py/_entity_of.GUARD_OFF.f46cba29.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_entity_of GUARD_OFF f46cba29",
-  "killed_by": "tests/entities.py",
-  "old": "    if device_class is not None:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 1a68c01eef..f8348679fd 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -16,9 +16,9 @@
  "max_method_loc": 361,
  "methods_over_150": 13,
  "methods_over_200": 6,
- "module_excess_loc": 21508,
+ "module_excess_loc": 21503,
  "name_kept_members": 37,
- "recorded_at": "99d5cea938fce3eb7836ee9f6c272274def7d642",
+ "recorded_at": "88962284d8fda02333bde8b3f56a22a9222710ce",
  "seam_cut_total": 416,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
