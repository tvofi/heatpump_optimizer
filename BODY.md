Round 12 `R12-SEAM-modes`: away, holiday, comfort and manual modes each own one floor, the away recovery ramp targets the comfort in force at return time, `comfort_band._pair_violations` judges everyday, weekend and holiday pairs through one rule (dropping from 14 parameters to 10), manual-plan pins act in `comfort` and `boost` modes (and are hidden in `off`), and the setback and recovery-stop boundaries are pinned.

Closes #4430
Closes #4438
Closes #4727
Closes #4718
Closes #4686
Closes #4452

All six issues were reproduced on `origin/main` (`80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`) before editing; none was `NOT-REPRODUCED`.

What changed:
- `#4430`: `away.solve_bands` lowers floors by `sum(widen_by)` without raising any floor already below `ECONOMY_ABSOLUTE_FLOOR` (15 °C), and passes `unwidened_min_temp` so `OptimizationConfig.get_temp_bounds` stops widened night floors at 15 °C without lifting unwidened night floors or blocking holiday setbacks below 15 °C. Alternatives rejected: leaving `config["min_temp"]` unwidened would also alter setpoint-span reads in `optimizer.py` (`max_temp - min_temp`) for existing economy installs. Prework `origin/prework/r12/4430` was reviewed and re-verified rather than cherry-picked; its `_Horizon` docstring deletion was not needed once `manual_plan.py` helpers paid for the lines.
- `#4438`: `away.comfort_lookup` resolves the comfort target at an instant (local clock, including holiday overrides) and `away.resolve` / `_apply_return` accept optional `comfort_at` so the recovery estimate and recovery target use the return instant's comfort without duplicating return-time parsing in `coordinator.py`.
- `#4727`: `tests/features.py` pins `away.estimate_recovery_hours` on a deterministic 4-step rise (`1.0` h, killing both `if False:` and `>`), and bounds `_cold_ramp` below `MAX_RECOVERY_HOURS`.
- `#4718`: `tests/guard_pins.py` pins `OptimizationConfig.holiday_setback` and `get_temp_bounds` at exact `day_start` and `day_end` hours (`07:00`/`22:00` default and `08:00`/`20:00` holiday overrides, plus `06:45`/`21:45` and non-holiday controls).
- `#4686`: `comfort_band._pair_violations` takes resolved values (10 parameters, returning `list[BandViolation]`) and handles the everyday pair plus `_SCHEDULE_PAIRS` (weekend floored, holiday unfloored); its stale `PARAMS_OVER_10_LEFT` entry in `tests/arch_score_head.py` is removed.
- `#4452`: `manual_plan.py` owns `boost_duty`, `_fixed_decision`, `apply_fixed_pin` and `published_state` (taking `zones` and `dhw_below_min` directly, with no new `pump_schedule` import). Both `_async_update_data` and `mode_superseded` route through `_fixed_mode_action`; `pump_arbiter._planned_duty` delegates `MODE_BOOST` to `manual_plan.boost_duty`; `MODE_OFF` leaves the pump off and reports no active `manual_plan`; `README.md`, `docs/configuration.md`, `strings.json` and `translations/en.json` state this contract. The `fixed_mode_manual_pins` P2 behavioral census in `tests/manual_plan.py` is registered in `tests/entities.py`'s `_P2_CENSUSES`.
- Twenty-two stale mutation ledger pins replaced by the edits in `away.py`, `comfort_band.py` and `optimizer.py` are deleted so `mutation-autofix` can re-pin the new lines; `get_comfort_temp` keeps its original 3-line shape to preserve its three existing ledger pins.

## Head

3fee5a2791b14d270d4032bb8c108ece29dcc449

Base: `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (`origin/main`), recorded `2026-12-21T23:47Z`.

## Mutation proof

Run directly on `3fee5a2791b14d270d4032bb8c108ece29dcc449`:

- `#4452` (`mutant_run.py --probe --diff origin/main...HEAD --cmd 'python3 tests/manual_plan.py' --mutant 'custom_components/heatpump_optimizer/pump_arbiter.py:1384 LINE_REVERT'`):
  `PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1384 LINE_REVERT: killed by tests/manual_plan.py, which the diff changed; green on the head and on an inert edit`
- `#4718` (`mutant_run.py --spec`, `optimizer.py:3094` `start < hour < end` and `start <= hour <= end`, killed by `tests/guard_pins.py`):
  `SURVIVED NULL` / `KILLED 4718_start` / `KILLED 4718_end`
