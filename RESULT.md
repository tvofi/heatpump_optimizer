VERDICT: RED (head rc not 0): tests_entities.py tests_env_drift.py_--all tests_doc_claims.py 
head=8ddde99af53744278ed3fa97a22652e512f0be38
base=57ec0ec716c147909e3b89b72167431607a68a48 (red scripts only)
tree=7579e60700fca9098c782e320e64cc25004cb472
branch=refs/heads/handoff/r12-fix-nzone-config-flow, detached, full history, no merge
scope: each script run whole, one at a time, PYTHONPATH=tests/hastub, homeassistant not installed

## Planned commands: rc at head, rc at base, seconds
- tests/config_flow_steps.py: head rc=0, base rc=-, 39s
- tests/entities.py: head rc=1, base rc=1, 3067s
- tests/features.py: head rc=0, base rc=-, 1082s
- tests/features_surface.py: head rc=0, base rc=-, 82s
- tests/features_inputs.py: head rc=0, base rc=-, 42s
- tests/guard_pins.py: head rc=0, base rc=-, 12s
- tests/env_drift.py --all: head rc=1, base rc=0, 306s
- tests/structure.py: head rc=0, base rc=-, 88s
- tests/class_ratchet.py: head rc=0, base rc=-, 72s
- tests/doc_claims.py: head rc=1, base rc=0, 606s

## Red scripts at head: FAIL lines with the 3 lines after, and the last 40 lines
### tests/entities.py (head rc=1)
FAIL lines:
last 40 lines:
    |   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 332 seams (consumer arm 144, mutator arm 119, tripwire 140), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    | 
    | -- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    |   ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
    |   ok   enumerate.py d12-cells lists both absent and present levels for CONF_PV_FORECAST_ENTITIES
    | 
    | -- R12-SEAM-entity-metadata: #4740 and #4768 class sweeps and dr-4 enum checks
    |   ok   HybridSourceSensor and DutyStepSensor pass enum, slug, all-language translation, and ValueError checks (dr-4)
    |   ok   hybrid_source.REASON_UNKNOWN stays 'unknown' while sensor_value maps it to 'availability_unknown'
    |   ok   no entity.*.*.state key is 'unknown' or 'unavailable' in any catalogue or icons.json; freeze_reason.unknown kept (#4740, dr-7)
    |   ok   every sensor (max-config) with °C/°F/K unit declares TEMPERATURE or TEMPERATURE_DELTA (#4740, #4471)
    |   ok   every stateful binary_sensor declares a state icon map in icons.json (#4740, #4474)
    |   ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton default tracks collector (#4740, #4473, #4366)
    |   ok   no two entities share a display name in any catalogue, and device_info.name follows entry.title (#4768, #4364, #4365)
    |   ok   a chosen entry title is shown as typed, and only the default title follows the language (#4365, D8-s2-01)
    | 
    | -- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
    |   ok   const.PLATFORMS is absent from production
    |   ok   __init__._LAZY_ATTRS is absent from production
    |   ok   __init__._lazy is absent from production
    |   ok   __init__.__getattr__ is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS is absent from production
    |   ok   climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat is absent from production
    |   ok   coordinator.HeatPumpOptimizerCoordinator.dhw_temperature is absent from production
    |   ok   pump_signals.PumpSignals.dhw is absent from production
    |   ok   climate entity keeps TURN_ON and TURN_OFF supported features
    | 
    | 1 of 3342 ENTITY CHECKS FAILED

### tests/env_drift.py --all (head rc=1)
FAIL lines:
last 40 lines:
    | INHERITED CLAIMS: tests/golden/card_claimed_drift.txt claims exactly
    | what origin/main already claims -- the same 1 scenario(s),
    | with the same reasons:
    |   savings_page
    | This branch edited the file and kept that list, so the list was
    | written for the baseline's diff and carried forward, not written
    | for this one; whatever it excuses here, it excuses by accident.
    | (The 'claims-for:' stamp cannot catch this: it only expires
    | claims when VERSION changes, and a merge at an unchanged version
    | inherits a matching stamp too.) Rewrite the list for THIS diff --
    | delete what this change does not move, and give what it does move
    | a reason that describes this change. An empty list is the right
    | answer for a change that moves nothing; if this branch claims
    | nothing, restoring the baseline's bytes is the other: a file merged
    | in and never edited claims nothing and passes.

### tests/doc_claims.py (head rc=1)
FAIL lines:
last 40 lines:
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | Heat-curve entity number.curve_offset is unavailable: not written
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   the null-control row: a plan is published on every install --installs prints
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | Optimization failed: planted solve failure
    | Traceback (most recent call last):
    |   File "<scratch>/out/head/custom_components/heatpump_optimizer/coordinator.py", line 5680, in async_run_optimization
    |     record = self._solve_record(solve_now, horizon)
    |   File "<scratch>/out/head/tests/doc_claims.py", line 6050, in <lambda>
    |     coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
    |                                           ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<scratch>/out/head/tests/doc_claims.py", line 6050, in <genexpr>
    |     coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
    | RuntimeError: planted solve failure
    |   ok   the observable reads false when the solve raises (its null control)
    |   ok   every options-field gate is a row's or a declared not-user-facing one
    |   ok   a new gated field no row names is red (null control)
    |   ok   every row's gate is still referenced in its owning module
    |   ok   a gate its module no longer references is red (null control)
    |   ok   enumerate.py --self-test --production: the d12-installs arms, which the bare --self-test leaves out because they import the integration
    | 
    | 1 of 489 checks FAILED

## Red scripts at base 57ec0ec: FAIL lines with the 3 lines after
### tests/entities.py (base rc=1)

### tests/env_drift.py --all (base rc=0)

### tests/doc_claims.py (base rc=0)

