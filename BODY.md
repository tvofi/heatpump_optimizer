Aligns feature gating, weather curves, heat-loss basis earning, and sensor advisor candidates with the configured plant (`R12-SEAM-plant-shape`, `ADR-R12-004`).

Closes #4588
Closes #4445
Closes #4433
Closes #4431
Closes #4671
Closes #4716
Closes #4585

Summary of changes:
- **#4588 (`D12-k3-2`)**: `InstallCapability.can_duty_cycle` returns `False` whenever `"switch" in self.writes` without a frequency entity or sensor, matching switch+setpoint (monotone in write surfaces); `compressor_modulation=modulating` still opts out.
  The clamp is the plan's alone: `learner_unmetered` read the same predicate, so the first version of this diff also stopped every learner on a switch-only install without a power meter. `learner_unmetered` now lets a power switch alone through, and freezes exactly the installs `main` freezes.
- **#4445 (`D17-k1-E4`)**: `CONF_UPPER_FLOOR_HEAT_LOSS` and `CONF_LOWER_FLOOR_HEAT_LOSS` join `TWO_ZONE_FIELDS`, so saving either with Automatic turns two-zone on (`presets.derive` only emits them when `preset.two_zone` is True). Updated `dev/audit/config/supported_installs.json` `two_zone` axis to match `two_zone_from_config` (`docs/setup.md` generated block stays identical).
- **#4433 (`D17-k1-B1`)**: Added `thermal_model.dhw_windows_save_updates` beside `dhw_enabled_from_config` (evaluating `dhw_enabled_from_config` without the stored flag) and called it from `async_step_modbus_prefill` (`explicit=True`) and `_hot_water_finish` (changed non-default windows); simplified `_omit_unstored_defaults` to drop untouched DHW presence-pair defaults whenever `not dhw_enabled_from_config(current)`.
- **#4431 (`D17-k1-A1`)**: `ThermalModel.flow_target_for_indoor` reuses `ThermalParameters.house_heat_loss_base` on the direct branch, so one-zone direct curves read `house_heat_loss_coefficient` while two-zone curves keep the zone sum.
- **#4671 (`D2-k3-15`)**: Added `InstallCapability.heat_estimated` and `metered_heat_basis` (computed in `_install_estimates`, keeping `probe_install` CC at 12). Both `heat_loss_basis` and `coordinator._async_earn_heat_basis` use `metered_heat_basis`, so an estimated thermal-power entity does not earn `measured_heat` or void metered evidence, while a metered heat entity with an estimated power entity, a heat counter, or flow heat still does.
- **#4716 (`D3-k1-5`)**: Added `tests/features_model.py` checks pinning absent and empty `CONF_HOLIDAY_DHW_WINDOWS` to `None` and everyday `windows_in_force` on a holiday date.
- **#4585 (`D12-k1-1`)**: Extracted `topology._advisor_candidates` (keeping `rank_sensor_advisor` CC at 10) to keep `CONF_LOWER_FLOOR_TEMP_ENTITY` only when `params.two_zone_enabled` and `CONF_DHW_TEMP_ENTITY` only when `dhw_enabled_from_config` holds with `CONF_DHW_TEMP_ENTITY` excluded (empty string cannot self-enable). `CONF_BUFFER_TANK_TEMP_ENTITY` stays admitted because `describe_setup` sets `"buffer_tank": True` on every plant (`topology.py`), `coordinator.py` learns `buffer_cooling_rate` when non-throttling, and `tests/features_surface.py` pins both `is_store=False` and `is_store=True` advisor labels.

Design notes (`ADR-R12-004` alternatives):
- **#4433**: An `options`-key provenance predicate alone was rejected because (1) `quick_setup.stored_answers` reads `current.get(CONF_DHW_ENABLED)` so an unrelated Configure save would silently turn DHW back off; (2) saving `dhw_windows` after `apply_topology(dhw=False)` (which stores `dhw_enabled=False` in `options`) would stay stuck off; (3) callers passing `{**entry.data, **entry.options}` would disagree with the coordinator; and (4) keeping a pump-read window equal to `data`'s default would stay off. Keeping `dhw_windows_save_updates` inside `thermal_model.py` keeps one owner for `dhw_enabled` (matching `_building_wood_flag` precedent).
- **#4585**: Gating `buffer_tank_temp_entity` was rejected because `describe_setup` models `buffer_tank` on every plant and `tests/features_surface.py` pins `buffer_tank_temp_entity` in `rank_sensor_advisor` for both `is_store=False` and `is_store=True`.

