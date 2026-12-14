Fix review: merge c286899d67e56ef6b14bd6519c9af4fa8d4e2e6a

bus-nonce: ff31a6ede8da6ab4a996c5257bee5069
Round: 1

Verified PR #4287 (`fix/r11-fixture-placeholders`) adversarially from a detached worktree at `c286899d67e56ef6b14bd6519c9af4fa8d4e2e6a` (merge base `68501a2054e48a4d479fad2c41ff25f5ce6fa13e` against `origin/main` `41015b806c54db1669df30722ff1dbfefd7dd947`). Role contract diff is empty; three-dot merge tree is clean (`d0c9326cc2f4352ba1aa89e398020d1df2c907cb`). No production logic changed under `custom_components/` (docstrings and comments only; `archscore` `+0.0000 NULL`; `mutation_table` empty pool).

## Notes (non-blocking)

- Note: test-gap: `tests/replay.py:cut_day_checks` has no `t <= start` or `t < start` away event in `_week_doc()`, so `tools/replay/cut_day.py:64 CONST_SWAP` (`max(0, ...)` -> `max(1, ...)`), `tools/replay/cut_day.py:132 LINE_REVERT`, and `tools/replay/cut_day.py:132 CONST_SWAP` survived `cut_day_checks`; synthetic `t < start` probe confirmed `cut_day.py` runtime output at HEAD is exact UTC `start` (`2026-10-29T23:00:00+00:00`), and `reloads()` uses `sorted(...)` instead of `sorted({...})` so multi-minute outages emit duplicate grid timestamps (matching pre-PR multi-minute reload behavior in `run_fixture`); Carry: dismissed: offline fixture-slicing tool behaves correctly at HEAD and test hardening can ride future replay work.
- Note: harness-stale: `dev/audit/harnesses/r10_replay_real_day_mutants.py:158-160` still matches the pre-grid timestamps `2026-10-30T15:42:54.058467+00:00` / `2026-10-30T18:39:25.778625+00:00` after updating `OWNER` to `tests/replay/install-away.json` (that historical round-10 harness also failed its `null` control at merge base due to missing `.github/workflows` and stale `export.py` patterns); Carry: dismissed: historical round-10 harness already non-functional at merge base.
- Note: root-cause-unrecorded: `tests / replay` (`151671388245` at `c286899d67e56ef6b14bd6519c9af4fa8d4e2e6a`) failed 1 of 216 checks on untouched `synthetic-dhw-only.json: cycle_cost` (`loop_cpu_ratio 0.1639` over budget `0.1527`), while `install-away.json` (`16 cycles over 85 entities`) and all 215 other checks passed and `gate` (`151688172489`) completed `success`; `tests / replay` itself is the runner-timed check (no cheaper local predictor for shared-runner CPU noise); Carry: dismissed: shared-runner CPU flake on untouched synthetic fixture, gate green.
- Note: owner-review: `dev/governance/decisions/0012-process-diet-and-round-cadence.md:43` replaces an install-specific phrase with neutral wording (no behavioral change to seat obligations) and `RELEASE_NOTES.md:146` edits a historical `#4245` bullet without touching any version heading, `VERSION`, `manifest.json`, or claim files; owner code-owner review remains required on GitHub (`reviewDecision: REVIEW_REQUIRED`); Carry: dismissed: disclosed in PR body and enforced by code-owner branch protection.

## Verification summary

RESULT archscore=0.0000
RESULT mutation_table_empty_pool=0
RESULT mutant_probes_killed=10_of_13_cut_day_survivors=3
RESULT ref_privacy_checks=134_self_test=0_refused
RESULT card_drift_states_identical=50
RESULT replay_controls=44_sanitiser=139_install_away_60m_offenders=0
RESULT ci_gate=success_ci_replay_install_away=pass
