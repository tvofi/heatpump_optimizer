Away recovery buys in the cheap hours before the return, a pinned step that could not run and a shortened expiry are said, and a failed candidate never replaces a plan that solved (R12-SEAM-modes-F, ADR-R12-049). None of these behaviours carries an issue, so this closes none.

- **D6-s11-14/away-recovery-peak**: reproduced, fixed. Recovery gave the whole plan the configured band at once, so heat was bought at any price from that moment. A return inside the plan now ends the setback one margin (1 h) before it, step by step (`away.solve_bands`, `OptimizationConfig.in_force_at`), and the solve picks the hours. A return the plan cannot see keeps the estimated ramp. The rails' floor, the why-now drivers and the card's what-if read the same setback. Hot water has one band per plan and still gets its minimum back when recovery starts.
- **D6-s4-01/pins-dropped**: reproduced, fixed. `ManualOverride.record_solve` names each step pinned on that got no power in `not_run_space` and `not_run_dhw`; the card says it. `_apply_pins_to_bounds` is unchanged: the drop is right, its silence was not. Reusing `released_*` lost: its event and texts say safety released the slot, which is untrue here. No event is fired for a step that did not run.
- **D6-s9-01/expiry-clamped**: reproduced, fixed. The clamp stays. The reply carries `requested_expires_at` and one warning names both times. Refusing the call lost: it would break automations that work today.
- **D5-s4-04 lead 2** (`_co_optimize`): reproduced, fixed. The coordinator raises on a failed status, so an adopted failed candidate threw away a plan that had solved.
- **D5-s4-04 lead 3** (`objective_value`): reproduced, a failed solve still has a finite score. The fix is where it is ranked: `_better_objective` never lets a failed plan displace a solved one, on either side.
- **D5-s4-04 lead 1** (`_power_to_displace_schedule`): the number reproduces (step 0 displace -1.7 to -2.0 with solar factor 1.0 to 0.6), not changed. `docs/heat-curve.md` states this bias over the first eight hours as the design, and no effect on the room was measured. The code comment that says otherwise stays with its text group.

What a user sees change: with a return time set, the house stays set back longer and can be cooler at the return than before. It is planned to be at the minimum temperature an hour before the return, where the old plan was often warmer. At a flat price too: 19.30 °C against 19.97 °C at the return in the finder's 18.6 °C house.

**Repair after the block of 5f4e25bbdb (class-open).** Every value the setback reaches is now read for the time it is used at.

- **B1**: `_power_to_setpoints` maps each step's power from the floor in force at that step, `_zone_setpoints` returns that same series for both zones, and `_idle_action` takes the target in force at the asking time. An indoor set-point is written at 16.0 °C again while the plan holds heat off.
- **B2**: `_fold_away` publishes `away.setback_floor_c`'s value as `min_temperature`, the floor the solve holds now. During recovery with the return ahead that is the setback's, named beside the configured one. An away state with no target publishes the 16 °C the solve falls back to; the old check pinned the configured floor there and is changed.
- **B3**: the wrapped call is restored and `max_class_loc` stays at its record. The two excess rows fall by code that left.
- **Found by the class rule, not in the verdict**: the degree price tiles. `price_tiles.specs` moves the configured schedule only, so before the return the tile's schedule was the plan's own. With the return 23 h away a degree priced at 0.00 a month, and with 12 h at about five times its value. `price_tiles.tile_base` moves the set-back schedule by the same degree. Its check runs in `tests/features_plan.py`, the plan seam's script.
- **Note not-run-shared-step**: `record_solve` reads `channel_heating_steps` with the other channel, so a small space step beside hot water is not called not run.
- **Found by a surviving mutant**: the "two-zone" house of the previous head's check was not two-zone (`two_zone_enabled` is no config key), so its row measured the space-only house again. It is now one, and a check pins what each house is.

Text written to the new behaviour here: the README's manual-plan note, `docs/configuration.md` (`apply_manual_plan`), `docs/how-it-works.md` (away recovery), and the service field's description in every catalogue. This touches what D6-s4-01, D6-s9-01 and D6-s11-14 describe; what is left of them stays with their text groups.