## Head

`ba97b02c870c43faed4157113d0d4d571c276afa`: tests and mutation ledger only over `fa69ae2fb1992634530fb69c4fd98d22a882fb55`; no file under `custom_components/` changes. It merges the bot's `0e78eaec0605600dacb9e1c84dfe872f263f47d9` (15 pins) and adds two checks and the 8 pins the bot did not record. The figures below that name an earlier head were not re-taken.

`fa69ae2fb1992634530fb69c4fd98d22a882fb55` re-keys 2 `## Unpinned sites` line(s) the main merge moved from `dd42e81ccac9f774cf0dc654fcc17946874ed425`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/coordinator.py:1256 BOOLOP -> custom_components/heatpump_optimizer/coordinator.py:1250 BOOLOP; custom_components/heatpump_optimizer/coordinator.py:1256 GUARD_OFF -> custom_components/heatpump_optimizer/coordinator.py:1250 GUARD_OFF.

`fa69ae2fb1992634530fb69c4fd98d22a882fb55` merges the batch below (`cfd6c77fc547bbcf96dfb4e1c96b83611880307f`) into this PR's previous head `dd42e81ccac9f774cf0dc654fcc17946874ed425`. The one resolution of its own: `tests/features_frozen_budgets.json` `lines` set to 106190, the line count of the merged `tests/features.py`.

`dd42e81ccac9f774cf0dc654fcc17946874ed425` merges the authored code head `0804f4bc62d6ffd7a389fa71a70ea02b41384f62`.

`0804f4bc62d6ffd7a389fa71a70ea02b41384f62`, base `origin/main` `d61fb33c08b266c1ac2491076769d8ee5d32e895` (2026-12-23). It is `1334ef29ff47db8a890044a9d4c3563cae89c761` plus the learner repair, two merges of main (one conflict by hand: both sides appended a section to `tests/features_model.py`, and both are kept) and the move of the added checks out of the frozen `tests/features.py`, whose recorded line count follows it down.

At this commit: `tests/entities.py`, `tests/features_model.py`, `tests/features_inputs.py`, `tests/physics_metamorphic.py`, `tests/manual_plan.py`, `tests/doc_claims.py`, `tests/structure.py`, `tests/class_ratchet.py`, `tests/guard_pins.py`, `tests/layout.py`. The rest of the scope, whole `tests/features.py` and `tests/stress.py` included, ran at `0e0d2a8fdf` on `a1e6856484`; no file under `custom_components/` and not `tests/features.py` has changed since.