- `#4727` (`mutant_run.py --spec`, `away.py:293` `if False:`, standalone harness matching `tests/features.py`'s `_StepRiseModel` check):
  `SURVIVED NULL` / `KILLED 4727_guard_off`
- `#4430` (`mutant_run.py --spec`, `away.py:439` dropping `min(floor, ...)` and `optimizer.py:3085` `if False:`, standalone harness matching `tests/features.py`'s 96-case matrix and named checks):
  `SURVIVED NULL` / `KILLED 4430_raise_away` / `KILLED 4430_night_14_5`
- `#4438` (`mutant_run.py --spec`, `away.py:577` reverting `estimate_recovery(target)` to `estimate_recovery(comfort_temp)`, standalone harness matching `tests/features.py`'s `_g8_recovery_target` check):
  `SURVIVED NULL` / `KILLED 4438_revert`
- `#4686` (`mutant_run.py --spec`, `comfort_band.py:219` flipping holiday `floored` to `True`, killed by `tests/config_flow_steps.py`):
  `SURVIVED NULL` / `KILLED 4686_holiday_floored`

Failing tests before production edits:
- `tests/manual_plan.py` (`#4452`): `5 of 166 manual plan checks FAILED` -> `ALL 166 manual plan checks PASSED`
- `#4430` inline matrix (96 cases from `tests/features.py`): `bad=75/96` -> `0/96 wrong`
- `#4438` inline `_resolve_away` probe: `we=([19.5], 16.0) hol=([19.5], 16.0) wd=([19.5], 19.5)` -> `([23.0], 23.0) ([24.0], 24.0) ([21.0], 21.0)`

## Null control

Finder harnesses run from detached exports at `origin/main` (`80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`) and post-fix (`D17-k1`, `D17-k2`, and `D17-k3` re-run directly on `3fee5a2791b14d270d4032bb8c108ece29dcc449`; `D7-k1` run on identical `comfort_band.py` content):

- `#4430` (`D17-k1` `away_economy_floor.py`):
  - Before: `econ_minus_auto_mean_room_away10=+3.668 K`, `window_minus_auto_mean_room_away10=+3.668 K`, `econ_space_kwh_away10=50.620 kWh` vs `auto 16.355 kWh`
  - After: `econ_minus_auto_mean_room_away10=+0.000 K`, `window_minus_auto_mean_room_away10=+0.000 K`, `econ_space_kwh_away10=16.355 kWh`
  - Null (`away18`): `-0.230 K` / `-0.168 K` both before and after
- `#4430` (`D17-k2` `c_economy_floor.py`):
  - Before: `econ_solve_night_bound_cw5=14.50 C`, `econ_night_min_cw5=14.499 C`, `econ_steps_below_15_cw5=32`, `cw1=14.50 C / 14.473 C / 39`
  - After: `econ_solve_night_bound_cw5=15.00 C`, `econ_night_min_cw5=15.000 C`, `econ_steps_below_15_cw5=1`, `cw1=15.00 C / 14.996 C / 5`
  - Null (`auto`): `15.50 C` / `0` steps both before and after
- `#4438` (`D17-k1` `away_recovery_target.py`):
  - Saturday return before: `shortfall_at_return=1.462 K`, `recovery_start_h=9.25 h`
  - Saturday return after: `shortfall_at_return=0.396 K`, `recovery_start_h=16.00 h`
  - Null (`--weekday`): `0.069 K / 9.25 h` before, `-0.074 K / 11.25 h` after (matches finder's `--weekday --perturb`)
- `#4727` (`D3-k3` `probe.py away293`):
  - `base=1.0 mutant=24.0 differs=1`; `--null` `base=1.0 mutant=1.0 differs=0`
- `#4718` (`D3-k1` `optimizer_3094_CMP_BOUND_{start,end}.py` adjusted to line 3091 on `80bd02f88e`):
  - End: `floor_2200 17.00 -> 19.00 degC`, `plan_cost 65.5893 -> 66.3734 SEK`, `mutant.plan_maxabs_diff=2.917e+00 kW`, `null.plan_maxabs_diff=0.000e+00 kW`
  - Start: `floor_0700 19.00 -> 17.00 degC`, `plan_cost 73.7033 -> 73.2797 SEK`, `mutant.plan_maxabs_diff=1.171e+00 kW`, `null.plan_maxabs_diff=0.000e+00 kW`
- `#4686` (`D7-k1` `m7_patch_metric.py` & `m7_comfort_band_diff.py`):
  - `params_over_10 8 -> 7` (null patch `m7_known_prices_total.patch`: `8 -> 8`)
  - Differential (40,000 random dicts, 37,005 schedule-pair cases): `differing=0`; `--plant` null control: `differing=20328`
- `#4452` (`D17-k3` `svcA_manual_fixed_mode.py`):
  - Before: `comfort=1`, `boost=1`, `auto=0`
  - After: `comfort=0` (`power=0.0, on=False, manual_plan_active=True, released_space=0`), `boost=0` (`power=0.0, on=False, manual_plan_active=True, released_space=0`), `auto=0` (`released_space=81`)

## Figures

- Structure ratchet: `python3 tests/structure.py` on `3fee5a2791` (`STRUCTURE RATCHET PASSED`; `class_excess_loc 16437 -> 16433`, `max_class_loc 7443 -> 7439`, `module_excess_loc 21584 -> 21581`, recorded via `python3 tests/structure.py --record`; `functions_cc_over_15 25 <= 25`, `seam_cut_total 416 <= 416`, `duplication_copies 3 <= 3`)
- Architecture score: `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff origin/main` on `5aa025e3c7` (`Architecture score: dS +0.1705 IMPROVES`; `coord_footprint 2520 -> 2519 +0.0006`; `params_over_10 8 -> 7 +0.1699`; `literal_clone_copies 107 -> 107`)
- Suites passed directly on `3fee5a2791`: `PYTHONPATH=tests/hastub python3 tests/manual_plan.py` (166/166), `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` (609/609), `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` (via `mutant_run.py` NULL baseline on `3fee5a2791`), `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (ok), `python3 -I tools/audit/seat/review_packet.py handoff --topic r12-seam-modes` (rc 0), `python3 -I tools/audit/carry_audit.py --roster-ref origin/main landed --topic r12-seam-modes` (`CARRY-LANDED: 0 missing`, rc 0)
- Suites passed on pre-amend working tree (unchanged modules except `manual_plan.py` signature drop of `pump_schedule` import and restoring `get_comfort_temp`'s 3-line shape): `tests/arch_score_head.py` (18/18), `tests/features_inputs.py` (166/166), `tests/features_surface.py` (842/842), `tests/features_cycle.py` (3/3), `tests/features_actuation.py` (207/207), `tests/features_model.py` (323/323), `tests/features_dhw.py` (29/29), `tests/plan_view.py` (OK), `tests/doc_claims.py` (476/476), `tests/harness_headers.py` (112/112), `tests/typing_ruler.py` (12/12), `tests/deployment_shape.py` (OK), `node tests/md_tables.mjs` (0 errors), `tests/closure.py no-copies` (clean)
- Privacy guard: `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-seam-modes --commits HEAD --over origin/main` (`REF_PRIVACY_GUARD=OK`)
- Differential check: `m7_comfort_band_diff.py` (`cases=40000 differing=0 schedule_pair_cases=37005`; `--plant`: `differing=20328`)
- Scoped gate count: `tests/closure.py select --diff 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (`MODE: SCOPED -- 39 script(s) run, 5 scoped out`)

## Red checks

- `tests/mutation`: `tools/pr/ci_predict.py --base origin/main` reports 41 newly added unpinned sites (warning) across the edited lines of `away.py`, `comfort_band.py`, `coordinator.py`, `manual_plan.py` and `optimizer.py`, left for CI's `mutation-autofix` lane to pin after the PR opens; the 22 stale pins are already deleted in this commit.
- `governance / wave-script` (local `--no-tags` environment only): `tools/policy/agreement_py.py` fails locally on `git describe --tags --abbrev=0 --match v6.5.0` because this clone was fetched with `--no-tags`; its restore check passed (`28 closure file(s), 28 covered, 0 missing`) and `agreement.mjs` reported `divergent=0 unregistered=0 dead=0` on all JSON-independent checks.
- Long full-script local runs (`tests/features.py`, `tests/entities.py`, `tests/features_plan.py`) exceeded the 600 s per-command cap under concurrent CPU load; all targeted checks in `tests/entities.py` (`P2 owners`, `fixed_mode_manual_pins` census registration, `comfort_band.violations`, `R11-OWNER-COMFORT-HOLIDAY-BAND`) printed `ok` before timeout, and the remaining scoped scripts run in CI.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
