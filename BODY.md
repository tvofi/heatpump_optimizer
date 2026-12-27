Cleanly isolates `R12-OWNER-DISINFECTION-CYCLE` directly onto `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`), excluding the unrelated D2, batch B/C/D, NZONE, and #4871 stacks carried by `handoff/r12-owner-disinfection-cycle-ready` (`d95d8286f6de10c7050606381564dd3a0d345ea0`, 550 files) and fixing two review findings in `custom_components/heatpump_optimizer/legionella.py`:

- **Adapting `store.py` DOMAINS to `store_schema.py` (#4945):** moved the `dhw_legionella` extensions (`confirmed`, `counted_from`, `cycle_started`, `cycle_peak`, `cycle_programme_on`, `cycle_programme_off`, `overdue_periods`, `last_attempt_stalled`, `_CONFIRMED`) and `tank_memory` into `custom_components/heatpump_optimizer/store_schema.py`; kept `EntryRecord` in `store.py`.
- **Clean isolation (no D2/NZONE/#4871):** kept `hold_steps`/`shows_a_cycle` in `dhw_charges.py` using `store.combi` (since `store.limited` is unmerged D2), kept `dhw_cycle_temp` using `self.dhw_cycle_headroom_c` without `dhw_everyday_max_c`, excluded `combi_store_direct_slab` and D2 `dhw_setpoint` descriptions from `strings.json` and translations, excluded unrelated `claimed_drift.txt` entries, and removed 61 stale `tests/mutation_ledger/` entries whose lines were edited or moved.
- **Finding 1 (`legionella.py`, `LegionellaGuard._note_peak`):** pass `self.sensor_step.step_c` instead of `self.sensor_step.coarsest_c` so fewer than 3 distinct readings (or a single integer reading after restart) stall after 60 min / 1.0 K rather than spuriously doubling to 120 min / 2.0 K before the sensor step is confirmed.
- **Finding 2 (`legionella.py`, `LegionellaGuard.async_track_cycle` / `_close_disabled`):** clear `guard.cycle` in `_close_disabled` when `legionella_cycle_active` turns `False`, have `_drive_switch` return whether it already persisted, and call `async_save()` when `had_shown` is `True` and `_drive_switch(False)` did not save — preventing `cycle_started` from resurrecting on restart within 12 h when no switch record changed, while avoiding repeat writes once cleared. Extracting `_close_disabled` and using a walrus binding for `changed` in `_drive_switch` kept `LegionellaGuard` at 661 lines (`class_excess_loc 15400 <= 15400`) and `async_track_cycle` at CC 25 (`functions_cc_over_25 6 <= 6`).
- **Additional integration fixes surfaced by checks:** typed `cycle_interrupt`'s `entry` parameter as `HeatPumpOptimizerConfigEntry` (`#4476` check in `tests/doc_claims.py`), updated `README.md` store list and count (`22 -> 23`, adding `tank_memory`), regenerated `dev/audit/rounds/round4/D6/claims.{json,md}` (`123 true, 0 false, 0 stale, 2 unverifiable`), updated `tests/closures.json` for `legionella_notices.py`, `running_cycle.py`, `tank_memory.py`, and the 4 `disinfection_*.py` harnesses, and recorded 3 improved `tests/structure_budgets.json` metrics (`inherited_excess_loc 768 -> 766`, `max_class_loc 6626 -> 6623`, `module_excess_loc 19719 -> 19659`).

## Head

32a6b5352b1548b11842b19bd84642a1241e1fd3

Merged cleanly against `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`), `git merge-tree --write-tree origin/main HEAD` exits 0 (`19e7b8d84536ae9ce068c14b5d58469aa1f86887`).

## Mutation proof

Targeted mutation probes executed in temporary copies of the worktree against `PYTHONPATH=<copy>/tests/hastub python3 tests/features_dhw.py`:

- `legionella.py` `_note_peak`: `self.cycle.note_peak(tank_c, now, self.sensor_step.step_c)` -> `self.cycle.note_peak(tank_c, now, self.sensor_step.coarsest_c)`:
  - `rc=1`: `FAIL R12: _note_peak uses confirmed sensor_step.step_c, not coarsest_c, so <3 readings stall at 60 min (120 min once confirmed)  [((1, 1.0, 0.0), False, (3, 1.0), False, True)]` (`1 of 198 FEATURE CHECKS (DHW SEAM) FAILED`).
- `legionella.py` `_close_disabled`: `if not await guard._drive_switch(False) and had_shown:` -> `if False and not await guard._drive_switch(False) and had_shown:`:
  - `rc=1`: `FAIL R12: disabling legionella_cycle_active persists cleared cycle_started (no resurrection on restart) and skips repeat saves  [(True, True, 0, 0, True)]` (`1 of 198 FEATURE CHECKS (DHW SEAM) FAILED`).

## Null control

- Failing-first before fixing the two review findings (`PYTHONPATH=tests/hastub python3 tests/features_dhw.py`): `2 of 198 FEATURE CHECKS (DHW SEAM) FAILED` with the exact two failures above; after fixing both: `ALL 198 FEATURE CHECKS (DHW SEAM) PASSED`.
- Finding 1 confirmed-step arm: after 3 distinct integer readings (`step_c == 1.0`), `stalled()` stays `False` at 61 min and turns `True` at 121 min.
- Finding 2 repeat-tick arm: a second disabled `async_track_cycle()` call when `self.cycle` is already `None` performs 0 extra saves (`saves_on_clear=1`, `saves_after_idle=1`).
- Unrelated stacks excluded: `git diff --stat $(git merge-base origin/main HEAD)...HEAD -- ':(exclude)tests/mutation_ledger'` touches 46 disinfection-cycle files (plus 61 deleted stale `tests/mutation_ledger/` entries, 107 files total); `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` have 0 lines diff vs `origin/main`.

## Figures

- `git merge-base origin/main HEAD`: `5058e9d1086f91df5e33afec140ce3120f1197e2`
- `git merge-tree --write-tree origin/main HEAD`: `19e7b8d84536ae9ce068c14b5d58469aa1f86887` (exit 0)
- `PYTHONPATH=tests/hastub python3 tests/features_dhw.py`: `ALL 198 FEATURE CHECKS (DHW SEAM) PASSED` (pre-annotation commit; only `entry: Any` -> `entry: HeatPumpOptimizerConfigEntry` under `from __future__ import annotations` followed in `legionella.py`)
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 660 GUARD PIN CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1292 checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/validate.py`: `NO ISSUES`
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `class_excess_loc 15400 <= 15400`, `functions_cc_over_25 6 <= 6`, `inherited_excess_loc 766` (from `768`, `-2`), `max_class_loc 6623` (from `6626`, `-3`), `module_excess_loc 19659` (from `19719`, `-60`); all 3 gains recorded in `tests/structure_budgets.json`, zero breaches
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2498 -> 2497  +0.0006`)
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: `claims_extracted=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2`, `arch_modules_on_disk=148`, `arch_map_listed=148`, `ha_importers_unnamed=0`
- `python3 tests/closure.py selftest`: `ALL 137 closure shrink pins PASSED`
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `python3 tests/mutation_table.py --base origin/main --max 0`: `stale count: 0` (after dropping 61 stale pins)
- Translation parity check across `strings.json` and `translations/{da,de,en,fi,nb,sv}.json`: all 6 match `strings.json` (`2162` keys each, exact placeholder sets).
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `3521 line(s) added since 5058e9d1086f judged, 0 refused`
- `python3 tools/audit/seat/tmp_paths.py --check`: `tmp_paths: 0 refused, 0 stale allow entries at HEAD`
- `ruff check --select F821,F822,F823` on the 14 touched/added integration modules: `All checks passed!`

## Red checks

- `tests/translation_parity.py`: file does not exist in this repository; placeholder and key parity across `strings.json` and all 6 translation files was verified directly (2162 keys each).
- `tests/entities.py` and `tests/doc_claims.py`: both hit the 600 s local command timeout under CPU contention (`load average: 5.38-7.21`) before completing full runs. The 3 failures printed in `entities.py` before timeout (`README.md` store list/count `22 -> 23` + `tank_memory`, and `tests/closures.json` missing `legionella_notices.py`, `running_cycle.py`, `tank_memory.py`) and the 1 failure printed in `doc_claims.py` (`legionella.py:112 cycle_interrupt(entry: Any)` `#4476`) were all repaired and verified by `D6/claims.py`, the `env_drift` closure coverage assertion (`148/148`), and AST signature check (`HeatPumpOptimizerConfigEntry`); full runs remain for CI.
- `tests/mutation_table.py --base origin/main --max 0`: 0 stale pins; newly added sites remain unpinned for CI `mutation-pins`/`mutation-autofix`.
- `tests / mutation` at 32a6b5352b15: red by construction on the 215 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
