Fix review: merge 6d1eb7ec38f99b513436f13b63d0e92009309a95

First round. Every measurement of plans was made at f2d7113d32; the two commits after it change nothing under custom_components/ (0 files), so those numbers stand at the head. Suites ran at the head joined with main 3e0d92eee2 (5033 merged; the join has no conflict).

**Read this first: `tests/replay.py` probably stays red in CI.** The search is cheaper, but by my estimate not by enough for the budget of 2.7082 (section 2). The red is main's, not this change's, and merging lowers it. CI has not read it: the replay job is skipped on 5034 and on main 3e0d92eee2.

RESULT houses=264 moved=0 stress_scenarios=55 moved=0 direct_cases=6400 different=0
RESULT cpu_ratio_base=3.294 cpu_ratio_head=2.989 budget=2.7082 ci_estimate=2.74
RESULT notices_without_text=3 left_after_update=0
RESULT f01=+1

## 1. No plan moves: holds

Instruments are the reviewer's own, in harness/. All 61 result fields but the solve time and the counted work are compared, to the bit.

| run | base e8abc421c1 vs f2d7113d32 | reach |
|---|---|---|
| plans.py, 264 random houses | 0 moved | 8 kinds of store, 33 each; 1, 2 and 3 zones, 88 each; humidity 160, draws and price seeds random, heat beside the charge priced 97, external heat 51, hours forced off 74. 219 searched, 105 with room made |
| st.py, the 55 scenarios of tests/stress.py | 0 moved | 26 searched, all 26 with room made |
| direct.py, hold_to_the_hour of both trees on random tanks | 0 of 6,400 differ | several hours served in 3,649 of them; up to 96 steps |

Two gaps in the 264: the 11 houses drawn as wood coil with three zones ran with two, and 15-minute steps ran over 12 hours. In the search, the 264 houses walk 106,267 tank steps in place of 631,608.

The instruments see a fault: with the walk started one step late in `fits`, direct.py finds 16 of 400 different, and 3 of the 6 first houses move.

**The proof, read and attacked.** `extend_dhw_temps` sets step i+1 from the temperature, power, weather, draw and heat beside at step i, and from parameters that do not change in the walk. So a plan cut at hour+1 gives the same first hour+2 temperatures, and a walk may start wherever plan and known tank agree up to that step. They do at each of the four call sites: `fits` at the charge before (tank of the plan given), the walk under the chosen level, `fits` at the hour (that walk), and the whole plan from its first changed step (an unchanged one gives argmax 0, a whole walk). The refusal of a forced-off hour moved ahead of the search; it could only discard the result before, so the outcome is the same.

**The one exception: a solve on a finite work budget, which follows a killed solve.** The walk is counted work, so a cheaper search leaves more for later optional stages. At a budget of 18,750 units, 29 of 120 houses change. The objective differs in 25: lower in 12, higher in 8, and by under 0.001 % in 5; the range is -6.7 % to +1.5 %. Control: with the search's own steps left uncounted in both trees, 0 of 120 change. So the meter is the only path. "No plan moves" is true without a budget.

## 2. cpu_ratio

`tests/replay.py --one tests/replay/synthetic-dhw-only.json`, alternating, on an otherwise idle 4-core box:

| tree | five runs | mean |
|---|---|---|
| base e8abc421c1 | 3.277 3.276 3.301 3.294 3.320 | 3.294 |
| head joined with main | 3.058 2.962 2.991 2.993 2.944 | 2.989 |

Head over base is 0.908 (pairs 0.887 to 0.933). This box reads higher than CI: CI read base at 3.001 and 3.029 (job 163716166577). Scaled by that, CI would read the head near 2.74, 2.67 to 2.81 over the pairs. That is an estimate, not a CI reading. Main before 5033 (dfbf802919) read 2.664 and 2.624 here.

## 3. The retired notice: holds

v11.3.5's own code, run on the stub, registers `combi_store_direct_slab` and `floor_return_implausible` as persistent and `return_sensor_shared` as not. These are the only three of its 83 notice texts gone at the head, in strings.json and in all six translations. `async_repairs` on the stub clears all three and leaves another entry's repair alone. Without the added id, one stays and the check is red.

## 4. Anchor and README: true

F01 goes 1 -> 2, +1. Control: on main without the change the plant is stale. README: the entities built for an install with hot water are 84, of which 20 are off by default, 19 sensors and the wood binary sensor; no button is off. doc_claims passes, 493 checks.

## 5. Planted faults

18 faults of my own, at least one per new production line. 17 turn the block of tests/features_model.py that covers the hold, or tests/setup_check.py, red. The 18th, `fits` started one step late, passes features_model, features_dhw, features_plan and guard_pins; `tests/optimality.py` catches it (1 of 116 red, 0 at the head). The other faults on that line are caught by features_model. The new tolerance check is red with `<` for `<=`. All ten new ledger rows replayed: each named script goes red.

No budget, claim file, golden, VERSION, manifest or release-notes line is in the diff. Fourth-party question: no line is more than the repair needs.

## 6. Suites, head joined with main 3e0d92eee2

Green: guard_pins 1198, features_dhw 217, features_plan 690, features_model 1199, setup_check 396, entities 3498, structure, comment_ratchet, class_ratchet, golden (57 fixtures, no drift against main), closure no-copies. closure check is green for guard_pins, setup_check and features_dhw, recorded here; other scripts were not recorded. mutation_table --scope changed --max 0 passes with an empty pool: it ran no mutant, which is why the ledger rows were replayed by hand. At f2d7113d32 it refused, and entities was red, on nine stale ledger rows; the head's last commit replaces them. stress (139) and optimality (116) are green at f2d7113d32.

Not checked: the architecture score the body quotes, tests/replay/install-away.json, env_drift.py --all, and the red history of the branch.

## Notes

- Note: replay: the budget is probably still exceeded in CI, near 2.74 against 2.7082. A CI reading of the head settles it; a raise is the owner's.
  Carry: #3394
- Note: body: "Red checks" says the first repair answers main's red replay. By the estimate above it lowers it and may not clear it.
  Carry: #3394
- Note: body: "No plan moves" holds without a work budget; with one, later stages get more work and some plans change.
  Carry: dismissed: intended effect of counted work
- Note: test gap: only optimality.py catches a walk started one step late at the charge before. No house in the hold's block cuts that charge to a part on a real tank.
  Carry: dismissed: caught by an existing suite
- Note: doc_claims stays green when the README says twenty-one; the count is true but unpinned.
  Carry: dismissed: count verified by hand
- Note: F02, F03, F04 and F13 of p2_fact_twice.py have stale plants. This diff does not touch them.
  Carry: dismissed: outside this diff
