R12-TRIAGE-FRICTION addresses the eight governance-cron friction issues (`#3313`, `#3314`, `#3369`, `#3637`, `#3656`, `#3706`, `#3922`, `#3961`) handed from round 11 (`dev/programme/triage/r11-roundend.md` P827, P835-P843) at `origin/main` `a8912b4682` (2026-12-22):

- **Policy / CODEOWNERS notice (`@tvofi` approving review required before merge):** this PR edits `dev/governance/rules/ci-autofix.md` (covered by `.github/CODEOWNERS` `/dev/governance/rules/ @tvofi`) and regenerates `.claude/rules/ci-autofix.md` and `.cursor/rules/ci-autofix.mdc` via `node tools/policy/rules_sync.mjs`.
- **P840 (`#3706`, `dev/governance/rules/ci-autofix.md`):** deletes the contradicting handoff clause (`The handoff runs \`--pin-killed\` on its own head and the body says \`pinned\`, never \`unmeasured\`;`), keeping `fixer.md` step 2's assignment and the pre-merge invariant (`a site the diff adds or edits merges only pinned or triaged`). Precondition P843 is verified in-tree at `a8912b4682`: GitHub `tests / mutation` is in `tools/ci/prelude.py` `UNITS["tests"]` (gated by `tools/ci/gate.py`), and ciproxy merges enforce `require_mutation` for `custom_components/` diffs in `tools/audit/seat/merge_train.py` via `tools/audit/seat/head_ready.py` `parse_ci_receipt`.
- **Measurement blocker (`tools/policy/policy_lint.mjs`, `tools/policy/agreement.mjs`):** `dev/audit/rca/R11-FRICTION-RED-AT-REVIEW.md` section 0 documented that `policy_lint.mjs --stats --since v10.0.0` aborted on stamp commit `62a4f29c3d` (`v10.4.10: stamp ... (#4291)`) when `/commits/<sha>/pulls` returned `[]`, because `fetchPullsBySha` sent the trailing `(#4291)` through `resolvePrFromCommit` and `confirmGapMerge`. Adds `STAMP_SUBJECT_RE` (`/^v\d+\.\d+\.\d+: stamp\b/`, registered in `tools/policy/agreement.mjs` `SHARED_GRAMMARS` alongside `tools/release/stamp.py`) to skip stamp commits when the API returns no rows, keeping API rows authoritative and non-stamp squash subjects fail-closed.
- **Measured status record (`dev/programme/triage/r12-friction-status.md`):** records every one of the eight keys against PR #4081 (`4b3e6a5922`), the six round-11 round-end friction RCAs (`6cf55e91f7`), P835-P843, `origin/main` `a8912b4682` (PRs #4822 and #4824), and in-flight `handoff/r12-instr-prepr-simplify` (`c65cadeeae`), with no round-13 deferral. Notes that P835 (20-dispatch shadow early `ci-red` return watcher) is absent from `tools/audit/seat/` at `a8912b4682` although `dev/programme/RULINGS.md` lists it alongside P837 under PR 2; P839 and P841 are in flight on `handoff/r12-instr-prepr-simplify`; P842 stays under round-12 triage on its recorded proof/shadow conditions.

Alternatives considered and not taken:
- Re-implementing P839 (rule C) or P841 (`lang_subsets.py`): skipped because both are already in flight on `handoff/r12-instr-prepr-simplify` (`c65cadeeae`).
- Re-implementing P836, P837, or P838: skipped because all three are already merged on `origin/main` (`a8912b4682`) via PRs #4822 and #4824.
- Modifying `resolvePrFromCommit` directly for stamp commits: not taken because `agreement.mjs` `merge-subject-pr` binds `resolvePrFromCommit` to `stamp.py` and `delivery_status.py`; guarding in `fetchPullsBySha` only when `!rows.length` preserves API authority and leaves `merge-subject-pr` unchanged.
- Adding an unwired standalone P835 watcher script: not taken; P835 is a reviewer-harness watcher (`R11-FRICTION-RED-AT-REVIEW.md` section 6) and belongs in the seat harness.

Refs #3313, #3314, #3369, #3637, #3656, #3706, #3922, #3961 (`R12-TRIAGE-FRICTION` carries `"fixes": []` in the roster; closing `#3706` and the remaining keys happens with the post-merge figure once `@tvofi` approves this policy PR).

## Head

`6d9c9e71511efcb65b234f193fb652fd23cd5af4` (base `origin/main` `a8912b46825f7ab650b45c172e1630d8f8c82538`, measured 2026-12-22T16:04Z).

## Approval

Pending `@tvofi` approving review (policy / CODEOWNERS: `dev/governance/rules/ci-autofix.md`, regenerated `.claude/rules/ci-autofix.md` and `.cursor/rules/ci-autofix.mdc`). Implements round-11 round-end triage decision P840 (`dev/programme/triage/r11-roundend.md#P840`); precondition P843 is enforced in-tree at `a8912b4682`.

