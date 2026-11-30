Fix review: blocked c6143b080de1ad46486a0c74845d4b8e206bfe73 mutation-vacuous: M6 fresh() names = owes(me, unit) survives 137/137 and reads a newer red run as no source (fail-open green)

bus-nonce: f6b48ae07b95f90ce6c15b126f60e696

## Block

Round 1 (first review, full scope). The fix changes three readers to `owes()`: `fresh()` (the source order), the source pick, and the per-job verdict. The body's M4 and M5 pin the last two. Nothing pins the `fresh()` change. Mutant M6 replaces `names = owes(r, unit)` in `fresh()` with `names = owes(me, unit)`. That is exactly what `fresh()` did before the fix: it ordered every candidate by this run's own shard names. All 137 self-test checks still pass with M6 applied, and the r10 harness mutant set does not cover it either.

M6 is not equivalent, and it fails open. Take a review gate (prelude 1/4..4/4) and two code runs at the head, both listing fast 1/3..3/3:
- run 91: fast 3/3 failed, and its shard started last ("9");
- run 92: green, all tests jobs started at "5".

At the head, run 91 is the source and the gate reads `tests / fast (3.14, 3/3): failure (run 91)`. With M6, the fast-shard start times of the other runs drop out of the ordering, so run 92 sorts first and the gate goes green over the newer red run. The probe check (`ev/probe-check-M6.txt`, inserted before `dctx = context("workflow_dispatch"...)` in `self_test`) passes at the head (138 checks, 0 failed) and fails under M6 (138 checks, 1 failed). That is the cheap repair: land a check of this shape, then show M6 killed.

## Evidence

- RESULT head self-test: `gate self-test: 137 checks, 0 failed` (ev/selftest-head.txt).
- RESULT body mutants M1 to M5 re-run by my own driver (ev/mutant-driver.py, ev/mutants-own.txt): all KILLED, with the failing checks the body names. M3 fails 5 checks, which include the one the body cites.
- RESULT M6 (fresh reads this run's names): SURVIVED, `137 checks, 0 failed`. It is the block above.
- RESULT null control: base da9dee363d code with the head's self-test hunk gives `137 checks, 2 failed`, on "#3974: a review gate judges the code run's 3 shards ... green" with `got (False, ["tests: no run at this head judged base 'main'"])`. That matches the body (ev/null-control-base-code-head-tests.txt). The base file alone gives `133 checks, 0 failed`.
- RESULT `python3 dev/audit/harnesses/r10_ci_gate_core.py mutants` at the head: `RESULT mutants=22 survivors=0`, matching the body (ev/r10-mutants-head.txt).
- RESULT neighbour self-tests at the head: prelude 168/0, shards 28/0, sweep 147/0, matching the body (ev/neighbour-selftests.txt).
- Not re-derived: the live replay of review run 46327988009, and the `r10_ci_gate_core.py replay` IDENTICAL claim. Neither was re-run.
- Merge with origin/main: `git merge-tree --write-tree origin/main c6143b08` exited 0 (tree f84eced915). There is no conflict.
- Role drift: the `dev/governance/roles/` diff from the merge base to origin/main is empty.
- VERSION, the manifest version, RELEASE_NOTES and both claim files are untouched. The diff is 3 files: gate.py, r10_ci_gate_core.py, delivery/3975.md.
- Finder's harness: the packet names none. This hotfix's finder evidence is the live #3974 runs, cited by the body.
- Class: the defect is the owed fast-shard set across runs of different prelude kinds. The fix covers every reader of the owed names in `gate()` (the source pick, the verdict and the order). `fresh()` is covered in code but not in tests, which is the block.
- CI: `merge_train.py classify` printed `WAIT c6143b080de1ad46486a0c74845d4b8e206bfe73 pending: gate red: none` on every poll (ev/classify-log.txt). The packet's `introduced-red` refusal was the in-progress `governance / instrument-self-tests` job. `tests / nightly-status` reads failure, but it is not in the owed-reds set (ev/owed-reds.txt), so no `## Red checks` answer is owed. The poll was stopped once the block was established.
- Head reviewed: c6143b080de1ad46486a0c74845d4b8e206bfe73 (ev/HEAD.txt), the body's head, which adds only the delivery row to code head dd290d41b8.
