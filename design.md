# R12-MOVE-M6-SOLVE-FRAME: the two solve paths take their shared steps from one frame

Plan ADR-R12-053 (plan/r12 45dd8548a043). Read and prototyped at 02aa84cfa6e4 (batches C and D, nzone-solver 8c4cc0581d0b). Also read: batch D's solver join bec346220cbe, whose diff from the base touches neither `optimizer.py` nor a module this group edits; solver-tank-credit r2 d41af7ab64ec; M3's work snapshot acd022a4aeae (no head pushed yet). A path without a directory is under `custom_components/heatpump_optimizer/`; a name said to be new is not in the tree. `proto/` holds one patch per part and the harnesses. No open finding: the evidence is the ADR's fitness functions, read by the harnesses here.

**Verdict.** The frame holds with no flag: it reads one record, and never asks which path filled it. Plans and figures are equal in every bit. No stop condition of the ADR is met. The design found one live fault of the class M6 is for (part C).

## Parts

| part | what | files | lands |
|---|---|---|---|
| A | the money enumerator can read a bill that a frame hands on | `tools/audit/classes/n_objective_as_money.py`, `dev/audit/config/class_ratchet.json` | first, alone; may start now. `proto/A.patch` holds the enumerator, not the ratchet rows |
| B | the frame, both paths on it | `optimizer.py` and the pins listed below | after A, solver-tank-credit, NZONE-SOLVER and M3 |
| C | the space path settles the house its bill paid for | `optimizer.py` (one line), a check | after B, if ruled in (`decision: orchestrator`) |

**Why A is its own pull request.** The enumerator follows a price closure by local name. In the frame the closure crosses a record, so at B today's enumerator refuses. A design may not rest on a grader changed in the same pull request.
**Why B is not split by path.** The space path alone on the frame raises `module_excess_loc` (20087 to 20127) and leaves every shared step at two sites. Its two commits stay separate for the reviewer.

## The seam

**Owner: `optimizer.py`,** alone. The frame is a function there and not a new module: it calls seven methods of `HeatPumpOptimizer`, and a second module would import the optimizer back. `dhw_planner.py`, `valve_store.py` and `thermal_model.py` are called as today and not edited. No caller changes: `_optimize_space_only(h)` and `_optimize_with_dhw(h, planner)` keep name, arguments and result, since `tests/features_plan.py`, `tests/features.py` and `tests/guard_pins.py` patch and call them; each becomes one line, `return _framed(self, h, lambda ref: self._solve_space_only(h, ref))` and its twin. **The lambda is part of the design:** handed over as a bare method reference, the solve is no call, and the N-confounded-learner census of `tests/entities.py` lost sight of `optimize`, its `_solve` and `optimize_in_process` (330 seams to 327).

New, all private to the module:

```python
class _Reference   # frame -> path: weather, anticipatory_weights, space_traj, objective, objective_batch, paid_cost_of,
                   #   baseline_power, baseline_end, baseline_cost (the house alone), anchor_power, p_min, p_max
class _Solved      # path -> frame
    space_power, heat_space, status, objective_value, trajectories, buffer_temps, wood_temps, source_kw
    end, reference_end                              # the two states the settlement compares
    baseline_power, baseline_cost, predicted_cost   # the bill, with every load the path carries
    log                                             # the path's own template and arguments
    dhw_power=None, store_flux=None, end_caps=None, reported={}, stamped={}
def _framed(opt, h, solve: Callable[[_Reference], _Solved]) -> OptimizationResult
HeatPumpOptimizer._solve_space_only(h, ref) -> _Solved
HeatPumpOptimizer._solve_with_dhw(h, planner, ref) -> _Solved
```

```
optimize -> _optimize_* -> _framed: weather, objectives, baseline and its bill, weights, anchor, pump range
                             -> solve(ref): starts, descent, walk, end, bill            (the path's own)
                           _framed: settle, fuel, saving, log, zone walk, _build_result, stamp
```

**The ADR's two differences.** *The baseline's cost.* The frame bills the thermostat's house once, and that figure enters the settlement on both paths, as today. The path returns its own bill: the space path hands the same figure back, the hot-water path returns what `DhwPlanner._baseline_dhw_economics` prices. *The end state.* The path supplies `end`: replayed on one, the published walk's on the other. The frame settles what it is given.

