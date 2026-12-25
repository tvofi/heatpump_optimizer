Fix review: merge d9972053b561077eed8f7bcef8b2616d7731f5b2
pending-ci: gate

Delta over f2af59f1f91d7da1d55335eae35f699adf68cf78, whose verdict stands and is repeated below: checks only, in `features.py` and `features_plan.py`; `custom_components` is byte-equal. The mode round trip now expects one solve and one trailing refresh, and none where a fixed mode superseded the solve. The fence check starts after the first plan, whose cycle adds no what-if by a rule with a check of its own. Two new checks: a request ends the what-if at once, and an unsolved cycle publishes nothing early. All four read, not run by me.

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
