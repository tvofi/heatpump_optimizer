Fix review: blocked 1f8f10500d478c3cb001023bbe43cf8b93ecd3e2 comment-false: the commit adds sentences that are false or no longer parse, where the base was true or readable
pending-ci: gate

Round 1. Range reviewed: `git diff cf72e91a175 1f8f10500d4`, 129 files, nothing outside `tools/`. The question asked was whether every changed sentence is true at the head. It is not. Code, checks and budgets are clean, so the next round is a prose delta.

## Findings

Each was read at the head and, where the base is named, at the base. Paths under `S/` are `tools/audit/seat/`, under `P/` are `tools/policy/`.

False at the head, and introduced here:

1. `tools/audit/classes/n_uncleared_issue.py:12` names `SetpointNotices.report`. No such class exists: `git grep SetpointNotices` prints only this sentence. The class is `ConfigNotices` (`custom_components/heatpump_optimizer/setpoint_check.py:43`).
   Carry: R12-TEXT-comments-tooling
2. `S/replay_draws.py:11-16`: the usage list was reflowed as prose. `--until` ends one line, its value opens the next, and `grade` and `shift` start in the middle of lines. A copied line is a wrong command. The base had one command per line.
   Carry: R12-TEXT-comments-tooling
3. `tools/audit/carry_audit.py:166-168` says a `blocked` verdict does not consult NOTE_HEADING. Line 304 (`kind_sec`) searches it for every verdict, and the result feeds `nonblock_words` at 305. Only `note_sec` (303) skips it.
   Carry: R12-TEXT-comments-tooling
4. `S/roster_lib.py:105-106`, "nothing clears or overwrites one. `closing_stage` alone derives one", and the same claim at 49-51. `roster_edit.py` `close_discharged` rewrites `carries-open`; `roster_edit.py` `hold_done` and `roster_sync.py` `hold_open` write it. The base was false too, so this is a correction that is still wrong.
   Carry: R12-TEXT-comments-tooling
5. `P/check-wave-script.mjs:19-20`, "It is INERT". `tests/closure.py` lists this file in `INERT_EXCEPT`, so it is not INERT. The base's "precedent: INERT" was ambiguous; the new subject makes it a claim about this script.
   Carry: R12-TEXT-comments-tooling
6. `tools/ci/gate.py:9-10` says "on branch probe/design-ci-rev4". Origin has no such branch, only the tag `archive/probe/design-ci-rev4` at that commit. The base named the commit alone.
   Carry: R12-TEXT-comments-tooling
7. `S/ref_privacy.py:14-16` now says every worktree outside the home directory is a session scratch under the temp root. The base gave that as an aside on the case at hand, and `slug` in the same docstring handles any other path.
   Carry: R12-TEXT-comments-tooling

Meaning lost or reversed by a sentence split:

8. `S/bus.sh:43-46`: "It is reported in one of four states" now follows the excepted topic. The four states belong to the handoff that owes a pull request; an excepted topic is only counted.
   Carry: R12-TEXT-comments-tooling
9. `P/policy_lint.mjs:2721`: "none of the 33 that did not. It saw them and keyed 6 of the 21" says the unseen 33 were seen.
   Carry: R12-TEXT-comments-tooling
10. `P/policy_lint.mjs:7454-7456`: "a merge of a branch that is not main." has lost its predicate, so the first of the two refused cases is no longer stated as refused.
    Carry: R12-TEXT-comments-tooling
11. `P/policy_lint.mjs:2738-2739`: "So `defect-root-cause` 1 + ..." turns a third parallel example into a consequence of the first two.
    Carry: R12-TEXT-comments-tooling
12. `S/review_carry.py:126-129`: "It carries when each merge git's automatic one outside main's driver files." has no verb, and the remaining conditions now read as facts, not as things `--carry` tests.
    Carry: R12-TEXT-comments-tooling
13. `S/round_metrics.py:77-80`: naming a file now reads as enough to count as examined; the unchanged-files condition became a separate prohibition.
    Carry: R12-TEXT-comments-tooling

