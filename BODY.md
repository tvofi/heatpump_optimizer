Fixes the five input-boundary defects in group `R12-SEAM-inputs-guards` (ADR-R12-002): post-conversion finiteness in `inputs.py`, a step-0 set-point regression pin, an absent `read_state` text pin, one shared `_begin_recorded` helper for `InputReader.read` and `InputReader.read_state`, and non-finite / `OverflowError` refusal across `wood_fuel.py`'s what-if wood override parsers.

Round 2 repair: resolves `mutation-vacuous` on `wood_fuel.py:477` by changing the `"kw_overflow"` test input to keep `wood_sek` finite (`1e304`) while overflowing `kw` (`price = 1.0`, `liters = 1e307`, 1-second slot), and moves the `#4503` checks out of frozen `tests/features.py` (restoring it to `106226` lines so `features_freeze.py --check` holds) into `tests/features_dhw.py`, the `dhw` seam script covering `wood_fuel.py`. Production files (`inputs.py`, `wood_fuel.py`) are unchanged from `221809091e1037ea0ab4f58f7a372d3a6dd6fa21`.

Closes #4501
Closes #4503
Closes #4691
Closes #4720
Closes #4723

## Head

`08460c22c90a4e8de3442740fcdc67362256dba3` (base `origin/main` `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, measured `2026-12-21T20:47:14Z`; prior head `221809091e1037ea0ab4f58f7a372d3a6dd6fa21`).

## Mutation proof

Round 2 targeted `wood_fuel.py` mutants against `tests/features_dhw.py` (isolated copy of `custom_components/` and `tests/`, `PYTHONPATH` pointed at the copy) at `08460c22c90a4e8de3442740fcdc67362256dba3`:

- `kw_overflow` intermediate values: `wood_sek: 1e+304 finite: True`, `kw: [0.0, inf, 0.0, 0.0, 0.0, 0.0] all_finite: False`, `sim: ('invalid_wood_slots', None, 0.0)`
- `SURVIVED NULL` (`rc=0`, `ALL 30 FEATURE CHECKS (DHW SEAM) PASSED`)
- `KILLED   4503_sim_kw_half_dropped` (`rc=1`, dropped `or not all(math.isfinite(v) for v in kw)` at `wood_fuel.py:477`)
- `KILLED   4503_sim_sek_half_dropped` (`rc=1`, dropped `not math.isfinite(wood_sek) or ` at `wood_fuel.py:477`)
- `KILLED   4503_sim_guard_off` (`rc=1`)
- `KILLED   4503_slot_overflow_catch` (`rc=1`)
- `KILLED   4503_slot_hours_cmp` (`rc=1`)
- `KILLED   4503_slot_liters_no_finite` (`rc=1`)
- `KILLED   4503_slot_isinstance_off` (`rc=1`)
- `KILLED   4503_wood_slots_to_kw_parsed_none` (`rc=1`)
- `KILLED   4503_wood_slots_error_any_off` (`rc=1`)
- `KILLED   4503_override_price_none_off` (`rc=1`)
- `KILLED   4503_override_eff_none_off` (`rc=1`)
- `KILLED   4503_override_price_finite_float_off` (`rc=1`)
- `KILLED   4503_override_eff_finite_float_off` (`rc=1`)

Drawn diff mutant probe on `221809091e1037ea0ab4f58f7a372d3a6dd6fa21` (`inputs.py` and `tests/features_inputs.py` unchanged in `08460c22c9`):

- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD --mutant 'custom_components/heatpump_optimizer/inputs.py:1369 LINE_REVERT' --cmd 'python3 tests/features_inputs.py'`
  `PROOF custom_components/heatpump_optimizer/inputs.py:1369 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`

D3 and `#4691` ledger/guard mutants (at `221809091e`; `inputs.py` and `tests/features_inputs.py` unchanged in `08460c22c9`):

- `SURVIVED NULL`
- `KILLED 4720_setpoint_step_CMP_BOUND_901cc8a6` (`inputs.py:678` `step > 0.0` -> `step >= 0.0`)
- `KILLED 4723_read_state_GUARD_OFF_9ebc2cb3` (`inputs.py:1307` `if state is None:` -> `if False:`)
- `KILLED 4691_read_RETURN_DEL_1254` (`inputs.py:1254` `return reading` -> `pass`)

Diff mutant sweeps (at `221809091e`; `inputs.py` and `wood_fuel.py` unchanged in `08460c22c9`):

- `inputs.py` (28 drawn mutants, against the `R12-SEAM-inputs-guards` section of `tests/features_inputs.py`): 26 killed, 2 behaviorally equivalent survivors:
  - `SURVIVED custom_components/heatpump_optimizer/inputs.py:1254 LINE_REVERT  return self.health.record(reading)` (equivalent: `_begin_recorded` already called `reader.health.record(reading)`, and `record` is idempotent)
  - `SURVIVED custom_components/heatpump_optimizer/inputs.py:1308 LINE_REVERT  return self.health.record(reading)` (equivalent: same as above)
- `wood_fuel.py` (against `W5-G8 j` block via `tools/audit/seat/features_block.py` with `--emit-prelude`): every behavioral mutant killed, 1 docstring-only survivor:
  - `SURVIVED custom_components/heatpump_optimizer/wood_fuel.py:391 LINE_REVERT  """kW-thermal per step. liters<=0 or hours<=0 skipped (caller may refuse)."""` (docstring wording only)

Failing test first:

- Before editing `inputs.py`, `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` failed:
  `FAIL #4501: energy, power, flow and price conversions refuse a finite input that overflows to inf; the same number in the model unit passes, and unknown or negative units keep their own problem  [en=(inf,None) pw=(inf,None) fl=(inf,None) price=inf]`
- Before editing `wood_fuel.py`, `tools/audit/seat/features_block.py` on `W5-G8 j` raised `OverflowError: date value out of range` at `wood_fuel.py:385` (`utc_elapsed_seconds(end, start)`).

## Null control

All five finder harnesses executed from scratch copies outside the worktree (sha1 cited; `inputs.py` and `wood_fuel.py` unchanged between `221809091e` and `08460c22c9`):

- `#4501` (`$EXPORT/energy_unit_overflow.py`, sha1 `d973abf2f7979a6665617cf66234410f49c302c8`):
  - Baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `unit=MWh: measured_energy=inf`, `unit=kWh: measured_energy=1e+306`, `RESULT nonfinite_published=1 fields`, `RESULT control_nonfinite_published=0 fields`
  - At `221809091e1037ea0ab4f58f7a372d3a6dd6fa21`: `unit=MWh: measured_energy=None`, `unit=kWh: measured_energy=1e+306`, `RESULT nonfinite_published=0 fields`, `RESULT control_nonfinite_published=0 fields`
- `#4503` (`$EXPORT/wood_nonfinite.py`, sha1 `0ce71a5996d90652ae2d9af1957556542e834581`):
  - Baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `arm=null` finite (`wood_sek: 40.0`), `arm=price_nan` nonfinite, `arm=price_inf` nonfinite, `arm=liters_nan` finite with 8 NaN steps, `arm=start_floor` `raised:OverflowError`; `RESULT nonfinite_answers=2 arms`, `RESULT raised=1 arms`, `RESULT wood_nan_steps=8 steps`, `RESULT null_arm_nonfinite=0 arms`
  - At `221809091e1037ea0ab4f58f7a372d3a6dd6fa21`: `arm=null` finite (`simulated_cost: 42.5, cost_delta: 27.61, wood_sek: 40.0`), `arm=price_nan` `error:wood_fuel_not_ready`, `arm=price_inf` `error:wood_fuel_not_ready`, `arm=liters_nan` `error:invalid_wood_slots`, `arm=start_floor` `error:invalid_wood_slots`; `RESULT nonfinite_answers=0 arms`, `RESULT raised=0 arms`, `RESULT wood_nan_steps=0 steps`, `RESULT null_arm_nonfinite=0 arms`
- `#4720` (`$EXPORT/d3s2_probe.py setpoint_zero_step`, sha1 `02b196873e677e06f021ca121470cc2d68840ef4`):
  - Baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `setpoint_step=1.0`, `on_entity_grid_21_3=21.0`, `exception=none`
  - Baseline `--mutant`: `setpoint_step=0.0`, `on_entity_grid_21_3=None`, `exception=ZeroDivisionError`
  - At `221809091e1037ea0ab4f58f7a372d3a6dd6fa21`: `tests/features_inputs.py` passes step 0 / `-0.5` -> `DEFAULT_SETPOINT_STEP`, null control `0.5` -> `21.5`, and kills `4720_setpoint_step_CMP_BOUND_901cc8a6` above.
- `#4723` (`$EXPORT/d3s2_probe.py mode_state_text`, sha1 `02b196873e677e06f021ca121470cc2d68840ef4`):
  - Baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `unconfigured_text_is_none=1 ok=0`
  - Baseline `--mutant`: `unconfigured_text_is_none=0 ok=0`
  - At `221809091e1037ea0ab4f58f7a372d3a6dd6fa21`: `tests/features_inputs.py` pins `text is None` on unconfigured, missing, and unavailable mode entities (plus `read_bool`), null control `"heat"` -> `ok=True`, and kills `4723_read_state_GUARD_OFF_9ebc2cb3` above.
- `#4691` (`$EXPORT/m7_prototype.py` sha1 `78b7a1a62d75123c2525a07e00f0266f7d204fc2`, patch sha1 `eff6d9a0ddbdb84183528dd893c948a189917ab6`):
  - Baseline `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `RESULT m7_p3_inputs_recorded_begin.patch duplication_copies 9->8 literal_clone_copies 107->107 shape_copies 29->29 coord_footprint 2520->2520`
  - Null (`--null`): `RESULT m7_p3_inputs_recorded_begin.patch (null) duplication_copies 9->9 literal_clone_copies 107->107 shape_copies 29->29 coord_footprint 2520->2520`
  - At `221809091e1037ea0ab4f58f7a372d3a6dd6fa21`: measured by `tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`duplication_copies 9 -> 8`) and `tests/structure.py` (`duplication_copies 3 -> 2`).