Figures marked (190e) were taken at `190e4f21ed4a4f37ea4b823fe99d879a08f3dfbe` on base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` and not re-taken. The production delta since is `learner_unmetered` and main's own commits.

## Mutation proof

The eight sites left after the bot's 15 pins, driven by `tests/mutation_table.py --pin-killed --base origin/main` (null control survived every driver):

- `thermal_model.py:1231 GUARD_OFF`: killed by `tests/config_flow_steps.py`, new check "a window saved over hot water enabled by its keys writes no switch". Under the mutant the saved options gain `dhw_enabled: True`.
- `thermal_model.py:1503 BOOLOP`: killed by `tests/features_model.py`, new check "the plan writes the frequency only with both a frequency entity and the control mode". Under the mutant all three rows write the frequency.
- `thermal_model.py:1388 RETURN_DEL`, `thermal_model.py:1702 RETURN_DEL`, `thermal_model.py:1692 RETURN_DEL`: killed by `tests/features_model.py`.
- `thermal_model.py:1491 RETURN_DEL`: killed by `tests/guard_pins.py`. `thermal_model.py:1635 RETURN_DEL`: killed by `tests/features_inputs.py`.
- `thermal_model.py:1458 RETURN_DEL`: killed by `tests/features.py`.

CI run 51327287482 shard 2 listed 1388 and 1702 `RETURN_DEL` as alive, in a table that called itself INCONCLUSIVE because `tests/class_ratchet.py` was red at its baseline. Here both die on checks that were already at `fa69ae2fb1`, so they needed a pin and no new test. Why that shard missed them was not established. Shard 5 ended `skip-measure-failed` and recorded nothing for 1458, 1491, 1635 and 1692.

At `0e0d2a8fdf`, each break by hand in its own worktree:

- `learner_unmetered` without its switch-alone arm (`switch_alone = False`): `tests/features_inputs.py` red on "a clamped switch-only install without a power meter keeps its learners", and `tests/features.py` red on "#1736 H2 ..." (`bands []`).
- `learner_unmetered` letting a declared on/off switch through (`and not cap.on_off` dropped): the same `tests/features_inputs.py` check red.
- `compute_cop` ignoring `flow_curve_cop`: `tests/features_model.py` red on "an overloaded pump's plan is colder with the option on" and "the plan costs more with the option on and a +10 K bias".
- `curve_flow_temp` dropping the learned bias: the same two red.
- `dhw_planner` not masking the fire's two hours: `tests/features.py` red on "precondition: the no-fire plan buys hot water in the two hours a fire suppresses" and on "null: with the switch off a fire suppresses discretionary hot water".

The #1736 and #3862 blocks were broken at `c27bdfef3f`; their text is the same here.

Earlier (190e):

`mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD`:

- `PROOF custom_components/heatpump_optimizer/thermal_model.py:1444 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/config_flow.py:4037 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`

Hand/in-memory reverts of the remaining sites (each verified red against its new check, green on head):

- `#4716` `thermal_model.py:_holiday_dhw_windows` (`GUARD_OFF`): `dhw_holiday_windows=[] -> in_force=[]` (was `None -> everyday`).
- `#4445` `thermal_model.py:TWO_ZONE_FIELDS` (drop heat-loss keys): `two_zone_from_config` returns `False` for both `upper_floor_heat_loss` and `lower_floor_heat_loss` (was `True`).
- `#4431` `thermal_model.py:ThermalModel.flow_target_for_indoor` (drop `house_heat_loss_base`): `hi - lo = 0.0 K` (was `> 10 K`).
- `#4671` `thermal_model.py:heat_loss_basis` (use `cap.measured_heat`): `pump_estimate` earns `measured_heat` (was `metered`).
- `#4671` `coordinator.py:_async_earn_heat_basis` (use `cap.measured_heat`): `earns_basis` returns `True` for `pump_estimate` (was `False`).
- `#4585` `topology.py:_advisor_candidates` (unfiltered raw list): `lower_floor_temp_entity` and `dhw_temp_entity` return on one-zone no-DHW plant.

## Null control

- `learner_unmetered` over 768 configurations (switch, set-point, power meter, frequency sensor, frequency entity, frequency mode, modulation, legacy clamp key; every combination): 0 answers differ from `main`; at `1334ef29ff` 4 did. `levels_clamped` differs from `main` on 8, the switch-without-set-point ones, as #4588 asks.
- The option off, or on with a curve below the reference: the plan is identical at bias 0 and +10 K.
- Solver work over 37 `tests/stress.py` cases (every season x zones x hot water, every building in winter and shoulder, one tariff+PV): evaluations, calls, simulate steps, parameters and predicted cost all identical to `c2f41ca8ac`.

### D12 matrix: what each plant gains or loses against main

| plant | levels clamped to {0} or p_min and up | learners | two-zone | one-zone curve at -10 degC, house loss 0.3 kW/K |
|---|---|---|---|---|
| power switch alone | gains (no -> yes) | unchanged, run | off | 24.99 -> 28.97 degC |
| power switch + power meter | gains (no -> yes) | unchanged, run | off | 24.99 -> 28.97 |
| switch + set-point, no meter | unchanged, yes | unchanged, frozen | off | 24.99 -> 28.97 |
| set-point alone | unchanged, no | unchanged, run | off | 24.99 -> 28.97 |
| switch, declared modulating | unchanged, no | unchanged, run | off | 24.99 -> 28.97 |
| a floor's heat loss saved, two-zone Automatic | unchanged, no | unchanged, run | gains (off -> on) | two-zone, 28.17 both |
| a floor's heat loss saved, two-zone Off | unchanged, no | unchanged, run | off | 28.17 -> 28.97 |
| none of these keys | unchanged, no | unchanged, run | off | 24.99 -> 28.97 |

