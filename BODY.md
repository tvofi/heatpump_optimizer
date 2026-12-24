One owner per physical law in the plant model (`R12-SEAM-plant-laws`), built to the approved note `design/R12-SEAM-plant-laws` 394865fc34. Heat at a draw, its inverse, the part-load level, the supply ceiling, the combi and coil floors, the Carnot bound and three duplicated terms each have one spelling, read by the scalar steps, the batch, the planner, the published prices and the experiment.

- #4651, #4706, #4656: `cop_law.derated_cop` floors the derated COP at 1.0; `delivered_heat_kw` and `power_for_heat_per_cop_kw` are the forward law and its inverse everywhere, floored alike. The factor is read at the compressor's level: both walks pass it, and `WeatherSeries.dhw_power_kw` carries the hot-water draw into the space solve and into the buffer-cap repair, which inverts for one leg beside the other. The combi flux a published plan is scored on, and the flux exchange's, read that level too. The hot-water taper's cap takes the COP that floors the law it bounds.
- #4706, the experiment: `HousePlant.pump` carries the band and derate, so the bookings, the sizer, the probe's top heat and the adoptability check use the delivered heat, and `_valve_drive` replays a booking as the draw that ran.
- #4650: an unvalved circuit takes at most `min(ua, C/dt) * (ceiling - T)`, the valved branch's law at the hottest flow. The excess comes off the pump's heat, the circuit and the balance, and is booked as refused. A solve descends on a batch with the ceiling lifted until a run ends where the law reads another value; that start and every later one of the call then run under the law (`optimizer._Descents`). Scores and the shipped plan always keep the law. The finite-difference kernel moves unchanged to `fd_gradient.py`, a new file outside the roster entry.
- #4649: a combi's net draw is held at each stability sub-step, scalar and batch, to what the store has above min(inlet, ambient).
- #4648: a coil debit is held to the wood tank's heat above inlet, on the walk and in the planner's credit; the rest stays on the draw.
- #4652: a map cell above the Carnot COP is refused, with its own message in all six languages.
- #4693, #4549, #4695: `buffer_loss_kw`, `floor_weighted_room`, `_single_zone_rates`, `battery._soc`, `entity.KeyedHeatPumpOptimizerEntity` (the note's `KeyedEntity`, named so the round instruments that count the base's users keep counting it), `optimizer._capped_value`, `wood_fuel._no_advice`.
- #4729: production was right and unpinned; the check is added.
- A fixed-speed pump, minimum power equal to maximum: `partload_factor` has the draw's shape on an empty band too, so the batch reads 1 at every draw. It returned a bare 1.0, which raised in every such solve at a derate.
- The descent arms rank at the hot water as planned: the priced shortfall reads a walk whose hot-water leg derates at its own draw (`dhw_alone`), the draw the planner sized it at. The published walk and objective keep the compressor's level.

Closes #4549
Closes #4648
Closes #4649
Closes #4650
Closes #4651
Closes #4652
Closes #4656
Closes #4693
Closes #4695
Closes #4706
Closes #4729
Closes #4769

Behaviour per setup. In every row, with no derate and below every bound, the floats are main's.

| setup | what differs | cell |
|---|---|---|
| no hot water | ceiling if unvalved; floor and inverse with a derate | `4769 sweep`, hot water `none` |
| one zone, unvalved | slab held at the ceiling; a summer solve takes main's evaluations | `unvalved direct plant caps slab ... (two_zone=False)` |
| several zones, unvalved | upper floor and slab each held by their own share | the same check, `two_zone=True` |
| valved | ceiling not reached: the tank bounds the flow | `4769 sweep`, valve `manual` |
| fixed-speed pump, any of the rows below or above | nothing: an empty band has no derate, and the plan is the base's | `a fixed-speed pump's batch is its scalar walk ...` |
| hot water with a derate | the house is heated as on the base; the published tank reads both legs | `a house with hot water and a derate is heated ...` |
| combi tank | draw held at the floor; charge derated at both legs' level | `a combi's net draw is held at each stability sub-step`, one and two zones |
| separate tanks | two-leg steps derated at the combined level | `the space solve's simulations derate at space + hot water` |
| wood tank with coil | relief and debit bounded, plan and walk | `the planner's coil credit is the walk's own` |
| hybrid source | pump heat compared at the combined level | `D12 P5 DHW axis` and `tests/wood_advisor.py` |

A stored map that holds a super-Carnot cell falls back to the modelled curve, as any refused map does, until the cell is corrected.

## For the owner: the solver work the supply ceiling costs

