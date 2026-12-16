Question: route (a) -- the 3a96a0182a cut plus a re-cut of the synthetic draw set by derive_cost_classes -- turns `control:cycle_cost:lane_prints_notice` red, because the rule's fallback budget (max of the class budgets) can no longer see a 2x cycle on the slowest class's job. May this group (c) also declare the measured pre-#4183 drift as a synthetic COST_CUTS entry for the window 7a8e1c659a..dc0facbae7^1 (factor 1.108, cProfile call counts; no single commit), or (d) change the fallback rule / that control (out of scope as route (b)), or should the red be left to the class-rule redesign?

Seat fixer-r11-hotfix-replay-cycle-cost (resume1), base origin/main b07ba1e0a4 (2026-12-16T06:42Z). Code is commit d1848e39fa (this ref reaches it through 170ea845d7), titled "replay: re-derive the cost tables for #4183's intended all-off arm" (tests/replay.py, tests/replay_cost_draws.tsv); not handed off, prepr not run: the head is red on its own lane.

## Refusing command
`PYTHONPATH=tests/hastub python3 tests/replay.py` at the head:
  ok   control:cycle_cost:class_rule
  ok   control:cycle_cost:draws
  ok   control:cycle_cost:level_shift
  ok   control:cycle_cost:runner_class_fallback
  FAIL control:cycle_cost:lane_prints_notice  [failures held 0, over the ref53 border 1, unbanded 2; unbanded notice printed True]
Job 127046649273 (2026-11-05, ref47), moved under every band, is graded on fallback_budget = max keyed = ref24 3.3251: clean 1.5604 under the floor 1.6626, cpu arm 3.074 not over 3.3251.

## Attribution (deterministic, this seat)
cProfile of `tests/replay.py --one tests/replay/synthetic-dhw-only.json`, call counts:
  d6c5338c25 -> 3a96a0182a (#4183): arm_through 48 -> 96, _co_optimize 48 -> 96, simulate_step 32303 -> 46127, _dhw_build 53 -> 58 (the all-off arm through every stage call, D0-s3-02: intended). Null: edae518476 / d6c5338c25 / 98f4f5e892 / cd24b20638 / d27913bde5 identical on each side of it.
  18a60ea5f6 -> 689f33e265 (#3736): _lbfgsb_restart 239 -> 287; box cycle CPU 1.0062 (8 pairs): no synthetic cut.
  linprog 96/102/106 alternates across main between 689f33e265 and f213fba0a2 (bisect skipped 40+ commits): no step.
  Box interleave (replay_draws.py interleave, 8 pairs, cycle CPU = cpu_ratio x ref_ms medians): 980d2c9e39 -> 3a96a0182a 83.9 -> 91.6, 1.0912.
  Agrees with fixer-r11-hotfix-nightly-1216 (213c43c3ed): #4183 +6.0% total calls, +10.8% spread 7a8e1c659a -> dc0facbae7^1 with no step.
  Wall-clock scan of 13 main states, 4 rounds, is box noise (min cycle 78.4 at edae518476, 78.1 at cd24b20638).

## What the rule gives (at d1848e39fa)
CI draws: `replay_draws.py fetch --ci-runs 160 --nightly-runs 40` + `parse`: 365 rows, 73 jobs, 2026-12-13..12-16; 11 rows of owner-2026-10-30-away.json (branch-only fixture, 8dde6f8bb6) left out.
Without retiring draws, the new rulers (21-31 ms) fill the ref23/28/31 gaps and the rule merges them (ref30, 19.36-35.81): 10 draw_offenders (job 124914706691 clean 1.218 under budget 2.471's floor; 127042207792 clean 2.475 over).
Retiring the 212 pre-2026-11-12 synthetic rows of the classes below 35.81 ms: draw_offenders 0, level_shift 0; bands ref24 (20.3, 27.6), ref31 (27.6, 34.62), ref38, ref40, ref47, ref53; synthetic cpu_ratio ref24 3.3251, ref31 3.2578, ref38 2.3918, ref40 2.9145, ref47 2.5006, ref53 1.4361; loop 0.1527 -> 0.1745; install-away cpu 1064.6876 -> 1057.9654, loop 0.2275 -> 0.2441.
Retiring every pre-11-12 synthetic row instead: install-away's loop_cpu_ratio becomes class-keyed (job rulers pool across fixtures), 1 offender (152496038412 loop 0.2423).
Projecting the drift too (option c): 1.5604 x 1.108 = 1.729 >= 1.6626 and 3.074 x 1.108 = 3.406 > 3.3251, a 2.4 % margin: arithmetic, not yet run.
Architecture score: dS +0.0000 NULL (`score.py --diff origin/main`); `tests/structure.py` passed.

## Comms
seat_comms NOTE 1 applied (route a).