**Invariants.** Every step's order of effects: `_solve_objectives`, `_compute_baseline_power`, `_start_anchor` and `_anticipatory_weights` neither read nor write `_space_avail`, `_dhw_requirement` or `_combi_dhw_fraction`, so running them before the hot-water plan is built changes nothing. The solver's `except` stays in the space path. Both log lines keep template and argument positions (`tests/guard_pins.py` reads the fourth argument). `end_caps` is the parameter `_settle_horizon` has today: `None` is "no tank to settle", not a path flag.

**A change, stated:** the reference's hot-water end is set on a copy, where today the path writes into the state the baseline returned.

## Measured

| | base | A + B |
|---|---|---|
| shared steps with more than one call site (`proto/fitness.py`, of nine) | 9 | 0 |
| `tests/structure.py`: `duplication_copies` / `class_excess_loc` / `module_excess_loc` / `methods_over_200` | 2 / 15500 / 20087 / 6 | 1 / 15399 / 20084 / 5 |
| architecture score, `score.py --diff` | | +3.7054, no rise (copies 3 to 2: the scorer also counts a shared window of two statements, so its count is one above the row above) |
| the same with M3's package diff under both | | +5.2224 (copies 2 to 1), the ADR's figure |
| 50 golden scenarios, every result field by `repr`, and the log line (`proto/ab.py`) | | 2750 fields and 52 lines, 0 differ |
| 30 installs the goldens leave out (`proto/extra.py`) | | 1650 fields and 35 lines, 0 differ |
| process CPU of those solves in seconds, both trees running at once, golden / other | 240.9 / 92.2 | 240.5 / 92.5 |

The base already breaks two budgets, `class_excess_loc` (budget 15483) and `module_excess_loc` (budget 20068); B clears the first and lowers the second. That breach is the batch's to settle, not a raise for this group. B records its rows down on the base it lands on.

**Controls.** Each planted fault moves the comparison where its term is live: no tank caps (5 differences), the reference's tank left as measured (4), the fuel dropped from the saving (4), the breach not stamped (3); a sign flipped on the settlement breaks a golden invariant. On the goldens they were run on, the first two move nothing: those end with the tank above its requirement. `coldwin_*` in `proto/extra.py` ends below it. **Not proven here:** dropping `store_flux` moves no install tried, so B pins it directly (below).

| D12 setup | cells, one and two floors unless said | result |
|---|---|---|
| space only; hot water; buffer store; heat from outside; wood tank, wood coil | goldens | equal |
| combi store, with and without a second source | `combi_*` | equal |
| second heat source; priced fuels | `source_*`, `fuel_*` | equal |
| one and three zone groups, with and without hot water, and on a combi store | `groups*`, `combi_groups_*` | equal |
| clamped levels; priced duty switches; hot water blocked on a cold tank; a solver that raises | `clamp_*`, `duty_*`, `coldwin_*`, `fail_*` | equal |

Sensors present or absent reach this seam only as a filled or empty `_Horizon` field; no field is read anew. **Null control:** the whole group is one, an install's plan and figures do not move.

**Suites on the prototype.** Exit 0: `tests/features_plan.py`, `tests/features_model.py`, `tests/features_inputs.py`, `tests/guard_pins.py`, `tests/optimality.py`, `tests/typing_ruler.py`, `tests/edge.py`, `tests/manual_plan.py`, `tests/physics_metamorphic.py`, `tests/rolling.py`, `tests/class_ratchet.py`; these ran before the lambda, the only change since. `tests/features.py` fails one check of 6489, the source-text pin below. `tests/backtest.py` fails "storage pays where the spread is wide" with the same figures at the base. `tests/entities.py`, on the final prototype with `proto/B_pins.patch`: the same eight checks fail as at the base. Two of them read one thing more: the census names `_optimize_with_dhw`, a seam beside `_solve_with_dhw` now, whose row the patch has gained since that run; and twelve more sites count as unpinned, the twelve kill records below.
**Stress lane:** its result on the prototype is posted on this seat's comms ref, since the run is longer than the note could wait. The solve is measured above; the ADR's stop on the lane is read by the fixer at B's head, with the base as its control, before the handoff.

## Evidence the fixer owes