The earlier head took about twice main's steps in six stress scenarios. That cost is gone: each takes the base's steps, evaluations, objective and plan exactly. Two costs remain, and no budget is raised for either. "Base" below is the batch base da7d20be5e, whose steps on these rows are the ones the earlier table gave for main.

| scenario | steps, base | steps, here | growth | objective, base to here |
|---|---|---|---|---|
| `light_new/shoulder` | 1337190 | 1337190 | 1.00x | 1131.655903, equal |
| `summer/1z/dhw` | 210616 | 210616 | 1.00x | 6437.293437, equal |
| `summer/2z/dhw` | 80440 | 80440 | 1.00x | 10599.640819, equal |
| `summer/2z/dhw/pin-off` | 79672 | 79672 | 1.00x | 10599.640819, equal |
| `summer_negative/1z/dhw` | 211146 | 211146 | 1.00x | 6436.521615, equal |
| `summer_negative/2z/dhw` | 80970 | 80970 | 1.00x | 10598.868997, equal |
| `light_new/winter`, where the ceiling binds | 3650834 | 5653394 | 1.55x | 31.980741 to 32.249282, the law's price |

Not cured: a two-zone house without hot water, no valve, on a summer day at a low heating flow. Its first start is refined under the law. The plan is the base's in every row.

| two zones, no hot water | flow, C | steps, base | steps, here | growth |
|---|---|---|---|---|
| summer | 28 | 75552 | 634464 | 8.40x |
| summer | 32 | 75552 | 280416 | 3.71x |
| summer | 36 | 75552 | 345600 | 4.57x |
| summer, negative prices | 28 | 75552 | 857760 | 11.35x |
| summer, negative prices | 32 | 75552 | 392160 | 5.19x |
| summer, negative prices | 36 | 75552 | 299040 | 3.96x |

The heaviest stress scenario, `shoulder/tariff+pv+cycle`, takes 14491656 steps on both trees, so the dearest row above is about a seventeenth of a solve that already ships.

## Head

