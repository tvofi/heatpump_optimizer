## Re-cut

Round 8 repair on top of `cd29bc73e965740c809f062f37530d6ad6dfc6fe`, merging `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`) as authorized in the round-8 brief.

- **Finding 1 (`ci-red`, `tests/guard_pins.py` `R11-MUTPIN-legionella` `bb4d484e`).** `_lgm_boost` now accepts `free=True` and passes it to `_lgm_guard`; `bb4d484e` explicitly pins both credit margins: `free=True` at `59.5` (no unreachable notice) and `59.49` (notice raised), and `free=False` at `59.0` (no unreachable notice) and `58.99` (notice raised). `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` exits 0: `ALL 666 GUARD PIN CHECKS PASSED` (up from 664 with the 2 added margin checks).
- **Finding 2 (`conflict` against `origin/main` `d8f38327b872`, `v11.3.1`).** Merged `origin/main` (no rebase) in `fecb5107b442e8e40304b3feeea6fa2444eac118`, resolving all 13 content conflicts (`README.md`, `comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `legionella.py`, `optimizer.py`, `slot_drivers.py`, `docs/architecture.md`, `tests/features_cycle.py`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`). `VERSION` (`11.3.1`), `custom_components/heatpump_optimizer/manifest.json` (`"version": "11.3.1"`), `RELEASE_NOTES.md` (`## v11.3.1`), and `claims-for: 11.3.1` in `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` match `origin/main`. `git merge-tree --write-tree origin/main HEAD` exits 0. Also corrected three auto-merge losses caught immediately by `guard_pins.py`: restored `comfort_floor.raised_floor`'s 3-tuple return from `HEAD~1`, restored `_Horizon` (`comfort_floors`, `mold_floors`, `away_floor_drops`) and `SolveLimits.away_floor_drop_c` in `optimizer.py`, and switched `objective`'s `zone_scores` call to `comfort[3]` and `h.temp_max_bounds`. Corrected `ledgermerge` double-subtraction on overlapping `optimizer.py` lines in `tests/structure_budgets.json` (`class_excess_loc 15328 -> 15347`, `module_excess_loc 19651 -> 19670`; still 53 and 50 lines below `origin/main`'s `15400` and `19720`, zero raises against `origin/main`). `tests/features_frozen_budgets.json` takes `origin/main` (`105525` lines, retaining the `R11-OWNER-FROST-HOLD` span that still exists in `tests/features_surface.py`).
- **Finding 3 (`test-gap`, `running_cycle._outlet_capped` `cause != "programme_off"`).** Added `_r12_max_outlet_combo` in `tests/features_dhw.py` driving `programme_off` with `heat_pump_max_outlet_temp=57.0` (`free=True`, target `60.0`), asserting `(attempted=True, stalled=False, notice="dhw_legionella_unreachable_programme_off")`. Mutating `and cause != "programme_off"` to `and True` changes the result to `(True, True, "dhw_legionella_unreachable_max_outlet")` (`KILLED`).
- **Finding 4 (`class-open`, secondary heat sources, D12 matrix, and 25 Dec single-number score).**
  - **Secondary-heat-source disposition:** In `custom_components/heatpump_optimizer/legionella.py` (`LegionellaGuard._judged`), `outlet_limit_c` is now passed as `None` when `self.disinfect.controlling and self.disinfect.memo is True`, because the pump's own disinfection programme switch is already configured, controlled, and held ON — avoiding false advice to enable a programme switch that is already running and avoiding full-interval retry spacing on `moved`/`unshown` (`stopped` still stalls with `dhw_legionella_unreachable_stopped`). By contrast, `dhw_wood_coil_enabled` only preheats cold refill water during draws up to `dhw_setpoint` (`thermal_model.dhw_coil_draw_reduction`), never heating a static tank above `pump_max_outlet_c`, and `heat_pump_dhw_booster_entity` is a passive monitoring binary sensor rather than a controlled heater; `_outlet_capped` therefore still applies to both. When `off_step` is active (`off_step.signature is not None`), `OffStepNotice.check` owns clearing and suppressing `dhw_legionella_unreachable`, while `attempt_stalled=True` continues to space retries by the full interval.
  - **Unit combination matrix (`tests/features_dhw.py`):** `_r12_max_outlet_combo` exercises `heat_pump_max_outlet_temp=57.0` paired with `programme_off`, `programme_control_held`, `programme_control_held_stopped`, `wood_coil`, `immersion_booster`, `combi_store`, and `off_step`.
  - **Closed-loop D12 harness (`dev/audit/harnesses/disinfection_cycle.py`):** added 4 `max outlet 57` rows (`combi store, max outlet 57`, `wood coil in tank, max outlet 57`, `immersion heater, max outlet 57`, `own programme, control, max outlet 57`). Three completed at 6 h (see Figures); `wood coil in tank, max outlet 57` exceeded the 600 s command limit at 6 h, 2 h, and 1 h under shared 4-CPU load (`load average: 6.15-9.32`).
  - **25 Dec single-number score (`dev/audit/harnesses/disinfection_solve.py`, `dev/audit/harnesses/disinfection_guarded.py`):** exported `comfort_targets` (`target`) and `temp_max_bounds` (`ceil`) from `SCORED[0]`, added optional `--max-outlet` and `--free` flags, and computed `score = cfg.price_weight * even + penalty + pull + dhw_breach` by calling the production `HeatPumpOptimizer._comfort_terms` and `hot_water_breach_cost` directly beside `even` (bill less `left` priced at mean price and `compute_cop_dhw`). Measured on row `53` at 0.5 h (due now and 8 h out) against `--seed 1` null-control noise (`±1e-6` price jitter). Longer 16 h and 48 h lives exceeded the 600 s command cap under shared load.

- **Ledger cleanup (`mutation-ledger-stale` from `28ae9ef836` review):** Dropped the 6 stale `killed_by` pins pulled in from `d8f38327b872` by merge `fecb5107b442` (`comfort_floor.py` `raised_floor.{CLAMP_DROP.cadeec82,RETURN_DEL.7cb5653d}`, `legionella.py` `LegionellaGuard.async_track_cycle.{CMP_BOUND.50f376ab,GUARD_OFF.15c20401,GUARD_OFF.50f376ab}`, `optimizer.py` `HeatPumpOptimizer._build_comfort_bounds.RETURN_DEL.248b0b04`). `tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0` now passes the ledger-vs-inventory consistency check and reports only the unpinned diff sites (`951` vs `405`, `550` added) for CI `mutation-pins`/`mutation-autofix`.
- **Conflict resolution (`origin/main` `df1b732a1bc4`):** Merged `origin/main` (`df1b732a1bc45d6b2878ac481414872bb517ddec`, including PR #4944) in `12d00c5a97694f1116bedf46a14cb075dbf16d4f`, resolving the 1-hunk conflict in `tests/features_dhw.py` by keeping both `_rdy_*` / disinfection checks and PR #4944's `Ledgered survivors, dhw seam` section. `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/features_frozen_budgets.json` match `origin/main`, and `tests/coverage_budgets.json` / `tests/structure_budgets.json` carry no raises against `origin/main`.

## Head

12d00c5a97694f1116bedf46a14cb075dbf16d4f

Merge with `origin/main` (`df1b732a1bc45d6b2878ac481414872bb517ddec`) on top of `b719ac416be9c6d197028e04297ebef3a5400b5b`. Earlier base merge with `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`): `fecb5107b442e8e40304b3feeea6fa2444eac118`. Previous handoff heads: `b719ac416be9c6d197028e04297ebef3a5400b5b`, `28ae9ef83616a9c785d73d1e131ccf47afb8cb9f`, `cd29bc73e965740c809f062f37530d6ad6dfc6fe`.

## Mutation proof

Direct targeted mutation probes at `28ae9ef836` (unmutated baseline: all 7 `_r12_max_outlet_combo` cases match expected `(attempted, stalled, notice)`):

- `running_cycle._outlet_capped` `and cause != "programme_off"` -> `and True`:
  - unmutated `programme_off`: `(True, False, 'dhw_legionella_unreachable_programme_off')`
  - mutated `programme_off`: `(True, True, 'dhw_legionella_unreachable_max_outlet')` (`KILLED`)
- `legionella._judged` secondary-source guard removed (always passing `outlet_limit_c=57.0`):
  - unmutated `control_held`: `(True, False, 'dhw_legionella_unreachable')`
  - mutated `control_held`: `(True, True, 'dhw_legionella_unreachable_max_outlet')` (`KILLED`)

Earlier round-7 `running_cycle.py` mutations remain covered by `tests/features_dhw.py` (`226/226` passed). `tools/audit/seat/mutant_run.py --probe` was not re-run across full `tests/features_dhw.py` because one run of `tests/features_dhw.py` takes ~420 s under shared 4-CPU load.

## Null control

- `tests/guard_pins.py` `bb4d484e`: `free=True` returns no notice at `59.5` and raises at `59.49`; `free=False` returns no notice at `59.0` and raises at `58.99`.
- `disinfection_guarded.py` row `53` price-jitter null control (`--seed 0` vs `--seed 1`, ±1e-6):
  - `8 on 0.5 53` seed 0: `even=1.92`, `comfort_cost=0.05`, `dhw_breach=0.0`, `score=1.97` (`36.5 s`)
  - `8 on 0.5 53` seed 1: `even=1.92`, `comfort_cost=0.05`, `dhw_breach=0.0`, `score=1.97` (`35.6 s`, `Δscore=0.00`)
  - `0 on 0.5 53` seed 0: `even=1.92`, `comfort_cost=0.05`, `dhw_breach=0.0`, `score=1.97` (`39.0 s`)
  - `0 on 0.5 53` seed 1: `even=1.92`, `comfort_cost=0.05`, `dhw_breach=0.0`, `score=1.97` (`33.1 s`, `Δscore=0.00`)
  - `0 off 0.5 53` seed 0: `even=1.92`, `comfort_cost=0.05`, `dhw_breach=0.0`, `score=1.97` (`39.0 s`)
- `off_step` active with `heat_pump_max_outlet_temp=57.0`: `(True, True, None)` (notice suppressed while `off_step` stands; retry still spaced by full interval).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 666 GUARD PIN CHECKS PASSED` (exit 0 at `b719ac416be9`).
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 249 FEATURE CHECKS (DHW SEAM) PASSED` (exit 0 at `12d00c5a9769`).
- `git merge-tree --write-tree origin/main HEAD`: exits 0 (`a6ca9fb996b68ef0fcad66098363e52aed2294db` at `12d00c5a9769`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (exit 0 at `12d00c5a9769`).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused` (`10211 line(s) added since df1b732a1bc4 judged, 0 refused`, exit 0 at `12d00c5a9769`).
- `python3 tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD` (exit 0 at `12d00c5a9769`).
- `ruff check --select F821,F822,F823` over all 10 merged Python files: `All checks passed!`.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (exit 0).
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-owner-disinfection-cycle --commits b719ac416be9c6d197028e04297ebef3a5400b5b --over 28ae9ef83616a9c785d73d1e131ccf47afb8cb9f --strict`: exited 0.
- `tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0`: ledger-vs-inventory consistency check passes (0 stale pins); reports `951 unpinned site(s) against 405 at the ratchet base d8f38327b87267b91f14ac81d5583ce166e986e0, 550 of them added by this diff` for CI `mutation-pins`/`mutation-autofix`.
- `tests/structure.py` `measure()` (matching `tests/structure_budgets.json` across all 25 keys, `ratchet()` timed out at 300 s under load average 51.50) vs `origin/main` (`d8f38327b872`) and `cd29bc73e9`:
  - `class_excess_loc`: measured `15347` (`helper_loc=779`; `ledgermerge` double-subtracted `15328`; `origin/main=15400`, `pre=15525`, `-53` vs `origin/main`)
  - `module_excess_loc`: measured `19670` (`ledgermerge` double-subtracted `19651`; `origin/main=19720`, `pre=20001`, `-50` vs `origin/main`)
  - `inherited_excess_loc`: measured `766` (`origin/main=768`, `pre=766`)
  - Remaining metrics checked in pre-correction run: `duplication_copies 1 <= 1`, `functions_cc_over_15 24 <= 24`, `functions_cc_over_25 6 <= 6`, `import_cycle_modules 0 <= 0`, `in_function_copies 0 <= 0`, `max_cc 44 <= 44`, `max_class_loc 6617 <= 6617`, `max_method_loc 333 <= 333`, `methods_over_150 10 <= 10`, `methods_over_200 6 <= 6`, `name_kept_members 34 <= 34`, `seam_cut_total 400 <= 400`, `unloaded_package_imports 0 <= 0`
  - `raised vs origin/main: []` (every key in `tests/structure_budgets.json` is `<= origin/main`).
- `tests/features_dhw.py` `_r12_max_outlet_combo` (direct probe, `heat_pump_max_outlet_temp=57.0`, `free=True`, target `60.0`):
  - `programme_off`: `(True, False, 'dhw_legionella_unreachable_programme_off')`
  - `control_held`: `(True, False, 'dhw_legionella_unreachable')`
  - `control_held_stopped`: `(True, True, 'dhw_legionella_unreachable_stopped')`
  - `wood_coil`: `(True, True, 'dhw_legionella_unreachable_max_outlet')`
  - `immersion_booster`: `(True, True, 'dhw_legionella_unreachable_max_outlet')`
  - `combi_store`: `(True, True, 'dhw_legionella_unreachable_max_outlet')`
  - `off_step`: `(True, True, None)`
- `dev/audit/harnesses/disinfection_cycle.py --hours 6 --jobs 1`:
  - `week: max outlet 57, disinfection on`: `{"on": "", "first": 0, "credited": null, "attempts": 0, "notice": null, "hot_min": 52, "space_min": 287, "peak": 54.4, "water_short": 0.57, "missed_in": 0.57, "missed_out": 0.0, "room_under": 0.0, "room_min": 20.49, "room_avg": 20.78, "plan": "9c4233f1", "s": 33}`
  - `combi store, max outlet 57`: `{"on": "C", "first": 0, "credited": null, "attempts": 0, "notice": null, "hot_min": 360, "space_min": 0, "peak": 57.0, "water_short": 0.0, "missed_in": 0.0, "missed_out": 0.0, "room_under": 2.53, "room_min": 17.27, "room_avg": 19.09, "plan": "1af4ed45", "s": 263}`
  - `immersion heater, max outlet 57`: `{"on": "", "first": 0, "credited": null, "attempts": 0, "notice": null, "hot_min": 31, "space_min": 285, "peak": 55.8, "water_short": 0.0, "missed_in": 0.0, "missed_out": 0.0, "room_under": 0.0, "room_min": 20.46, "room_avg": 20.84, "plan": "4912fbd8", "s": 80}`
  - `own programme, control, max outlet 57`: `{"on": "", "first": 0, "credited": null, "attempts": 0, "notice": null, "hot_min": 47, "space_min": 284, "peak": 54.5, "water_short": 0.0, "missed_in": 0.0, "missed_out": 0.0, "room_under": 0.0, "room_min": 20.45, "room_avg": 20.81, "plan": "d11fd27a", "s": 74}`
- `dev/audit/harnesses/disinfection_guarded.py` row `53` (0.5 h, single-number score):
  - `8 on 0.5 53` seed 0: `bill=4.2, left=2.61, even=1.92, comfort_cost=0.05, dhw_breach=0.0, score=1.97` (`36.5 s`)
  - `8 on 0.5 53` seed 1: `bill=4.2, left=2.61, even=1.92, comfort_cost=0.05, dhw_breach=0.0, score=1.97` (`35.6 s`)
  - `0 on 0.5 53` seed 0: `bill=4.2, left=2.61, even=1.92, comfort_cost=0.05, dhw_breach=0.0, score=1.97` (`39.0 s`)
  - `0 on 0.5 53` seed 1: `bill=4.2, left=2.61, even=1.92, comfort_cost=0.05, dhw_breach=0.0, score=1.97` (`33.1 s`)
  - `0 off 0.5 53` seed 0: `bill=4.2, left=2.61, even=1.92, comfort_cost=0.05, dhw_breach=0.0, score=1.97` (`39.0 s`)
  - `0 on 0.5 53` `max_outlet=57.0, free=True` seed 0: `started_h=0.0, bill=4.2, left=2.3, even=2.21, comfort_cost=0.05, dhw_breach=0.0, score=2.26` (`54.1 s`)
  - `0 off 0.5 53` `max_outlet=57.0, free=True` seed 0: `bill=4.2, left=2.61, even=1.92, comfort_cost=0.05, dhw_breach=0.0, score=1.97` (`47.1 s`)
- `store_domains`: `23` (matching `README.md` after merge).

## Red checks

- `wood coil in tank, max outlet 57` in `disinfection_cycle.py` exceeded the 600 s command cap at 6 h, 2 h, and 1 h under shared 4-CPU load (`load average: 6.15-9.32`); left for CI / uncontended re-run (unit combo test `wood_coil` passes in `tests/features_dhw.py`).
- `disinfection_guarded.py` at 16 h and 48 h exceeded the 600 s command cap under shared 4-CPU load (`0.5 h` = 2 solves took `33-54 s`); left for CI / uncontended re-run.
- `tests/structure.py` second full run exceeded 600 s under shared 4-CPU load; `class_excess_loc` (`15347`), `module_excess_loc` (`19670`), and `inherited_excess_loc` (`766`) were measured directly with `structure.py`'s own functions after updating `tests/structure_budgets.json`.
- `tests/closures.json` and `prepr.sh` code/closure checks skipped per owner ruling (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