## Figures

- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (exit 0; `tests/features.py` restored to `106226` lines)
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 30 FEATURE CHECKS (DHW SEAM) PASSED` (exit 0)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`duplication_copies 2 <= 2`, recorded from `3` via `python3 tests/structure.py --record`; `class_excess_loc 16437 <= 16437`, `module_excess_loc 21584 <= 21584`)
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: exit 0 (`18 unpinned site(s) the diff adds -- a warning`; `no closures, fast, governance or instrument red predicted against 8178ae9f363a`)
- `git merge-tree --write-tree origin/main HEAD`: `1853585b0e9240d6afd2eebd1e15e965d83d1bb4` (exit 0)
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.3570 IMPROVES` (`duplication_copies 9 -> 8  +1.3570`; at `221809091e`; `custom_components/` unchanged since)
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 170 FEATURE CHECKS (inputs) PASSED` (at `221809091e`; `inputs.py` and `tests/features_inputs.py` unchanged since)
- `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py` (`W5-G8 j`, `W5-G8 d`): `ALL 6 FEATURES BLOCK PASSED`; `ALL 10 FEATURES BLOCK PASSED` (at `221809091e`; `tests/features.py` restored to base)
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED` (at `20db8b5d9d`; `inputs.py` unchanged since)
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 606 GUARD PIN CHECKS PASSED` (at `20db8b5d9d`; `inputs.py` unchanged since)
- `PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`: `ALL 28 wood-advisor checks PASSED` (at `20db8b5d9d`)
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED` (at `20db8b5d9d`)
- `python3 tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED` (at `20db8b5d9d`)

