Fix review: changes needed fe8fa4f60fc878a3f49cb28bae8e34de30d080ef

Part HEAT, first round. Base a5b4956115a9a399e00bf0a157b2f22779569653. The head did not move during the review. Lines are the head's.

**In short.** Both harms are cured in the houses the repairs aim at. The false valve shift is gone wherever a pump entity or a house flow meter shows that the water stands. The hybrid law still gives the right heat, at about a fifth of the base's solver time. Two things need a change before the merge, both small: the hybrid step no longer gives the scalar walk and the batch the same bits (finding 1), and parts of the repairs can be removed without any test I ran turning red (finding 2).

## Findings, worst first

### 1. Scalar and batch no longer agree bit for bit in the hybrid step (changes needed)
- Where: `valve_store.py`, `_step_series_lift`, the new shortcut `return [q + zero ...]`. The scalar walk takes the shortcut alone; a batch takes it only if every candidate can. The others add `q` up `n_sub` times and divide, which rounds.
- Houses: hybrid source with a capacity limit and a small tank (100 and 300 L here; 500 and 1000 L are clean at 15 min).
- Number: whole 96-step trajectories, scalar against batch, 24 each. Head: 13, 5, 10 and 7 of 24 differ (100 and 300 L, one and two zones), at most 2.1e-14 K. Base: 0 in all 16 rows. In the step alone up to 196 of 600 differ, at most 3.6e-15 kW; base 0.
- Harm: none in heat or cost. It breaks what the `series_lift` docstring still promises ("the scalar step and its twin agree bit for bit"), and the PR's own pin allows 1e-12, so it does not see it.
- See it: `harness/traj_parity.py <checkout>`, `harness/parity.py <checkout>`.
- Smallest repair: let the shortcut form the same average, `circuit_total([q + zero] * n_sub) / n_sub`. Tried in a scratch copy: 0 of 600 differ in all 16 rows of `parity.py`. Python's `sum` does not do, it compensates rounding. Make the pin an exact comparison, with one cold candidate among hot ones.
- Carry: #4967

### 2. Four parts of the repairs can be removed and no test turns red (changes needed)
Each mutant ran against the whole of `features_model`, `features_actuation`, `features_inputs` and `guard_pins`. None failed anything the clean head does not.

| Mutant | What it does to a house |
|---|---|
| `coordinator.py:4412` `loop_still=False` | the pump judgement of `circulation` never reaches the shift |
| `thermal_learning.py:632` drops `loop_still` | the same |
| `_step_series_lift` shortcut without the two `t_end` conditions | tank at 38.5 over a lift of 38, 8 kW drawn: store 8.00 and source 0.00 kW, where 6.40 and 1.60 are right |
| `ValveCurveShift.observe` always renews `updated_at_h` | an old +9 K stays for good where the reading now supports +4 |

- The first two matter when a stop is shorter than a cycle: the reader sees the pump on both times and only `circulation` saw it change. I read this from the code; I did not run it as a plan.
- Dropping only `t_end >= floor_c`, or factor 4.0 to 2.5, also survives. I did not find a house where either changes the heat.
- Smallest repair, tests only: one coordinator cycle with a pump whose `last_changed` moved while it reads on; one step that starts above the lift and ends below it; the +9/+4 row sampled every half hour for 2.5 h (`harness/survivors.py` holds the last two).
- See it: `harness/mutants.py`, then `harness/wide.py`; results in `out/wide.txt`.
- Carry: #5016

