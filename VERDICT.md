Fix review: request-changes 6a407a5f0d3ff32e03dae940ebb25a958358d17a

# Second Independent Adversarial Review: R13-NOTICES

Reviewed head: `6a407a5f0d3ff32e03dae940ebb25a958358d17a`
Branch base vs `origin/main`: `4a56951fdb79024aee6ab0f2222a0be2eccc716f`
Current `origin/main`: `5d4513b465e22e06619aaa85cc5be2b5debe917a`
Seat: second independent adversarial reviewer (no seat id in this environment; no builder conversation or prior review read).

Verified clean:
- Finder harness `dev/audit/harnesses/notice_lifecycle.py` matches all expected numbers (`logs/01-notice-lifecycle-base.log`, `logs/02-notice-lifecycle-head.log`): `unload_deletes 0/4`, `removal_left 0/6`, `feature_off_left 0/3`, `overwritten 0/1`, `dhw_off_writes_offered 0/1`, controls `raised=6`, `stands_on=5`, `dhw_on_writes_offered=1`.
- `VERSION`, `manifest.json`, and `RELEASE_NOTES.md`: untouched (`logs/06-git-checks.log`).
- Golden diffs (`tests/golden/coord_{grid_fee,minimal,pv_forecast_sensor,two_zone}.json`): only the 9 DHW-off leaves (`dhw_hold_hours`, `dhw_legionella_cycle_active`, `dhw_next_window_in_hours`, `dhw_windows`), all 4 claimed in `tests/golden/claimed_drift.txt`.
- Translation parity: all 6 languages (`da`, `de`, `en`, `fi`, `nb`, `sv`) match `strings.json` `issues` keys (`logs/05-targeted-checks.log`). `sv.json:3008` `"Optimeraren aktiv"` aligns with the switch's actual Swedish name at `sv.json:3599`; `fi.json:2972` fixes phrasing.
- `setpoint_check._dhw` gates on `params.dhw_enabled`; `issues.settle` keeps notices while `store.keeps_document()` is `True` (`logs/05-targeted-checks.log`); `RunningCycle.bound` and `ArbiterState.waiting` clamp backward clock jumps cleanly (`logs/04-repro-head.log`).
- `legionella.py:422` (`judge_handed`) is inside `try:` and `QuarantiningStore.async_load()` raises on downgrade, `NotImplementedError`, cancellation, and read exceptions, so unread stores do not falsely clear handed notices.
- `solve_gate.async_publish_solved` is called from `_actuate_plan()`, which runs in `MODE_OFF` as well, clearing `no_plan_after_start`.
- Both detached worktrees left clean.

## Blocking Findings

Every logic finding below is reproduced by `repro_notices.py` at head (`logs/04-repro-head.log`) vs base (`logs/03-repro-base.log`), where `adopt`, `withdraw`, `settle`, `notice_id`, and `Finding` do not exist.

1. **`issues.adopt()` permanently drops unscoped persistent notices for disabled entries** (`blocked 6a407a5f0d3ff32e03dae940ebb25a958358d17a logic: adopt-drops-disabled-entry-notices`)
   - Where: `custom_components/heatpump_optimizer/issues.py:372-385`.
   - Mechanism: When entry A is disabled (`disabled_by is not None`) and entry B is enabled, `adopt()` hands v12.0.1 unscoped persistent notices (`_UNSCOPED` and `dhw_disinfection_switch_lost_*`) only to B and then calls `clear_issue(hass, issue_id)`, deleting the unscoped original. Once B's stores show the condition does not apply to B, `settle()` (or `judge_handed()`) clears B's copy. Re-enabling A later loses A's persistent notice permanently.
   - Reproduced in `logs/04-repro-head.log`: `[N1] adopt w/ disabled A & enabled B -> after_adopt=['cop_degradation_entry_b'] after_B_settle=[]`.
   - Fix direction: either hand persistent unscoped notices to disabled entries too (so each keeps its copy until it loads and settles it) or avoid deleting the unscoped original until no disabled entry remains un-adopted.

