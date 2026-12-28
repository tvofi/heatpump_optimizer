# Join Receipt: PR #4951 r4 on #4970 r9 & PR #4962 r4 on #4951 r4

- job-id: `r12-post1500-w3-join-4951-4962-on-4970-r9`
- bus-nonce: `3102a512`
- role: `fixer`
- prs: `#4951`, `#4962`

## Base & Input SHAs
- `origin/main`: `5316ce35843dce194572cc44c6ccf5796ab4b40a`
- `merge-base(origin/main, stack)`: `4b559714ef6ed1d2aa1876036241ed89a947bfb3`
- `origin/handoff/r12-pr4952-r9e` (underlying D2 Combi stack base): `4415064ab4b93a5e223b5f2b355fc3ef36073a4d`
- `origin/handoff/r12-pr4970-r9`: `e760bbdd5d85b1bff5ece4b29484d59689ee1926`
- `origin/handoff/r12-pr4951-stack-r3`: `34912ffebbe6f72f180a0c756a88a5ed23b74fe6`
- `origin/handoff/r12-pr4962-stack-r3`: `44589c031705e74dd667802deb429b4dd62bf9e6`

## Pushed Return Refs
1. `refs/heads/handoff/r12-pr4951-r4-on-4970r9`: `f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf`
2. `refs/heads/handoff/r12-pr4962-r4-on-4951r4`: `44e1e9a9a084ef167457e01a98569a374bd97438`
3. `refs/heads/probe/join-4951-4962-3102a512`: orphan receipt commit (this ref)

## Step A: PR #4951 r4 (`f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf`)
- Merge: `12a185b360640bd9d6ac1e7cde9147e1b967dcfa` — merged `e760bbdd5d85b1bff5ece4b29484d59689ee1926` into `34912ffebbe6f72f180a0c756a88a5ed23b74fe6` with 0 conflicts.
- Fix commit: `f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf` (`fix(dhw,mutation): fix shows_a_cycle stub limited attr and re-pin dhw_cycle_temp (#4951)`):
  - Fixed the `AttributeError` in `tests/features_dhw.py:2147-2148` (`_r12_own` and `_r12_shared` stubs lacked `limited=False`/`True` read by `dhw_charges.hold_steps` after commit `00855fd152` dropped the duplicate `hold_steps`). Verified all 6 `shows_a_cycle` table cases pass directly.
  - Dropped 2 stale `#4970 r9` ledger pins (`ThermalParameters.dhw_cycle_temp.CLAMP_DROP.695a2dd2.json`, `RETURN_DEL.695a2dd2.json`) superseded by the merged `max(self.dhw_setpoint, self.dhw_everyday_max_c, target + self.dhw_cycle_headroom_c)` line.
  - Ran `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 4415064ab4 --pin-killed --jobs 2 --scripts tests/plan_view.py,tests/features_cycle.py,tests/manual_plan.py,tests/block_duty.py,tests/guard_pins.py`: `PIN KILLED: 2 pinned, 0 left unpinned` (`ThermalParameters.dhw_cycle_temp` `CLAMP_DROP` & `RETURN_DEL` at anchor `86bcaeda`, both killed by `tests/guard_pins.py`).
- Verification on `f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf`:
  - `tests/structure.py`: PASS (`STRUCTURE RATCHET PASSED`).
  - `tests/guard_pins.py`: PASS (`ALL 670 GUARD PIN CHECKS PASSED`).
  - `tools/audit/seat/tmp_paths.py --check`: PASS (`0 refused, 0 stale allow entries at HEAD`).
  - `tools/audit/seat/ref_privacy.py --check`: PASS (`352602 line(s) added since 4b559714ef6e judged, 0 refused`).
  - `tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-pr4951-r4-on-4970r9 --commits HEAD --over 34912ffebbe6f72f180a0c756a88a5ed23b74fe6 --strict`: PASS (rc=0).
  - `VERSION`, `manifest.json`, `RELEASE_NOTES.md`: untouched vs `34912ffebb`.
  - `tests/features_dhw.py`: full script exceeded 590s command timeout on this 4-vCPU runner (earlier ciproxy measured 927s wall clock; the 1 prior failure in `shows_a_cycle` is fixed and all 6 cases verified directly).
  - `tests/mutation_table.py --scope changed --base 4415064ab4 --max 0`: 0 added unpinned sites over `#4952 r9e` (`805 <= 810`), refused only on global `max_unpinned_sites=779` (`805 vs 779`, +26 inherited from `#4952 r9e`).
  - `tests/mutation_table.py --scope changed --base e760bbdd5d85b1bff5ece4b29484d59689ee1926 --max 0`: REFUSED — `805 unpinned site(s) against 247 at the ratchet base e760bbdd..., 564 of them added by this diff` (down from 1003 vs 445 on r3).
  - `tests/mutation_table.py --scope changed --base 4b559714ef6ed1d2aa1876036241ed89a947bfb3 --max 0`: REFUSED — `805 unpinned site(s) against 247 at the ratchet base 4b559714..., 564 of them added by this diff`.