An upgraded install meets the first, second and sixth rows without a save: the switch and the floor's heat loss are already stored.

Earlier (190e):

- `tests/features_inputs.py`, `tests/config_flow_steps.py`, `tests/features_surface.py`, `tests/features_dhw.py`, `tests/features_model.py`, `tests/assistant.py`, `tests/guard_pins.py`, `tests/class_ratchet.py`: all passed.
- Golden diff against cached `origin/main` baseline (`57` fixtures): `50` fixtures byte-identical (`config_flow` and 49 scenarios including `winter_single_no_dhw`, `winter_two_zone_dhw`, `winter_two_zone_no_dhw`, `shoulder_two_zone`, `wood_two_tank`, `wood_two_tank_smart_write`, `valve_upper_direct_slab`). Only the `6` `coord_*` fixtures (`sensor_advisor.candidates` phantom rows dropped, 2 leaves each) and `direct_flow_carnot` (turns two-zone on under `#4445` to match its docstring "two 0.2 kW/K zones") moved; all `7` are claimed in `tests/golden/claimed_drift.txt` (`# may-drift: direct_flow_carnot` suspended for this release).
- `direct_flow_carnot` curve tuple in `tests/features.py` (`_tz_unchanged`) stays bit-for-bit `(30.142857142857146, 35.85714285714286, 41.57142857142857)`.
- `D12-k1` card null control: `two_zone_nosensor:zone2=±2.83 °C` preserved; `card_throws=0`.
- `D17-k1 A` null control: `valve_branch_delta=34.14 K` unchanged at both ends.
- `D12-k3` null control: `null_all_features_cold=0`, `null_all_features_mild=0` at both ends.

## Figures

- At the two test additions: `tests/features_model.py` 342 pass, `tests/config_flow_steps.py` 1049 pass; `tests/entities.py`, `tests/doc_claims.py` and `tests/structure.py` pass.
- `tests/class_ratchet.py`: 1 failed at the merge base `cfd6c77fc547bbcf96dfb4e1c96b83611880307f` and at this branch, 0 failed at `origin/main` `ed93672c04138000de371b57df5c5c09f228bab3`.

- `tests/features.py` whole, not the sample: `1334ef29ff` 3 of 6493 fail, `c2f41ca8ac` all 6488 pass; the three are the only differences. At this head: all 6487 pass.
- `tests/features_model.py` 341 pass; `tests/features_inputs.py` 0 fail; `dev/audit/harnesses/features_freeze.py --check`: HOLDS; `tests/features.py` 106191 lines, the frozen count recorded down from 106226 to match.
- Fire against no fire, hot water in the first two hours, 2026-11-22 at half past each of 24 hours, on the #3862 fixture's switch-only plant: 6 hours have some and the fire removes some in all 6. Declared modulating: 10 hours, all 10.
- `k3_A_switch_submin.py` (`refs/heads/r12pre/find/D12-k3`, sha1 e2498a3257606af630eb77aa7388be1c9dbf8e6b): `main` reads `switch_only_cold=2`, `switch_only_mild=4`, `climate_switch_only_mild=4` (0.835 kWh); this head reads 0 (0.000 kWh) in every arm; both null controls 0 at both ends.
- Two-zone 0.2 + 0.2 kW/K on a 3 kW pump at -10 degC: cost 72.0 in all three arms; mean room 15.67 (option off), 15.44 (on), 15.18 degC (on, +5 K). 0.08 + 0.07 kW/K: cost 52.99 at bias 0, 55.63 at +10 K.
- `python3 tests/structure.py`: passed, no figure raised.
- Scoped gate: the selection (`tests/closure.py select`, MODE: SCOPED, 38 scripts run, 6 scoped out) was run as single scripts in parallel, part of it by `tests/run.sh` with `GATE_SCOPE=auto GOLDEN_MODE=drift`; every one passed, `tests/env_drift.py --all`, `tests/golden.py`, `tests/entities.py` and `tests/stress.py` included.
- `tests/stress.py`: one run each, back to back, nothing else running during the timed sweep: `main` `a1e6856484` 63.34x, `0e0d2a8fdf` 62.91x, budget 68.54x; all 133 checks pass there.