Stacked on handoff/r12-batch-a at 324ee832aae81a54ce0133ea46cbb16ec9301b94, merged in; the pull requests that batch carries land first.

## Head

f446439774c80be2bcf35738cde573cd834a6ec7, merge base with main b3809bfe1ab79c8c7047722d811c40d2c723494a.

This head is one merge: 2fdc8da7615b672bcb28dc70aeb16628173cf7af with handoff/r12-batch-a at 324ee832aae81a54ce0133ea46cbb16ec9301b94. `tests/features_actuation.py` and `tests/features_plan.py` conflicted, two sections appended at one place each; both sides are kept, and every line either side added is in the result. `tests/structure_budgets.json` takes both deltas. The rest of this group's patch is the same against the batch as it was against main at 744e9a7735.

`tests/closure.py select` answers FULL here, because the batch changes `tests/closure.py`. The suites this merge reaches were run one by one and pass; `tests/stress.py` and `tests/harness_headers.py` were not run at this head and are left to CI. The figures below were retaken on this head unless a line says otherwise.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff b3809bfe1a...HEAD --mutant 'custom_components/heatpump_optimizer/optimizer.py:6650 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`:

`PROOF custom_components/heatpump_optimizer/optimizer.py:6650 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

The 44 mutants `mutant_run.py --list` draws on the lines this repair adds were applied one at a time, at the first repaired head and not again after either merge, against the away and tile checks, or `tests/manual_plan.py` for its module: 40 killed (7 of them only because the line sits inside a longer statement), null control green. Of the four left, two were rounding digits: one rounding is removed and the set-points are now compared to the published decimal. The other two are the tile's `limited=False`, which `tests/features.py` pins (#1753), and the call in `_build_data_dict`, whose revert passes a mapping where the function reads a configuration and stops there.

`python3 tests/mutation_table.py --pin-killed` pins every new site, the tile's by `tests/features_plan.py`; the 8 pins of replaced lines are dropped.

The new checks on the blocked head's production code: the written set-point, the per-step mapping, the idle action and the small-space-step checks go red.

## Null control

- The first head's tests on the base's production code: the card check goes red; `tests/manual_plan.py` and the away span stop on the missing field.
- Home, away with no return, and a return past the plan write the set-points they wrote at the base. At home the degree tile's figure is the same at both ends.
- Home, away with no return, and a return past the plan give the bands they gave before; at home the solve gets the configured fields and no other.
- No limit in the way: no space step is listed as not run. The hot-water steps after the tank is full are.
- An expiry inside the window, at its edge, or left out: no requested time and no warning.
- Goldens: `tests/env_drift.py --all` against the merge base with main passes at this head, and this group touches no claim file.

## Figures

Base, then head. The base is the merged batch where the figure was retaken.

- D6-s11-14, the finder's harness (`v_recovery.py` at adcd13e8ca, sha1 9b1274873e5e, run from the tree root; the first 2 h cost 10x, return in 6 h), kWh bought in those 2 h: room 18.6 °C 7.87, 0.84. Room 18.0 °C 10.00, 5.07. Room 17.0 °C 10.00, 10.00: that house needs every hour. Room at the return: 19.83, 19.06; 19.58, 19.07; 18.75, 18.75 °C.
- D12 matrix, one band against per step, kWh at 10x and room at the return, `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: space only 7.87 and 19.83, 0.84 and 19.06. With hot water 7.86 and 19.84, 0.86 and 19.06. Buffer store 4.06 and 19.13, 1.34 and 18.93, which is 0.07 °C under the 19 °C floor; the check allows 0.1. Two-zone 4.85 and 20.79, 0.00 and 21.08.
- Written set-point, a real solve then `pump_arbiter._space_target`, 18 °C house, flat price, same script; blocked head, then this one, return in 12 h and in 23 h 19.0, 16.0 on all four houses (the head's power now is 0 in each but the two-zone house at 12 h, 0.002 kW); the blocked head's column was not retaken; no return and a return past the plan 16.0, 16.0. The reviewer's harness is not on its ref (`ev/` holds only `HEAD.txt`), so this check follows the method the verdict states.
- Published floor, same script: return in 6 h and recovering, 19.0 with no second floor named, then 16.0 beside 19.0. Once the margin is reached, 19.0 at both.
- Degree tile (not retaken after the merge; `tests/features_plan.py` holds its check), a month's held figure for a degree less and a degree more, space-only house at a flat price of 1, `price_tiles.monthly_deltas` over a real solve; blocked head, then this one. Return in 23 h: 0.00 and 0.00, then -34.74 and 34.74. Return in 12 h: -175.84 and 174.43, then -36.20 and 36.20. No return: -37.90 and 37.90 at both. Home: -31.37 and 36.37 at both.
- D6-s4-01 (its figures and D6-s9-01's are not retaken by hand; `tests/manual_plan.py` pins them), steps named for a slot pinned on over steps 4 to 7: space blocked none, 4 to 7. Quiet window over 4 and 5 none, 4 and 5. Zero cap at 6 none, 6. No limit none, none. `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`. The finder's `h_plan.py` reads the result's `released` fields, which the fix leaves alone, so it is flat.
- D6-s9-01, 48 h asked: 20 h kept at both ends; the reply and one warning name both times at the head only. Same script.
- D5-s4-04 leads (not retaken after the merge), `h_opt.py` at a510ecf21a: `_co_optimize` returns 'failed (boom)', then 'optimal'. Lead 3's harness reads the failed result's own score, which stays finite: flat by design. Lead 1: -1.7 to -2.0 at both ends.
- Structure, recorded lower: `class_excess_loc` 16140, 16118; `module_excess_loc` 21259, 21236; `max_class_loc` at the base's record: `python3 tests/structure.py`.
- Architecture score dS +0.0000: `python3 tools/audit/archscore/score.py --diff 324ee832aa`.

Seams, `grep -nE '_better_objective\(|_hot_water_better\(' custom_components/heatpump_optimizer/optimizer.py`: `_lowest_arm` (two calls), the valve-hold candidate and the cap repair go through `_better_objective`, closed there; `_co_optimize` is closed at its own call. 

Class rule, every reader of the band, the recovery flag and the setback's owners, 123 lines at this head:

`grep -nE '(\.|")(min_temp|target_temp|comfort_temp_(day|night)(_weekend)?|holiday_comfort_(day|night)|unwidened_min_temp|away_band|away_until)\b|recovery_active\b|\b(get_temp_bounds|get_comfort_temp|_comfort_at|in_force_at|setback_floor_c|floor_drop_c|_setback_target|solve_bands|_whatif_banded)\(' custom_components/heatpump_optimizer/*.py | grep -v outage_recovery`

- Closed in this repair: `_power_to_setpoints` (and `_zone_setpoints` through it), `_idle_action`, `_fold_away`, `price_tiles.specs` through `tile_base`.
- Already per step: `_build_comfort_bounds`, `slot_drivers.away_floor_drops`; `in_force_at`, `_comfort_pair`, `get_comfort_temp`, `get_temp_bounds`, `holiday_setback` are the readers' own accessors.
- The owner of the setback: `away.py`'s `_setback_target`, `setback_floor_c`, `floor_drop_c`, `_setback_fields`, `_widened`, `solve_bands`, `delivered_floor_c` (now, for the rails) and `_apply_return` (sets the flag). `_solve_hubs` and `_solve_record` hand its answers to the solve.
- `target_temp` as padding past a full-length schedule, never reached: `_settlement_schedule`, `optimize`'s held start, `reference_day`, `_compute_baseline_power`, `_start_gap_cost`.
- `target_temp` as the value of heat at the horizon's end or over it, where the configured band is the one in force: `_buffer_survival`, `_settlement_caps`, `_buffer_charge_ceiling`; `_optimize_space_only` seeds starts with it.
- `_analyze_forecast_trajectory`: one typical heat loss for the whole horizon. The configured target lowers the solar share, so the curve displacement drops less for coming sun: at 0 °C outdoors by at most 0.48 °C against a 16 °C target. Left: it is the base's own reading once recovery starts, and a step with no power stays clipped at the bottom.
- The hub's configured band, which no solve writes, the same at the base: `_fixed_mode_action`, `_mixing_valve_view`, `_track_curve_comfort`, `_record_quiet_comfort_period`, `_battery_view`, `_plan_settings_view`, `early_cutoff.threshold`, `scenario_savings._thermostat_weight`, `wood_fuel_from_parts`, `away.comfort_lookup`. A re-cut of a plan (`_cut_action` with no solver) also idles at the hub's target, as at the base.
- Not reached while away: `rooms.resolve` and `rooms.floor_limits`, through `_comfort_at`; `rooms.gate` gives no lift.
- What-if: a user's override moves the configured schedule, so it applies from the return on and the setback holds before it; `_whatif_solve` caps the mold floor at the configured target, as the live solve does.
- Readers of the flag alone: `_whatif_banded` (reads the return too; `async_simulate` asks it), `_freeze_facts` (freezes learning), `AwayState.as_dict` and the binary sensor (publish it).
- The rest are declarations: the parsers, schemas and key tables in `const.py`, `inputs.py`, `services.py`, `whatif.py`, `payload.py`, `sensor.py`, `away.py` (`_OPT_FIELDS`, `AwayState`) and `OptimizationConfig.from_mapping`, and two comments, one of them in `_mold_floor_series`.

`tests/dst_checks.py`, outside this diff's scope, has 8 of 161 checks red on the measuring machine, the same 8 at the merge base; measured before both merges, at 2e69d126a093e6a004805dbf5f09d705cbe9f7d9.

## Red checks

`mutation`: `ci_predict.py` names 69 unpinned sites against main, all on lines the merged batch adds and none on a line this group adds over 324ee832aa. The cheaper detector is that prediction, which `prepr.sh` already runs; it costs nothing more.
- `tests / mutation` at f446439774c8: red by construction on the 69 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

`git diff -U0 324ee832aa...HEAD` holds none of these lines. `mutation-autofix` pins each on the pull request that brought it, or at the batch's landing.

- `custom_components/heatpump_optimizer/coordinator.py:533 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:993 CMP_BOUND`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:993 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:998 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:1240 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:5104 BOOLOP`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:5104 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:5119 CLAMP_DROP`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:5119 CMP_BOUND`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:5119 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:5122 CLAMP_DROP`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:6707 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:8929 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:8935 BOOLOP`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:8935 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:9042 CMP_BOUND`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:9172 CMP_BOUND`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:9287 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:9289 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/coordinator.py:10474 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/curve_learning.py:90 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/curve_learning.py:91 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP`: the batch's
- `custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP`: the batch's
- `custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND*2`: the batch's
- `custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND*2`: the batch's
- `custom_components/heatpump_optimizer/curve_learning.py:103 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/curve_learning.py:211 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/fabric_learning.py:424 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/fabric_learning.py:433 BOOLOP`: the batch's
- `custom_components/heatpump_optimizer/fabric_learning.py:433 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/fabric_learning.py:438 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/fabric_learning.py:453 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/fabric_learning.py:455 BOOLOP`: the batch's
- `custom_components/heatpump_optimizer/fabric_learning.py:455 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/fabric_learning.py:460 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2`: the batch's
- `custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP`: the batch's
- `custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP`: the batch's
- `custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/room_record.py:139 BOOLOP`: the batch's
- `custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/store.py:216 CMP_BOUND`: the batch's
- `custom_components/heatpump_optimizer/store.py:222 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/store.py:231 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/store.py:961 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/store.py:963 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/store.py:966 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/store.py:969 RETURN_DEL`: the batch's
- `custom_components/heatpump_optimizer/store.py:1241 BOOLOP`: the batch's
- `custom_components/heatpump_optimizer/store.py:1313 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/store.py:1316 GUARD_OFF`: the batch's
- `custom_components/heatpump_optimizer/store.py:1367 GUARD_OFF`: the batch's

## Forward-carry

none

## Friction

none

## Approval

Pending. `dev/governance/dimensions/D15.md` is in the diff against main only because the merged batch changes it; this group changes no policy file. The owner's approval belongs to the batch's own pull request and none is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
