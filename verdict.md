Fix review: blocked 081f855e0a40e52d05b67678c54659269b6fe262 conflict: git merge-tree --write-tree origin/main 081f855e0a40e52d05b67678c54659269b6fe262 exits 1 with CONFLICT (content) in tools/ci/selftest_closures.json

Round: 2

## Block

- `081f855e0a40e52d05b67678c54659269b6fe262` merged `d8f38327b87267b91f14ac81d5583ce166e986e0`, which is now behind `origin/main` (`aa618b5ad1461b66b60f3ced11609eff1dbfab0d`, after PRs `#4943`, `#4944`, and `#4946`). `git merge-tree --write-tree origin/main 081f855e0a40e52d05b67678c54659269b6fe262` exits `1` with `CONFLICT (content): Merge conflict in tools/ci/selftest_closures.json` (step `ci-predictor`: `origin/main` added/removed measured reads from `#4944`/`#4946`, while `HEAD` added 17 `tools/audit/classes/*.py` entries).
- Because `081f855e0a40` still carries the pre-`#4944` tools batch, `d8f38327b872...081f855e0a40` spans 237 files (2,706 insertions, 1,978 deletions): 172 files are now byte-identical on `origin/main`, 59 files are `HEAD`-only, and 6 files diverge from `origin/main` (`tests/arch_score.py`, `tools/audit/archscore/ABOUT.md`, `tools/audit/archscore/metrics/common.py`, `tools/audit/seat/INSTRUMENTS.md`, `tools/audit/seat/instruments/beatd.py.md`, `tools/ci/selftest_closures.json`). Merging or rebasing onto `origin/main` (`aa618b5ad146`) resolves the conflict and drops the redundant `#4944` delta.

## Round-1 disposition (5b01ee5306c5)

- Conflict in `tools/ci/selftest_closures.json`: still open (re-introduced by `origin/main` advancing from `d8f38327b872` to `aa618b5ad146` after `081f855e0a40` merged `d8f38327b872`).
- `tests/golden/card_claimed_drift.txt` and `tests/golden/claimed_drift.txt`: resolved (both unchanged in `d8f38327b872...081f855e0a40` and `origin/main...081f855e0a40`).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `*_budgets.json`: unchanged.
- `RELEASE_NOTES.md`: top heading `## v11.3.1` is untouched; 10 insertions / 10 deletions edit historical entries (`v11.0.2`, `v11.0.0`, `v10.4.11`, `v10.4.2`, `v10.2.6`, `v10.2.5`, `#3998`). Verified: `v10.2.6` (`a08cade3091d`) contains 11 first-parent merges since `v10.2.5` (`53a7d0b2c437`), excluding `#4207` (`30fe9f9428ff`); `dhw_approach.py` caps at `LEG_MIN_MAX_MINUTES = PLAN_STEP_MINUTES` (`plan_step.py:26`, `15`).

## Notes

- Note: carry: `handoff-wip/r12-text-dev-docs-body` (`dd347ff6b11e0cc7d5f5eb462fffb45db102ebf0`) carries `REFUSAL` (`body_push: REFUSED BODY-LINT`): `carry_audit` refused `BAD-DEST` because `R12-CLASS-CLOSE-GOV` is not a group in `origin/handoff/audit-r11-roster` (`15aa12f44c`, 2 bad destinations). `BODY.md` also still cites the older merge base (`d8f38327b8`) rather than `origin/main` (`aa618b5ad146`). Re-route or register the carry destination and re-run `body_push.sh` after merging `origin/main`.
- Note: docs-accuracy: `RELEASE_NOTES.md:1091` (`#3998`) changes `a restored boost is held to two hours` to `a restored block is held to two hours`; `boost.py:755-765,835-840` applies the same two-hour fallback (`_restored_length`) to both boosts (`_BOOST_WINDOW`) and blocks (`_BLOCK_LEAD`).
- Note: docs-accuracy: `tools/audit/archscore/ABOUT.md` pins `common.py:263`, while `origin/main` also modified `tools/audit/archscore/metrics/common.py` in `#4944`; re-check that line pin after merging `origin/main`.
- Note: policy-approval: 45 files under `CLAUDE.md`, `.claude/`, `.cursor/`, `.agents/`, `.github/`, and `dev/governance/` are modified; the owner's approving GitHub review is required before merge.
- Note: light-seat: `python3 tests/entities.py` exits `1` without `PYTHONPATH=tests/hastub` (`ModuleNotFoundError: No module named 'homeassistant'`); `tests/closures_recorded/tests/entities.py.json` records `4064.8s`, so full execution is omitted under the light-seat constraint.

## Evidence

- `git diff d8f38327b872...origin/main -- dev/governance/roles/`: empty (`fix-review.md` matches `origin/main`).
- `git merge-tree --write-tree origin/main 081f855e0a40e52d05b67678c54659269b6fe262`: exit `1`, `CONFLICT (content): Merge conflict in tools/ci/selftest_closures.json` (`steps.ci-predictor`; `tests/closures.json`, `tests/case_closures.json`, and `tests/closures_recorded/tests/features_surface.py.json` auto-resolved by `LEDGER-MERGE`).
- `node tools/policy/policy_lint.mjs --verdict-class conflict`: exit `0`.
- `node tools/policy/policy_lint.mjs`: exit `0` (`TOTAL: 0 error(s) across 58 policy file(s)`, `KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`).
- `node tools/policy/policy_lint.mjs --budgets`: exit `0` (all 58 per-file caps and all 5 aggregate caps within limit).
- `node tools/policy/brief_lint.mjs`: exit `0` (`TOTAL: 0 error(s) across 43 file(s)`, `CARRY: 42 carry file(s)`, acceptance fixtures ok).
- `node tools/policy/rules_sync.mjs --check`: exit `0` (`RULES-SYNC ok: every generated rule is the generated form of its source`).
- `node tools/policy/fragments_sync.mjs --check`: exit `0` (`FRAGMENTS ok: 13 canonical fragment(s) ... match every copy across 3 script(s)`).
- `node tools/policy/check-wave-script.mjs`: exit `0` (`329 passed, 0 failed`).
- `python3 tools/audit/seat/selftest_wiring.py --check`: exit `0` (`182 self-testing, 182 wired, 0 unwired`, `5 control(s) that need a run line, 0 without one`, `0 index gap(s)`).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: exit `0` (`claims hygiene: origin/main ok`).
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-text-dev-docs --commits 081f855e0a40e52d05b67678c54659269b6fe262 --over d8f38327b87267b91f14ac81d5583ce166e986e0`: exit `0`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: exit `0` (`38 file(s) with a push site, 14 guarded, 1948 line(s) added since d8f38327b872 judged, 0 refused`).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: exit `0` (`0 refused, 0 stale allow entries at HEAD, ledger lines added since d8f38327b872`).
- `git diff --check d8f38327b87267b91f14ac81d5583ce166e986e0...081f855e0a40e52d05b67678c54659269b6fe262`: exit `0`.
- Added-file check: 0 added files in `6e011d7b03e..a98364af361`, and 0 added files in `d8f38327b872...081f855e0a40` absent from `origin/main`.
- Spot checks: all 6 deleted `.github/CODEOWNERS` paths are absent at `HEAD`; `tools/audit/fold_ledger.py` defines `rule_yield` (line 543) and CLI choice `yield` (line 1261); `tools/audit/seat/session_yield.py` exists; `CLAUDE.md` `D7 (decision 0015)` matches `dev/governance/decisions/0018-objective-function.md:64`.
