head=d731a13c80846eefca38470371d63e41a70608d5
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
tree=ddf829b35e9a858365e590d44a31c9b767fc2cd2
setup: detached checkout of head; origin/main pinned to main above; git fetch --unshallow done; PYTHONPATH=tests/hastub; python3 3.14.7

planned commands (each with rc):
  tests/entities.py  rc=1  seconds=1847

entities.py rc=1 seconds=1847

VERDICT FAIL: 3 of 3401 entity checks failed (the script's own count). Three non-self-test failures:
  1. P2 owners: every registry fact has a null-control plant -- unplanted=['dso_product_write']
  2. P2 null controls: fenced_cycle_step is unfenced / step_gone (a registry fact fails its null-control plant; the tail census lists fenced_cycle_step as the cycle step gone, renamed on_threshold_kw)
  3. R10 N-no-expiry barrier: mismatch {('zone_learning.py', '_rows'): (1, 0)} -- an 'entry covering now' lookup in zone_learning.py _rows is not through plan_step.covering_index and not on the reasoned list with its exact count

FAIL lines in full, each with the 3 lines after it (shown behind '    | '):
    |   FAIL P2 owners: every registry fact has a null-control plant  [unplanted=['dso_product_write']]
    |   FAIL and each P2 fact fails on a new sibling outside its owner, and each refusal fires on its planted skip (null controls)  [planted={'two_zone_enabled': {'two_zone_enabled'}, 'wood_furnace_on': {'wood_furnace_on'}, 'dhw_enabled': {'dhw_enabled'}, 'state_age': {'state_age'}, 'on_threshold_kw': {'on_threshold_kw'}, 'plan_running_rule': {'plan_running_rule'}, 'peak_tie_rule': {'peak_tie_rule'}, 'cyclic_range_wrap': {'cyclic_range_wrap'}, 'cop_law_fork': {'cop_law_fork'}, 'zone_setpoint_names': {'zone_setpoint_names'}, 'slot_floor_rule': {'slot_floor_rule'}, 'savings_percentage': {'savings_percentage'}, 'pv_covered_price': {'pv_covered_price'}, 'plan_spend': {'plan_spend'}, 'adopted_currency_passed': {'adopted_currency_passed'}, 'meter_floor_rows': {'meter_floor_rows'}, 'supply_switch_reading': {'supply_switch_reading'}, 'option_reparse': {'option_reparse'}, 'entity_write_domain': {'entity_write_domain'}, 'hour_clock': {'hour_clock'}, 'power_state_kw': {'power_state_kw'}, 'channel_active_kw': {'channel_active_kw'}, 'dhw_window_in_force': {'dhw_window_in_force'}, 'defrost_standoff': {'defrost_standoff'}, 'scenario_currency_mismatch': {'scenario_currency_mismatch'}, 'scenario_stat_unit_scale': {'scenario_stat_unit_scale'}, 'window_overlap': {'window_overlap'}, 'killed_worker_reap': {'killed_worker_reap'}, 'entry_key_placement': {'entry_key_placement'}, 'planned_split': {'planned_split'}, 'loss_residual_gate': {'loss_residual_gate'}, 'sensor_trajectory': {'sensor_trajectory'}, 'billed_window_pad': {'billed_window_pad'}, 'plan_window_count': {'plan_window_count'}, 'evidence_attributes': {'evidence_attributes'}, 'ranked_peak_lists': {'ranked_peak_lists'}, 'window_partition': {'window_partition'}, 'window_starts_walk': {'window_starts_walk'}, 'water_heat_capacity': {'water_heat_capacity'}, 'naive_instant_zone': {'naive_instant_zone'}, 'evidence_cap': {'evidence_cap'}, 'stored_instant_decode': {'stored_instant_decode'}, 'elapsed_seconds_owner': {'elapsed_seconds_owner'}} unfenced={'fenced_cycle_step'} tail={'valve': (set(), set()), 'follow': (set(), set()), 'publish': (set(), set()), 'actuate': ({'fenced_cycle_step'}, {'fenced_cycle_step'}), 'hand_back': ({'fenced_cycle_step'}, {'fenced_cycle_step'}), 'answer_dropped': ({'fenced_cycle_step'}, {'fenced_cycle_step'}), 'tail_bare': ({'fenced_cycle_step', 'elapsed_seconds_owner', 'entity_write_domain', 'supply_switch_reading', 'channel_active_kw', 'dhw_enabled', 'dhw_window_in_force'}, {'fenced_cycle_step'})} step_gone={'fenced_cycle_step'} new_fence=set() new_cycle_fn={'fenced_cycle_step'} renamed={'on_threshold_kw'}]
    |   ok   D17-s3-51: every consumer of the flat every-day hot-water windows, followed from each attribute load through locals, returns and same-module parameters, is a resolver or a dispositioned no-instant read; none stale, and the walk found its two sources (its own precondition)
    |   ok   and the consumers census fails on each planted flat read: the pre-fix countdown, a returned set, a parameter (null controls)
    |
    |   FAIL R10 N-no-expiry barrier: every 'entry covering now' lookup goes through plan_step.covering_index or is on the reasoned list with its exact count  [mismatch {('zone_learning.py', '_rows'): (1, 0)}; read 5 lookups in 139 modules; planted=[('coordinator.py', '_weather_series'), ('plan_step.py', 'covering_index'), ('planted.py', 'count_bool'), ('planted.py', 'count_if'), ('planted.py', 'count_int'), ('planted.py', 'count_sub'), ('planted.py', 'current'), ('planted.py', 'from_alias'), ('planted.py', 'from_bisect'), ('planted.py', 'imp_alias'), ('planted.py', 'max_and_other'), ('planted.py', 'max_gen'), ('planted.py', 'max_list'), ('planted.py', 'max_reversed_cmp'), ('planted.py', 'max_strict_enumerate'), ('planted.py', 'max_strict_range'), ('planted.py', 'mod_alias'), ('planted.py', 'mod_plain'), ('planted.py', 'rev_next'), ('planted.py', 'right_of_any_object'), ('planted.py', 'slice_next'), ('sysid.py', '_probe_waits'), ('sysid.py', 'experiment_interval')]]
    |   ok   R10 N-log-flood barrier: every unlatched WARNING/ERROR is on the reasoned list with its exact count -- a persisting condition goes through log_held
    |   ok   R12 N-log-flood barrier owners: every latched log call in the package, through any function relaying its owner, names an owner that outlives the cycle
    |   ok   R11 N-log-flood barrier reach: every package logger is a module-level ``_LOGGER = logging.getLogger(...)``, the one name the barrier reads
    |

Not listed: the other 71 FAIL-prefixed lines are the self-tests' planted negative controls (each is paired with an 'ok' line that the rule fails on it, e.g. 'ok a3:orjson fails a payload orjson rejects'). The script's count of 3 matches the three above. Also shown: P2 null-control FAIL line 303 is the second line of item 2 above.

last 40 lines of the log, behind '    | ':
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
    |   ok   R11 N-confounded-learner guard binding (#4568): gutting heat_loss_refit's settle filter alone refuses it, and a token matching two branch tests refuses guard-ambiguous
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
    | 3 of 3401 ENTITY CHECKS FAILED

VERDICT: FAIL
