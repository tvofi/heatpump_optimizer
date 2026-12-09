Question: CI's coil-wood red on #4183 (`tests / fast (3.14, 2/4)`, job 148304641227) is caused by the PR's cold all-off ranking in `HeatPumpOptimizer._solve_space`. The repair that removes the cause re-adds a descent from the all-off plan on the cold DHW solve, which the PR's design (D0-s3-02, "ranked against the committed plan, not descended from") removed. May the fixer depart from that design, or does the group's designer re-cut it?

Seat fixer-r11-nightly-slow-lane-4183-red4, at PR head 2140612bf629c46975c485a2c3ba7904c8fd7685; code tip 59f1136e7b (item 1 only).

Evidence (commands and outputs in handoff-body/r11-nightly-slow-lane-4183-red4, `## Red checks`):
- CI red 1.1728 K / 0.009930 kW at 2140612b is byte-identical to the red at da5f85dc (job 147979947229). It is green at fb56243f, which has the same custom_components/ and tests/features.py. Main's production delta between those two runs is arbiter_record.py and store.py only. So the red is deterministic on one CI runner class, and which runner a job draws decides it.
- The red does not reproduce here: four OpenBLAS kernels via `cloud-setup.sh --kernels`, five more `OPENBLAS_CORETYPE` classes, and numpy with AVX512 disabled. In the block, head (merge tree 2d0887e3) and main d6da72aa print byte-identical gaps under every kernel.
- Over 500 CI runs since 2026-12-05, the only `fast (3.14, 2/4)` job failing this row is #4183's.
- Perturbation: forcing the cold ranking's predicate true (`... - 1e-9 or True`) reproduces the failure class on every kernel: priced vs published 3.51-4.24 K, credited vs applied 0.027-0.036 kW. `_co_optimize` prices the coil from the cold solve's plan; when that plan is the undescended all-off plan, the warm re-solve descends away and publishes another plan.
- A candidate repair: descend from the all-off plan only when it wins the cold ranking (`_relaxed_plans(..., [off], ...)` then `_commit_runs`). Under the forced predicate it gives gaps 0.0 / 0.144 / 0.011 / 1.7e-5 K (SkylakeX/Haswell/Sandybridge/Nehalem). Haswell's 0.144 K is still over the 0.05 K cap. Committing from `[off]` without a descent changes nothing (gaps identical to the unfixed tree).
- No failing-first test exists: the predicate never fires naturally in any features block on any kernel here, so no mutation proof can be taken.

Refusing condition: fixer.md step 17 ("a group's architect note followed; a departure is raised, not made"), step 2 (failing test first), and no in-container reproduction of the natural trigger.
