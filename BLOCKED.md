Question: the scheduled Nightly's `slow` red is the replay lane's `owner-2026-10-30-away.json: cycle_cost` (cpu_ratio over its one budget 589.7, `tests/replay.py` `COST_BUDGETS`). The excess is solver work that merged production changes added, not a flake. Clearing it without raising a budget needs a solver change that removes that work; clearing it within the cost rule needs a declared `COST_CUTS` entry and a re-derived owner budget, which raises `cpu_ratio`. The brief refuses a raise. Which of the two does the owner rule?

Seat: fixer-r11-nightly-slow-lane. Base: origin/main 3deb75ef5484b98c6538d51ecb619c0946935181, measured 2026-12-07T07:30Z. No code change was made.

## Refusing check (CI)

Scheduled Nightly runs on main, job `slow`, read with `gh api repos/tvofi/heatpump_optimizer/actions/jobs/<job>/logs` (`tools/audit/seat/failure_logs.sh` takes a pull-request number, not a scheduled run's job):

    run 47725304194 (a470a20d6e, 2026-12-07) job 146322097814:
      FAIL owner-2026-10-30-away.json: cycle_cost  [1 offender(s): cpu_ratio 605.5 over its budget 589.7]
      1 of 206 replay checks FAILED
    run 47590023953 (3f27f27d60, 2026-12-06) job 145893972538:
      FAIL owner-2026-10-30-away.json: cycle_cost  [1 offender(s): cpu_ratio 612.3 over its budget 589.7]

Every other replay check passes in both. (Run 47242562693, 2026-12-04, was red on `stress.py`'s solve budgets, the #3805 cost that #4070 answered; not this check.)

## The readings: a level that rose, not a draw that strayed

Owner-fixture clean `cpu_ratio` per scheduled Nightly `slow` job, from each log's `-- replay owner-2026-10-30-away.json` cost line (25 most recent scheduled runs; the ref23 runner class is ref_ms 19.36-25.63, `COST_RUNNER_CLASSES`):

    ref23 class:  11-20 429.0 | 11-21 508.0 | 11-23 505.1 | 11-24 506.2 | 11-29 538.1 | 12-01 508.7 | 12-02 518.4 | 12-04 513.7 | 12-06 612.3 | 12-07 605.5
    ref30 class:  11-19 404.8 | 11-22 453.0 | 11-25 454.3 | 11-26 494.4 | 11-27 500.3 | 12-03 523.6 | 12-05 543.5

CI `tests / replay` pull-request and Nightly draws created since 2026-12-06T19:00Z (`tools/audit/seat/replay_draws.py fetch --cache DIR --ci-runs 150 --nightly-runs 25`, then `parse`; owner clean rows: 35, each pull-request draw at its branch's code): ref ~21-25 read 566.8-606.6, ref ~30-32 read 532.5-554.2, ref 37-48 read 553.7-594.0, apart from two rows of 1329.6 (jobs 146341097441 and 146397319263, run 47729647167, branch fix/r11-reintake-dhw-seeds at 88ea84178d), a branch's own cost, not main's. Of the ref23 class's 12 rows in that window, 9 exceed 589.7; the two branch rows removed, 7 of 10. The ref23 class straddles the budget at the current code. The budget's own recording (`COST_BUDGETS` comment, 2c84a85c8c cut) spanned 361.9-480.5.

## Cause: two production steps, measured as solver work

Probe (scratch, not in the tree): run `replay.run_fixture` on the owner fixture at a detached checkout, wrapping `heatpump_optimizer.optimizer.minimize`'s objective to count its calls and `time.process_time()` over the whole replay. Objective-call counts are deterministic for a given code and kernel; the probe ran on this box (4 cores, OPENBLAS_CORETYPE=Haswell), two checkouts at a time.

    window 1, 11-20 -> 11-21 nightly heads, one production merge (#3736, R11-SEAM-solver, 689f33e265):
      9d65fe80b0  minimize 444  objective calls 21075  replay CPU 1304.1 s
      053c33bcc6  minimize 510  objective calls 25330  replay CPU 1569.6 s    (+20.2 % calls, +20.4 % CPU)
    window 2, 12-04 -> 12-06 nightly heads (#4066 #4037 #4080 #4087 #4052 #4044 #4070 #4013 #4014 #4114):
      2747609a02  minimize 466  objective calls 24899  replay CPU 1489.5 s
      3f27f27d60  minimize 467  objective calls 25428  replay CPU 1583.2 s    (+2.1 % calls, +6.3 % CPU)

Null control for "the step is the code, not the runner": the counts are runner-independent, and window 1's call count moved by the same factor as its CPU. Window 2's CPU rose 4 % per objective call beyond its call count; which of its ten merges carries that was not bisected (each replay costs about 25 CPU-minutes here). #3736's own body names the added work: both solve paths' first multi-start carries `_lower_bound_start(bounds)`, and the space-only path also hands that plan to `_commit_runs`.

Product: 1.204 x 1.063 = 1.28 over the 11-20 code, which on the ref23 class's 429-445 readings (11-17 to 11-20) projects to 549-570; the remaining distance to the 584-612 draws is runner spread inside the class and the 11-21 to 12-04 merges, not measured here.

## Options, and why this seat takes none

1. Re-derive the owner budget: declare each step in `COST_CUTS` (commit, from, factor measured as CI's, as 2c84a85c8c's entry does) and re-derive by `derive_cost_classes`, sqrt(COST_DETECTION) x the geometric midpoint of the projected draws. On the current draws (532.5-612.3) that is about 807, a raise of the owner `cpu_ratio` budget. The brief refuses a raise; CLAUDE.md rule 2 makes it the owner's.
2. Remove the added solver work: a change to `_lower_bound_start`'s use in the multi-start or `_commit_runs` reverses a reviewed fix (D0-s3-02); window 2's per-call rise is unattributed. Neither is a nightly-lane repair; each is a solver design change.
3. Key the owner budget by runner class: `derive_cost_classes` keys a metric only when one budget cannot hold its draws (largest over COST_DETECTION x smallest); 532.5-612.3 is held by one, so a hand-keyed table is refused by `cycle_cost:class_rule`, and the ref23 cap it would give is a raise too.
4. Not taken, refused: shrinking the timed cycles or moving the fixture out of the lane.

## Nightly dispatch

Not dispatched: no fix head exists.

Carry: dismissed: no finding outside this seat's scope was measured
