# Merge resolution: R13-LEARNER-LAWS into write door

- First parent (`refs/heads/handoff-wip/r13-write-door-joined`): `af587d87d7a325a82ed59e7513e053f143ff5c0d`
- Second parent (`refs/heads/handoff-wip/r13-learner-laws-2`): `7103de04b50fc025e2bbeb0b1e0849c5f6d9558c`
- Merge base: `f04a62f592d0c4e0d7746cb96e9c0cf3f27dd1b8`
- Joined merge commit (`refs/heads/handoff-wip/r13-learner-laws-joined`): `062c53816ef9ae011ab10dffe1b2dd861d58118d`
- `refs/heads/handoff-wip/r13-write-door-joined` re-checked before push: still `af587d87d7a325a82ed59e7513e053f143ff5c0d`.
- No new behaviour added. `git diff --stat af587d87d7a3..062c53816ef9` reports 256 files changed (2800 insertions, 856 deletions); `git diff --stat 7103de04b50f..062c53816ef9` reports 652 files changed (12469 insertions, 3908 deletions).

## Content conflicts resolved

### 1. `custom_components/heatpump_optimizer/coordinator.py` (cycle tail, after `_record_accuracy`)

- First parent (`af587d87d7a3`):
  ```python
  await _best_effort_cycle_step(lambda: day_record.async_note_cycle(self, dt_util.now()), "Day record skipped: %s", hass=self.hass)
  ```
- Second parent (`7103de04b50f`):
  ```python
  await _best_effort_cycle_step(functools.partial(  # a sample only ``fold_coupling``, behind its gates, has noted as due
      self._learned.flow_bias.coupling.async_settle, functools.partial(_await_off_loop, self.hass)), "Coupling sample skipped: %s", hass=self.hass)
  ```
- Kept and why: kept both independent `_best_effort_cycle_step` calls in sequence (`day_record.async_note_cycle`, then `self._learned.flow_bias.coupling.async_settle`). Each step owns its own failure and touches disjoint state. Verified `functools`, `day_record`, `_await_off_loop`, and `dt_util` are present in the merged module and read back both lines against both parents.

### 2. `custom_components/heatpump_optimizer/drift.py` (imports)

- First parent (`af587d87d7a3`):
  ```python
  from datetime import datetime, timedelta, timezone, tzinfo
  from functools import lru_cache
  ```
- Second parent (`7103de04b50f`):
  ```python
  from datetime import date, datetime, timedelta, timezone, tzinfo
  ```
- Kept and why: kept the union (`from datetime import date, datetime, timedelta, timezone, tzinfo` and `from functools import lru_cache`). Both `date` (used by `drift_days` handling) and `lru_cache` (used by `_parsed`) are needed by the merged module. Read back against both parents.

## Ledger-merged files

### 3. `tests/structure_budgets.json`

Resolved by the ledger merge driver and checked by `tests/structure.py` (`logs/structure.log`, rc 0):

| Key | Merge base | First parent (`af587d87d7a3`) | Second parent (`7103de04b50f`) | Merged / measured |
|---|---:|---:|---:|---:|
| `class_excess_loc` | 13920 | 13886 | 13900 | 13866 |
| `max_class_loc` | 5418 | 5347 | 5415 | 5344 |
| `inherited_excess_loc` | 496 | 415 | 496 | 415 |
| `module_excess_loc` | 16583 | 16438 | 16583 | 16438 |
| `seam_cut_total` | 302 | 273 | 302 | 273 |

`recorded_at` stayed `4a56951fdb79024aee6ab0f2222a0be2eccc716f`. Every one of the 25 budget metrics passed exact at its measured value, with none raised.

### 4. `tests/closures.json`

Resolved by the ledger merge driver: `closures.tests/harness_headers.py` merged as a set (920 entries), adding `dev/audit/harnesses/r13_learner_laws.py` and `dev/audit/harnesses/r13_learner_laws_null.py` from `7103de04b50f`.

## Auto-merged overlapping files (21 files, 25 overlapping total)

- Production (3 disjoint auto-merges):
  - `custom_components/heatpump_optimizer/entry_config.py`: `af587d87d7a3` added `parsed_key`; `7103de04b50f` added `solar_radiation_entity`.
  - `custom_components/heatpump_optimizer/quiet_windows.py`: `af587d87d7a3` changed `silent_cap_kw`, `compose`, `compose_with_silent`, `apply_config_keys`; `7103de04b50f` changed `measured_ceiling_kw`.
  - `custom_components/heatpump_optimizer/store_schema.py`: `af587d87d7a3` added `DOMAINS["day_record"]`; `7103de04b50f` updated `_ACCURACY`, `solar_aperture`, `snapshots`, `drift_days`, `bias_days`/`silent_days`.
- Docs and translations (8): `README.md`, `docs/how-it-works.md`, `custom_components/heatpump_optimizer/strings.json`, `custom_components/heatpump_optimizer/translations/{da,de,en,fi,nb,sv}.json`.
- Tests (9): `tests/dst_checks.py`, `tests/entities.py`, `tests/features.py`, `tests/features_actuation.py`, `tests/features_dhw.py`, `tests/features_model.py`, `tests/features_surface.py`, `tests/guard_pins.py`, `tests/replay.py`.
- Notice: `tests/mutation_table.py --scope changed --max 0` passed against `origin/main` (merge base `8e8e37da242c`), `af587d87d7a3`, and `7103de04b50f` with 0 unpinned sites of 13616 candidate sites.
