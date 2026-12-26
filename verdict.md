Fix review: merge 7eb934e19387a2cb25c039326af0b62ceb658aa3
pending-ci: gate

Reviewed as a delta over base 7d86524ff12e01a0638d0a2e7656a60f1308acfa (3 files, tools only). Body read at 6628475c61. Round 1. The handoff head has no check runs, so no CI result of it was read.

## What was checked

RESULT no self-test dropped or weakened: `MUTANTS` holds 96 entries at base and head; the 190 output lines are byte-identical (run 1), 96 mutants killed at both ends; the per-mutant limit (300 s) and the kill rule are unchanged.
RESULT `selftest_scope.py --self-test` at head: 188 checks, 0 failed. `selftest_scope_mutants.sh` at head: every mutant applied and refused, exit 0.
RESULT mutation proof, reviewer's own plants. Both null plants (a comment or a space) pass. In `fork_map`, each refused by the self-test: results reversed; last item dropped; an item dropped on the in-process path; always forks; never forks; pool error swallowed; the run's arguments set in the parent before the fork (refused by the two-folds race arm, so the moved hold still catches that race).
RESULT mutation proof in `round_metrics_selftest.py` (5 real mutants kept, plus the plant): a surviving mutant, an absent needle, a died worker (BrokenProcessPool) and a child timeout each exit 1.
RESULT read-set row: the step traced at head and folded gives no drift against the committed table; with `tools/ci/selftest_scope.py` taken out of that row it is refused as UNDER-SCOPED.
RESULT contention: `pr_args.sh`'s `mut:unlock` arm, which the workflow names as sensitive to CPU load, passes 2 of 2 beside this step at head (load near 7), 2 of 2 beside the base's, 2 of 2 alone. Each run was cut at 200 s, after that arm; the rest of that self-test was not run.
RESULT `VERSION`, manifest version, notes heading, budgets, claim files and workflow untouched; `git merge-tree` with origin/main bb113e71a6 is clean.

## Timing (one 4 CPU box, wall seconds)

| arm | base | head | runs |
|---|---|---|---|
| untraced, as the body measured | 186.7, 189.8 | 53.4, 53.2 | 2 each, alternating |
| traced through `selftest_step.sh`, as main's push runs it | 729 | 259 | 1 each |

The body's ratio is reproduced (3.5 here, about 3.4 there); its absolute seconds are its own box's and were not reproduced. The planted runs of the body were redone with plants of my own, not its files.

## Combination matrix

Not reached: no file under `custom_components/` moves, so no D12 row can change and no plant comparison was run.

## Special cases

None added. One shared pool replaces a second one; no new constant, threshold or branch beyond the existing one-job path.

## Notes, none blocking

1. Note: timing: the body times the step untraced only, while the job that was cut runs it under strace, where the gain is 2.8 and not 3.4. CI job 160470236138 spent 19.5 minutes in this step and was cut 2.9 minutes into its last fold; the completed runs read took 3.6 to 7.2 minutes there. At 2.8 the step gives back about 12 minutes, so that job would have ended near 140 of its 150 minutes. This is an estimate from one box, not a measured main run: the limit is met with roughly 10 minutes to spare, and the next growth of any traced step spends it.
Carry: dismissed: main's next traced push measures it and this diff needs no change for it
2. Note: cause: the step's CI time went from 3.8 minutes (88b4b39842) to 14 to 20 minutes while `MUTANTS` grew from 62 to 96 in c670e34a02 and a6e7e8371f. The count alone does not explain that growth; each run also got slower and I did not trace why. The body names the serial loop, not this.
Carry: dismissed: explanatory only and the repair holds whatever the cause
3. Note: trace-size: the head's trace is 1.54 GB against 1.12 GB at base. One file is folded by one worker: 52 s here at head, base not timed. It is inside the estimate's error in note 1.
Carry: dismissed: small against the time saved
