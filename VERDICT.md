Fix review: merge 74bc9a1b5a47e15d451c8e6a70e98dc60fdcc6c4

bus-nonce: 20d4c8799158e1cd3943d7db609bb4be

Round 2 (delta over the reviewed head 9ea84ecca8a8fd28c9bd8d8bdb325942a95888bd; review scope delta).

## Evidence

- RESULT head: measured 74bc9a1b5a47e15d451c8e6a70e98dc60fdcc6c4 in a detached worktree (ev/HEAD.txt). It matches the body's `## Head`.
- RESULT role currency: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT scope: `git diff 9ea84ecc 74bc9a1b` touches only `self_test()` in tools/audit/seat/closeout.py (+19/-2) and tools/audit/seat/prune_refs.py (+12). It changes no `custom_components/` line, so nothing widens the scope (ev/delta-stat.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 74bc9a1b...` exits 0 with tree 614e9dd1ca. It merges cleanly (ev/merge-tree.txt).
- RESULT self-tests at head: `closeout.py --self-test` prints 48 checks, 0 failed, and `prune_refs.py --self-test` prints SELF-TEST PASS (84 checks). Both match the body's figures (ev/base-closeout.log, ev/base-prune.log).
- RESULT previous block resolved: I applied the round-1 verdict's three survivors verbatim at this head (ev/mutants.txt, ev/mut-*.log).
  - ctx-const (closeout.py:131) is killed, rc=1. It fails "a round-11 dry run with only its own closeout group open does not refuse" and "null control: the same round-11 dry run names R10-CLOSEOUT-CLEANUP open".
  - run-uses-const (closeout.py:411) is killed, rc=1, on the same two checks.
  - tip-no-len (prune_refs.py:280) is killed, rc=1. It fails "tip_ages: a lone missing sha costs one git call, never a re-read of itself".
  - Survivors at this head: none.
- RESULT null controls: the new R10-not-started arm requires the `would REFUSE` line's last field to equal exactly `R10-CLOSEOUT-CLEANUP`. The two-sha arm requires 1 + 2 git calls and the held sha's age. Both pass unmutated, and each fails or holds as the body states under its mutant (ev/mut-*.log).
- RESULT figures (ev/figures.txt): `tests/structure.py` prints STRUCTURE RATCHET PASSED. `closure.py select` prints `MODE: SCOPED -- 0 script(s) run, 34 scoped out.`, as the body now says. The three-dot diff does not touch VERSION, the manifest or RELEASE_NOTES.md.
- RESULT round-1 notes: the closure-select figure is corrected in the body. The HANDOVER `--orch-root` follow-up is carried to R11-CLOSEOUT-CLEANUP, a later part of this three-part split ("Part 1 of 3"). That is fixer.md's split-part exception, so the own-group carry is admissible.
- RESULT claims: the diff holds no golden fixture or claim file and no production code, so env_drift is not engaged.
- RESULT finder's harness: none is named (an instrument fix built from carries). The self-test arms are the fixer's own.
- RESULT owed reds: `tests / nightly-status` is red, but it is not in the `merge_train.py owed-reds` set (ev/owed-reds.txt), so it is neither answered nor a block.
- RESULT CI: `merge_train.py classify 74bc9a1b... --pr 3942` printed WAIT `pending: gate` from 20:19 to 20:41 UTC, then exited 0 with `GREEN 74bc9a1b5a47e15d451c8e6a70e98dc60fdcc6c4 pending: none red: none` at 20:42:19 UTC (ev/classify.log).
