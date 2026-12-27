## Summary

Prepares `R12-OWNER-DISINFECTION-CYCLE` (`12d00c5a97694f1116bedf46a14cb075dbf16d4f`, prior review `probe/pre-owner-disinfection-cycle-12d00c5a-local`: `Fix review: merge`) for PR opening on top of `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`):

- **Merge `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`) in `39eeaf4d274fc8b148cdaf5607bab83368ed7239`:** resolved the conflict in `custom_components/heatpump_optimizer/store.py` by taking `origin/main`'s extraction of the schema table and helpers to `custom_components/heatpump_optimizer/store_schema.py`, and porting this branch's `_CONFIRMED`, `dhw_legionella` (`last_cycle`, `confirmed`, `counted_from`, `cycle_started`, `cycle_peak`, `cycle_programme_on`, `cycle_programme_off`, `overdue_periods`, `last_attempt_stalled`), and `tank_memory` schema entries into `custom_components/heatpump_optimizer/store_schema.py`. `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` match `origin/main` byte-for-byte.
- **Fix `archscore` regressions in `7e0677e4f9eebba460c93d363a101d88a4af9be6`:**
  - `shared_inplace_writes` (`0 -> 1`, `-5.4429` -> `0`): added `shown: bool = False` to `RunningCycle.__init__` (`custom_components/heatpump_optimizer/running_cycle.py`) and `LegionellaGuard._open` (`custom_components/heatpump_optimizer/legionella.py`) so `LegionellaGuard._adopt` passes `shown=True` at construction instead of mutating `cast(RunningCycle, self.cycle).shown = True` in place.
  - `private_cross_module` (`2 -> 7`, `-1.4150` -> `2`): exported the five helpers `dhw_planner.py` already imports from `custom_components/heatpump_optimizer/dhw_charges.py` without leading underscores (`forced_off_with`, `with_placement_ban`, `legionella_off_mask`, `legionella_charge`, `place_legionella_step`), updated `custom_components/heatpump_optimizer/dhw_planner.py` and `tests/manual_plan.py`, and re-keyed the 14 mutation ledger entries (13 `killed_by`, 1 `survivor_triage`; updated the 2 digests whose `old` line text changed to `91dbcef3` and `3b203384`).
- **Record improved structure budget in `d95d8286f6de10c7050606381564dd3a0d345ea0`:** removing the direct `cast(RunningCycle, self.cycle).shown = True` line lowered `class_excess_loc` from `15347` to `15346` in `tests/structure_budgets.json` (all other 24 metrics matched their budgets exactly, `raised vs origin/main: []`).
- **Prior round-8 repair preserved from `12d00c5a9769`:** `tests/guard_pins.py` `bb4d484e` pins both `free=True` and `free=False` margins; `running_cycle._outlet_capped` skips `programme_off`; `legionella._judged` passes `outlet_limit_c=None` when `self.disinfect.controlling and self.disinfect.memo is True`; 6 stale `killed_by` pins remain dropped.

## Head

d95d8286f6de10c7050606381564dd3a0d345ea0

Stacked on `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`), following `12d00c5a97694f1116bedf46a14cb075dbf16d4f` (`merge 39eeaf4d274fc8b148cdaf5607bab83368ed7239`, `archscore fixes 7e0677e4f9eebba460c93d363a101d88a4af9be6`, `structure budget d95d8286f6de10c7050606381564dd3a0d345ea0`).

## Mutation proof

Re-verified the two renamed `dhw_charges.py` `RETURN_DEL` mutations in an isolated copy with `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`:

- `legionella_off_mask RETURN_DEL` (`return forced_off_with(None, off_steps, n_steps)` -> `pass`, anchor `91dbcef3`): `rc=1 fails=3` (`KILLED`: `an Off window covering the placed step plans the cycle outside it`, `an Off window on the deadline's cheap hour plans the cycle elsewhere`).
- `with_placement_ban RETURN_DEL` (`return forced_off if ban is None else forced_off_with(forced_off, ban, n_steps)` -> `pass`, anchor `3b203384`): `rc=1 fails=1` (`KILLED`: `an Off window covering the placed step plans the cycle outside it`).

Prior round-8 probes carried from `12d00c5a9769`:

- `running_cycle._outlet_capped` `and cause != "programme_off"` -> `and True`: `programme_off` moves from `(True, False, 'dhw_legionella_unreachable_programme_off')` to `(True, True, 'dhw_legionella_unreachable_max_outlet')` (`KILLED`).
- `legionella._judged` secondary-source guard removed (`outlet_limit_c=57.0`): `control_held` moves from `(True, False, 'dhw_legionella_unreachable')` to `(True, True, 'dhw_legionella_unreachable_max_outlet')` (`KILLED`).

## Null control

- `tests/guard_pins.py` `bb4d484e`: `free=True` returns no notice at `59.5` and raises at `59.49`; `free=False` returns no notice at `59.0` and raises at `58.99`.
- `tests/manual_plan.py` unmutated baseline at `7e0677e4f9`: `ALL 187 manual plan checks PASSED` (`rc=0`).
- `disinfection_guarded.py` row `53` price-jitter null control carried from `12d00c5a9769` (`0.5 h`, `seed 0` vs `seed 1`): `score=1.97`, `Δscore=0.00`.

## Figures

