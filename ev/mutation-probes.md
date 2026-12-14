# Targeted mutation probes at c286899d67e56ef6b14bd6519c9af4fa8d4e2e6a

- `tests/mutation_table.py --scope changed --base origin/main`: `475 unpinned site(s) of 9472 candidate sites, 475 at the ratchet base 68501a2054e48a4d479fad2c41ff25f5ce6fa13e; the ledger agrees with the deterministic inventory`, `MUTATION TABLE -- scope changed: 3 production file(s) whose code this diff adds or modifies`, `no mutant is both generatable and drivable`, `MUTATION TABLE PASSED (empty pool)`.
- `mutant_run.py --probe --diff 68501a2054e48a4d479fad2c41ff25f5ce6fa13e...HEAD --mutant "tools/audit/seat/ref_privacy.py:707 GUARD_OFF" --cmd "python3 -I tools/audit/seat/ref_privacy.py --self-test"`:
  `PROOF tools/audit/seat/ref_privacy.py:707 GUARD_OFF: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit`
- `mutant_run.py --probe` (`conf_keys_drops_building_era` in `custom_components/heatpump_optimizer/replay_doc.py` vs `tests/debug_collect.py`):
  `PROOF conf_keys_drops_building_era: killed by tests/debug_collect.py, which the diff changed; green on the head and on an inert edit`
- `mutant_run.py --probe` (`fixture_identity_date_arm_off`, `fixture_identity_loc_arm_off`, `fixture_identity_answers_arm_off` in `tests/replay.py` vs `replay.sanitiser_checks`):
  All 3 reported `PROOF ... killed by tests/replay.py, which the diff changed; green on the head and on an inert edit`.
- `mutant_run.py --probe` on `tools/replay/cut_day.py` vs `replay.cut_day_checks`:
  - `PROOF tools/replay/cut_day.py:63 STMT_DEL`
  - `PROOF tools/replay/cut_day.py:64 RETURN_DEL`
  - `PROOF tools/replay/cut_day.py:134 LINE_REVERT`
  - `PROOF tools/replay/cut_day.py:134 CONST_SWAP`
  - `PROOF tools/replay/cut_day.py:154 LINE_REVERT`
  - `NON-BLOCKING GAP`: `tools/replay/cut_day.py:64 CONST_SWAP` (`max(0, ...)` -> `max(1, ...)`), `tools/replay/cut_day.py:132 LINE_REVERT`, and `tools/replay/cut_day.py:132 CONST_SWAP` did not fail `cut_day_checks` because `_week_doc()` lacks an away event at `t <= start`.
  - Direct synthetic edge-case probes on `cut_day.cut()`:
    - Pre-start away active across window boundary -> `[['2026-10-29T23:00:00+00:00', True, '2026-11-02T08:00:00+00:00'], ['2026-10-30T10:30:00+00:00', False, None]]` (exact UTC `start`).
    - Two consecutive unavailable minutes inside one 15-min bucket -> `['2026-10-30T09:15:00+00:00', '2026-10-30T09:15:00+00:00']` (duplicate grid timestamp; pre-PR also emitted two entries on a 2-minute outage).
