Question: the replay cycle_cost reds are real CPU creep that no measurement change can absorb; may this group re-record (raise) the replay cost budgets by the tree's own rule over current CI draws -- synthetic-dhw-only cpu_ratio keyed 2.0215-2.5112 -> one budget 3.0264, synthetic loop_cpu_ratio 0.1527 -> 0.1948, install-away loop_cpu_ratio 0.2275 -> 0.2707 -- or should the cost be cut in the optimizer instead (a solver-quality change, not a hotfix)?

Seat fixer-r11-hotfix-replay-cycle-cost, base d27913bde5 (= origin/main at 2026-12-16T06:45Z). No code written; the brief says a raise needs the owner's confirmation before push, stop and report if it is the only option. Every number below was measured in this session.

Refusing rule: brief of R11-HOTFIX-REPLAY-CYCLE-COST ("A budget raise ... needs the owner's confirmation before push ... stop and report if it is the only option"); CLAUDE.md rule 2.

## Creep, not variance
1. CI draws, current code. `replay_draws.py fetch --cache $C --ci-runs 120 --nightly-runs 30` then `parse --cache $C --out new.tsv`: 415 rows from 83 jobs (2026-12-13..12-16). Graded at d27913bde5 exactly as the lane grades (`replay.cost_draws` + `draw_rulers` + `job_cost` per job):
   synthetic ref31: 27 of 27 jobs offend; ref28: 8 of 8; ref23: 18 of 23; ref47: 0 of 24; ref40: 0 of 1. install-away: 1 of 67 (loop_cpu_ratio).
   Null control: the same grader over the committed tests/replay_cost_draws.tsv offends 0 jobs of every class (0/33 ref31, 0/160 install-away).
2. Not run-to-run noise: in each job the memory arm is a second clean-CPU replay; on ref31 it reads 2.16-2.47 against budget 2.0841, beside clean 2.14-2.48. The lane's own 1x confirmation re-measure (attempts 2 and 3 of run 49503127358) read 2.2206 and 2.239, both over. Repeat-and-take-min cannot bring any of 27 ref31 jobs under budget: the lowest ref31 clean draw is 2.1414.
3. Code, not runner: `replay_draws.py interleave --pre <main d08ed31049, 2026-11-11> --post d27913bde5 --pairs 6` on one 4-core box: medians pre 2.1958 post 2.5937, post/pre 1.1812, post higher in 6 of 6 pairs. Null control: `--pre fdb191b008` (main at the last committed draw, 2026-12-11) `--post d27913bde5`: post/pre 1.0298, pairs split 3/3. CI's same-band classes agree: ref47 1.5508 (job 128866186676, 2026-11-08) -> 1.83-2.00 now; ref40 1.7266 (job 130240315059) -> 2.2542.
   Cause of the stale tables: COST_CUTS declares 689f33e265, 8a3ed5e2e8 and b392e366cd for install-away.json only; the committed table holds 2 synthetic draws after 17bb738485's cut, so every synthetic class budget but two rests on projected pre-November draws.
4. install-away loop red (attempt 4, job 152496038412): own-ruler figure 0.2041, re-normalised to the job's pooled loop ruler (87.74 ms, the synthetic runs') read 0.2423. Both rulers moved together for the owner run (ref_ms 27.78 vs 21.2-22.6; loop_ref_ms 104.1 vs 79-90), so the owner run's own ruler is the right one -- but own-ruler draws on ref23 runners already read 0.2288 and 0.2301 (jobs 152221602603, 152270768226) over 0.2275, so per-fixture ruler pooling alone does not clear it.

## What the rule gives (derive_cost_classes over the 83 new jobs)
synthetic cpu_ratio spread 1.83-2.51 (<2x) -> one budget 3.0264 (floor 1.513); loop 0.1948. install-away cpu_ratio 1044.93 (under the committed 1064.69, kept), loop 0.2707. Arms still detect: doubled lowest synthetic draw 3.66 > 3.0264; `draw_offenders` over new.tsv reports no arm not over budget.

## Options for the owner
a) confirm the raise: append the new rows to tests/replay_cost_draws.tsv, declare synthetic COST_CUTS for the creep window (d08ed31049..fdb191b008) with the interleave evidence, re-derive the tables by `derive_cost_classes`, reason in the commit message.
b) cut cost: bisect d08ed31049..fdb191b008 for the synthetic creep (1.18x on one box) and reduce it in optimizer.py; a production solver change, not this hotfix's size. A preserved partial optimizer.py edit (eed0086b8f on wip-sync/ext-fix-replay-synthetic-creep-d93ce82e) changes solve behaviour (skips descents, adds a pinned mask), not cost alone; not taken.