Seam enumeration (unit conversions via `git grep -n "normalize_temperature_c\|normalize_energy_kwh\|normalize_power_kw\|normalize_flow_kg_s\|normalize_price_per_kwh" custom_components/heatpump_optimizer/`):

- `inputs.py:463` (`state_power_kw`): already guarded with `math.isfinite(kw)`
- `inputs.py:482` (`temperature_c`): all `TEMPERATURE_UNIT_TO_C` factors are `<= 1.0` (`1.0`, `5.0 / 9.0`), cannot overflow finite inputs
- `inputs.py:929` (`price_per_kwh`): closed in this diff (`math.isfinite(converted)`, returns `None`)
- `inputs.py:958-960` (`_value_in_model_units`): closed in this diff (`math.isfinite(converted)`, raises `ValueError` into `read`'s `not_numeric` arm)
- `inputs.py:1364` (`read_power_kw`): closed in this diff (`math.isfinite(converted)`, `not_numeric`)
- `inputs.py:1390` (`read_flow_kg_s`): closed in this diff (`math.isfinite(converted)`, `not_numeric`)
- `external_heat.py:79` (`reading_of`): compares `kw > EXTERNAL_HEAT_POWER_ON_KW` to produce `bool | None`; no non-finite number leaves the function
- `coordinator.py:2951`, `price_model.py:862`, `scenario_offer.py:517,558`: pass literal `1.0`; cannot overflow

Seam enumeration (`wood_fuel.simulate_wood_slots` call tree via `git grep -n "float(\|utc_elapsed_seconds" custom_components/heatpump_optimizer/wood_fuel.py`):

- `_slot_liters_and_hours` (shared by `wood_slots_to_kw` and `_wood_slots_error`): closed via `const.finite_float` and `try ... except OverflowError` around `utc_elapsed_seconds`
- `_wood_override_fuel`: closed via `const.finite_float` for `price` and `eff` (removing `or 0.0` defaults)
- `simulate_wood_slots`: closed via `math.isfinite(wood_sek)` and `all(math.isfinite(v) for v in kw)`

Stale `tests/mutation_ledger/killed_by/` entries removed (8): `InputReader.read.RETURN_DEL.03e781e0~2.json`, `InputReader.read_flow_kg_s.CMP_BOUND.a53547be.json`, `InputReader.read_flow_kg_s.GUARD_OFF.a53547be.json`, `InputReader.read_power_kw.GUARD_OFF.f2329fb3.json`, `price_per_kwh.RETURN_DEL.b78847cf.json`, `_wood_slots_error.GUARD_OFF.1fb25a2b.json`, `_wood_slots_error.GUARD_OFF.8eaf576d.json`, `wood_slots_to_kw.GUARD_OFF.1fb25a2b.json`. Replacement sites are left for `mutation-autofix` (`--pin-killed`).

## Architecture score

`duplication_copies` improved `3 -> 2` in `tests/structure.py` (`9 -> 8` in `archscore`), recorded in `tests/structure_budgets.json` (`recorded_at` updated to `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`). No budget raised.

Design alternatives rejected:

- Adding `_begin_recorded` as a method on `InputReader` would push `InputReader` past the 300-line class threshold (`class_excess_loc`); keeping it at module level keeps `InputReader` at 299 lines.
- Returning `None` from `normalize_power_kw` / `normalize_flow_kg_s` on overflow would conflate numeric overflow with `unknown_unit`; checking `math.isfinite` in each reader keeps problem codes accurate.
- Rejecting non-finite strings only in `SERVICE_SCHEMA_SIMULATE_PLAN` (`services.py`) would leave direct callers of `simulate_wood_slots`, `_wood_slots_error`, `wood_slots_to_kw`, and `_wood_override_fuel` exposed and would raise `vol.Invalid` before `async_simulate`; fixing in `wood_fuel.py` protects all callers.
- Keeping `#4503` checks inside `tests/features.py` violated `tests/features_frozen_budgets.json` (`106313 > 106226` lines); moving them to `tests/features_dhw.py` matches `features_freeze.py`'s `dhw` seam table (`wood_fuel`), reuses the existing `wood_fuel.py` closure entry, and restores `tests/features.py` to `106226` lines.

## Unpinned sites

- `custom_components/heatpump_optimizer/inputs.py:931 GUARD_OFF: if converted is None:` — killed by `tests/features_inputs.py` (R12-SEAM-inputs-guards section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:933 RETURN_DEL: return converted if math.isfinite(converted) else None` — killed by `tests/features_inputs.py` (R12-SEAM-inputs-guards section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:964 GUARD_OFF: if not math.isfinite(converted):` — killed by `tests/features_inputs.py` (R12-SEAM-inputs-guards section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:966 RETURN_DEL: return converted` — killed by `tests/features_inputs.py` (R12-SEAM-inputs-guards section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1263 RETURN_DEL: return self.health.record(reading)` — killed by `tests/features_inputs.py` (R12-SEAM-inputs-guards section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1369 GUARD_OFF: if converted is None or not math.isfinite(converted):` — killed by `tests/features_inputs.py` (R12-SEAM-inputs-guards section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1395 CMP_BOUND: if converted is None or not math.isfinite(converted) or conv` — killed by `tests/features_inputs.py` (R12-SEAM-inputs-guards section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1395 GUARD_OFF: if converted is None or not math.isfinite(converted) or conv` — killed by `tests/features_inputs.py` (R12-SEAM-inputs-guards section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1425 GUARD_OFF: if state is None:` — killed by `tests/features_inputs.py` (R12-SEAM-inputs-guards section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1427 RETURN_DEL: return reading, state` — killed by `tests/features_inputs.py` (R12-SEAM-inputs-guards section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:369 GUARD_OFF: if not isinstance(slot, dict):` — killed by `tests/features_dhw.py` (`#4503` section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:374 CMP_BOUND: if liters is None or liters <= 0.0 or start is None or end i` — killed by `tests/features_dhw.py` (`#4503` section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:374 GUARD_OFF: if liters is None or liters <= 0.0 or start is None or end i` — killed by `tests/features_dhw.py` (`#4503` section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:380 CMP_BOUND: return (liters, start, end, hours) if hours > 0.0 else None` — killed by `tests/features_dhw.py` (`#4503` section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:380 RETURN_DEL: return (liters, start, end, hours) if hours > 0.0 else None` — killed by `tests/features_dhw.py` (`#4503` section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:397 GUARD_OFF: if parsed is None:` — killed by `tests/features_dhw.py` (`#4503` section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:418 GUARD_OFF: if any(_slot_liters_and_hours(slot, stamps) is None for slot` — killed by `tests/features_dhw.py` (`#4503` section); left for `mutation-autofix`
- `custom_components/heatpump_optimizer/wood_fuel.py:477 GUARD_OFF: if not math.isfinite(wood_sek) or not all(math.isfinite(v) f` — killed by `tests/features_dhw.py` (`#4503` section); left for `mutation-autofix`

## Red checks

- `tests / mutation` at 08460c22c90a: red by construction on the 18 site(s) under `## Unpinned sites`; `mutation-autofix` pins killed sites after the push.
- `governance / env-matrix`: unrelated `origin/main` PR `#4797` (`ea0227a431`), merged after base `8178ae9f363a` (flagged by `since-ref` on prior head `221809091e10`).
- `tests / nightly-status`: pre-existing dispatched nightly run `50715060230` (head `924c213`), unrelated to this PR (failed on prior head `221809091e10`).

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
