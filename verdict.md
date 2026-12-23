Fix review: blocked 42b23573f669e69b5f96e5c556a373d3c68bed81 class-open: axis 7 strong and 33 weak registries unenumerated (e.g. custom_components/heatpump_optimizer/arbiter_record.py:139 STATES)

Round 1, full scope, #4878. Measured at 75d03fb2d93255f587cba23a7593ada0f9cc94ec (the handoff head). The live head 42b23573f669e69b5f96e5c556a373d3c68bed81 is its child and adds only dev/programme/delivery/4878.md; the four enumerators were re-run there and read the same.

## The extra order: is the P1 rise 51 -> 93 a correction of the count?

**Yes. Of the 42, none added by this branch.** The rise is a correction of the count.

| enumerator | main e24da1b7 | main + #4874 | branch |
|---|---|---|---|
| main's p1_nonfinite_input.py | 51 | 51 | 51 |
| the branch's p1_nonfinite_input.py | 93 | 93 | 93 |

- The branch's enumerator prints byte-identical output on all three trees. It keeps all 51 of main's seams and adds 42: overflow-float 25, overflow-ts 6, attr-plausibility 6, bool-int 3, json-envelope 2. All 42 are in main's own code.
- Seams on the branch and not on main + #4874: none added (ev/p1_added_by_branch.txt is empty). The branch changes no file under custom_components/, the only tree the enumerator reads.
- P7's 22 and N-unreleased-hold's 1 are also the same on all three trees: none added. Finding 2 disputes what P7's 22 counts.

The 42, all present on main (ev/p1_42_existing_on_main.txt):

- attr-plausibility custom_components/heatpump_optimizer/assistant_flow.py::ai_task_entity_ids
- attr-plausibility custom_components/heatpump_optimizer/freq_control.py::resolve_reading
- attr-plausibility custom_components/heatpump_optimizer/inputs.py::_own_range
- attr-plausibility custom_components/heatpump_optimizer/inputs.py::number_reading
- attr-plausibility custom_components/heatpump_optimizer/inputs.py::setpoint_and_unit
- attr-plausibility custom_components/heatpump_optimizer/inputs.py::setpoint_step
- bool-int custom_components/heatpump_optimizer/draw_range.py::_cell
- bool-int custom_components/heatpump_optimizer/duty_switch.py::_tally
- bool-int custom_components/heatpump_optimizer/notifier.py::_manual
- json-envelope custom_components/heatpump_optimizer/coordinator.py::_parse_ecl110_state
- json-envelope custom_components/heatpump_optimizer/services.py::<module>
- overflow-float custom_components/heatpump_optimizer/boost.py::_due_inside_horizon
- overflow-float custom_components/heatpump_optimizer/config_flow.py::_widen_to_fit
- overflow-float custom_components/heatpump_optimizer/coordinator.py::HeatPumpOptimizerCoordinator._solar_location
- overflow-float custom_components/heatpump_optimizer/cop_law.py::_row_values
- overflow-float custom_components/heatpump_optimizer/debugger.py::trace_cell
- overflow-float custom_components/heatpump_optimizer/dhw_learning.py::DhwProfileLearner.apply_payload
- overflow-float custom_components/heatpump_optimizer/dhw_planner.py::DhwPlanner._dhw_window_floors
- overflow-float custom_components/heatpump_optimizer/diagnosis.py::attribute
- overflow-float custom_components/heatpump_optimizer/duty_legs.py::priced_pair
- overflow-float custom_components/heatpump_optimizer/fault_log.py::flag_text
- overflow-float custom_components/heatpump_optimizer/flow_lift.py::ChargeOffset.restore
- overflow-float custom_components/heatpump_optimizer/flow_lift.py::CouplingShare.restore
- overflow-float custom_components/heatpump_optimizer/grid_fee.py::GridFeeSchedule.from_config
- overflow-float custom_components/heatpump_optimizer/grid_fee.py::_parse_rule
- overflow-float custom_components/heatpump_optimizer/grid_fee.py::peak_window_shown
- overflow-float custom_components/heatpump_optimizer/inputs.py::InputReader.read
- overflow-float custom_components/heatpump_optimizer/price_model.py::pull_prices
- overflow-float custom_components/heatpump_optimizer/pump_arbiter.py::_observed
- overflow-float custom_components/heatpump_optimizer/quiet_windows.py::silent_cap_kw
- overflow-float custom_components/heatpump_optimizer/replay_doc.py::json_decimal_places
- overflow-float custom_components/heatpump_optimizer/replay_doc.py::text_ok
- overflow-float custom_components/heatpump_optimizer/scenario_offer.py::_finite_field
- overflow-float custom_components/heatpump_optimizer/thermal_model.py::ThermalModel.internal_gains_at
- overflow-float custom_components/heatpump_optimizer/thermal_model.py::ThermalParameters.clamp
- overflow-float custom_components/heatpump_optimizer/wood_fuel.py::wood_fuel_ready
- overflow-ts custom_components/heatpump_optimizer/fault_log.py::_iso
- overflow-ts custom_components/heatpump_optimizer/scenario_offer.py::_backfill_cutoffs
- overflow-ts custom_components/heatpump_optimizer/scenario_offer.py::_build_hourly_maps
- overflow-ts custom_components/heatpump_optimizer/scenario_offer.py::async_backfill_entry
- overflow-ts custom_components/heatpump_optimizer/scenario_savings.py::_collect_covered_hours
- overflow-ts custom_components/heatpump_optimizer/scenario_savings.py::prepare_open_month

