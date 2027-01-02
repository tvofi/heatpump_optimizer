Extend the existing cold alarm (`cold_watch.py` + `notifier.py` + `messages.py` + `issues.py`) to watch the hot-water tank beside the rooms, with no second alarm mechanism and no new setting.

- **Same path, timing, settings, and shape**: `dhw_cold` (`act_now`, `hot_water`), `dhw_cold_unwatched` (`look`, `sensors`), `dhw_cold_unread` (`look`, `sensors`) in `strings.json` and all six translations (`da`, `de`, `en`, `fi`, `nb`, `sv`), plus `README.md` Repairs leads and `docs/automations.md`. `dhw_cold` explains `plan_below_hot_water_floor`, shares `_COLD_AGAIN = (1 h, 12 h)` with `house_cold`, and uses `cold_watch.step` unchanged.
- **No false alarms**: `pump_schedule.measured_dhw_beside_floor` returns `None` when `dhw_enabled` is false or live pump mode reports `dhw_blocked=True`; `tank_memory.dhw_beside_floor` returns `None` in `MODE_OFF`; away (when not recovering) lowers the floor and passes `heat_allowed=False`; `quiet_windows.off_now` pauses the watch during Off windows; `tank_memory.direct_dhw_reading` returns `reading.ok_value` only (never held/default/planned values), raising `dhw_cold_unread` after 1 h. `dhw_windows` is not used as a gate because houses without explicit windows default to demand windows with `dhw_idle_min_temp=20.0`, which would miss a cold tank outside demand windows and reset `STALLED` at each transition.
- **What a house without a tank sensor is told**:
  - Hot water disabled (`dhw_enabled=False`): nothing is raised, and `"cold_dhw"` is omitted from the saved notifier document (byte-identical to before).
  - Hot water enabled with no direct probe (`store_probes` checks `dhw_temp_entity`, or `buffer_tank_temp_entity` on combi stores): raises `dhw_cold_unwatched` (`look`, `sensors`), no `dhw_cold`, no `dhw_cold_unread`, and no `"cold_dhw"` key in the store.
  - Hot water enabled with a probe and short Off windows (`longest_open_h < needed_h`): reports `cold_unwatched_windows` once (not duplicated when the room cold alarm already reports it).
- **What a house whose tank set-point is under 40 °C sees**:
  - Floor is `base = min(DHW_MIXED_USE_TEMP + BELOW_K, params.dhw_min_temp, params.dhw_tank_setpoint)` (`DHW_MIXED_USE_TEMP = 40.0`, `BELOW_K = 2.0`, `CLEAR_K = 0.5`).
  - Default (`setpoint=55, min=45`): `floor=42.0` -> alarms `< 40.0 °C` for `> 4 h` not rising, clears `>= 41.5 °C` (`limit="40"`, `clear="41.5"`).
  - Lower set-point or minimum (e.g. `setpoint=38, min=33`): `floor=33.0` -> alarms `< 31.0 °C`, clears `>= 32.5 °C` (`limit="31"`, `clear="32.5"`).
- **Architecture hygiene**: `HeatPumpOptimizerCoordinator.measured_dhw_beside_floor` is bare delegation to `tank_memory.dhw_beside_floor` (keeping `coord_footprint` flat at `2064`), `dhw_cold_gap` reuses `tank_memory.direct_dhw_reading`, and `_watch_reading` / `_watch_dhw_reading` / `_show_cold` call `issues.set_issue` with literal `ISSUE_*` constants.

## Head

`ff3dddf75fad9b623742c85c5bb2d04d621f2ad0` (base `04b1515cfc1898970e51d47c228030ee41f2e3e3`).

## Mutation proof

Command: `python3 -u tools/audit/seat/mutant_run.py --spec logs/mutants.json --cmd "python3 -u logs/tank_check.py"` (`rc=0`, log `logs/mutant_run.log`, rc file `logs/mutant_run.rc`):

- `SURVIVED NULL`
- `KILLED dhw_disabled_not_gated`
- `KILLED dhw_blocked_ignored`
- `KILLED dhw_away_still_alarms`
- `KILLED dhw_mode_off_not_gated`
- `KILLED dhw_store_always_written`
- `KILLED dhw_cold_limit_not_shown`
- `KILLED dhw_unread_not_watched`

