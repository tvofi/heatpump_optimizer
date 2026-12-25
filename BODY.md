`governance / instrument-self-tests`: a step red at the head and red at the same step of main is now main's, not the pull request's (group R12-GOV-inherited-red, finding D13-s2-01).

`merge_train.introduced_at`, the one rule `classify --pr` and `review_packet.py` read, called every red step the diff's scope reaches INTRODUCED, whatever main read. For such a step it now also reads the latest `instrument-self-tests` job on main that did conclude. Red at the same step there: inherited, and named in the summary line. In every other case it stays INTRODUCED: green there, red at another step, no concluded job in main's newest 50 pushes (the newest 50 push runs of `ci.yml`), or any main read that fails. Cancelled, skipped and running jobs are walked past; an unreadable commit ends the walk, so an older red never hides a newer job. A head job that timed out keeps its timeout line even when main shares the hung step, because the steps after it were not read.

The owner's ruling CI-4 (2026-11-21) is kept in what it decides: no reading waits on a merge-base job or on any job of main. The comment above `SELFTESTS` says both halves.

Limit, as for ordinary checks in `head_ready.class_red`: a diff that adds a second failure inside a step main already fails reads inherited.

**Policy change.** One sentence of `dev/governance/rules/defect-root-cause.md` (and its two generated copies) stated the old rule; it now carries the exception. The file sits at its line and token caps, so the clause "others stay unowed" was dropped to pay for it: the same paragraph already says that a red outside the owed set blocks nothing. No budget is raised.

Also in the diff: the companion harness `dev/audit/harnesses/r12_inherited_selftest_steps.py`, its two inert entries in `tests/closures.json` (written by `ci_predict.py --apply-inert`), and the instrument pages of both tools.

## Head

35456b78f33bf9b38ccff489d4f4340f9d4c042f

Base: `origin/main` at `3ed506859c7eb4922c8154e888eacd2f318eee49`. `origin/main` stood at `771c3df73733c612609bb6238f1ded5aebdfcc47` on 2026-12-25T04:51:12Z.

## Approval

Pending. The change to `dev/governance/rules/defect-root-cause.md` needs the owner's approving review at this head before the merge; none has been given yet.

## Mutation proof

```
PROOF tools/audit/seat/review_packet.py:307 LINE_REVERT: killed by tools/audit/seat/review_packet.py, which the diff changed; green on the head and on an inert edit
```

Command: `python3 tools/audit/seat/mutant_run.py --in-place --probe --diff 3ed506859c...HEAD --mutant 'tools/audit/seat/review_packet.py:307 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/review_packet.py --self-test'`

Failing test first: with the checks in place and the fix absent, `merge_train.py --self-test` failed 6 checks and `review_packet.py --self-test` failed 1, all named D13-s2-01.

By hand, 24 mutants of the added code (20 in `merge_train.py`, 4 in `review_packet.py`), each making the self-test checks fail or stop. A 25th, ignoring the listing's return code, survived; that branch was then replaced by the shared reader `_api_list`. Among them: main never read; main read with no reached red; one shared step clearing all; an unreadable push walked past; any conclusion counted as concluded; `success`, then `timed_out`, not counted; only the newest push read; the timeout line cleared by main; the listing's failure not guarded.

## Null control

- The checks that must not move passed before and after the fix: green on main, red on main at another step, no push listed, an unreadable listing, no concluded job, an unreadable job, a newer green over an older red, and an ordinary check red on both sides (inherited).
- The companion harness with main forced green blames 34 of 34 blocks, the same as the rule at the base.
- The unmutated tree passes both commands the hand mutants were judged by.

## Figures

- Blocked verdicts blamed on the pull request: 34 of 34 at the base, 21 of 34 at this head, 13 cleared by main: `python3 dev/audit/harnesses/r12_inherited_selftest_steps.py`; the base figure adds `--seat` with the base's `tools/audit/seat`, the null `--main-green`. Population: verdicts of class ci-red or introduced-red in the finder's window whose head had the self-test job red. It applies the current rule to past verdicts.
- The finder's `red_blocks.py` (sha1 `febe2b3fb0ccf69a9c1e7319ca93cdcea9e838e6`, at commit 1c24cdd62f) reads 115 red blocks and 20 strictly inherited at the base, 0 with `--perturb main-green`. It classes whole checks through `head_ready.class_red`, whose code this diff does not touch, so it was not re-run at the head. Of its 22 inherited blocks, 12 involve self-tests and 10 have no other red.
- Look-back of 50 pushes: the longest run without a concluded job was 45 pushes, over the 70 newest on 2026-12-25. A live read at that time found the latest concluded job after 4 check-run reads.
- Unpinned production sites, before and after: 0 and 0. `python3 tests/mutation_table.py --base 3ed506859c` finds no production file in scope.
- Gate scope: SCOPED, 3 scripts: `python3 tests/closure.py select --diff 3ed506859c`.

- Run at this head, exit 0: `python3 tests/entities.py`, `python3 tests/doc_claims.py`, `python3 tests/class_ratchet.py`, `python3 tests/harness_headers.py`, `python3 tests/closure.py selftest`, `python3 tests/structure.py`, `python3 tests/layout.py`, `python3 tests/env_drift.py --claims-only 3ed506859c`, `node tools/policy/policy_lint.mjs`, `node tools/policy/rules_sync.mjs --check`, and `--self-test` of `merge_train.py` and `review_packet.py`.
- Prepr ran scoped, with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`; its log says the code steps were skipped. The red history of the branch was not read here.

## Red checks

none

## Forward-carry

- `.github/workflows/governance.yml`, the comment above `instrument-self-tests`, says "merge base" where it should say main's latest concluded job; stale since CI-4. Carry: dismissed: its outcome (a step red on both sides is main's) is right after this diff, and an edit there forces the full gate for one word.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