### 3. Note: without a pump entity or flow meter the false shift is still there
- Where: `emitters.py:735` `loop_stopped`; nothing tells it the water stands.
- Houses: manual or smart_read valve, outlet and tank sensors, neither pump entity nor house flow meter, and a pump that something else stops.
- Number: same readings, shift -6.7 K at both ends. Such a plan followed for 24 h at -8 °C heats 13.2 instead of 33.6 kWh, coldest 17.0 instead of 19.5 °C (the base's row with the same false shift). In closed loop at 3 °C, 16 of 36 plans are made on it and the rooms are no colder. No worse than the base.
- Possible repair: take no shift from an outlet within a few kelvin of the warmest room. Not tried.
- Carry: #5016

### 4. Note: a hybrid solve takes about twice the time it took before #4967
- Finder's `plan_cost.py`, house `stv_store_hybrid_dhw_tank`, CPU seconds per solve, all arms side by side on one 4-core box:

| Law | Three solves | Process total |
|---|---|---|
| before #4967 | 5.2 / 6.8 / 4.5 | 16.7 |
| base | 49.4 / 66.0 / 46.2 | 161.8 |
| head | 12.1 / 9.6 / 10.9 | 32.9 |

- So it is not within the old time, but the tenfold cost is gone. At the finder's assumed factor of 5 this is 48 to 61 Pi-seconds against the limit of 60. That factor was not measured.
- Carry: #4967

### 5. Note: the new stress budget is measured, and sees most but not all of what it names
- 124.99 is real: 120, 125 and 135 in three runs, 172 and 182 in two later ones on the same box.
- The base's whole kernel gives 1013 and 1350, over the limit of 375, so that fault is caught. Eight substeps in the new kernel give 256 to 289 and pass. The comment in `tests/stress.py` says a substep-count regression is caught; only the guard pin does that.
- Smallest repair: the comment.
- Carry: #4967

### 6. Note: large tanks with a capped source get one substep
- `_lift_substeps` looks at step length and tank only, not at how much heat is drawn. At 1000 L and 15 min it picks 1. Worst error 0.61 to 1.05 kW at normal emitters and 3.39 kW at three times those; mean 0.006 to 0.041 kW. Eight substeps give 0.02 at worst. Random states, 1500 per row (`out/lift-wh.txt`).
- The mean is too small to matter to a plan. A floor of 2 for a capped source would cover it.
- Carry: #4967

### 7. Note: a pump entity that reads neither on nor off turns the shift off for good
- `circulation._flow` calls that state mixed, so `loop_still` holds. `loop_stopped` says such an entity "says nothing". Base -6.7 K, head 0 in every cycle. The plan then uses the plain curve, which is the safe side.
- Carry: dismissed: safe side, and rare

### 8. Note: two hybrid checks in `features_model.py` still fail
- "single-zone step: with the tank at the return ..." and "a hold under the curve ...". They are finding 2 of the #4967 review: the expectations are from before the law change. The clean head has six failures there; they match the six the #5016 review names on main. The finder's restored copies pass 9 of 9 at both ends.
- The commit repairs only that review's finding 1. While these are red, this script cannot guard the hybrid step.
- Carry: #4967

## What was asked, and the answer

- **Cold house of #5016: cured where a sensor shows the stop.** `solve_shift.py`, one and two zones, -8, 5 and 12 °C, pump off: the base plans on shifts of -2.9 to -11.1 K, the head on 0. At -8 °C the coldest room goes from 17.01 to 19.53 °C (one zone) and 17.79 to 19.50 °C (two zones), equal to the plan with no shift. `sticky.py`: the -3 K that lasted 8 h is gone by the first sample an hour later. #4962's `shift_while_standing.py` part B, the real input cycle: 0 in every standing step.
- **Closed loop with a pump sensor**, 36 h at 3 °C: plans off by over 1 K go from 20 of 36 to 0. Cost 15.22 to 15.19, coldest 19.78 to 19.66 °C. With a valve that really runs 6 K low, the coldest room is equal at both ends.
- **With a valve that really runs 6 K high** the base's coldest room is 19.94 °C, the head's 19.67, and a plan that knows the truth gives 19.50. The head loses no comfort the right plan would have kept.
- **Sensors that report only on change** hold: a pump off or a meter at 0 for 10 h still counts as stopped, through the real `InputReader`.
- **Wrong heat of #4967: still cured.** Against a 1500-slice walk, 100 to 2000 L, 15 and 60 min, the mean error is at most 0.041 kW.
- **Houses without a hybrid source: the same plan, bit for bit.** 36 of 36 equal: valve none, manual, smart_read and smart_write, one and two zones, -8, 3 and 12 °C, with and without a real shift. This compares the solver at a given shift. The shift itself changes only for manual and smart_read, by the code path.
- `VERSION`, the manifest and the release notes are untouched.

## Commands
Threads pinned to 1. `rc` is the return code.

| Command | Base | Head |
|---|---|---|
| finder `sticky.py`, `mutant.py`, `shift.py` | 0 | 0 |
| finder `solve_shift.py`, six rows | 0 | 0 |
| finder `dropped_checks.py` | 0 | 0 |
| finder `shift_while_standing.py` | 0 | 0 |
| finder `plan_cost.py` (`new`; `old` on the base) | 0 | 0 |
| `parity.py`, `traj_parity.py`, `stale.py`, `nullplans.py`, `loop_pump.py` | 0 | 0 |
| `lift_grid.py` | not run | 0 |
| `budget.py asis`, `8`, `1` | 1: the base has no such scenario | 0 |
| `basekernel.py base`, `head`, `old` | - | not recorded; all rows printed |
| `mutants.py`, 16 mutants and a clean tree | - | not recorded; all rows printed |
| `features_model.py`, clean | - | 1, six known failures |
| `features_actuation.py`, `features_inputs.py`, `guard_pins.py`, clean | - | 0 |

The finder's `lift_law.py` cannot run on the head: it edits the fixed 8 substeps, which are gone. `lift_grid.py` is mine and takes its place. `loop_pump.py` is the finder's `loop_shift.py` with a pump reading, a real valve offset and a shorter run. The other harnesses in `harness/` are mine too. `parity.py` and `traj_parity.py` had early runs that stopped on a fault of the script; the rows here are from the repaired ones. In `out/`, a run's code stands at its end where it was kept.

## Not covered
- Three or more zone groups with a hybrid source; the cost of a two-zone hybrid plan; anything on a Pi.
- `smart_read` through whole plans with a false shift: read as the same path as `manual`, run only at the sample.
- The closed loop at other outdoor temperatures than 3 °C, or with two zones.
- The full gate, `env_drift.py`, the mutation table, the body, and the test scripts not named above.
- The `features_model.py` failures were not re-run on the base.
- Everything outside part HEAT, the learner changes for #5016 (2) to (6) included.