- `python3 -I tools/audit/archscore/gate.py --base origin/main --head HEAD --body ...` at `7e0677e4f9`:
  - before fixes (`39eeaf4d27`): `FAIL: dS -3.1502 WORSENS; unexplained: shared_inplace_writes 0->1; private_cross_module 2->7` (`duplication_copies 3 -> 2 +3.7054`, `coord_footprint 2498 -> 2494 +0.0023`, `shared_inplace_writes 0 -> 1 -5.4429`, `private_cross_module 2 -> 7 -1.4150`).
  - after fixes (`7e0677e4f9`): `Architecture score: dS +3.7077 IMPROVES` (`duplication_copies 3 -> 2 +3.7054`, `coord_footprint 2498 -> 2494 +0.0023`), `PASS: dS +3.7077 IMPROVES, no gate metric rose`.
- `python3 tests/structure.py` at `7e0677e4f9`: 24/25 metrics `ok` (`module_excess_loc 19669 <= 19669`, `inherited_excess_loc 766 <= 766`, `duplication_copies 1 <= 1`, `functions_cc_over_15 24 <= 24`, `functions_cc_over_25 6 <= 6`, `import_cycle_modules 0 <= 0`, `in_function_copies 0 <= 0`, `max_cc 44 <= 44`, `max_class_loc 6617 <= 6617`, `max_method_loc 333 <= 333`, `methods_over_150 10 <= 10`, `methods_over_200 6 <= 6`, `name_kept_members 34 <= 34`, `seam_cut_total 400 <= 400`, `unloaded_package_imports 0 <= 0`, `const_modules_over_50 4 <= 4`, `coordinator_attrs 123 <= 123`, `coordinator_module_reach 12 <= 12`, `coordinator_multiassigned_attrs 89 <= 89`, `coordinator_private_reach 0 <= 0`, `dead_class_constants 4 <= 4`, `dead_methods 0 <= 0`, `dead_nested_functions 0 <= 0`, `dead_top_level_symbols 0 <= 0`) and 1 improvement (`class_excess_loc 15346`, budget `15347`, `-1`), recorded at `d95d8286f6`; `raised vs origin/main: []`.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at `d95d8286f6`: `ALL 666 GUARD PIN CHECKS PASSED` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/manual_plan.py` at `7e0677e4f9`: `ALL 187 manual plan checks PASSED` (exit 0).
- `PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -u tests/features_dhw.py` (with timestamp hook) at `7e0677e4f9`: timed out at 600 s at `578.6 s` with `218` `ok` lines and `0` `FAIL` lines (covering `R11-DHW-DISINFECTION-RETRY`, `Ledgered survivors`, `D2-k3-14`, combi-store sweeps, `_r12_place`, and `R12` through line 3206).
- `tests/features_dhw.py` `R12` + `R12-SEAM-actuation-lifecycle` tail (`lines 1..160 + 1682..2144 + 2163..3541`) at `7e0677e4f9`: `ALL 111 FEATURE CHECKS (DHW SEAM) PASSED` (exit 0).
- `python3 -I tools/audit/seat/ref_privacy.py --check` at `d95d8286f6`: `ref_privacy --check at HEAD: 38 file(s) with a push site, 14 guarded, 10236 line(s) added since 5058e9d1086f judged, 0 refused` (exit 0).
- `python3 -I tools/audit/seat/tmp_paths.py --check` at `d95d8286f6`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 5058e9d1086f` (exit 0).
- `git merge-tree --write-tree origin/main HEAD` at `d95d8286f6`: exit 0 (`ccc34ed2c5c8f17b16cb228f7ce0c0b7abdbb89c`).
- `python3 dev/audit/harnesses/features_freeze.py --check` at `d95d8286f6`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` at `d95d8286f6`: `claims hygiene: origin/main ok` (exit 0).
- `node tools/policy/policy_lint.mjs` at `39eeaf4d27`: `TOTAL: 0 error(s) across 58 policy file(s)` (exit 0).
- `ruff check --select F821,F822,F823 custom_components/heatpump_optimizer/` at `39eeaf4d27`: `All checks passed!`.
- `tests/mutation_table.py --scope changed --base origin/main --max 0` at `7e0677e4f9`: ledger consistency and canonical form pass (0 stale pins, 0 form errors); unpinned ratchet refuses as detailed in Red checks.

## Red checks

- `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` exits 1 with `MUTATION TABLE REFUSED -- 800 unpinned site(s) against 254 at the ratchet base 5058e9d1086f91df5e33afec140ce3120f1197e2, 550 of them added by this diff`. This exceeds the 60-site single-CI-run shard limit (`MAX_SHARDS=12 * SITES_PER_SHARD=5`) because `r12-owner-disinfection-cycle` carries the stacked Batch D / `optimizer.py` (164), `zone_solver.py` (80), `dhw_charges.py` (50), `thermal_model.py` (33), `dhw_planner.py` (27), `lockstep.py` (22), `valve_store.py` (19), `tariff.py` (18), `early_cutoff.py` (14), `room_source.py` (12), and remaining commits alongside `running_cycle.py` (5), `legionella_notices.py` (3), and `legionella.py` (1). Note: `origin/main`'s `tests/mutation_budgets.json` sets `max_unpinned_sites: 779` (below 800). Reducing 550 added unpinned sites to <=60 requires either landing Batch D's prerequisites and pins first, or multi-round CI `mutation-pins`/`mutation-autofix` runs.
- `tests/features_dhw.py` single-process run hit the 600 s command cap at `578.6 s` under shared 4-CPU load (`load average: 8.22-8.57`); verified via the timed run (`218` `ok`, `0` `FAIL` through line ~3206) plus the `R12` + `R12-SEAM-actuation-lifecycle` tail (`111/111` passed). Full single-process run left for CI.
- `tests/doc_claims.py` hit the 600 s command cap under shared 4-CPU load; left for CI.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