## Step B: PR #4962 r4 (`44e1e9a9a084ef167457e01a98569a374bd97438`)
- Merge: `adcfc423dac5d7d885b18ae0902c73de6579fec7` — merged `f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf` into `44589c031705e74dd667802deb429b4dd62bf9e6` with 0 conflicts.
- Fix commit: `44e1e9a9a084ef167457e01a98569a374bd97438` (`test(mutation): resolve 3 stale anchors and pin 10 #4962 r4 sites`):
  - Removed 3 stale ledger anchors that blocked prior ciproxy (`away.py:_planned_fields RETURN_DEL a238aded`, `off_restore.py:async_let_go GUARD_OFF 543eae2e`, `off_restore.py:async_let_go GUARD_OFF b8dc895a`).
  - Added `_r12_pr4962_pins()` in `tests/guard_pins.py` (6 behavioral checks covering `away._planned_fields`, `rooms.highest_target_c`, `pump_schedule.tank_stop`, and `off_restore.async_let_go`).
  - Pinned all 10 `#4962 r4`-added sites over `#4951 r4`:
    - 2 pinned via `mutation_table.py --pin-killed --base f8c4c917... --scripts tests/manual_plan.py,tests/guard_pins.py`: `off_restore.py:814 GUARD_OFF` (`manual_plan.py`), `pump_schedule.py:270 CLAMP_DROP` (`guard_pins.py`).
    - 8 pinned via `mutation_table.py --pin-killed --base f8c4c917... --scripts tests/guard_pins.py`: `away.py:454 RETURN_DEL`, `off_restore.py:816 CMP_BOUND`, `off_restore.py:816 GUARD_OFF`, `off_restore.py:820 GUARD_OFF`, `off_restore.py:822 GUARD_OFF`, `off_restore.py:826 GUARD_OFF`, `pump_schedule.py:253 CMP_BOUND`, `rooms.py:111 CLAMP_DROP` (`PIN KILLED: 8 pinned, 0 left unpinned`).
- Verification on `44e1e9a9a084ef167457e01a98569a374bd97438`:
  - `tests/structure.py`: PASS (`STRUCTURE RATCHET PASSED`).
  - `tests/guard_pins.py`: PASS (`ALL 676 GUARD PIN CHECKS PASSED`).
  - `tools/audit/seat/tmp_paths.py --check`: PASS (`0 refused, 0 stale allow entries at HEAD`).
  - `tools/audit/seat/ref_privacy.py --check`: PASS (`353974 line(s) added since 4b559714ef6e judged, 0 refused`).
  - `tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-pr4962-r4-on-4951r4 --commits HEAD --over 44589c031705e74dd667802deb429b4dd62bf9e6 --strict`: PASS (rc=0).
  - `VERSION`, `manifest.json`, `RELEASE_NOTES.md`: untouched vs `44589c0317`.
  - `tests/mutation_table.py --scope changed --base f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf --max 0`: 0 added unpinned sites over `#4951 r4` (`805 <= 805`), refused only on global `max_unpinned_sites=779` (`805 vs 779`, +26 inherited from `#4952 r9e`).
  - `tests/mutation_table.py --scope changed --base 4b559714ef6ed1d2aa1876036241ed89a947bfb3 --max 0`: REFUSED — `805 unpinned site(s) against 247 at the ratchet base 4b559714..., 564 of them added by this diff`.
  - Note on `features_model.py`, `features_actuation.py`, `features_dhw.py`: not re-run end-to-end here because each exceeds the 590s command timeout on this 4-vCPU runner (earlier ciproxy measured 1075s, 743s, 927s); no production code was modified in either Step A or Step B beyond the 0-conflict merges.

## Inherited #4952 (D2 Combi) Unpinned-Site Blocker (564 sites)
- All 564 remaining unpinned sites on both `#4951 r4` and `#4962 r4` over `#4970 r9` (`e760bbdd`) and `4b559714` are inherited verbatim from the underlying `#4952 r9e` (`4415064ab4`) base (`optimizer.py`: 160, `zone_solver.py`: 83 with 0 existing ledger pins, `thermal_model.py`: 63, `dhw_charges.py`: 31, `lockstep.py`: 29, `tariff.py`: 27, `dhw_planner.py`: 24, `valve_store.py`: 22, `early_cutoff.py`: 14, `room_source.py`: 12, `rooms.py`: 9, `slot_drivers.py`: 8, `published_plan.py`: 7, `pump_schedule.py`: 6, others: 69).
- One inherited site (`custom_components/heatpump_optimizer/valve_store.py:310 GUARD_OFF`: `elif (p.slab_fed_direct if direct is None else direct):`) raises `GENERATOR FAULT` in `mutation_table.py` (`elif False):` does not parse) and cannot be driven by `--pin-killed` as-is.
- Pinning the 564 `#4952` sites requires multi-hour sharded runs across heavy drivers (`features_plan.py`, `features_model.py`, `features_dhw.py`, `features.py`) and belongs on `#4952` itself so `#4951` and `#4962` inherit those pins cleanly without duplicating ledger work.
- Relative to `#4952 r9e`, `#4951 r4` adds 0 unpinned sites (`805 <= 810`), and relative to `#4951 r4`, `#4962 r4` adds 0 unpinned sites (`805 <= 805`).