`c8e0dd05b9a12eacacb8aad1ebead141e3328554` continues the live head `1959104b715e2f48bf4b3587b20231a98febe333` with four commits: `a07920d6ac`, one check of `tests/features_model.py`; two merges of `origin/main`, `7e94959af0a127d22db05755fe12af788637afbf` (#4872, #4867, #4904) and `c9c5b96f4fc1dfcf5918245b6e50f6ba1caebd75` (#4876); and `dev/audit/config/scopes.json` as `69b4891c5a` has it, byte for byte. No production line is written by hand here. Neither merge needed a hand resolution: `tests/structure_budgets.json` went through the ledger driver, and no budget is above main's. The paragraphs below describe the earlier heads.

`1959104b715e2f48bf4b3587b20231a98febe333` merges the authored code head `3209bc88bdab99987f56ef5172523e202c81f8ed` and then merges origin/main `d46b45d398` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`3209bc88bdab99987f56ef5172523e202c81f8ed` is a merge commit whose tree is identical to the reviewed `e540d13d5d9fa5a1593565dce98add951037d180` and whose first parent is the pull request's previous head `654748c7c7f4f5d7505f96dd6a3e541aeef0e191`. The text below describes `e540d13d`.

`e540d13d5d9fa5a1593565dce98add951037d180`. It continues `0cfc99a3b7d347cdd146408c4c5e1731941bef52`, the head reviewed last, with this round's repairs and two merges of `origin/main`, 47d1ccda4ec6353cfe235dab2b845db5c85165de and then f9d635d981 (#4897). The second conflicted in `tests/features_model.py` alone, where both sides appended a block: both are kept, main's first. Main's delta there touches no solver or plant module. Figures below that name da7d20be5e as base were taken at the earlier heads and say so.

How the conflicts with the base were resolved:

- `tests/wood_advisor.py`: `a585cd63b7` had resolved the conflict with main, this branch's `_no_advice` check and main's four #4808 checks sharing one closing parenthesis at the end of the file. Merged with da7d20be5e it conflicts no more. Relative to the base the file changes in two places, the two-leg count check and the `_no_advice` check, and every check of the base is kept; the script passes.
- `thermal_model.py`: the base reads the pump's maximum outlet through its parsed settings and this branch added the flow ceiling beside it; both lines stay, the first in the base's form.
- `tests/features_model.py`: both sides appended a block; both are kept, this branch's first.
- `tests/structure_budgets.json`: the ledger merge, then re-recorded.

`VERSION`, the manifest, the release notes and `tests/golden` are the base's, byte for byte.

## This round: what was found and what changed

Round 4, after the red of `tests / fast (3.14, 4/4)`:

- The check `the combi flux a published plan is scored on ...` asked three things of real solves, and one of them was not about the law: that the solve has a step with space heat and hot water at once. At derate 0 in one zone CI's solve had none. Both comparisons with the law were true in that row.
- Whether such a step exists at derate 0 is the solver's choice. On the Mac used here it is 0 steps on main `d46b45d398`, main `7fb57fa32c`, the reviewed `e540d13d5d` and `1959104b71` alike, so neither this branch's product change nor its join with main moved it. A relative price noise of 1e-12 moves the hot-water steps from 50 to 48.
- The derate 0 rows now ask what they are there for, that the level is not read: the flux at a space plan 1 kW higher is the same. The derate 0.3 rows still need steps with both legs, since the flux at the hot water's own draw must differ; one zone had 6 to 7 of them under the same noise.

- `dev/audit/config/scopes.json`: the audit's D5 seat s10 takes `tools/release/**` from s2. With main's copy s2 holds 4530 units at this tree against a cap of 4500, with this one 4358, and s10 holds 3999. The count is `scopes_ledger_line` of `tools/pr/prepr.sh` against main `c9c5b96f4f`.

The round before it:

1. The blocked item. `partload_factor` returned a plain float on an empty band whatever it was given, and `simulate_trajectory_batch` indexes it per step. The repair is in the law, so each reader gets the draw's shape. Building the matrix only on an open band, the reviewer's copy, repairs the one reader and leaves the law's contract broken for the next.
2. Found by this round's null control, and in both heads reviewed before: with a derate, hot water and an open band, some houses shipped no space heat at all, status `optimal`. Hot water is planned at its own draw and walked at space + hot water, so the heated arm carried a shortfall the all-off arm did not, and at the hot-water slack price it outbid the day's comfort. 8 of 42 houses with the first repair alone, the same eight at 0cfc99a3b7, 0 of the same 42 on the base, 0 of 89 with the second.

What stays: the published hot water of a two-leg step is still short of its plan at a derate, since the planner sizes it at its own draw. That is the first forward carry.

## Mutation proof

Round 4, on the merged tree, the check's own block run with a fault planted at run time:

- as it stands: green.
- the scored flux taken at the hot water's own draw: red, in both derate 0.3 rows.
- `delivered_heat_kw` reading the level at derate 0, by 1e-6 per kW: red, in both derate 0 rows. In one zone only the new comparison sees it: there the old one, against the hot water's own draw, stays true.

The rounds before it:

`PROOF custom_components/heatpump_optimizer/thermal_model.py:2556 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`

This round, on copies of the head, the new checks of `tests/features_model.py` that go red:

- `partload_factor`'s empty-band return back to `1.0`: all three fixed-speed checks. To zeros: the same three. Its guard moved to `< 0.0`: a division by zero in the first of them.
- the rank read from the published walk: `a house with hot water and a derate is heated ...`, on its heated and equal-shortfall clauses. The published walk taken at the hot water's own draw: the same check, on its published-tank clause.
- `dhw_alone` not reaching the combi charge: `a walk of the hot water as planned charges the combi store at its own draw ...`.

Failing first, at 0cfc99a3b7: the three fixed-speed checks, with all 12 fixed-speed cells raising and all 12 modulating cells passing. At the first repair alone: the ranking check, its derate 0 row passing.

The earlier rounds' proof:


The previous repair's lines, mutated by hand on copies of 0cfc99a3b7 against `tests/features_model.py`; the check named goes red:

- the level dropped from the scored flux: `the combi flux a published plan is scored on ...`; from the exchange's series: `the flux exchange hands the space step ...`; from the exchange's call: `the flux exchange passes the space plan it fixes`.
- the COP dropped from the taper's cap, and from its reader in the top-up: `the hot-water taper's cap is floored as the forward law is ...`, once each.
- never returning to the law: `a winter plant the ceiling binds on ...`, one and two zones. Always returning to it: `a summer solve with starts over the ceiling ...` and `a valved plant's solve moves by no evaluation`.
- the memo kept across the switch: `a winter plant the ceiling binds on ... (two_zone=True)`.
- `res.fun` read in place of the memo's value, and a dropped memo point read as unequal: `a run stands where the law reads the lifted batch's value ...`.
- the lift taken without the law's batch: `a multi-start given no batch objective makes no batch call ...`.
- the ceiling not lifted: that summer check and both `a lifted batch refuses exactly 0 ...` checks.
- the two-zone test off in `_with_continuation`: the summer check.

Failing first: at the merged design with neither finding repaired, `the combi flux ...` is red. With the first repaired alone, `the hot-water taper's cap ...` is the one red of 406.

The group's added lines, mutated by hand, with the checks of `tests/features_model.py` that go red:

- `derated_cop` returns the bare product: `part-load derate floors delivered COP at 1.0 ...`, `power_for_heat_kw inverts delivered_heat_kw ...`, `the hot-water and top-up inverses undo the floored forward law ...`, 5 in all.
- `direct_excess_kw` returns 0: `unvalved direct plant caps slab and upper at flow_heat_c ...` on one and two zones, `the ceiling's excess is booked ...`, 6 in all.
- `combi_net_floored_kw` returns its input: `combi store draw stays at or above min(inlet, ambient) ...`, `a combi's net draw is held at each stability sub-step ...`, 6 in all.
- `dhw_coil_debit` returns no excess: `apply_dhw_coil caps debit ...`, `dhw_coil_debit: a tank at or under inlet gives nothing ...`.
- `_grid_refusal` without the Carnot test: `4769 sweep: a wood tank ... every COP reader at or under Carnot ...`.
- the level dropped from the combi charge, from the hot-water leg, and from the batch: one check each, `a combi store's hot-water charge beside space heat ...`, `part-load derate floors ...`, `the space solve's simulations derate at space + hot water ...`.
- `_valve_drive` back to `q / cop`: `a booked draw replays as itself behind a valve ...`. The step booking back to `P * cop`: `sysid books the step, sizes it and tops a probe ...`.
- the buffer-cap repair on the bare weather: `the buffer-cap repair replays and cuts at space + hot water ...`.
- `presets.derive`'s `upper_emitter == EMITTER_FLOOR` off: both `two-zone preset with upper_emitter=floor ...` checks.

## Null control

- This round: an inert comment on the empty-band guard leaves the new checks green. At derate 0 the three trees agree in every row of the review's table. A 2 to 3 kW band must and does read the derate.
- An inert edit in `_Descents`' docstring: every check of `tests/features_model.py` green. An inert comment on `derated_cop`: the same.
- Goldens: `tests/env_drift.py --all` reads `NO UNCLAIMED DRIFT: 57 scenario(s)` and `NO STALE FIXTURE`; no fixture is claimed here and both claim files are the batch base's, byte for byte.
- Derate 0: the scored flux and the taper's cap read alike at both ends, and the new checks carry derate 0 as a row that must not read the level.
- A valved plant: the lift moves no evaluation.

## Figures

Round 4, at `a80c29303f`, before #4876 and the scope line, on the Mac: `tests/structure.py` rc 0; `tests/comment_ratchet.py` rc 0, long units 2244 against main's 2244; `tests/features_model.py` 418 of 419, the one red being the physics oracle told under "Red checks"; the repaired check is green. The full gate was not run here: the stand-in at this head owes it.

This round. Base da7d20be5e, blocked 0cfc99a3b7, here the head named above; the drivers are scratch and rebuild the review's stated setup.

- The review's table, rebuilt (3 kW minimum and maximum, 24 h at 0 C, `winter_typical`, derate 0.2; unvalved, unvalved with hot water, valved 300 L and combi 300 L; one and two zones, 8 solves a tree). Blocked: 8 `failed`. Here: 8 `optimal`, each objective equal to the base's in all printed digits, for example unvalved one zone 27.351259, with hot water 34.937129, valved 35.333824, combi 58.357920. The starting state was not stated in the verdict, so the absolute figures differ from its table by a few percent.
- Readers of the empty band, by command: `grep -nE "partload_factor\(|partload_at\(|delivered_heat_kw\(|heat_per_cop_kw\(" custom_components/heatpump_optimizer/*.py`. One reader indexes the factor, `simulate_trajectory_batch`. The rest use arithmetic or `float()`. The other branches on the band (`partload_derate_limit`, `power_for_heat_per_cop_kw`, the load share in `optimizer.py`) return a limit, their own input or a scalar for a scalar.
- The class by behaviour: 24 cells, one and two zones, valve or none, no, separate or combi hot water, fixed-speed or modulating, each at derate 0 and 0.2, batch against scalar walk to the bit.
- Heated houses: `tests/profiles.py`'s house over `winter_typical` and `winter_extreme`, -8 and 2 C, bands 1 to 6, 1.5 to 5 and 2 to 3 kW, derates 0.1 and 0.2, one and two zones, valve or none: 96 cells, cut by wall clock to 42 on the base and at 4fe487e1cb, the first repair merged with main, and 89 at 595c1a4eb6, the second repair before its switch moved to the series record. No space heat: 0 of 42, 8 of 42, 0 of 89. The eight, solved again at both exact heads: 0.00 kWh each at 0cfc99a3b7, 14.69 to 64.97 kWh here, for example 18977.226 to 71.122 for one valved zone at -8 C.
- Objective at 595c1a4eb6 over base on the 42 shared cells: 0.998 to 1.482. Two exceed 1.05, both an undersized 2 to 3 kW pump on two zones at -8 C and derate 0.2: 1.055 behind a valve and 1.482 without one, 145.542 to 215.709. That is the derate now read at both legs, and 4fe487e1cb reads the same 215.709.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: 0 new unpinned sites.
- `python3 tests/structure.py`: against main f9d635d981 `class_excess_loc` 16325 to 16246 and `module_excess_loc` 21469 to 21388, recorded; no budget raised.
- Suites: 31 of the scripts the scoped gate names ran at 803e307051, each rc 0, `entities.py`, `features.py`, `features_plan.py` and `features_model.py` among them; `env_drift.py --all` against f9d635d981 apart, `NO UNCLAIMED DRIFT` and `NO STALE FIXTURE`, 57 each. The head differs from it in `tests/features_model.py` alone, comments and annotations, after which `features_model.py`, `doc_claims.py`, `class_ratchet.py`, `typing_ruler.py` and `structure.py` ran again, rc 0. Not re-run after the second merge, whose delta touches no solver or plant module, and rc 0 at 20f4b53e4a, the head before it: `stress.py` (136 ok, the sweep at 1.0278x of the same-host baseline, 111.6 s against 108.6 s of solver CPU), `harness_headers.py` (112 ok), `optimality.py`, `backtest.py`, `boost_drift_replay.py` and `card_drift.mjs`.

The previous repair, base `batch/r12-w1b` da7d20be5e, head 0cfc99a3b7, not re-taken but for the lines above:

- The two review findings, by a driver of the reviewer's setup (combi 300 L, valve manual, 24 h, one price curve; real `optimize` solves, the scored series against the per-step law at the published space draw beside hot water). a585cd63b7 to here, derate 0.3: one zone at -8 C, 0.7216 to 0.0000 kWh overstated; one zone at 2 C, 0.1168 to 0.0000; two zones at -8 C, 0.9285 to 0.0000; two zones at 2 C, 0.1449 to 0.0000. Derate 0: 0.0000 and equal objectives at both ends. The driver is not landed: the check named above asserts the same equality.
- The taper's cap where its fraction is 1, `dhw_heat_kw` over `delivered_heat_kw` at derate 0.3 and 3 kW: 0.84 to 1 at COP 1.2, 0.98 to 1 at COP 1.4, 1 at both ends at COP 2 and at derate 0.
- The seams of the first finding: `grep -n "combi_dhw_net_series(\|combi_dhw_net_kw(" custom_components/heatpump_optimizer/*.py`. The published walk, the scored series and the exchange pass the level. Residue: `solve_space`'s descent, whose space draw is its unknown, runs beside a flux at the hot-water draw alone; what it returns is walked and scored at both. Seams of the second: `grep -n "dhw_cap_per_cop_kw(" custom_components/heatpump_optimizer/*.py`, three calls, each with its COP.
- Step counts of the owner section: `stress.py`'s own `SolverWork` meter over `stress.build_case`, one solve per scenario and tree.
- The same meter over all 54 stress scenarios, base against here: 53 equal in steps and plan; `light_new/winter` alone differs, as in the owner's table. Sum 240136693 to 242139253 steps.
- `tests/stress.py`, alone on the box under the gate lease: `ALL 133 STRESS CHECKS PASSED`; the whole-sweep ratio reads 66.45x against its 68.54x budget (122.0 s of solver CPU over 1.8 s of reference). Under the closure recorder the same head read 84.40x, which the script does not grade.
- `tests/harness_headers.py`, alone under its lease: `ALL 103 HARNESS HEADER CHECKS PASSED`.
- Suites, each run under the closure recorder with its exit code kept: `features.py`, `features_plan.py`, `features_model.py`, `features_surface.py`, `features_inputs.py`, `features_actuation.py`, `features_dhw.py`, `features_cycle.py`, `entities.py`, `doc_claims.py`, `optimality.py`, `structure.py`, `typing_ruler.py`, `guard_pins.py`, `finite_boundary.py`, `class_ratchet.py`, `arch_score_head.py`, `backtest.py`, `boost_drift_replay.py`, `cycle_lane.py`, `edge.py`, `validate.py`, `config_flow_steps.py`, `block_duty.py`, `manual_plan.py`, `deployment_shape.py`, `wood_advisor.py`, `plan_view.py`, `assistant.py`, `debug_collect.py`, `solar_alignment.py`, `boost_duration.py`, `card.mjs` and `card_drift.mjs`, all rc 0; `env_drift.py --all` apart, rc 0. `doc_claims.py` and `entities.py` were first rc 1 here, answered under Red checks. After those runs the head changed in `tests/features_model.py`, re-run rc 0, in ledger rows and in recorded closures only.
- `python3 tests/structure.py`: passed; `class_excess_loc` 16271 to 16252 and `module_excess_loc` 21468 to 21391, recorded; no budget raised.
- `python3 tools/audit/archscore/score.py --diff origin/main` at the head: the score line below.

Dispositions of the design reviews' carries:

- dr1-1: the 57 goldens are byte-identical, the four where the bound binds on search candidates among them.
- dr1-2: `unvalved direct plant caps slab ...` holds a 35 C flow; the winter check runs at 28 C.
- dr1-3: the excess comes off the pump's heat, the circuit and the balance: `the ceiling's excess is booked ...`.
- dr1-4: the hunks were re-derived on main by the group's first repair, and are merged with da7d20be5e here.
- dr1-5: carried, under Forward-carry.
- dr2-1: `_tighten_buffer_caps` replays and cuts beside the hot-water leg: `the buffer-cap repair replays and cuts ...`.
- dr2-2: `_to_ceiling` and the cheapest-first fill pass the step's COP: `a hot-water fill to the ceiling lands on it ...`.
- dr2-3: the refill callback takes the heat, whose ratio floors the sum; one law serves scalar and batch.
- dr2-4: the two-argument inverse call stays valid.
- dr2-5: one check per issue; the finder harnesses are below; the wood advisor's is in `tests/wood_advisor.py`.
- dr2-6: the #4769 census counts below, wood tank with coil included.
- dr2-7: `dhw_coil_debit` at a zero scale is finite and in its check.
- dr3-1: the lift needs the law's batch; `tests/optimality.py`'s stripped control now runs on scipy's own differences, and passes.
- dr3-2: pinned: a lifted batch refuses exactly 0 and stays finite, one and two zones.
- dr3-3: the second table of the owner section.
- dr3-4: 15 ledger rows re-keyed to `fd_gradient.py`, their lines unchanged; the `_batch_fd_gradient` name stays bound in `optimizer.py`.
- dr3-5: carried, under Forward-carry.
- dr3-6: `_Descents` says that refusing the heat changes no cost at that point, not that none is refused.
- dr3-7: `tests/stress.py` taken alone, above.

Earlier repair, against main d61fb33c08, not re-taken:

- Production calls (`stress.py`'s own meter, one solve per scenario, main then f81b7b73a2's code then this head); plans and step counts equal to main's in every row: `summer/1z/space` 84521, 119963, 78712; `summer/2z/space` 107327, 176839, 108162; `heavy_old/winter` 1439212, 1945233, 1277981; `winter/tariff+cycle` 4023269, 7090160, 3829834; `winter/pv+cycle` 5482094, 9724444, 5213673; `summer/1z/space/valve` 214501, 230483, 217033; `summer/2z/space/wood-two-tank` 433359, 465598, 419120. The largest ratio to main over the 12 equal-step scenarios driven is 1.012.
- What changed: `direct_limits` is taken once per trajectory and carries the conductance that certifies a step, so the ceiling law runs only where it can bind; the batch takes its unvalved heat and its per-step floats once; the stability count takes no ceiling division at a ratio of 1 or less; a step called on its own takes the limits once for its sub-steps and never for a pump at rest; `_step_pump_heat` and `_positive` are gone.
- `stress.metered_seam_cut()`: no uncovered leaf; f81b7b73a2 leaves `_simulate_step_single` and `_simulate_step_two_zone`, which `partial` hid.
- `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py`, both trees side by side: 199.9 s of CPU at main, 198.1 s at this head, against the 240 s bound. One draw, least of nine: 0.743 s at main, 1.196 s at f81b7b73a2, 0.774 s here, the fitted loss identical in all three.

The group's figures, taken at 05b5085eb5 and not re-taken, since this repair leaves every law's floats as they were:

Finder harnesses, main then head. Each runs from a worktree root with the source at the named ref.

- `ec_energy.py --no-golden --coil-config` (`r12pre/find/D2-k1`, sha1 fa64859977): 50 L, 1000 L/day, one hour: residual 9.499e-01 to 1.895e-14 kWh, tank overstated 2.7297 to 0.0000 K. 500 L/day in half an hour: 1.583e-01 to 1.952e-14 kWh. The 500 L null arms are equal at both ends.
- `mb_combi_floor.py` (`r12pre/find/D2-k1`, sha1 17a0b5c68f): violations 2702 to 75, margin -162.1897 to -0.1222 K. The 75 are the seam the issue excludes: an unheated two-zone house below 10 C draws on the tank. At 100 L with no hot-water draw the store still reads 9.9420 C, and 9.9117 C with combi off, beside a zone or slab at 9.85 C or less.
- `mb_direct_ceiling.py` (`r12pre/find/D2-k1`, sha1 1233f58499): `direct_over_ceiling_total` 1356 to 0; `valved_over_ceiling_total` 0 at both ends.
- `m2_copcarnot_partload_floor.py` (`r12pre/find/D2-k2`, sha1 e123d4fba9): winter_cold at derate 0.15, `sim_dhw`, `pub_dhw` and `pub_price` 56, 56, 56 to 0, 0, 0, least delivered COP 0.873591 to 1.000000; at derate 0, 0 and 1.027754 at both ends.
- `m2_copcarnot_map_admits.py` (`r12pre/find/D2-k2`, sha1 0cee4bf5f0): `map_typo_accepted` 1 to 0, `super_carnot_typo[winter_cold]` 127 to 0; `map_doc_accepted` 1 at both ends.
- `m2_priced_bothstep.py --partload 0.3` (`r12pre/find/D2-k2`, sha1 ff856d68ad): `both_partload_overstate` 0.0719 to 0.0819 on main, 0.0000 at head, where the plans it solves no longer hold a two-leg step at that derate. It computes its ratio from the schedule, not from the booking, so it cannot show the booking: the `part-load derate floors ...` and `the space solve's simulations ...` checks do, on a fixed two-leg schedule.
- `M8-C_physics_money_agreement.py --repo .` (`r12pre/find/D7-k3`, sha1 ea09d11362): `_max_pump_rise` 6 to 0, `_thermostat_weight` 7 to 0, `SystemIdentification.step` 12 at both ends, total 25 to 12; the derate 0 null 0 at both ends. It calls `step` with no `house`, so its 12 read the bare product by design; `sysid books the step ...` and `a booked draw replays as itself ...` cover that seam.
- the `N-duplicated-rule` whole-body census (`r12pre/find/D14-k1`, sha1 a6d183f22e): instances 3 to 0.
- `probe.py presets264` (`r12pre/find/D3-k3`, sha1 727ed58f19): flat at both ends, since production is unchanged; the check it asked for is added.

Sweep for #4769: the `4769 sweep` checks in `tests/features_model.py` drive 144 store cells (one and two zones, valve or none, no, separate or combi hot water, 35 and 55 C heating flow, full power and a 60 kW tap), a wood tank with its coil, and 360 COP cells against Carnot. Over the bound at main: 40 store cells (32 unvalved ceilings, 8 combi floors) and 14 COP cells. At head: 0 and 0. The class has no `class_ratchet.json` entry; this census is its enumerator.

Census of the inverses: `every production call of a power inverse carries the COP that floors it` reads the package's tree and refuses a call without one.

## Approval

n/a: no policy file is touched (`git diff --name-only origin/main...HEAD -- .claude dev/governance .cursor CLAUDE.md AGENTS.md` prints nothing).

## Architecture score

Architecture score: dS +1.7657 IMPROVES (`duplication_copies` 7 to 6, `literal_clone_copies` 95 to 92)

Alternatives and why each lost are in the design note.

## Unpinned sites

None: `mutation_table.py --pin-killed --base origin/main` finds 0 new unpinned sites against f9d635d981. The list an earlier head carried is not reported against this base.

## Red checks

- `tests / fast (3.14, 4/4)`: job 159136167200 at `1959104b71`, `tests/features_model.py`, one check of 419. Cause: the check required a step with both legs from a solve that need not have one, as told under "This round". State (c): the check was written and mutated as the contract asks, and still rested on the solver's layout. Repaired in the check; the law was right. The cheaper detector exists: the same script on a second kind of machine, since the Mac shows the missing step at the reviewed head too.
- `governance / wave-script`: job 159135237932 at `1959104b71`, `UNRECORDED-BARRIER: N-instrument-locator`. Not this change's: it came with main's #4870 and was repaired on main by #4904, which this head merges. State (c). The cheaper detector is the same `bugclasses.mjs` check on #4870's own merged tree.
- `gate`: jobs 159136090360 and 159143393565 at `1959104b71`, both "run(s) [51493192338] at this head are still being judged; their gate decides". No verdict of their own. State (c); no cheaper detector, since it is the order of two runs.
- Seen on this Mac only, not a CI red: `tests/physics_metamorphic.py`, run by `features_model.py`, reports its known defect `flat-price 1z valved (carnot=True)` as fixed (savings 0.0000). Main `7e94959af0`, `e540d13d5d` and `1959104b71` give the same 0.0000 here, and CI's job above gives 1.6533 and passes it. It is this machine's solve, not this branch's change; nothing is changed for it.
- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It is on `main` at `6502411cdb`, `tests/entities.py:14955` (opened 2026-12-23T08:34Z), and this pull request does not add or change that line. The flagged environment renders blueprint templates inside a test; its output is compared as text and is not served as a page. No cheaper detector exists here: the alert is CodeQL's own, and its disposition belongs with the change that added the line.
- `gate` (job `158317127953`, at `f81b7b73a2`): the gate ran while run `51234696911` at that head was still unfinished and printed "at this head are still being judged; their gate decides"; it concluded cancelled. No job's own verdict is in this red; no cheaper detector, since it is the order of two runs.
- `tests / fast (3.14, 4/4)`: job 158300090057, real: the comment ratchet refuses one new sentence over 40 words in valve_store.py (long units 3 to 4), repaired since. The cheaper detector is tests/comment_ratchet.py (88 s on a loaded host); prepr.sh does not run it, and that is its standing cost if added.
- `tests / fast (3.14, 3/4)`: job 158300090037, one harness header check of 112: sysid_estimator_frontier.py cost 241.1 CPU-s against a 240 s limit. Whether this diff slowed it is not established. No cheaper detector: the bound is a CPU figure of the CI runner.
- `tests / stress`: red on the earlier heads for the six scenarios of the owner section. Repaired by the design delta; the script passes here. The cheaper detector is one scenario's step count against the merge base, under a minute, for a red this gate already finds; none is built.
- `tests / typing`: `prepr.sh` reports it red for the history this head stands on; which commit was not traced. It is success at #4859's head `216040cbe4` and at the eight pull request heads inherited through the batch base, and `tests/typing_ruler.py` passes here with its pinned mypy census, no error more. That census is the cheaper detector, under a minute.
- `entities.py`, first run here: three checks refused `fd_gradient.py`, in no measured closure yet. Recorded; the script passes. `ci_predict.py` names it in under a minute, and is the cheaper detector.
- `doc_claims.py`, first run here: one test comment over 40 words, split, as a docstring was on an earlier head. `tests/comment_ratchet.py` is the cheaper detector, one minute.
- `check scopes` (`prepr.sh`, not a CI red): main's new tests and this branch's comments together put the audit's D5 seat s2 at 4527 units against 4500. Repaired by deleting 29 comments that repeated the name of the check beneath them or silenced a wrong annotation: 4498. `prepr.sh` is the cheaper detector and found it.
- `harness_headers.py`: the 352 s was partly this branch's and not only the box's. The experiment calls `simulate_step` on its own, and each of its three sub-steps re-derived ceiling limits for a pump at rest. Repaired: main and this head now cost the same, and both sit under the bound on this box when run side by side, though main alone read 253.6 s in an earlier run here, so the bound stays marginal on a slow host. No cheaper detector than this harness exists; the new check on a lone step pins the cause.
- `tests / mutation`: red at the earlier heads for sites with no recorded killer. Every site this diff adds is now pinned or triaged. The cheaper detector exists: `ci_predict.py` names each site in under a minute.

## Forward-carry

- The hot-water planner prices a charge at its own draw, also when it is called again beside a fixed space plan, and the combi space descent's flux does the same; the walk re-prices what ships, so the tank ends a two-leg step short of its plan. The arms therefore rank at the planned draw (`dhw_alone` in `arm_through`); once the planner sizes a charge at both legs' level, that second walk has nothing left to correct and goes. Opt-in, derate above 0. It lands in `custom_components/heatpump_optimizer/dhw_planner.py`. For group `R12-SEAM-solver-dhw-legs`, which is on the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one by the group named here.
- Items dr3-5 and dr1-5: `_relaxed_plans` now hands each descent a lifted batch, a function of nothing outside the call's key, so a per-descent cache there stays valid. `optimizer._deferred_energy_cost` now calls `_capped_value` and hands `_bought_back` the heat it buys: the later of the two groups re-reads this. For group `R12-SEAM-solver-objective`, which is on the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one by the group named here.
- `valve_store.direct_excess_kw` is per circuit, for the zone module to take per zone. For group `R12-NZONE-PHYSICS`, which is on the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one by the group named here.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

