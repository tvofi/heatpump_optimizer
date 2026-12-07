Question: the replay `cycle_cost` red on PR #4174 is caused by this diff, and only a replay budget move or a seed-set narrowing that gives up measured optimality clears it. Which one: (1) raise `tests/replay.py` COST_BUDGETS["owner-2026-10-30-away.json"]["cpu_ratio"] (589.6842) under the mandate, re-derived by its documented rule over post-change CI draws; (2) narrow `_space_starts`' DHW-path seeds to option C or A from the PR body (CPU x1.27 / x1.17 on the sweep), accepting tests/optimality.py's `DHW flat` row at +0.1185 and option A's `flat/dhw-48h` +0.505; or (3) something else?

Seat: fixer-r11-red-4174, PR #4174, head 88ea84178db21e45c102d27bc0d51272203be977 (unchanged on origin); this ref adds 3e6b531f76 on top of it.

Refusing command (CI run 47729647167, job 146446629698):
  python3 tests/replay.py
  FAIL owner-2026-10-30-away.json: cycle_cost  [1 offender(s): cpu_ratio 1330 over its budget 589.7]
  1 of 206 replay checks FAILED

## The cause, measured

`PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json`. One 4-core cloud box, OPENBLAS Haswell. Each base/head pair ran at the same time, so both sides saw the same load. Base is the merge base 578ebe43c3; head is 88ea84178d.
- pair 1: base cpu_ratio 675.6462 (ref_ms 22.98, 1490.4 s); head 1403.2286 (ref_ms 22.58, 2916.3 s)
- pair 2: base 686.3827 (ref_ms 22.86, 1427.8 s); head 1422.4311 (ref_ms 22.26, 2822.8 s)
- null control (base vs base): 675.6 vs 686.4, a 1.6 % spread. Head/base: x2.08 on both pairs.
- CI agrees: the head read 1330 at ref_ms 20.67. Main's CI draws at ref_ms 20.7-23.3 in tests/replay_cost_draws.tsv read 433-444.

Code path: `_space_starts(..., headroom)` now feeds the DHW path's cold `_solve_space` multi-start. `_multi_start_minimize` refines every candidate in full. Spy probe on `golden.make(two_zone=True)`, counting candidates per `_multi_start_minimize` call: base 1 call, 5 candidates, 1.7 s CPU; head 1 call, 9 candidates, 3.3 s CPU. Single zone: 5 -> 8 candidates. The extra starts are the thermostat-anchored ones that are the fix itself. The PR body records the payments already tried: all 511 seed subsets, endpoint dedup, screen-then-refine. Every seed is the unique winner on some cell. To get under 589.7, the head must sit at or below about 1.34x base (589.7 / ~440 on CI). Only option A (x1.17) or C (x1.27) from the body reaches that, and each loses the optimality rows above.

## Other reds of the run, state at 3e6b531f76

- fast 2/4 `doc_claims`: repaired. Two new sentences in tests/stress.py went over 40 words (long units 95 -> 96); they are split. `ALL 449 checks PASSED`.
- fast 2/4 `entities --sample` and fast 3/4 `harness_headers`: one cause, repaired. The head's `--record-budgets` wrote `rss_attrib_mb` 0.0 into most rows of tests/stress_budgets.json. `budget_table_problems` returned 54 problems, and h7_memory_gate.py hit a ZeroDivisionError. The raise covered the CPU columns only, so 160 memory fields (rss_peak_mb, rss_attrib_mb, traced_peak_mb) return to the merge base's values. `budget_table_problems` now returns 0. Results: `ALL 2898 ENTITY CHECKS PASSED`, `ALL 112 HARNESS HEADER CHECKS PASSED`, `STRUCTURE RATCHET PASSED`. This restores main's memory budgets and raises nothing against main.
- fast 3/4 `features --sample`: not repaired, because it hangs on the seed ruling. `a flat fee moves no energy INTO either half of the day` fails only under OPENBLAS_CORETYPE=SkylakeX, CI's kernel. Base: day 42.97 -> 41.99, night 18.78 -> 18.72, PASS. Head: day 42.97 -> 46.65, night 18.78 -> 16.63, FAIL; the fee plan's objective is 109.3280 against base 109.3966. Under Haswell the head passes (43.06 / 18.13). The extra seeds reach a lower basin under the fee objective only. Probe: /tmp feeprobe (the features.py `_fee_plan` body), base and head at each kernel.
- `tests / mutation` and `mutation-autofix`: four added sites are unpinned (optimizer.py:2215 GUARD_OFF, :2216 CLAMP_DROP, :2234 GUARD_OFF, :2240 CLAMP_DROP). The mutation job refused before it drove anything, so autofix had nothing to pin. `--pin-killed` is deferred until the seed set is ruled, because option A or C deletes or rewrites these lines.
- `budget-raise-gate`, `pr-contract`, `gate`, `nightly-status`: not in this seat's brief. The first clears only on the owner's approving review.

Nothing was pushed to fix/r11-reintake-dhw-seeds. On an answer, this seat resumes from this ref.