Text that no longer parses, all from the same edit:

14. `P/policy_lint.mjs`: 371-372 "A Such a second copy"; 420-421 "inside the same acceptance Both were"; 546-547 "in this list, which That is the same bar"; 817-820 "so `POLICY-NOTES.md`. Take prose moved into". `P/check-wave-script.mjs`: 14-15 "ANY edit to The script web-fix-wave.js"; 231-232 "an agent is handed `STAGE_REFERENT.fix` meanwhile required neither".
    Carry: R12-TEXT-comments-tooling
15. Closing parentheses left without an opener: `S/train.sh:17` (in the text `usage()` prints), `S/pr_args.sh:137`, `tools/ci/sweep.py:39`.
    Carry: R12-TEXT-comments-tooling

Class: a sentence split that keeps the old joining word, bracket or subject. Items 8 to 15 are instances, so the repair should re-read every split in the commit and not only these lines. The lists are what this review found, not a proof that no other exists.

Notes, not reasons for the block:

16. Note: `S/plan_table.py:28` says the self-test "checks three things". `_self_test` also checks the rendered table, an empty roster, the refusal of `--repo` and a missing roster ref.
    Carry: R12-TEXT-comments-tooling
17. Note: `tools/pr/prepr.sh:25` still says the `pr-contract` job runs its self-test. `.github/workflows/pr-contract.yml` says those moved to `governance.yml` `instrument-self-tests`. False at the base as well.
    Carry: R12-TEXT-comments-tooling

## What holds

- Code is unchanged. 101 Python files have equal ASTs with docstrings blanked. 9 `.mjs` files have equal acorn ASTs. All 19 shell files print the same under `bash --pretty-print`. No file mode changed.
- No budget file, closure file, claim file, `VERSION` or notes heading is in the diff, so no line budget is raised.
- Nothing a check reads was found deleted. `structure.py`, `policy_lint.mjs`, its `--budgets` and `--self-test`, `brief_lint.mjs`, `rules_sync.mjs --check`, `fragments_sync.mjs --check` and `check-wave-script.mjs` exit 0 at both ends. Five shell files print their own header by line number; four print it unchanged and `train.sh` prints item 15.
- Of 80 self-tests and checks run at both ends, 75 exit 0 at both. `check_scopes.py` and its `--self-test` exit 1 at both ends. Three differed once: `bus.sh` and `mutant_run.py` failed at the base only, `round_metrics.py` at the head only (`mutant killed: unexamined none`). `bus.sh` at the base and `round_metrics.py` at the head pass when run again; `mutant_run.py` was not run again.
- `tests/entities.py` did not finish here. When this was written it had printed 2974 ok lines at the base and 2974 at the head, with 71 and 71 FAIL-marked lines, the same arms at both ends (they read as planted negative cases of its nightly-harness checks). It gave no exit code. The full run is left to CI.

## The three predictor refusals, checked at the base

- R6 anchor: `r10_deeplink_mutants.py --self-test` prints the same output at both ends, `615 checks, 61 failed`. Pre-existing.
- D5 s2 over its cap: `check_scopes.py --repo .` prints `s2:594f/0loc/4577u` at both ends. Pre-existing.
- The two INERT READS (`row_position.py`, `run_twins.py`): `ci_predict.py --base cf72e91a175` prints both. They are predicted because this commit touches the files, so they are this commit's to answer: `ci_predict.py --apply-inert` on `tests/closures.json`, or the closures autofix after the push. A note, not a block.
  Carry: R12-TEXT-comments-tooling

## Combination matrix

Not applicable. The diff holds no product file and no code change, so no D12 row can move and the null control is the AST identity above.

## Method and limits

The changed prose was rejoined and diffed by word, giving 1634 edits. Read-only helper agents read all of them against the head; I confirmed every item above myself. Pure punctuation splits were judged from their context and not each traced into code. Historical figures and pull request numbers in the prose were not re-derived. The gate was not run.