2. **`issues.adopt()` erases `dismissed_version` on non-persistent dismissed notices and copies deleted entries' dismissed notices onto live entries** (`blocked 6a407a5f0d3ff32e03dae940ebb25a958358d17a logic: adopt-clobbers-dismissed-and-deleted-entries`)
   - Where: `custom_components/heatpump_optimizer/issues.py:372-401`.
   - Mechanism:
     - `[N2a]` `scoped` only lists *current* entries (`hass.config_entries.async_entries(DOMAIN)`), so an inactive dismissed row left by a deleted entry (e.g., `setup_check_tank_level_dhw_12345678_deleted_entry`) passes `not issue_id.endswith(scoped)` and is handed over to every enabled live entry as `setup_check_tank_level_dhw_12345678_deleted_entry_live_entry` (with `active=True`, ignored), deleting the original.
     - `[N2b]` For an inactive dismissed non-persistent v12.0.1 notice (e.g., `price_feed_stale`, `dhw_legionella_overdue`, `pump_fault_hold`, `floor_return_silent`), `adopt()` re-creates it with `is_persistent=False`, calls `async_ignore_issue(..., True)`, and marks `_STANDING[...] = False`. At the end of Cycle 1, `settle()` -> `clear_unraised()` calls `clear_issue()` -> `ir.async_delete_issue()`, which deletes `dismissed_version`. When the condition recurs later, the user's dismissal is lost (`after_recur_ignored=False`).
   - Reproduced in `logs/04-repro-head.log` (`[N2a]`, `[N2b]`).
   - Fix direction: exclude already-scoped ids from unknown/deleted entries (e.g., known prefixes like `setup_check_`, `store_version_`), and do not run `clear_unraised()` deletion on an adopted inactive dismissed row before the condition recurs (or only adopt non-persistent dismissed rows if kept inactive / preserved outside `_STANDING` deletion).

3. **`issues.withdraw()` substring check collides across entry IDs and leaks `_HANDED`** (`blocked 6a407a5f0d3ff32e03dae940ebb25a958358d17a logic: withdraw-substring-collision`)
   - Where: `custom_components/heatpump_optimizer/issues.py:52, 349-353`.
   - Mechanism: `f"_{entry_id}_" in f"{issue_id}_"` deletes another entry's notices whenever one `entry_id` appears as a prefix/segment of another (`"home"` deletes `solve_failures_home_2` and `store_version_heatpump_optimizer_home_2_learned`). `withdraw()` also never removes entries for the deleted `entry_id` from `_HANDED`.
   - Reproduced in `logs/04-repro-head.log`: `[N3] withdraw('home') -> remaining=[] handed_left=['dhw_legionella_unreachable_home']`.
   - Fix direction: match `issue_id.endswith(f"_{entry_id}")` or explicit `store_version_{DOMAIN}_{entry_id}_` prefix (and clean matching `_HANDED` keys).

4. **Merge conflicts against `origin/main` (`5d4513b465e22e06619aaa85cc5be2eccc716f`)** (`blocked 6a407a5f0d3ff32e03dae940ebb25a958358d17a conflict: merge-tree`)
   - `git merge-tree --write-tree origin/main HEAD` reports 8 conflicting files (`logs/06-git-checks.log`):
     - `custom_components/heatpump_optimizer/__init__.py`
     - `tests/closures.json`
     - `tests/golden/claimed_drift.txt`
     - `tests/golden/coord_grid_fee.json`
     - `tests/golden/coord_minimal.json`
     - `tests/golden/coord_pv_forecast_sensor.json`
     - `tests/golden/coord_two_zone.json`
     - `tests/structure_budgets.json`

## Notes (non-blocking)

