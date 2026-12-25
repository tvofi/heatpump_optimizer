Fix review: merge 95d258172f6954be06457e459bf3642b65434a26
pending-ci: gate
bus-nonce: 50865df9db8bce3d19aa7cc5242a7a1a

Read at signing, at this head: `budget-raise-gate` waits for the owner's approving review of the five `loop_calls` rows; `nightly-status` reports last night's run on main and is not required; the test runs were still going, `replay` with the open red named below among them. The cloud box at this head passed.

## Delta over 631e2c4d, whose verdict stands and is repeated below

`tests/features.py` only, 16 lines: two checks that held the old order follow the new one, and one text with them. No product line.

- Strength: a request during a refresh and one during a solve now set one mark, cleared between the two, so each is proven alone. The `UX-5` assertions are unchanged.
- `UX-5` runs the price tile from the gate, not through `async_what_if`, so alone it does not see a cycle that drops it. The hotfix section of `features_plan.py` drives the whole cycle and does.
- Run by me: the three changed checks and three of that section, cut out of their scripts, all green unmutated.

| Mutant | `UX-5` | Request checks | `features_plan.py` |
|---|---|---|---|
| the solve hands on no tile | red | green | red |
| `async_what_if` skips its steps | green | green | red |
| the cycle hands `async_what_if` nothing | green | green | red |
| a request in a solve is not absorbed | green | red | green |
| a request in a refresh is not absorbed | green | red | green |
| the trailing mark is never set | green | red | red |
| a tile priced from the live state, not the solve's record | green | green | green |

- The last mutant is an older gap: both states carry the same setback in this check, and its assertions are not changed here.
Carry: R12-CLASS-CLOSE-PRODUCT
- Two old comments and a debug line in `coordinator.async_run_optimization` still speak of a re-run that the solve's `finally` honours; it is a refresh after the cycle now.
Carry: R12-CLASS-CLOSE-PRODUCT
- The author reports the whole of `features.py` green on this tree, 6488 of 6488. Not run by me.

## Open red, this change's own

`tests / replay` at 631e2c4d, the same product code, check `cycle_cost`: work on the event loop per cycle over its limit in both recorded houses, 0.3077 against 0.2503 and 0.2213 against 0.1838; in the second the whole cycle too, 2.793 against 2.708. It fits the raised `loop_calls`: a cycle builds its payload more often. That cause is likely, not measured. It is a cost, not a fault in what the plan does, and the check is not a required one. The body names it as this branch's own red, no limit is raised, and the repair is bound to the group below. By the coordinator's ruling it does not hold this head; this verdict follows that and does not call the check green.
Carry: R12-CLASS-CLOSE-PRODUCT

## Delta over a13c656f, whose verdict stands and is repeated below

- Product, one function: the late-plan warning is handed the gate and a reader for the mode, no longer the coordinator. The gate is the one object its owner keeps, and the mode is read when the timer fires, so nothing changes for a user.
- Run by me on a real Home Assistant 2026.12.3 at this head. The warning (`ev/late_warning.py`): said once while the first solve runs or has not finished, and where the mode is turned on before the timer; not said with a plan out, with the mode turned off before the timer, or after an unload. Whole integration: no request gives one solve, published; a target changed in three solves gives the first plan after one solve, four published and four actuated.
- `entities.py`: the timer's cancel joins the known unsubscribe calls, the warning gets its reasoned row (one timer per start), and a planted text moves ahead of the last section. Read, not run by me.
- `replay.py`: the `whatif` arm starts past the first plan, whose cycle runs no what-if. Run here: its cycle's kernel calls are all in the worker, none on the loop. The author reports the red proof; I did not repeat it.
- `features_plan.py` follows the new signature, and two ledger rows follow the edited line, which stands in the source. The P11 detector still reads 20, as recorded.

## The block at be5aa443 is resolved

The delta over be5aa443 is one line: class P11's `count` in `dev/audit/config/class_ratchet.json`, 19 to 20. Its reason, in the commit message, is right: `solve_gate.py::async_what_if` awaits a publication and writes to no device, and the detector cannot follow the call. `tests/class_ratchet.py`, run at a13c656f: rc 0, no class failed.

