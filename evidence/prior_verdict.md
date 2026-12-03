Fix review: blocked 02dde25a955672e11622d68d8fc84fa05e21699c tests: optimizer.py:4604 repairs_caps survives BOOLOP and throttling-drop mutants; a capped non-throttling install silently loses the branch

bus-nonce: rev4037-1796252718

Round 1, full review from a detached worktree at 02dde25a955672e11622d68d8fc84fa05e21699c (merge base 7c9ffb609d = origin/main; `git merge-tree --write-tree origin/main 02dde25a955672e11622d68d8fc84fa05e21699c` exit 0).

## Block

- `repairs_caps = power_caps is not None and throttling` (custom_components/heatpump_optimizer/optimizer.py:4604) is the fix's own gate predicate: `_first_solve_branches` reads it. Its `throttling` conjunct is pinned by no test. `_build_space_power_caps` (optimizer.py:4950-4991) builds `power_caps` on a non-throttling install whenever `power_caps_extra` (T2's fuse guard, shadow solves), `space_blocked` or an Off window is set. On that domain both mutants below turn the branch off and ship today's plan, and every test stays green:
  - M10, CI's own BOOLOP at 4604 (`power_caps is not None or throttling`): survives `PYTHONPATH=tests/hastub python3 tests/features_plan.py` (ALL 101 PASSED; ev/mut_M10_boolop_4604.txt). The body's Unpinned-sites line for `optimizer.py:4604 BOOLOP` names a killing check (`no solve branches ... throttled cells`) that does not kill it at this head. The off-side cells either build no caps or force `throttling=True`, so the two operands never differ there.
  - M7 (`repairs_caps = power_caps is not None`): survives features_plan.py (ev/mut_M7_repairs_no_throttle.txt) and the full `tests/features.py` (rc=0, 15m51s; ev/mut_M7_full_features.txt).
  - Non-equivalence measured (ev/m7_probe.txt, ev/m7probe.py): the finder's `_switch_solve` house at -2 degC with `_build_space_power_caps` returning `(False, full 5.5 kW caps, None)`. Head: flags `[True]`, duty-cycle publishes 31.41932215906225. M7: flags `[False]`, duty-cycle publishes 31.480083353859808, the base's excess of 0.0608 restored.
- Owed: an on-side cell beside the off-side loop in tests/features_plan.py that pins the branch on a capped, non-throttling install (e.g. `_build_space_power_caps` patched to `(False, np.full(n, 5.5), None)`): flag `[True]` on the first solve, and the published objective at most each arm's. It must kill M7 and M10 and pass at the head. Correct the 4604 BOOLOP line in the body to match.

## Findings

- Residual: the forward-carry (arm ranking and publish read one objective) is not yet in R11-OUTSIDE-HYBRID-SOURCE's or R11-OWNER-WOOD-COST-SAVING's `brief` on origin/handoff/audit-r11-roster; the body routes it through the relay's carry fold at merge, so confirm it on the next round's head. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Evidence

- RESULT mutation proof (my own mutants, ev/mut.py driver, `tests/features_plan.py` at the head with one replacement each): M1 flag off KILLED (3 red); M2 entry restore off KILLED (1); M3 winner restore off KILLED (2); M4 no reuse of the first stage call KILLED (1); M5 last arm wins without `_better_objective` KILLED (4); M6 operand/unpriced slices swapped KILLED (2); M8 `dhw_pins is None` dropped KILLED (1); M9 arm order swapped KILLED (2); M7 and M10 SURVIVED (see Block).
- RESULT both ends: head `tests/features_plan.py` ALL 101 PASSED (ev/features_plan_head.txt). Base 7c9ffb609d with the head's script: 4 of 101 FAILED, the same four checks the body names, with the body's figures (`both 31.480083353859808, operand 31.41932215906225`; unbranched 31.288302680744128 both) (ev/features_plan_base_with_head_script.txt).
- RESULT finder's harness `r11_honest_starts_runs.py scan` (head's harness file at both ends, Haswell, OPENBLAS_NUM_THREADS=1): base duty-cycle 2 of 13 [-3,-2] largest 0.0608, modulating clamped 6 of 13 [-8,-6,-5,-1,0,2] largest 0.1018; head 0 of 13 on both; null days 0 of 13 at both ends. This matches the body's Haswell row (ev/scan_base_haswell.txt, ev/scan_head_haswell.txt). Other kernels and the `coopt` CPU table were not re-taken.
- RESULT state class: a subagent's grep of optimizer.py, dhw_planner.py and duty_legs.py lists the attributes the arms mutate on the optimizer as `_space_avail` and `_dhw_requirement` (both restored in `_lowest_arm`) and `_floor_l1_scale` (set in a nested `move_starts`, not traced). There are no module-level runtime caches.
- RESULT figures: class_excess_loc 17053 -> 17043 and module_excess_loc 21808 -> 21806 at f1ad2a3a7b; the merge with main carries module_excess_loc 21803 -> 21801 at the head (main lowered it by 5). `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. `score.py --diff 7c9ffb609d`: `Architecture score: dS +0.0000 NULL`.
- RESULT untouched: VERSION, manifest.json, RELEASE_NOTES.md and both claim files have an empty diff against the base. env_drift was not run by me; the body's run is cited.
- RESULT design: design/R11-SEAM-solver-coopt at 45c1d559c9, `Design review: approve 45c1d559c9...` on design-verdict/R11-SEAM-solver-coopt (0635d2897b).
- RESULT CI: `merge_train.py classify` at this head still read WAIT (`pending: gate red: none`) through 23:37Z (ev/ci_classify_poll.txt). The block above does not depend on it.
- Roles current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
