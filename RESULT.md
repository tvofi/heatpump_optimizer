Fix done: ac55a8396f0b96488f049d38b45af8a8a79f1280

One commit on e11e359b2c194ffe5183029f801e886e6989554d, refs/heads/handoff-wip/r13-loops-end. Verdict 38b45275a. No pull request. Linux.

## F4
Every line `watch_lease` writes goes through `_say`, which ignores OSError.

Self-test: E2 (disk full for one failed reading, then free) and E1 (full at the end time), in process, with a stdout that raises; no mounted disk.

| liveness self-test | result |
|---|---|
| `_say` reduced to a plain print | 46 checks, 2 failed: exactly E1 and E2 |
| at the head | 46 checks, 0 failed |

harness/disk4.py of the verdict, the real train.sh, 1 run per head; "8 s after the end time":

| row | e11e359b2c | new head (same liveness.py) |
|---|---|---|
| E1 | train and child alive | ended |
| E2 | train and child alive, watcher gone | ended |
| E3 null | ended | ended |
| E4 null | ended | ended |
| E5 child that prints | ended, 1 process alive | the same |

disk4.py ran before the commit message was last amended; the tree is the same.

## Self-tests at the head's tree, side by side, all rc 0
liveness 46 checks 0 failed; train.sh rc 0; merge_train 1003/0; hooks_setup 82/0; pr_args 319/0.
prepr and the check-scope step were not run (no pull request).

## Notes of the verdict
- Fixed: the two handlers without a check (hanging origin, list lease reading); the 15 s ls-remote limit and allow_abbrev=False now checked; NUL in head_ref is a failed reading; ADD_SETTLE_SECONDS 10 -> 30 (no new row for the 12 s origin case: not re-measured).
Carry: R13-LOOPS-end
- Left: `kill -0` before refusing a held train.pid stays unchecked (it only refuses more starts).
Carry: R13-LOOPS-end
- The NUL fix covers head_ref only, not every exception of a reading.
Carry: R13-LOOPS-end
- Fourth round owes a re-cut.
Carry: dismissed: the orchestrator decides the form
