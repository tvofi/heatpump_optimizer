Fix review: merge 3c0fa55666cd8d087458a947e388cb49fca6c7be

pending-ci: gate

Round 3, a delta review. Read: `git diff 8ddde99a 3c0fa556`, eight commits, and the body on `handoff-wip/r12-fix-nzone-config-flow-r3-body`, which names this head. The harnesses are the reviewer's own unless said otherwise. This return may hold one evidence file, so each is described where it is used.

## The second review's findings

- **ncf-8, resolved.** A stored zone holds the user's answers and a flag; the band, masses, slab and exchange are the house's, read anew. Own harness: five zones (floor heating; radiators at 19 C; 22 C by day and 20 C by night; two without an emitter at 12 C and 25 C), 31 comfort bands, every change from one to another.

  | 930 band changes | 8ddde99a | this head |
  |---|---|---|
  | zones differ from a fresh save, at once | 920 | 0 |
  | the same after a second save | 920 | 0 |
  | a fresh save differs from the band worked out by hand (of 31) | 0 | 0 |

  Through `away.solve_bands`, 20 band changes in 9 modes (home, away, recovering, each with none, one or two widenings): 180 of 180 differ from a fresh save before, 0 now. The floors, the away drops and the mold caps are in the comparison. A running plan whose air mass, slab, slab transfer and exchange are changed holds the zones of a fresh save; the zones' parts add up to the house's four figures. The one place that rewrites the groups in a running plan, `zone_learning.replay_params`, changes heat shares only, and the masses stay.
  Carry: dismissed: resolved at this head
- **ncf-9, resolved.** Own harness, `describe_setup` for 7 plants and all 26 ways to give three zones floor heating, radiators or no emitter with at least one emitter, 182 houses. In the houses with floor heating somewhere, two layouts share a drawing in 95 before and in 0 now; where the direct slab may be stored, drawing it gives it in 38 of 95 before and in 95 of 95 now. In force, the single tank feeds every zone behind the valve and the direct slab only the floor-heated one past it. In 49 houses with no floor heating the single tank and the direct slab still look alike; there is no slab to feed past the valve, so the plan is the same. Null, two floors without zones: no shared drawing at either head.
  Carry: dismissed: resolved at this head
- **ncf-10, resolved.** Own harness on `layoutArrange` lifted out of the card: 7 zones 17 ms, 12 zones 78 ms, 32 zones 478 ms, every box placed; the same function took 38 s for 7 zones before. Null: 96 random houses of at most 120 orders get the same positions at both heads. Above 120 orders it is no longer the best order: on 15 random tangles it was worse than the full search in 10, by at most 7 on the cost the card counts, which is mainly crossings. The user can still move boxes.
  Carry: dismissed: resolved at this head
- **ncf-11, answered.** Four rows of the fixer's harness `r12_zone_plan_plant.py` were run again here, one zone and a valve with no hot water, with hot water, all radiators and all floors. The numbers without and with zones and the noises equal the body's to the last digit, and no row is worse. The other 38 rows were not repeated. The first of them still has a noise of 16.39 on 43.95, so it can show no loss smaller than that.
  Carry: dismissed: the rows repeated here agree with the body
- **ncf-12, resolved.** The body is this round's and names this head.
  Carry: dismissed: resolved at this head
- **ncf-13, open by design.** `tests/entities.py`: 1569 unpinned sites against a cap of 779, its only red of 3342. It was 1585 at 8ddde99a. The body lists the sites of this group.
  Carry: dismissed: mutation-autofix pins the killed sites once the pull request exists

## What was asked

- **Null control.** 120 installs without zones (five shapes, six plants, with and without hot water, two bands): the thermal parameters, the zone table, the zone configurations, the drawings and catalog, and `solve_bands` at home and away, with and without widening, are identical at both heads. `env_drift.py --all 8846b9404f`: 57 scenarios, no unclaimed drift, no stale fixture.
- **The combination matrix.** The branch now adds to it a check of every house setting the zones are derived from, and of every number the entry declares, up and down, at once and after a second save. It passes here, and it is the check that fails under the mutants below.
- **A room without an emitter is asked for a target.** The delta does not touch the refusals. The options editor, the wizard and the assistant still refuse such a room without one; the checks pass here.
- **Release rule.** The branch holds R12-NZONE-SOLVER (8c4cc058 is an ancestor), so it cannot land without the solver. The solver is not in main today. There is no switch in the code: the editor, the wizard and the assistant store zones as soon as they ship. No release can offer them before the solver as long as this branch lands whole and after batch D, which the body says.
- **Radiators or floor heating per zone.** The branch locks no zone to one kind. Each zone chooses radiators, floor heating or no emitter for itself and may change it later. One zone cannot hold both at once.

## Checks at this head

- Mutants, each in its own worktree. With `tests/features_surface.py`: the house's band not read in `zone_solver._entries`, 5 checks red; the masses not split in `ThermalParameters`, 4 red; the pipes drawn from the layout in force, 2 red; the band not given in `away.solve_bands`, 2 red; the lower margin without its limit at 0, 1 red. With `tests/features_inputs.py`: a list where only some zones follow the house let in, 1 red.
- Green: `features_surface` 1209, `features_inputs` 288, `config_flow_steps` 1295, `features_model` 658, `assistant` 217, `doc_claims` 489, `structure`, `card.mjs`.
- `VERSION`, the manifest version, the release notes, the claim files and the budgets are untouched by the delta.

## Notes

- **ncf-14 (note). `features_plan` stops half way, and so it does on batch D alone.** Two combi checks are red and the script then ends on a missing `builds`, at this head and at 8846b9404f alike. This answers the question round 2 left open: they are the batch's. What stands after that line does not run in the suite. Run here with only the earlier definitions it uses, it gives the same output at both heads, line for line: 180 checks pass, 26 fail and 42 statements raise. Which of those are faults and which come from cutting the script up was not looked into, so this shows no difference between the heads, not that those checks pass.
  Carry: dismissed: inherited from batch D and named under the red checks of the body
- **ncf-15 (note). A what-if ask that changes the band while the house is away does not move a zone with its own target.** Measured: lowest 19 to 16 C moves the bedroom's floor from 18.5 to 15.5 at home; away it stays. The previous head moved it in neither. The plan itself does follow. The body names this limit and adds economy to it; on economy the card's ask carries no widened floor, and there the zone does follow.
  Carry: dismissed: the limit is stated in the body and touches an ask only
- **ncf-16 (note). Conflicts.** Beside main 638ef80f these conflict: the card file, `docs/dashboard-card.md`, `tests/features_surface.py` and `tests/golden/claimed_drift.txt`, where the claim driver refuses and a person has to choose. The body names only the last.
  Carry: dismissed: resolved by whoever makes the merged head

Not run here: `tests/features.py`, the mutation table, the architecture score, `tests/stress.py`, the closures and the full gate. The red history was not read in this box.