- **A.** Four plants run on the prototype each read one seam: the frame hands `objective` on; the path books `ref.objective`; the economics get `ref.objective`; the frame books `objective`. The clean fixture gains a frame, and the first three become `--perturb` rows in the ratchet. Null: 0 seams at the base and on B, existing controls unchanged.
- **B, failing test** in `tests/features_plan.py`: each of the nine shared steps has one call site in `optimizer.py` (`proto/fitness.py` as the check; it reads 9 today), with a refusal when a step is not found. Beside it, by spying on real solves: `_zone_walk` receives the combi flux the solve settled on, and `_settle_horizon` the tank caps on `coldwin_*`.
- **B, comparison:** `proto/ab.py` and `proto/extra.py` at the merge base and the head, then `tests/golden.py` in its default mode. No fixture moves; both claim files stay as they are.
- **B, mutation:** target lines are `_framed`'s saving, `end_caps`, `reference_end` and `stamped`. The kill rate of `optimizer.py` may not fall.
- **B, pins that follow a renamed body:** in `tests/entities.py` the P2 disposition of `_optimize_with_dhw` and its two rows in the learner registry become `_solve_with_dhw`, and `_optimize_with_dhw` keeps a registry row of its own; three records of `_optimize_space_only` and nine of `_optimize_with_dhw` under `tests/mutation_ledger/killed_by/optimizer.py/` are re-keyed the same way. `proto/B_pins.patch` holds the `tests/entities.py` rows. In `tests/features.py`, "both solve paths pass the baseline array into _build_result" searches the source for two literal arguments the frame no longer spells. It becomes a check on two real solves: the space plan's `baseline_power_schedule` is the thermostat's draw, the hot-water plan's is that plus the always-hot tank's; dropping either load from `_Solved.baseline_power` must fail it. The scripts under `dev/audit/harnesses/` that patch either method keep working, because both methods keep their signature; so do the two planted perturbations of `tools/audit/archscore/planted/` that look `_optimize_with_dhw` up.

## C. The space path settles a house it did not heat

`_optimize_space_only` bills `heat_space`, the draw the house receives, and replays the end from `optimal_power`, the draw as shipped. The two differ once the pump's approach is learned. The hot-water path walks what it bills. On the `shoulder` house without hot water, with a planted approach of 3 kW over two hours (`proto/end_state_probe.py`): settlement 8.28 and saving 1.08 as it is, 2.97 and 6.38 with the received draw; without an approach, no digit moves. Main 4230235afbe0 reads the same. The plan does not change, only the published figures.
The fix is the argument of `_replay_end_state`. B leaves the fault as it is, because B is judged on equal bits. `decision: orchestrator`: part C here with its own failing test, or a finding for the next round.

## Conflicts

- **solver-tank-credit d41af7ab64ec:** it conflicts with the base in ten places of `optimizer.py` without M6; those belong to its own join. The frame adds two, both in the hot-water path: the `solve_space` arguments (keep theirs, with `ref.anchor_power`), and the last lines, where `unpriced_space=shipped.unpriced` joins `stamped`. `_shipped_arm`, the serving arm and the objective's new argument stay inside the path. No interface here changes. B is cut on the merged tree, not merged across it.
- **M3 (snapshot acd022a4aeae):** none; its package diff applies to the prototype cleanly and touches no line of `optimizer.py`.
- **NZONE-SOLVER:** in the base. NZONE-CYCLE-SURFACE (`design/r12-nzone-cycle-surface`) changes `_horizon_weather` and `_day_mean_weather`, not a line B moves.
- `coordinator.py` is not touched. TEXT-comments-production follows B.

## Alternatives

- **The frame prices every load itself,** the path supplying powers only: `_baseline_dhw_economics` would go, with twelve call sites in three suites and one site of the enumerator, for a figure that already has one owner.
- **A helper before and one after the solve,** called by each path: both paths still spell the order, and a step can be dropped from one.
- **A base class with two subclasses:** the module functions of the solve take the one `HeatPumpOptimizer`, so the subclass would carry no state of its own.
- **Merging the two solves:** refused by the ADR.

## Stops

As ADR-R12-053, dates included. For B in addition: a branch in `_framed` on what the path is; one differing field in either comparison; a budget raise.

Carries: none received. Sent: the end-state fault (C). A lead for the orchestrator, not verified: a combi install (`combi_False`) plans 6.0 kW of space heat and 4.8 kW of hot water in one step on a 6 kW pump, at the base and on main.