- `Note: logic: FloorReturnWatch.handle() drops a standing floor_return_silent across reload when data.get("input_problems") is None` (`issues.py:237`, reproduced `[N5]`): returns early without calling `keep()`, so `settle()` clears it even though `input_problems` was absent on that payload. Carry: R13-NOTICES
- `Note: logic: clock setback bypasses cooldown in power_guard.throttled() and whatif.limited_answer()` (`power_guard.py:130`, `whatif.py:178`, reproduced `[N6]`): with `now = last - 1s`, `throttled` returns `False` and `limited_answer` returns `None` (unlike `arbiter_record.waiting()`, `running_cycle.bound()`, `coordinator._command_frequency()`, and the other `not_ahead` sites). Confirm whether one unthrottled call after a setback is intended or switch to `not_ahead`. Carry: R13-NOTICES
- `Note: docs-dev: issues.note_shortened() docstring contradicts reload behavior` (`issues.py:473-481`, reproduced `[N7]`): docstring says "Not kept over a restart, which counts anew", while `else: keep(...)` keeps `solve_shortened` over a reload whenever `1 <= in_a_row < 48`. Clarify reload vs restart in the docstring (or drop `keep`). Carry: R13-NOTICES
- `Note: logic: arbiter_record.judge_ignored() keeps resolved pump_write_ignored when a different slot is retrying` (`arbiter_record.py:342`, reproduced `[N8]`): `and not held.retry` delays clearing `number.space`'s notice while `mode` is retrying. Carry: R13-NOTICES
- `Note: logic: _check_pump_mode_expired() keeps old pump_mode_unreadable text after changing heat_pump_mode_entity before first read` (`coordinator.py:3748-3751`) and `supply_hold.return_heating()` keeps old `kept_<mode>` text if live cooling mode changed across reload (`supply_hold.py:283`). Carry: R13-NOTICES
- `Note: harness: notice_lifecycle.py:184 reads /proc/vmstat unconditionally`, raising `FileNotFoundError` off Linux after printing all `RESULT` lines (`logs/01-notice-lifecycle-base.log`, `logs/02-notice-lifecycle-head.log`). Carry: R13-NOTICES

Docs: repair notices scoped per entry, kept over reload and cleared on removal/feature-off, README lists dhw_legionella_unreachable and drops retired return_sensor_shared/floor_return_implausible bullets, docs/architecture.md updates issues.py summary | dhw_legionella_unreachable, floor_return_silent, same sensor, far warmer, Optimeraren aktiv | none (README removals match retired IDs in setup_history.py:325; sv.json matches sv.json:3599)

## What was run

- `dev/audit/harnesses/notice_lifecycle.py` on base (`4a56951fdb79024aee6ab0f2222a0be2eccc716f`) and head (`6a407a5f0d3ff32e03dae940ebb25a958358d17a`) -> both printed all expected `RESULT` lines, then exited 1 on Linux-only `/proc/vmstat` (`logs/01-notice-lifecycle-base.log`, `logs/02-notice-lifecycle-head.log`).
- `repro_notices.py base` at `4a56951fdb79024aee6ab0f2222a0be2eccc716f` -> exit 0 (`logs/03-repro-base.log`).
- `repro_notices.py head` at `6a407a5f0d3ff32e03dae940ebb25a958358d17a` -> exit 0 (`logs/04-repro-head.log`): reproduces N1, N2a, N2b, N3, N5, N6, N7, N8, plus sanity checks on `RunningCycle.bound` and `ArbiterState.waiting`.
- Targeted checks on `setpoint_check._dhw(dhw_enabled)`, `issues.settle(store.keeps_document())`, and 6-language `issues` key parity -> exit 0 (`logs/05-targeted-checks.log`).
- `git diff` on `VERSION`/`manifest.json`/`RELEASE_NOTES.md`, `git merge-tree --write-tree origin/main HEAD`, `claimed_drift.txt` diff, and clean-worktree status -> exit 0 (`logs/06-git-checks.log`).

## What was not run

- `dev/audit/harnesses/r13_notice_house_null.py` (spawns multi-process solver sweeps; skipped to keep local Mac checks small and focused).
- Full `tests/features_surface.py`, `tests/features.py`, `tests/features_dhw.py`, `tests/entities.py`, `tests/ha_contract.py`, `tests/doc_claims.py`, scoped gate, mutation driver, `env_drift.py`, and CI checks (not loaded on `hpo-burst`).
- `tools/audit/seat/loop_ledger.py --propose-cause` (known shallow clone in review environment).
