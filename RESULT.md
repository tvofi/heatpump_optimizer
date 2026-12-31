Fix review: merge e8abc421c1b92c34d0c03020c4e1b03354bd2833
COMPLETE

Batch R + Combi at its joined head, everything but `custom_components`. Fourth round for this part.

**In short.** Nothing blocks on code or tests. `tests/stress.py` stays red on its coverage checks, so the merge depends on the owner's own word on the pull request (note 1). One row is missing from the list of unjudged solves (note 2).

## Who read what

- This review: `948da55b12..e8abc421c1` outside `custom_components`, without what comes unchanged from main and the late repairs.
- The rest of the batch up to 948da55b12: ebaa067aff. The late repairs: pull request 5031, f72a15060f and 4bdeefb8f5. Production code of the join: probe/pre-t-review-brc-join-engine.

## The findings of ebaa067aff

| finding | at this head |
|---|---|
| 1, 32 checks lost in two merges | back: 29 under their names, 3 renamed because the functions they asked are gone. The join itself lost none (names compared with both sides) |
| 2, scripts that stop part-way | they end: features 6435 and features_plan 690 pass (probe/pre-t-brc-fin-a, at a924c3d201), features_inputs 386 (here). It had 391: the late repairs took out ten checks of a retired notice and brought five |
| 3, published hot-water target | pinned; the fault turns the check red |
| 4, setup_outcomes red | 88 of 88 self-test arms pass; see "Limits that changed" |
| 5, the card's hot-water station | asked for again, and its symbol is checked in the drawing |
| 6, `dhw\|one\|winter_narrow\|shoulder` | limit 0.16 %. Main exempted this cell altogether, so this is tighter than main |
| 7, structure | passes; every figure is at or below both sides of the join and main |
| 8, entities | 3498 pass at this head; the two tank probes are on the list with their reason |
| 9, figure dhw-demand-windows.svg | redrawn; doc_claims 493 pass |
| 10, no scenario judged by itself | open, note 1 |
| 12, unused text | removed in all six languages |
| 13, two lost conditions | back |

Finding 11 was dismissed there.

## Limits that changed, and whether the reason holds

- **Softplus verdict in stress.py, retired: holds.** Over 160 random houses the softplus takes 4.4 % more evaluations than the hard hinge, and the check's own ratio runs from 0.59 to 1.25 (b3906a2af4). The softplus itself is still held: taken out of the descent, 3 checks of features_plan turn red.
- **A later step may end 0.05 K colder (was 0.001 K): holds.** With the old figure put back, one house misses 8.8 K where the limit is 1.0, a small combi store 57.3 K where it is 45. Two pins keep the losses from adding up; both turn red on their fault.
- **Three planted faults in features.py moved to other houses: holds.** On the old ones the new hour-holding step cures the fault too. Each now also asserts that the unchanged planner passes on the same house.
- **The simulated combi house in house_plant.py: holds.** It now has the parts and litres of the setup, and counts a missed hour at the tap, behind the exchanger, which is stricter. A new arm shows that a plan without its hot-water charge misses water.
- **The card's drag, one plan step instead of an hour: holds.** The hour ran into the next run of the new plan. With the drag made to take the first member, the check still turns red.
- **Warm-night half width 0.5975 (was 0.6033): holds.** Without the clamp two checks turn red.
- **RUNNER_CONDITIONAL_5030 removed: holds.** Its own text says to remove it with this batch, and the fixture is claimed now.

## Measured here

- 13 planted faults, each in a tree of its own at 916d001f88 (the card's at the final head): all 13 are caught. The unchanged tree passes. Two pass guard_pins and are caught by features_plan and features_dhw.
- Claims: 57 fixtures captured on main and at 64bcdc9fa2. All 143 stated figures are right, every claimed fixture moves, and the only unclaimed mover is direct_flow_carnot, a may-drift entry. `claims-for` equals VERSION.
- At the final head: guard_pins 1198, features_dhw 217, features_actuation 740, features_inputs 386, doc_claims 493, optimality 116, card, structure, setup_outcomes self-test: all pass. entities 3498 passes too.
- At 3f286166e3: architecture score head 18 of 18 (it was red at a924c3d201), boost_duration 75.
- The question on `class_ratchet`'s void row: main dfbf802919 prints void=1 too. The class N-swallowed-failure counts 53 on both and its controls move. The handler in `_avoid_priced_switches` is the same code on main and is marked "not reached" there as well. A failure there is logged at debug level and the incumbent plan stands, on main and here.
- VERSION, manifest version and release notes are untouched. Main merges without conflict.

## Notes

**1. `tests/stress.py` is red on five coverage checks, and no entry in the tree can turn them green.** All 54 scenarios change their plan, so none is compared with main or with 2ac50c3b08; `coverage_floors` takes an override only above 0. The five reds of ef69f70b9c are all of this kind. They were run at a924c3d201, not at this head. What still holds the scenarios is three times their recorded budget and the sum of processor time.
I was told that the owner allows this on conditions. I did not find that ruling in RULINGS.md or on #3394, so it is recorded here as pending owner confirmation: the owner's approval of the pull request should say so. Of the conditions as told to me, the list exists (89 solves, with evaluations and seconds); that the last full run on main judges all scenarios was not shown to me.
Carry: R12-ONE-ENGINE

**2. The list of unjudged solves in pull request 5033 leaves out one scenario.** `winter/1z/space/valve-hybrid` is new here, has no baseline and is judged by neither reference. The figures in the list were measured at 948da55b12, as the text says.
Carry: R12-ONE-ENGINE

**3. A certificate limit without a claim is never checked for being too wide.** Three of the cells with a limit have a claim that must still show a gap; the others, the new one included, would keep their limit after the gap closes. Main refused a claim whose gap had fallen under the limit.
Carry: R12-ONE-ENGINE

**4. The simulated combi house now takes its litres, charge split and exchanger from the product's own parameters.** Its self-test pins the total litres and the tap temperature by number, but a wrong charge split in the product would be simulated as wrong as it is planned.
Carry: R12-OWNER-COMBI-LAYERED

## Not covered

- features, features_plan, features_model, features_surface, stress and coverage at the final head: read from the boxes at a924c3d201. The 30 driven houses of setup_outcomes were not run here.
- The checks of pull request 5033 were still running when this was written. `tests / nightly-status` had failed there; its cause was not read.
- The mutation ledger was read by name only; the mutation table was not run here.
- The red history of the branch was not read here. carry_audit.py was not run.

Fix review: merge e8abc421c1b92c34d0c03020c4e1b03354bd2833