## Null control

Failing checks captured on base `04b1515cfc1898970e51d47c228030ee41f2e3e3` before edits (no `.rc` file was saved for the two pre-edit captures; tracebacks are in the logs):

- `logs/failing_first_coordinator.log`: `AssertionError: missing HeatPumpOptimizerCoordinator.measured_dhw_beside_floor`.
- `logs/failing_first_features_surface.log`: `AttributeError: 'Notifier' object has no attribute '_watch_dhw_reading'`.

`mutant_run.py` also executed the automatic unedited-tree null mutant (`SURVIVED NULL`, `logs/mutant_run.log`), and the real-coordinator surface suite asserts a house without a tank produces byte-identical saved state (`logs/features_surface.log`).

## Figures

Verification runs at `ff3dddf75fad9b623742c85c5bb2d04d621f2ad0` (all `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=tests/hastub` for Python test scripts):

- `python3 -u tests/features.py` — `rc=0`, `ALL 6454 FEATURE CHECKS PASSED` (`logs/features.log`, `logs/features.rc`).
- `python3 -u tests/features_surface.py` — `rc=0`, `ALL 1658 FEATURE CHECKS (surface) PASSED` (`logs/features_surface.log`, `logs/features_surface.rc`).
- `python3 -u tests/entities.py` — `rc=0`, `ALL 3535 ENTITY CHECKS PASSED` (`logs/entities.log`, `logs/entities.rc`).
- `python3 -u tests/doc_claims.py` — `rc=0`, `ALL 493 checks PASSED` (`logs/doc_claims.log`, `logs/doc_claims.rc`).
- `python3 -u tests/structure.py` — `rc=0`, `STRUCTURE RATCHET PASSED` (`logs/structure.log`, `logs/structure.rc`; all 25 budgets flat).
- `python3 -u tests/plan_view.py` — `rc=0`, `plan reason codes, price provenance and slot energy OK` (`logs/plan_view.log`, `logs/plan_view.rc`).
- `GOLDEN_REF=04b1515cfc1898970e51d47c228030ee41f2e3e3 node tests/card_drift.mjs` — `rc=0`, `card_drift: identical in all 50 states` (`logs/card_drift.log`, `logs/card_drift.rc`).
- `python3 tools/audit/archscore/score.py --diff 04b1515cfc1898970e51d47c228030ee41f2e3e3 HEAD` — `rc=0`, `Architecture score: dS +0.0000 NULL` (`logs/archscore.log`, `logs/archscore.rc`).
- `python3 -I tools/audit/seat/tmp_paths.py --check` — `rc=0`, `0 refused, 0 stale allow entries at HEAD` (`logs/tmp_paths.log`, `logs/tmp_paths.rc`).

## Red checks

Resolved during this branch before the final head (logs kept for traceability):

- `logs/doc_claims_before_readme.log` (`rc=1`, 492/493): `check_surface_coverage` flagged missing `README.md` Repairs bold leads for `dhw_cold`, `dhw_cold_unwatched`, and `dhw_cold_unread`. Fixed by adding all three leads under `README.md` Repairs; `doc_claims.py` now passes 493/493 (`rc=0`).
- `logs/entities_before_notifier_fix.log` (`rc=1`, 3532/3535): P2 owners (`dhw_enabled`) flagged `notifier.py:327` in `dhw_cold_gap` (plus its null-control arm), and the repair-issue class pin flagged dynamic `issue_id` at `notifier.py:658,685`. Fixed by reusing `tank_memory.direct_dhw_reading` in `dhw_cold_gap` and passing literal `ISSUE_*` constants to every `issues.set_issue` call; `entities.py` now passes 3535/3535 (`rc=0`).
- Earlier `archscore` run on pre-amend commit flagged `coord_footprint 2064->2068` (`-0.0028`) and `2064->2065` (`-0.0007`). Fixed by moving logic to `tank_memory.dhw_beside_floor` and keeping `_capacity_tariff`'s two plumbing bindings; `archscore` is now `dS +0.0000 NULL` (`rc=0`).

At `ff3dddf75fad9b623742c85c5bb2d04d621f2ad0`: none.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
