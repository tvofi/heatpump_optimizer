STATUS: FINAL

# R12 pre-intake verifier: D9, lens 1 of 3 (V1 reproduce)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktrees, 4-vCPU shared box, one harness at a time per sub-seat
(three sub-seats in parallel; load1 0.3-3.1). Input: `r12pre/find/D9-k1` (1 finding), `-k2` (0), `-k3` (5) = 6 findings.
Each was re-run with the finder's harness exactly, with its perturbation and its null control; then the method was attacked
(verifier.md step 3). Security/privacy findings dropped: 0.

| id | verdict | re-run (base -> perturbed; null) | note |
|---|---|---|---|
| D9-k1-1 | confirm | msm/cycle default max 2 (null) vs duty series 3,6,6,6,6,6,6,5,6,6,3,5; tiles_fuse_duty max 16 (main 64, tile 45, fuse 13); `--perturb drop_unpriced` msm 6 -> 4 in all nine 6-msm cells, CPU down 10/10 | counts exact and identical to the finder's. CPU B1 tallies came out lower (duty arm 9/12 vs 11/12; grid 5/10 vs 7/10; clamp 1/10 vs 6/10; tiles_fuse_duty 12/12 both): timing only, so they are unresolved until the quiet box re-takes them, not refuted. Reachable in production: one observed stop episode prices a stop at 1/6, and a stop of 0.01 already gives msm 6 |
| D9-k3-1 | confirm | leak:8192 retained 10616-11073 B/cycle, lane_fails 0; leak:32768 34679-35611, lane_fails 5; floor 4096 -> leak:8192 lane_fails 5; clean 2629-3489, lane_fails 0 | the 82x compares a 3-difference window against B4's post-warm-up slope. 431 MiB/yr matches the net ~8.6 KB, not the gross 11 KB |
| D9-k3-2 | confirm | outside2x:const.finite_float loop_calls 2879/2891/3041/2890/3041 = clean, pkg_calls 85271 -> 93926, lane_fails 0; outside2x:coordinator._comparable_ts 3515-3725, lane_fails 2 | coordinator share 0.336 reproduced. The example's own cost is ~0.3 ms/cycle (provisional) |
| D9-k3-3 | confirm | tariff 8/54 x2: sweep median 1.008 (factor 1.414), checks_fired 0; dhw 36/54: median 1.942, checks_fired 1; null median 1.007, checks_fired 0 | partly documented at stress.py:353 and 1991-1993, but the comment at 1991 says the per-scenario channels cover a gap they do not cover for a slowdown outside the kernels |
| D9-k3-4 | confirm | warm candidate x2: cold counts and plans bit-identical, warm evals 1.0392-1.1674x in 20/20; identity null 0/20 | tests/optimality.py's warm candidate-count pin catches this injection (7 vs 6). Nothing meters warm cost, and these moves are under the 1.80 factor |
| D9-k3-5 | confirm | slope null 386.8 -> leak 2437.4 B/solve (+2050.6); probe leak2k passes 3/3 at traced 1.11 MiB, 1 optimize call per probe; pos1m fails traced 3/3; null passes | the production worker is one persistent Popen with no recycling. Medium is borderline because no leak ships |

Totals: 6 confirm, 0 refute, 0 void. Per-finding readings, attacks, metric definitions and load1/thread_factor are in `verdicts.jsonl`.
