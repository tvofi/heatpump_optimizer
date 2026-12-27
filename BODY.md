Retires the duplicate second review on table-only `handoff/selftest-absorb` pull requests (R12-PROP-RETIRE-ABSORB-REVIEW / P850, sourced from `dev/audit/rca/R12-FRICTION-absorb-verify.md`).

- `tools/audit/seat/bus.sh`: `dispatch` calls `selftest_absorb_exempt` (reusing `selftest_absorb.py`'s `AUTHOR`, `AUTHOR_ID`, `TABLE`, and `automerge_refusals`) before `carry_landed` and refuses to mint a nonce or record a dispatch when the PR is an open same-repo `handoff/selftest-absorb` -> `main` PR authored by `hpo-author[bot]` (id `331381602`) at the dispatched head modifying only `tools/ci/selftest_closures.json` in place (with `changed_files` either `1` or omitted). Any API error, invalid JSON, head mismatch, non-matching author/ref/repo/state, conflict, `changed_files != 1`, or extra/non-modified file fails closed to full review. `--nonce` re-records are left alone.
- `dev/governance/roles/fix-review.md`: deletes the standing absorb PR duplicate-review clause. Requires owner (`@tvofi`) or mandate approval as a policy edit.
- `tools/audit/seat/selftest_absorb.py`: `absorb()` inspects `gh run download`'s exit code and stderr so HTTP 403 and other download failures raise `selftest-closures artifact download failed in run(s) ...` with `rc` and stderr instead of claiming `no selftest-closures artifact`; non-zero downloads carrying a partial file are refused. Updates stale `fix-review.md` references in `selftest_absorb.py` and `tools/audit/seat/instruments/selftest_absorb.py.md`; documents the P850 rule in `tools/audit/seat/instruments/bus.sh.md`.

Sequencing note: open PR `#4955` also edits `dev/governance/roles/fix-review.md` and is not in base `5058e9d1086f91df5e33afec140ce3120f1197e2`.

## Head

`0b8315cee29eb47490efd54e33a6e68f26553757` (base `5058e9d1086f91df5e33afec140ce3120f1197e2`)

## Mutation proof

- `python3 -I tools/audit/seat/mutant_run.py --probe --in-place --diff 5058e9d1086f91df5e33afec140ce3120f1197e2...HEAD --mutant 'tools/audit/seat/selftest_absorb.py:228 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/selftest_absorb.py --self-test'` -> `PROOF tools/audit/seat/selftest_absorb.py:228 LINE_REVERT: killed by tools/audit/seat/selftest_absorb.py, which the diff changed; green on the head and on an inert edit`
- `python3 -I tools/audit/seat/mutant_run.py --probe --in-place --diff 5058e9d1086f91df5e33afec140ce3120f1197e2...HEAD --mutant 'tools/audit/seat/selftest_absorb.py:227 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/selftest_absorb.py --self-test'` -> `PROOF tools/audit/seat/selftest_absorb.py:227 LINE_REVERT: killed by tools/audit/seat/selftest_absorb.py, which the diff changed; green on the head and on an inert edit`
  (`--in-place` used because `selftest_absorb.py`'s `body_contract` check calls `policy_lint.mjs`, which invokes `git ls-files .cursor/rules/*.mdc` and fails in a `.git`-less `git archive` copy.)
- Added `MUTANTS` entries in `tools/audit/seat/selftest_absorb.py` (`download_rc_ignored`, `download_err_swallowed`, `download_mixed_any`): all killed by `python3 -I tools/audit/seat/selftest_absorb.py --self-test`.
- Hand mutant for `tools/audit/seat/bus.sh` (`# mut:absorbexempt`): replacing `if [ -z "$n" ] && selftest_absorb_exempt "$pr" "$h"; then` with `if false; then` flipped an exempt PR dispatch from `rc=1 nonce=0` (`bus: REFUSE: dispatch: #7 at e0c9d527e1fbb67f3dc9705ab8d414341aa5d63d is a table-only handoff/selftest-absorb PR by hpo-author[bot]; selftest-absorb.yml runs verify -- no second reviewer is dispatched (P850)`) to `rc=0 nonce=1` (`bus-nonce: 8ca4c1b23d1b1e904b9d2d5aa1bf85b6`).

## Null control

- On base `5058e9d1086f91df5e33afec140ce3120f1197e2`, the four new `selftest_absorb.py` download-error cases failed (`absorb()` discarded `rc` and stderr and reported `no selftest-closures artifact`), and `bus.sh dispatch` on a matching table-only `handoff/selftest-absorb` PR by `hpo-author[bot]` exited `0` and minted `bus-nonce: 1c700c9c90d4801fc9d3bccdb10d3315`.
- `tools/audit/seat/bus.sh --self-test` verifies 22 fail-closed non-exempt/error cases (wrong id, wrong login, wrong type, wrong head ref, fork repo, wrong base, head SHA mismatch, closed PR, conflict, `changed_files=2`, `changed_files=true`, second path, renamed table, deleted table, empty files, bad PR JSON, list PR JSON, bad files JSON, dict files JSON, null file entry, pulls API error, files API error) dispatch full review (with `/files` skipped on the 13 fast-rejected cases), and `--nonce` re-records are left alone.
- `python3 -I tools/audit/archscore/score.py --diff 5058e9d1086f91df5e33afec140ce3120f1197e2 HEAD` -> `Architecture score: dS +0.0000 NULL`.

## Figures

- `python3 -I tools/audit/seat/selftest_absorb.py --self-test` -> `selftest_absorb self-test: 124 checks, 0 failed` (baseline: `117 checks, 0 failed`).
- `bash tools/audit/seat/bus.sh --self-test` -> `bus self-test: 314 checks, 0 failed` (baseline: `289 checks, 0 failed`).
- `node tools/policy/rules_sync.mjs --check` -> `RULES-SYNC ok` (rc 0).
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)` (rc 0).
- `node tools/policy/policy_lint.mjs --budgets` -> `dev/governance/roles/fix-review.md` moved from `134` lines / `2773` tokens to `133` lines / `2687` tokens (cap `140` lines / `2775` tokens); `corpus` moved from `71420` to `71334` tokens (cap `71488` +band `500`).
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (rc 0).
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `0 refused` at `HEAD` (`181 line(s) added since 5058e9d1086f judged`).
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `0 refused, 0 stale allow entries at HEAD`.
- `python3 tests/closure.py select --diff 5058e9d1086f91df5e33afec140ce3120f1197e2` -> `MODE: SCOPED -- 3 script(s) run, 41 scoped out` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`).
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` -> `RESULT classes=27 controls_run=25 void=1 failed=0` (rc 0).

## Red checks

none

## Forward-carry

none

## Friction

none

## Approval

Pending `@tvofi` approving review (or mandate approval) before merge; this PR edits `dev/governance/roles/fix-review.md` under round-end ACCEPT proposal `P850` (`refs/heads/handoff/r12-owner-proposal-triage:dev/programme/triage/r12-roundend.md`).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
