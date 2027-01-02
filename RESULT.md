Fix done: 4f22da566f81cd1901e7de5d68f155c06f877bd8

R13-SEAM-STEP-KERNEL. Code on `handoff-wip/r13-step-kernel` (the `-wip` twin is the same). BODY.md and TITLE.txt are beside this file. Base 4989674191b5; main has one unrelated record more and no conflict (checked at 23:25Z, before the last commits).

## Not finished here

**The scoped gate did not run to its end at this head.** It was stopped on the orchestrator's order at 02:36Z. 37 steps had ended, all ok, among them features, features_plan, features_surface, features_model, entities, guard_pins, structure, typing_ruler, optimality, arch_score and the golden drift against the claims.
Not run to the end at this head: `stress`, `harness_headers`, `finite_boundary`, `class_ratchet`, `deployment_shape`.
- `stress` passed all 139 checks at 696222f63b, beside other runs. The change after it is in `_at_one_water` and the order of a sum in the one-zone step.
- An earlier gate logged `stress` as failed. Another gate shared the machine, files changed under it, and its log is gone. In a later run side by side main failed one processor-time check and the head none.
- `class_ratchet` passed at 696222f63b, `finite_boundary` and `deployment_shape` in the gate of an earlier head. `harness_headers` has never run to its end in this job; its contract refusal (`thread_factor`) is repaired and prepr's own look at it passes.
The lead's server runs the whole suite at this head: `probe/pre-t-srv-step-kernel`. The join should wait for it.

## Findings

| issue | state |
|---|---|
| #5114 | repaired, with a room's own heat as well |
| #5159 | text only: the law was right, its docstring promised too much |
| #5254 | repaired for each emitter circuit; the source heats the rooms before the tank |
| #5406 | repaired: `duplication_copies` 3 to 0, dS +17.8556 |
| #5454 | repaired |
| #4734 | a roll-up of more rules than these; stays open |

Fitness: held and top states equal to the last bit for the refactor commit (0 of 76 houses); structure and tripwires do not rise; no budget was raised.
**Step time is not met everywhere.** Without a capped second source it is level. With one, the solver's batch costs 4 to 23 % more by house; the body says so, and that a solve may search longer.
The slab in series is spelled in two owners, `valve_store.through_slab` for arrays and `emitters.in_series` for numbers, not only in valve_store. A registry entry in tests/entities.py refuses a third.

## Live review

F1 to F5 and the second review's F2 are repaired; STATE.md says how. The mutation table at `--max 0` passes: new sites are pinned by tests/guard_pins.py, two are marked equivalent. prepr (scoped, code steps skipped) passes with the body; the red history was not read here.
