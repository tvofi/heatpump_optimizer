Fix review: merge b13b2d0b9c145a9a8945fcc3efb7421fd979a3b8

bus-nonce: 098d3d3641fffd5f149e489af0b18ef3
pending-ci: gate

## Round

Round 6, on the round-5 block (4f37e5e8, blocked 1ce14cde mutation-vacuous: R12). The body carries the `## Re-cut` the fourth and later rounds owe. Scope: the delta from 1ce14cde. That delta is `tools/audit/seat/merge_train.py`, all in `_skip_readmit_self_test` (`git diff 1ce14cde 1e374016`), with no production line. On top of it I re-ran every earlier mutant on the whole diff, plus five new ones.

## Evidence

- RESULT mutation: the round-5 driver `review/3949:evidence/muts.py`, run unchanged and extended with R14, R16, R17 and R18 (`ev/muts.py`, `ev/run.sh`). Each mutant ran the full `merge_train.py --self-test` in its own detached worktree at b13b2d0b. NULL: `854 checks, 0 failed`. All 19 mutants were KILLED (`ev/mutant_results.txt`):
  - M17, M18, R1 to R13: KILLED.
  - R12 (`code not in (0, 4)`): KILLED by `skip readmit null: the live head RED, WAIT or APPROVAL-OWED ...`, which settles the round-5 block.
  - New mutants, all KILLED: R14 (removes the `cls not in READMIT_ON_GREEN` guard; P189 HOLDER arm fails), R16 (the pre-flight park always passes), R17 (MAIN_MOVED dropped from READMIT_ON_GREEN), R18 (the `add` readmit call is deleted; 6 checks fail).
  - Failing check names are in `ev/mutant_fail_lines.txt`.
- RESULT train.sh: `bash tools/audit/seat/train.sh --self-test` prints `ok` at the head. A mutant that drops `${add_only:+"$add_only"}` from the `add` call is refused: `self-test: add's argv shape wrong` rc 2, KILLED.
- RESULT figures re-derived at the head, all equal to the body:
  - `tests/structure.py`: STRUCTURE RATCHET PASSED.
  - `archscore/score.py --diff <merge-base>`: `Architecture score: dS +0.0000 NULL`.
  - `closure.py select`: `MODE: SCOPED -- 2 script(s) run, 32 scoped out.`
  - `doc_claims.py`: ALL 445 checks PASSED.
  - `entities.py`: ALL 2801 ENTITY CHECKS PASSED (`ev/entities_tail.txt`).
  - `merge_train.py --self-test`: 854 checks, 0 failed (`ev/NULL_selftest.log`).
- RESULT merge: `git merge-tree --write-tree origin/main b13b2d0b` rc 0 with origin/main at b34a7a23 (`ev/merge_tree.txt`).
- RESULT versions and claims: the three-dot diff touches none of `VERSION`, the manifest, `RELEASE_NOTES.md` or `tests/golden/`.
- RESULT role contracts: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- RESULT finder's harness: none. The group is a proposal measured on train 2's log, not an audit finding, so step 2 has nothing to run at either end. The self-test nulls are the fixer's and are disclosed as the fixer's.
- RESULT CI at b13b2d0b: classify printed `WAIT b13b2d0b9c145a9a8945fcc3efb7421fd979a3b8 pending: gate red: none` from 13:01 to 13:31 UTC (`ev/classify.log`).
  - The provisional `gate` job 141354655226 failed with `FAIL run(s) [46264101953] at this head are still being judged; their gate decides`. That run's `tests / closures` is still in_progress.
  - Every other required check has concluded success: fast 1/4 to 4/4, typing, coverage-ratchet, mutation, validate-hacs, instrument-self-tests.
  - `tests / nightly-status` is red, but it is not in the set `merge_train.py owed-reds` prints, so it is owed no answer.
- RESULT red checks: the owed red `tests / fast (3.14, 1/4)` at the old head 78d4d9d0 is answered in the body's `## Red checks`, with a cheaper detector named as none for this diff and main's #3946 named as the owner. Fast 1/4 is green at this head.
- RESULT self-audit: `carry_audit.py check` on this verdict prints `CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)` rc 0. The PR body's own audit, from the review packet at the head, prints the same zero counts.
- RESULT head: the live branch tip re-read before return is b13b2d0b9c145a9a8945fcc3efb7421fd979a3b8, the head measured.
