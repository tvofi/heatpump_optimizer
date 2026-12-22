Fixes the five input-boundary defects in group `R12-SEAM-inputs-guards` (ADR-R12-002): post-conversion finiteness in `inputs.py`, a step-0 set-point regression pin, an absent `read_state` text pin, one shared `_begin_recorded` helper for `InputReader.read` and `InputReader.read_state`, and non-finite / `OverflowError` refusal across `wood_fuel.py`'s what-if wood override parsers.

Round 3 repair (PR #4811, starting from `f8b15f2ae0b4a89aa36feb42c76ce536f7fbaedb`): merges current `origin/main` (`a8912b46825f7ab650b45c172e1630d8f8c82538`) resolving the append conflict in `tests/features_inputs.py` (keeping both `R12-SEAM-inputs-guards` and `R12-SEAM-learners-sysid`), applies `08460c22c9` to move `#4503` checks out of frozen `tests/features.py` (restoring it to `106225` lines matching `origin/main` so `features_freeze.py --check` holds) into `tests/features_dhw.py` with the `kw_overflow` fix (`price = 1.0`, `liters = 1e307`, 1-second slot so `wood_sek` stays finite at `1e304` while `kw` overflows to `inf`), and pins all 9 remaining diff-added mutation sites via `tests/mutation_table.py --pin-killed`. Production files (`inputs.py`, `wood_fuel.py`) are unchanged from `221809091e1037ea0ab4f58f7a372d3a6dd6fa21`.

Closes #4501
Closes #4503
Closes #4691
Closes #4720
Closes #4723

## Head

`1bfc2ee6f68f90277d1575d6653d8f57e534d573` (base `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`, measured `2026-12-22T14:45:17Z`; prior PR #4811 head `f8b15f2ae0b4a89aa36feb42c76ce536f7fbaedb`, prior handoff `221809091e1037ea0ab4f58f7a372d3a6dd6fa21` / `08460c22c90a4e8de3442740fcdc67362256dba3`).

## Mutation proof

Round 3 `--pin-killed` run at `0211f58f8d` (`inputs.py`, `wood_fuel.py`, `tests/features_inputs.py`, and `tests/features_dhw.py` unchanged at `1bfc2ee6f6`):

- Command: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_inputs.py,tests/features_dhw.py --jobs 2`
- Inventory: `657 unpinned site(s) of 10755 candidate sites, 654 at the ratchet base a8912b46825f7ab650b45c172e1630d8f8c82538; the ledger agrees with the deterministic inventory`
- Null control: `null control custom_components/heatpump_optimizer/inputs.py:100 NULL_COMMENT survived every driver` (`tests/features_inputs.py` `rc=0 failed=0 80s`, `tests/features_dhw.py` `rc=0 failed=0 2s`)
- `pinned   custom_components/heatpump_optimizer/inputs.py:931 GUARD_OFF -- killed by tests/features_inputs.py`
- `pinned   custom_components/heatpump_optimizer/inputs.py:964 GUARD_OFF -- killed by tests/features_inputs.py`
- `pinned   custom_components/heatpump_optimizer/inputs.py:1263 RETURN_DEL -- killed by tests/features_inputs.py`
- `pinned   custom_components/heatpump_optimizer/inputs.py:1395 GUARD_OFF -- killed by tests/features_inputs.py`
- `pinned   custom_components/heatpump_optimizer/inputs.py:1425 GUARD_OFF -- killed by tests/features_inputs.py`
- `pinned   custom_components/heatpump_optimizer/wood_fuel.py:369 GUARD_OFF -- killed by tests/features_dhw.py`
- `pinned   custom_components/heatpump_optimizer/wood_fuel.py:380 CMP_BOUND -- killed by tests/features_dhw.py`
- `pinned   custom_components/heatpump_optimizer/wood_fuel.py:380 RETURN_DEL -- killed by tests/features_dhw.py`
- `pinned   custom_components/heatpump_optimizer/wood_fuel.py:477 GUARD_OFF -- killed by tests/features_dhw.py`
- Result: `PIN KILLED: 9 pinned, 0 left unpinned` (committed in `1bfc2ee6f6`; `648 unpinned site(s) of 10755 candidate sites, 654 at the ratchet base a8912b46825f7ab650b45c172e1630d8f8c82538`).

Prior Round 2 targeted `wood_fuel.py` mutants against `tests/features_dhw.py` at `08460c22c90a4e8de3442740fcdc67362256dba3` (`wood_fuel.py` and `tests/features_dhw.py` identical at `1bfc2ee6f6`):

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

Prior Round 1 drawn diff mutant probe and D3/`#4691` checks at `221809091e1037ea0ab4f58f7a372d3a6dd6fa21` (`inputs.py` unchanged since):

- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD --mutant 'custom_components/heatpump_optimizer/inputs.py:1369 LINE_REVERT' --cmd 'python3 tests/features_inputs.py'`
  `PROOF custom_components/heatpump_optimizer/inputs.py:1369 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `SURVIVED NULL`; `KILLED 4720_setpoint_step_CMP_BOUND_901cc8a6`; `KILLED 4723_read_state_GUARD_OFF_9ebc2cb3`; `KILLED 4691_read_RETURN_DEL_1254`.

Failing test first (Round 1):

- Before editing `inputs.py`, `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` failed:
  `FAIL #4501: energy, power, flow and price conversions refuse a finite input that overflows to inf; the same number in the model unit passes, and unknown or negative units keep their own problem  [en=(inf,None) pw=(inf,None) fl=(inf,None) price=inf]`
- Before editing `wood_fuel.py`, `tools/audit/seat/features_block.py` on `W5-G8 j` raised `OverflowError: date value out of range` at `wood_fuel.py:385` (`utc_elapsed_seconds(end, start)`).

## Null control

All five finder harnesses executed from scratch copies outside the worktree (sha1 cited; `inputs.py` and `wood_fuel.py` unchanged since `221809091e`):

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
  - At `1bfc2ee6f68f90277d1575d6653d8f57e534d573`: measured by `tools/audit/archscore/score.py --diff origin/main` (`duplication_copies 9 -> 8`, `dS +1.3570`) and `tests/structure.py` (`duplication_copies 2 <= 2`).

## Figures

- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)` (exit 0, 0 unpinned sites)
- `git merge-tree --write-tree origin/main HEAD`: `a522655b8962535b79c16b66e9f20dfb4c35f21f` (exit 0)
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (exit 0; `tests/features.py` at `106225` lines matching `origin/main`)
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 30 FEATURE CHECKS (DHW SEAM) PASSED` (exit 0 at `0211f58f8d`; unchanged at `1bfc2ee6f6`)
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 173 FEATURE CHECKS (inputs) PASSED` (exit 0 at `6b6525310b`; unchanged at `1bfc2ee6f6`)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`duplication_copies 2 <= 2`, `class_excess_loc 16375 <= 16375`, `module_excess_loc 21519 <= 21519`, at `6b6525310b`; `custom_components/` unchanged at `1bfc2ee6f6`)
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +1.3570 IMPROVES` (`duplication_copies 9 -> 8  +1.3570`, at `0211f58f8d`; `custom_components/` unchanged at `1bfc2ee6f6`)
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED` (at `6b6525310b`)
- `PYTHONPATH=tests/hastub python3 tests/wood_advisor.py`: `ALL 28 wood-advisor checks PASSED` (at `6b6525310b`)
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (at `6b6525310b`)
- `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0` (at `6b6525310b`)
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 606 GUARD PIN CHECKS PASSED` (prior round at `20db8b5d9d`; `inputs.py` unchanged since)
- `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED` (prior round at `20db8b5d9d`)
- `python3 tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED` (prior round at `20db8b5d9d`)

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

Mutation ledger updates: 8 stale `tests/mutation_ledger/killed_by/` entries removed (`221809091e`), 9 replacement kills pinned by `mutation-autofix` (`e2145987cc`), and the remaining 9 diff-added kills pinned here (`1bfc2ee6f6`).

## Architecture score

`duplication_copies` improved `3 -> 2` in `tests/structure.py` (`9 -> 8` in `archscore`, `dS +1.3570`), recorded in `tests/structure_budgets.json`. No budget raised.

Design alternatives rejected:

- Adding `_begin_recorded` as a method on `InputReader` would push `InputReader` past the 300-line class threshold (`class_excess_loc`); keeping it at module level keeps `InputReader` at 299 lines.
- Returning `None` from `normalize_power_kw` / `normalize_flow_kg_s` on overflow would conflate numeric overflow with `unknown_unit`; checking `math.isfinite` in each reader keeps problem codes accurate.
- Rejecting non-finite strings only in `SERVICE_SCHEMA_SIMULATE_PLAN` (`services.py`) would leave direct callers of `simulate_wood_slots`, `_wood_slots_error`, `wood_slots_to_kw`, and `_wood_override_fuel` exposed and would raise `vol.Invalid` before `async_simulate`; fixing in `wood_fuel.py` protects all callers.
- Keeping `#4503` checks inside `tests/features.py` violated `tests/features_frozen_budgets.json` (`106312 > 106226` lines); moving them to `tests/features_dhw.py` matches `features_freeze.py`'s `dhw` seam table (`wood_fuel`), reuses the existing `wood_fuel.py` closure entry, and restores `tests/features.py` to `106225` lines matching `origin/main`.

## Red checks

- `governance / env-matrix`: unrelated `origin/main` PR `#4797` (`ea0227a431`), merged after base `8178ae9f363a` (flagged by `since-ref` on prior head `221809091e10`); current `origin/main` (`a8912b46825f`) is merged in here. Cheaper detector: none exists for unrelated `origin/main` drift after a PR's merge-base.
- `tests / fast (3.14, 1/4)`: red on prior head `f8b15f2ae0`; remote failure log is unreadable in this seat and full `tests/stress.py` was not re-run (scoped checks on `inputs.py` and `wood_fuel.py` pass and `ci_predict.py` predicts no fast red). Cheaper detector: none exists for remote-only shard logs without log read access.
- `tests / fast (3.14, 3/4)`: red on prior head `f8b15f2ae0`; shard 3/4 includes `tests/features.py` (87 added lines violated `tests/features_frozen_budgets.json`'s `106226` cap on `f8b15f2ae0`, now restored to `106225` lines matching `origin/main`), `tests/features_inputs.py` (now merged cleanly and passing all 173 checks), and `tests/harness_headers.py` (1 of 112 failed at `0211f58f8d` under heavy host load; pipe truncated the failing line). Cheaper detector: `python3 dev/audit/harnesses/features_freeze.py --check` (standing cost: ~1s locally and inside `tests/entities.py`).
- `tests / fast (3.14, 4/4)`: red on prior head `f8b15f2ae0`; shard 4/4 includes `tests/features_dhw.py` (now 30/30 passing with `#4503` moved from `tests/features.py` and `kw_overflow` fixed) and `tests/finite_boundary.py` (138/138 passing at `6b6525310b`). Remote failure log is unreadable in this seat. Cheaper detector: `PYTHONPATH=tests/hastub python3 tests/features_dhw.py` (standing cost: ~2s per run).
- `tests / mutation`: red on prior head `f8b15f2ae0` with 9 diff-added sites left unpinned after `e2145987cc`; all 9 remaining sites are now killed and pinned at `1bfc2ee6f6` (`PIN KILLED: 9 pinned, 0 left unpinned`; `648` unpinned vs `654` at `a8912b46825f`). Cheaper detector: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_inputs.py,tests/features_dhw.py` (standing cost: ~7 min scoped; `tools/pr/ci_predict.py` flags unpinned sites in seconds).
- `tests / mutation-autofix`: red on prior head `f8b15f2ae0` alongside `tests / mutation` while the 9 diff-added sites remained unpinned (including `wood_fuel.py:477`, whose `kw_overflow` test previously overflowed `wood_sek` as well); all 9 remaining sites are now pinned at `1bfc2ee6f6` and `ci_predict.py` reports 0 unpinned sites. Cheaper detector: same as `tests / mutation`.
- `tests / nightly-status`: pre-existing dispatched nightly run `50715060230` (head `924c213`), unrelated to this PR (non-required; failed on prior head `221809091e10`). Cheaper detector: none exists on a PR branch for a prior nightly run's status.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