## Delta over f2af59f1

- No product line differs up to a13c656f: `custom_components` is byte-equal to f2af59f1.
- `tests/cycle_budgets.json`: only `loop_calls` rose, in all five rows, each to exactly the count a cloud box read at f2af59f1 (21007, 21343, 22397, 21313, 22397). Against the old record that is about 2.4 times; against what the commit says main reads, 12382 to 13213, about 1.7 times. I did not measure main.
- `tests/structure_budgets.json`: five counts fall, none rises. Read, not measured by me.
- `tests/cycle_lane.py`: the memory pass now gives each job its own recorded answers. Right by reading: a first cycle without a what-if used to hand a price answer to the main solve. The counting pass, where `loop_calls` comes from, is unchanged.
- `tests/features_model.py`: the wait is compared to a tenth of a minute. It answers three red checks of the f2af59f1 run, where a what-if's milliseconds came off the wait.
- Ledger: 14 rows added, each with its line in the source; the seven removed are of lines that are gone, or of a second copy that is.
- `features.py` and `features_plan.py`: read, checks only.
- None of these scripts was run by me.

Condition outside this verdict: the `loop_calls` raise needs the owner's confirmation and approving review at this head. At a13c656f the body named that head and the known payment that is put off (removing the second payload build), quotes the ruling it rests on, and says that the raise waits for that confirmation. This verdict judges the change, not the raise.
Carry: R12-CLASS-CLOSE-PRODUCT

# The review at f2af59f1, the same product code



v11.1.1: a solved plan is published before anything else solves, and a solve whose descents all fail says failed. Each half is unaltered in the join. Since my verdict at cc38c480 the what-if steps are built where the solve ends and the gate no longer reaches into the coordinator; behaviour is the same, and everything below was run again at f2af59f1, the same product code.

## A finished plan waited for the next solve

Cause, shown on v11.1.0 with my own harness in a real Home Assistant 2026.12.3 (`ev/real_ha.py`, results in `ev/real_ha.txt`): a refresh asked for during a solve started another solve inside the running cycle, and nothing was published until the last one ended.

| Case | v11.1.0 | This head |
|---|---|---|
| No request (null control) | 1 solve, published after it | the same |
| One request, in the first solve | 2 solves, first plan out after the second | first plan out after the first; the second follows |
| A request in every solve (I stop at 12) | first plan out after 12 | out after the first; every later plan is published and actuated once |
| Target changed in solves 1 to 3 | first plan out after 4 | out after the first; the last plan has the last target |
| Fixed mode set in the second solve | ends in the fixed mode | the same; the superseded plan is never published |
| Entry unloaded in the second solve | ends unloaded, no plan | the same; the first plan had been out |

Each finished cycle writes the pump once; no plan is written twice.

Also run: a request in the very loop turn in which a background what-if's time runs out, which raised and was lost on an earlier head, is now taken; two requests in a row are taken; after a cancelled job the next one gets a fresh worker, 3 of 3 with the real worker (`ev/limit_race.py`). A cancel is neither a solve failure nor a worker fallback, as read.

## A failed solve

`ev/descents.py`: every descent raising, with hot water: v11.1.0 ships an all-off plan as "optimal"; here it is "failed", so the last plan stays. None raising: the plan is equal to the last bit in four houses. The commit after that run changes a docstring only.

## Not run by me

`features_plan.py` had not ended here; `features_actuation.py` passed at 029d31f4, before the last two source commits. `features.py`, `features_model.py`, `entities.py`, `stress.py`, `structure.py` and the mutants are not run here.

## Notes

- On a machine where the weekly fuse advisor needs longer than one interval, it is cut off every cycle before it notes that it ran. It then starts again in every cycle, keeps the worker busy, and no price tile gets a turn. Plans are not held by it. Noting the attempt before the solve would end that. Carry: R12-CLASS-CLOSE-PRODUCT
- After a what-if, the published time of the next optimization is late by the what-if's own time. Carry: R12-CLASS-CLOSE-PRODUCT
- The pump's mode select and power switch are written with no time limit. A call that never answers no longer hides a plan, but still stops the cycles after it. Carry: R12-SEAM-actuation-feedback
