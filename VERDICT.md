Fix review: blocked 00860f72ce2766211946d958702801c39c95c04e class-open: axis d12 unenumerated (e.g. a house with zone groups, internal-gains learning on)

R12-CLASS-CLOSE-PRODUCT part 3, round 1, read against batch D1 at 32ae616ba0b6417f140332b352d3b14cf1afbd12. One block; it asks for a matrix row and a check, not for another repair. Everything else below passed.

## The block

1. The learned gains reach houses with zone groups, and the matrix names one and two zones only.
   - The learner folds there: coordinator.py `_async_learn_house_heat_loss` compares zone groups as one house and calls the changed fold. The solve reads the profile there: zone_physics.py `_free_heat` spreads it over the groups by area.
   - Driven (ev/groups.py), a house of three groups, the audit harness's day-60 profiles of both ends: the plan moves by up to 1.892 and 2.549 kW in one step (predicted cost 14.183 to 14.264, and 21.941 to 21.324). Null: the same profile twice 0.0, and a constant-gains cell without noise 0.0.
   - The body's row says "internal-gains learning on, one or two zones", its table measures those two, and the words zone group do not occur in it. The owner's order of 25 December and fix-review.md step 6 block on a reached combination that is absent from the matrix.
   - The body also says that the one and two zone rows have no check. The order asks for a check per row, or a named reason.
   - To close: a zone-group row, measured as the other two are, and a check or a named reason for each of the three. The fold itself takes no zone argument, so I expect no code change.
   - I did not measure whether a zone-group house gets better or worse. The figures above show only that the change reaches it.
   Carry: R12-CLASS-CLOSE-PRODUCT

## Measured

The finder's harness (fabric_arms.py at a128625b63, unedited, arm A) at both ends, day 60, one-day room error:
- evening gains, 18 cells: 0.1870 to 0.0415 K, 18 better, 0 worse;
- constant gains, 36 cells: 0.0140 to 0.0097 K, 14 better by more than 0.001 K, 3 worse, the worst by 0.0117 K. The seed range is 0.0084 K on average and 0.0262 at most.
These are the body's figures.

The bill plus comfort (ev/bill.py, mine): my own one-node room and slab, the product's solver replanning every 3 h, two cold days, end heat priced, one zone. Lower is better.
- 60 min cells, two seeds each, 24 rows: 20 lower, 4 higher, the largest +2.56 in a constant-gains cell whose other seed reads -2.71. Evening gains fall by 1.8 to 14.0 at a true loss of 1.0 and 1.25; at 0.8 they move by -0.60 to +0.11.
- That cell again, with noise. Eight more rows (seeds 1 to 3) read -1.96 to +5.95, so I took 12 fresh seeds at 15 min: +0.64 (sd 3.97) at loss 1.0 and +2.85 (sd 7.24) at loss 1.25. Neither differs from zero. The null, the base profile moved by 0.001 kW, has sd 1.39 and 5.59.
- What this cannot show: near the 19 degree floor this score does not rank models. With the exact true house it reads 73.4 at loss 1.25, worse than with gains 0.05 too low (65.1) or 0.02 too high (66.0). So it neither finds a worse row nor proves there is none. The mean is up in both of those cells, and a finer plant could settle it.
- No two-zone bill was measured by me. The body gives room error for its rows, not the one number the owner's decision names.

Mutation proof, each file put back to the base under the head's tests:
- heat_energy, legionella, pump_signals: 15 of 312 checks of features_inputs fail, all in the three new sections;
- fabric_learning: 3 of 686 of features_model; log_latch and store: 2 of 487 of features_plan; services: 1 of 1322 of features_surface.

At the head, exit 0: features_inputs, features_model, features_plan, features_surface, features_dhw, structure, class_ratchet, guard_pins, entities.

Budgets: no number rises. class_excess_loc falls from 15597 to 15594; the only other line is recorded_at.
VERSION, the manifest version, the notes and the golden and claim files are untouched. The head merges with main 381da76e7e without a conflict.

## Read

- Meter: a set-back refuses the open span once, and the next opens on the new clock. The hot-water fields are now cleared where a span opens, which covers the refused span too.
- Disinfection: both stamps become now, as the load does. Where both were ahead, the cycle falls due no later than before, because an attempt follows its completion by about one interval. If the clock was only briefly behind, the stamp ends up older and the cycle comes sooner.
- The new branches come from physics or a stored rule. I found none that exists for one test row.
- The #4668 check: the sampled hours read 0.3817 kW at both ends. Its old scenario passed because of the unsampled hour at 0.0004. With every hour sampled it keeps the 0.08 bound and passes with and without the repair.
- Architecture score: dS -0.0006, coord_footprint 2482 to 2483, reproduced. I accept it: it is the one read of the stop's mark, and each payment the body lists hides the statement or moves it into the coordinator.

## Notes

- Note: matrix: the body measures room error where the owner's decision asks for the bill plus comfort. The new row should carry that number, with a null beside it.
  Carry: R12-CLASS-CLOSE-PRODUCT
- Note: figure: the body says class_excess_loc falls from 15602 to 15599; against this base it is 15597 to 15594.
  Carry: R12-CLASS-CLOSE-PRODUCT

## Not run

The gate, the mutation table, env_drift, tests/generality_matrix.py, tests/stress.py, and the finders' harnesses of the set-back items, for which the new sections were run at both ends instead. The red history was not read here. bill.py, groups.py and the seed variant of the audit's harness are the reviewer's own, not the finder's.