Earlier (190e):

- `D12-k1` (`advisor.py`): `phantom_rows=10` -> `phantom_rows=0`
- `D12-k1` (`states.py` + `card_cells.mjs`): `bp_fail=0`, `card_fail=0` (baseline 9), `advisor_phantom_rows=0` (baseline 18), `advisor_phantom_rows_with_reading=0`, `card_throws=0`
- `D12-k3` (`k3_A_switch_submin.py`): `switch_only_cold` `2` (`0.155 kWh`) -> `0` (`0.000 kWh`); `switch_only_mild` `4` (`0.835 kWh`) -> `0` (`0.000 kWh`); `climate_switch_only_cold` `2` (`0.155 kWh`) -> `0` (`0.000 kWh`); `climate_switch_only_mild` `4` (`0.835 kWh`) -> `0` (`0.000 kWh`)
- `D17-k1 E` (`zone_auto.py`): `not_turned_on=2` (of 5) -> `not_turned_on=0` (of 5)
- `D17-k1 B` (`b1_prefill_dhw_windows.py`): `dhw_planned=0` -> `1`; `hot_water_page_dhw_planned=0` -> `1`; `windows_saved=1` both
- `D17-k1 A` (`flow_curve_one_zone.py`): `curve_delta=0.00 K` (`curve_hl060=25.63 C`, `plan_keys_hl060=0`) -> `curve_delta=13.88 K` (`curve_hl060=39.51 C`, `plan_keys_hl060=7`)
- `D2-k3` (`power_estimate.py`): `pump_estimate` and `pump_estimate_auto_named`: `earned_basis=measured_heat`, `metered_evidence_voided=True`, `scale_samples_after_earn=0` -> `earned_basis=metered`, `metered_evidence_voided=False`, `scale_samples_after_earn=500`; `metered` and `power_estimate` unchanged (`measured_heat`, `True`, `0`)
- `D3-k1` (`thermal_model_168_GUARD_OFF.py`): `orig` `holiday_windows_field=None`, `in_force_holiday=[(6.0, 8.5), (17.0, 22.0)]`, `dhw_kwh=5.3254`, `dhw_min_0600_0830=45.860 degC`; `mutant` `[]`, `[]`, `2.1000`, `30.512 degC`; `null` identical to `orig`
- `python3 tests/structure.py`: `class_excess_loc 16437 -> 16436 (-1)`, `module_excess_loc 21584 -> 21582 (-2)`, `functions_cc_over_15 25 <= 25` (`probe_install` CC `16 -> 12`, `rank_sensor_advisor` CC `17 -> 10`); recorded with `python3 tests/structure.py --record`
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0000 NULL`
- Scoped tests passed: `tests/features_inputs.py` (167/167), `tests/config_flow_steps.py` (1048/1048), `tests/features_surface.py` (842/842), `tests/features_dhw.py` (29/29), `tests/features_model.py` (323/323), `tests/assistant.py` (174/174), `tests/guard_pins.py` (606/606), `tests/class_ratchet.py` (14 classes, 0 failed), `tests/env_drift.py --claims-only` (ok), `tools/audit/enumerate.py d12-installs --markdown` (`docs/setup.md` identical)
- `GATE_SCOPE=auto` selected 38 scripts (6 skipped) via `tests/closure.py select`.

## Unpinned sites

None added: each of the 23 sites this diff added is pinned under `tests/mutation_ledger/killed_by/`.

## Red checks

- `governance / wave-script` and `governance / instrument-self-tests` at `38e5dbdb05`: a commit of #4839 that is in this range because this branch merged main. Neither red is this PR's: #4839 repaired `wave-script` in `f49e057f84` and is merged. Cheaper detector: none owed here.
- `tests / fast (3.14, 3/4)` at `1334ef29ff`, `tests/features.py`, three checks, each with its own cause:
  - "#1736 H2: an economy solve hands the quiet-period learner the configured comfort band": **a production defect.** `can_duty_cycle` became False for a power switch alone (#4588); `learner_unmetered` reads it, and its reason stops every learner but the defrost ratio. The check's plant is a switch, no meter, no modulation answer, which is the plainest real install, new or upgraded. Repaired in `learner_unmetered`; the check is unchanged.
  - "null: with the switch off a fire suppresses discretionary hot water (#3862)": **the check's hour, not the feature.** The same switch-only plant now plans hot water in whole charges, and at its 19:30 none falls in the two hours a fire suppresses, so there was nothing to remove. The feature works on that plant at every hour that has such a charge (Figures). The check moves to 05:30, keeps its plant, and asserts first that the charge is there.
  - "at -10 degC the plan costs more with the option on and a +5 K bias than at bias 0": **the check's plant.** It names two 0.2 kW/K floors. Before #4445 the plan heated the default 0.15 kW/K house while its curve used 0.4, the mismatch #4431 reports. Now the plan heats the 0.4 kW/K house: 12 kW of loss on a pump that gives 6, so it runs flat out and the bill cannot move. A real install can look like this, and for it the plan is right; the lift shows as a colder room, which the check now reads. The bill is read on a house the pump can carry.
- `tests / fast (3.14, 2/4)` at `1334ef29ff`, `tests/entities.py`, 6 checks: five are `tests/features.py` over its frozen line count, answered by moving the added checks to `tests/features_model.py`; one is the suspended `direct_flow_carnot` entry in `tests/golden/claimed_drift.txt`, which was not in the form `stamp.py` restores and now is.
- `tests/stress.py` in the full gate at `1334ef29ff`, 71.22x against 68.54x: {the host, not this diff. On one quiet machine main reads 63.34x and this diff 62.91x, and the solver does the same work in 37 of 37 cases (Null control). No budget moved and no solver code changed for it.}
- `tests / mutation` at `fa69ae2fb1`: red on 23 added sites without a pin; all 23 are pinned at this head.
- `tests / fast (3.14, 4/4)` at `fa69ae2fb1`, `tests/class_ratchet.py`: `N-swallowed-failure: seams_not_carried_not_narrow_parse=56 above its recorded 54`. Inherited: the merge base reads the same red and `origin/main` is green, so a run on a merge with current main clears it. Cheaper detector: none owed here.
- `governance / instrument-self-tests` at `fa69ae2fb1`: cancelled, not failed.
- `tests / graders-head-copy` at `fa69ae2fb1`: cancelled, not failed.
- `tests / mutation-pins (5)` at `fa69ae2fb1`: recorded nothing; its four sites are pinned here.
- `gate`: red because the jobs above are.
- Cheaper detector: the first version was handed off with `tests/features.py` and `tests/entities.py` timed out and left to CI. `tests/features_inputs.py` (about a minute) now holds the learner table, so this defect is red in the seam script a change to the predicate runs first. For the two others none is cheaper than running `tests/features.py`: each needs a solve of the plant it is about. The freeze and the claim note are read in seconds by `features_freeze.py --check` and `tests/entities.py`; running the first before a handoff costs nothing.

## Forward-carry

- `docs/configuration.md` ("Compressor runs below min power") and `strings.json` `compressor_modulation` still say Automatic counts a switch plus a set-point as on/off and anything else as modulating; after #4588 a switch alone counts too. The text belongs to R12-TEXT-docs-mechanics (ADR-R12-018). Carry: dismissed: `R12-TEXT-docs-mechanics` is planned on `plan/r12` and is not yet a group of `wave-r11-groups.json`; the orchestrator adds the sentence above to its brief
- The unmetered-power freeze stops learners that never read the commanded power (quiet comfort periods, buffer cooling, internal gains) on a switch plus set-point install without a meter. Same on `main`, not touched here; ADR-R12-005 owns which reason refuses which sample. Carry: dismissed: `R12-SEAM-learners-admission` is planned on `plan/r12` and is not yet a group of `wave-r11-groups.json`; the orchestrator adds the sentence above to its brief

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