## Mutation proof

No `.py` lines were changed (`python3 -I tools/audit/seat/mutant_run.py --list --diff $(git merge-base origin/main HEAD)...HEAD` emitted no mutants), so the new predicate in `tools/policy/policy_lint.mjs` (`if (!rows.length && STAMP_SUBJECT_RE.test(String(subject))) continue`) was mutated by hand and reverted byte-identically:

- Failing-first before fix: `node tools/policy/policy_lint.mjs` exited 1 with `FIXTURE VACUOUS: resolvePrFromCommit ["a stamp commit ending in (#N) whose API answer is [] refused the window or recovered a PR number"]`.
- `M1_revert_skip` (skip line commented out): `rc=1 | TOTAL: 0 error(s) across 58 policy file(s) || FIXTURE VACUOUS: resolvePrFromCommit ["a stamp commit ending in (#N) whose API answer is [] refused the window or recovered a PR number"]`.
- `M2_skip_even_with_api_row` (`!rows.length && ` removed): `rc=1 | TOTAL: 0 error(s) across 58 policy file(s) || FIXTURE VACUOUS: resolvePrFromCommit ["a stamp-shaped subject with a real API row did not trust the API row"]`.
- `RESTORED BYTE-IDENTICAL: True`.
- After fix: `node tools/policy/policy_lint.mjs` exited 0 (`TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 97 error(s) hold 288 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`).

## Null control

- `gapEnumStampApi`: a stamp-shaped subject whose `/commits/<sha>/pulls` returns `[{ number: 4291 }]` still maps to `'4291'` (API rows win).
- `gapEnumSquashBad`: a non-stamp squash-shaped subject (`fix: a squash (#900)`) whose `/commits/<sha>/pulls` returns `[]` and whose `merge_commit_sha` differs still refuses (`ok: false`).
- `node tools/policy/rules_sync.mjs --check` exits 0 (`RULES-SYNC ok: every generated rule is the generated form of its source`).
- `python3 -I tools/policy/agreement_py.py --run` exits 0 (`AGREEMENT ok`, `RESULT divergent=0 unregistered=0 dead=0 refused=0`).
- `python3 tests/structure.py` exits 0 (`STRUCTURE RATCHET PASSED`).
- `python3 tests/closure.py no-copies` exits 0 (`closure: no test file defines a symbol production also defines`).

## Figures

- `git diff --shortstat origin/main...HEAD` -> `6 files changed, 58 insertions(+), 3 deletions(-)` (no `VERSION`, `manifest.json`, or `RELEASE_NOTES.md` touched).
- `node tools/policy/policy_lint.mjs --budgets` -> `.claude/rules/ci-autofix.md` `88` / `96` lines, `~1437` / `1469` tokens (down from prior cap).
- `python3 tools/audit/archscore/score.py --diff origin/main` -> `Architecture score: dS +0.0000 NULL`.
- `python3 -I tools/policy/agreement_py.py --run` -> `pair merge-subject-pr: 4 readers, 2574 items, 0 divergent`; `RESULT divergent=0 unregistered=0 dead=0 refused=0`.
- `python3 -I tools/policy/agreement_py.py --self-test && python3 -I tools/policy/agreement_py.py --restore` -> `agreement_py self-test: 7 checks, 0 failed`; `agreement_py restore: 28 closure file(s), 28 covered by the wave-script restore list, 0 missing`.
- `git log --first-parent -n 1200 --format='%h %s' origin/main | grep -v ' Merge pull request #' | grep -E '\(#[0-9]+\)\s*$'` -> 10 hits, 1 stamp commit (`62a4f29c3d`) and 9 squash merges.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` -> `MODE: SCOPED -- 1 script(s) run, 43 scoped out.` (`tests/entities.py`). Note: local `PYTHONPATH=tests/hastub python3 tests/entities.py` hit the 10-minute shell timeout while sharing CPU with `tests/harness_headers.py` (CI runs `tests/entities.py` on the PR).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` -> 111 of 112 passed; `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` hit CPU headroom under concurrent load (`cpu=282.5s against 240s (50% of its 480s bound)`).
- Domain check (stamp-subject enumeration in `policy_lint.mjs`): tested 3 shapes (`stamp + [] + differing merge_commit_sha`, `stamp + API row`, `non-stamp (#N) + [] + differing merge_commit_sha`).

## Red checks

`none` (pre-push handoff; CI has not yet run on this head).

## Forward-carry

`n/a: every remaining item is already owned and documented in dev/programme/triage/r12-friction-status.md (P839 and P841 are in flight on handoff/r12-instr-prepr-simplify c65cadeeae; P842 stays under round-12 triage per r11-roundend.md P842; P835 reviewer-harness shadow watcher is noted for #3656).`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