Commands, from the root of each tree, with `<I>` the tree holding the instrument:

    python3 <I>/tools/audit/classes/p1_nonfinite_input.py --root .
    python3 <I>/tools/audit/classes/p7_dst_compare.py
    grep ' FLAG ' out | sed 's/ FLAG.*//' | sort     # then comm -13 between two trees
    git diff --stat origin/main...HEAD -- custom_components     # empty

The block below is on the two new class gates, not on the P1 rise.

## Findings

### 1. N-registry-leak: weak-keyed registries are counted, never checked, and one leaks on main now (blocks)

The body says "7 strong and 33 weak registries checked", and bugclasses.json moves the class from open to barriered with 0 seams. The enumerator skips every WeakKeyDictionary on the stated ground that "GC reclaims them". That is false when a value reaches its own key, and that is the mechanism of the class's only recorded instance, R10 D1-s1-01 (early_cutoff._STATES, a WeakKeyDictionary).

- Round-10 baseline: the finder's registry_leak.py reads torn_alive=3, early_cutoff._STATES pins_key=3, and --clean reads 0. The new enumerator does not list early_cutoff._STATES there; its one seam is store.py _NEWER_ON_DISK. (That tree lacks the harness's rig.py; I copied it from the branch.)
- At the branch and at main, the finder's dev/audit/harnesses/r10_registry_leak.py reads torn_alive=5 of 5, where its docstring expects 0 once fixed. The new enumerator reads seams=0.
- The pin (reviewer's probe, ev/registry_pin_chain.py): arbiter_record.STATES -> ArbiterState -> SupplyWiring -> the bound coordinator.arbiter_inputs -> the coordinator. SupplyWiring is built at coordinator.py:7631. Popping that registry at shutdown takes torn_alive from 5 to 0; popping early_cutoff._STATES leaves it at 5.
- Plant: a WeakKeyDictionary whose value is a bound method of its key keeps the key alive after gc.collect(), and the enumerator still reads seams=0 (weak_registries 33 -> 34).

Wanted: list each weak-keyed registry whose stored value can reach its key, with a perturbation of that shape, and record arbiter_record.STATES as a seam; or state the residue, drop "33 weak ... checked", and leave the class open. The production leak predates this branch.
Carry: enumerator to this pull request's next round; the arbiter_record.STATES leak to the N-registry-leak class (#2231, closed), for a production fix group.

### 2. P7: "same-zone datetime" comparisons are chosen by variable name, so real ones are missed and floats are counted (blocks)

The body and bugclasses.json say the comparisons of two same-zone stamps in the repeated autumn hour are enumerated. ev/p7_quiet_windows_probe.py records the operand types in quiet_windows.next_gchv_window (reviewer's probe, a planted schedule):

| line | comparison | operands | listed |
|---|---|---|---|
| 267 | now < finish | two datetimes, same tzinfo object | no |
| 268 | now >= begin | two datetimes, same tzinfo object | no |
| 278 | now < finish | two datetimes, same tzinfo object | no |
| 263 | start < end | two floats (hours) | yes |
| 275 | start < end | two floats (hours) | yes |

- Line 267 orders 2 of its 40 evaluations differently from UTC on 2026-10-25, so it is an instance of the class. A planted function with the same `now < finish` leaves the count at 22, so the gate would pass a new one.
- By reading only: plan_step.py:78 `now < starts[i] + span`, coordinator.py:745 `now < starts[0]` and accuracy.py:599 `start < s.when <= end` compare datetimes that can be local-zoned, and are not listed.
- So 22 holds at least 2 false seams and omits at least 3 real ones. The first value is not yet a count of its class.

Wanted: type operands from what they are assigned (datetime.combine and package helpers returning a datetime, subscripts and attributes of datetime sequences) and drop the numeric ones; or state the unread shapes as residue in bugclasses.json. Re-record the count either way.
Carry: this pull request's next round.

## What holds

- Mutation proof re-run: p1_nonfinite_input.py:170 LINE_REVERT killed.
- Controls re-run for P1, P7, N-unreleased-hold and N-registry-leak: every null reads 0 and all 25 perturbations move the count by one.
- N-unreleased-hold on the round-11 baseline reads 8 seams, among them the stale, Off, unload and expire exits; it reads 1 now. The enumerator sees its class.
- tests/class_ratchet.py: classes=21 controls_run=18 void=1 failed=0. structure.py passed. fold_ledger.py: 0 violations.
- n_swallowed_failure.py is byte-identical to #4874's.
- VERSION, manifest, release notes, custom_components/ and golden files are untouched, so no claim is owed. The head merges cleanly with main.
- env_drift.py --all: no unclaimed drift, no stale fixture, 57 scenarios.

Not run to its end here: tests/entities.py (left to CI).

pending-ci: gate. At the live head gate, prelude and sweep-self are cancelled and the other lanes skipped; no lane is red. CI has not graded this head.

RESULT p1_added_by_branch=0 p1_existing_on_main=42
RESULT registry_leak torn_alive=5 enumerator_seams=0
RESULT p7 missed_same_zone=3 false_numeric=2 listed=22
