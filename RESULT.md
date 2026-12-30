VERDICT: DONE. Repair the check, not the code.

# brc-hotwater-pin

Commit: `b78b1d2cdc1f926ab3e4cfa8112690e422504792` (refs/heads/handoff-wip/r12-brc-hotwater-pin), one commit on 2021c46d9f, two lines of tests/guard_pins.py. It does not need a5c8231e20 beneath it: the pin is green on both trees.
"Joined" below = 2021c46d9f + the custom_components/ diff f24cf262ab..a5c8231e20.

## 1. Cause, proven
Joined tree: red. The pin's tank starts at 45 C, and step 7 leaves it at exactly 60.0 C, the pump's outlet limit, whether step 7 runs at 3.0, 2.999998 or 2.5 kW (trace.py). The top-up buys no heat, so the take-back removes it. With the take-back replaced by `if False:` the old pin is green again (case.py, "no take-back").

## 2. What the pin guards, and what the owner loses
It guards the "step is full" bound in `usable`: mutant `plan[j] < p_dhw_max - 1e-6` -> `<=` (ledger cc3b33a8, killed by guard_pins.py). Loss for the owner: none found.
- By construction a charge is taken back only if the short hour did not get warmer, so a top-up that helps that hour is kept.
- The take-back also blocks every earlier step for that hour. In 4000 random synthetic cases there were 6851 take-backs; in 8 of them an earlier blocked step at full power could still have warmed that hour (up to 7.2 K). Control: 16827 of 16827 charges that were kept could.
- That does not reach the finished greedy plan: blocking only the step itself gave the same cost and the same worst shortfall in all 4000 cases (shortfall walks 63967 against 50307).
- Limits: single hot-water tank, 24 hourly steps, greedy stage only. Combi stores and quarter-hour steps were not swept.

New case: start 15 C, need 55 C, so step 7 ends under the outlet limit.

| guard_pins.py | rc | last line |
|---|---|---|
| joined + a5c8231e20's own guard_pins hunk, new pin | 0 | ALL 1094 GUARD PIN CHECKS PASSED |
| same + mutant (mutant dead) | 1 | 1 of 1094 GUARD PIN CHECKS FAILED (5b123e9e) |
| same + mutant, pin entry removed (mutant alive) | 0 | ALL 1093 GUARD PIN CHECKS PASSED |
| commit + mutant, no a5c8231e20 (mutant dead) | 1 | 1 of 1094 GUARD PIN CHECKS FAILED (5b123e9e) |

## 3. Eight cells and twelve stress plans
Not run: no production line changed.

## 4. Other reds on the joined tree (none repaired)
- `brc-v1135 simulate_trajectory_with_dhw upper_slab`: red only because a "production part" merge leaves out a5c8231e20's own one-line change to tests/guard_pins.py (`not _dc_called` -> `_dc_called == [1]`). With that line it is green. **Take that line along in the merge.**
- a5c8231e20 alone, not the joined tree: guard_pins.py ends in `IndexError: tuple index out of range` in `_brc_zero19_pins`, with and without this repair. The joined tree does not show it.

## Exact results
| script | tree | rc | last line |
|---|---|---|---|
| guard_pins | 2021c46d9f | 0 | ALL 1094 GUARD PIN CHECKS PASSED |
| guard_pins | the commit | 0 | ALL 1094 GUARD PIN CHECKS PASSED |
| guard_pins | joined, old pin | 1 | 2 of 1094 GUARD PIN CHECKS FAILED |
| guard_pins | joined, new pin, without the hunk | 1 | 1 of 1094 GUARD PIN CHECKS FAILED |
| features_model | the commit | 0 | ALL 1186 FEATURE CHECKS (MODEL SEAM) PASSED |
| features_model | joined, new pin | 0 | ALL 1186 FEATURE CHECKS (MODEL SEAM) PASSED |
| structure | 2021c46d9f, the commit, joined, joined + new pin | 2 | table with this change, and say in the commit which rows moved. |

**structure.py does not pass (rc 2), and did not before this commit.** It names no violation, only "3 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED": class_excess_loc, methods_over_150, module_excess_loc. Whoever joins the batch runs `python3 tests/structure.py --record` on the final tree; not recorded here, since the joined numbers differ (14010/16690 against 14007/16687).

Not run: prepr.sh, the scoped gate, the mutation ledger tool. The mutants were made by hand.
Scripts, run from a tree's root: trace.py, case.py, sweep.py (these need the joined tree, except case.py), cost.py `<tree|only-j|no-takeback> <out.npy>`.
