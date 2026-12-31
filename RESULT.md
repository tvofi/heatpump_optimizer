DONE

# leftover-moves: did any wanted work stay behind on four old branches?

Target 3e4d4b4b1b2f222f6c3cce260c90cb484cb778e8. All line numbers are in the target.
Branches: m6 = handoff/r12-move-m6-solve-frame (161aeadf), m8 = handoff/r12-move-m8 (4193d937),
l1 = handoff/r12-l1-phys-act-ledger (599a73b0), s0 = handoff/r12-safety-s0 (65093fe1), s0w = handoff-wip/r12-safety-s0 (d7fe903f).
What probe/pre-t-audit-lost-work settled (L1-L6, D1, D2, its "replaced" rows) is not repeated; it is cited where a branch holds the same work.

## Answer

Two items are LOST, both small in code:

- **LOST-1** (l1): the notice that a direct-slab combi house cannot reach the disinfection temperature, with its tests. A review blocked that form, so it needs a repair, not a plain carry.
- **LOST-2** (m6): the check that the zone walk is handed the hot water. The behaviour is there; no test in three scripts catches its removal.

Nothing wanted was found left behind from s0, s0w or m8.

## Method

Every line each branch adds over its merge base with the target was looked up in the whole target tree (ledger rows and budget records left out). What was missing was then traced by check name, function name and `git log -S`. For m6 and m8 the lines were also compared with the reviewed heads that were merged (970d6159, b768edca; both ancestors of the target). "By reading" means no test was run for that row. m8's merge base is old, so its diff holds other batches' work; those rows are grouped by the later change that replaced them.

## Table

| branch | item | verdict | proof |
|---|---|---|---|
| m6 | one frame around both solve paths, start anchor, N-objective reader | IN TARGET | merged as 970d6159 (4e3a1ba0b0); missing optimizer lines are later forms of the same fields; tests/features_plan.py:13195 |
| m6 | check: the zone walk gets the received draw and the hot water | **LOST** (LOST-2) | walk at custom_components/heatpump_optimizer/optimizer.py:5313, called at :5392 and :5546; `_FR_STEPS` (tests/features_plan.py:13200) has no `_zone_walk`; mutation below |
| m6 | check: the zone walk gets the combi store's flux | REPLACED BY | `_zone_walk` (optimizer.py:5313) takes no flux, so there is nothing left to check |
| m8 | the learners' move, replay port, fold_flow_lift, _store_admitted, advance_rooms, test accessor | IN TARGET | thermal_learning.py:320, :1360, :1513; coordinator.py:2623, :2626 (later signatures) |
| m8 | one way to hear Home Assistant stop (power switch and held pump) | REPLACED BY | off_restore.py:777 (shutdown job), circulation.py:221 and :272 (`before_stop`); tests/features_actuation.py:7785 |
| m8 | the plan told where the space pump stands: PlannedStop, its checks, docs sentence | REPLACED BY (removed on purpose) | audit D1, 64c2335a96 |
| m8 | free_pins / abandon_forced_off and their check | REPLACED BY | behaviour optimizer.py:4596-4611; tests/guard_pins.py:5989 and :8145. By reading |
| m8 | combi store: pump's space and water heat stop at the user's limit (dhw_everyday_max_c, pump_heat_stop_c, combi_store_limited, their checks and option texts) | REPLACED BY | layered store: thermal_model.py:959, docs/configuration.md:621 ("the limit of the hot-water part only ... The heating part may be charged to" the tank and pump maxima) |
| m8 | cap repair's serving arm, store shortfall priced in the space solve, quietened descents, exchange rounds, their checks | REPLACED BY | 0c1c51e873, 7a2f25e064 (both in the target's history); audit's batch D row |
| m8 | #4450: a zone over the maximum pays what one under the floor pays, two checks | REPLACED BY (removed on purpose) | 2ec4f6965e; zone_solver.py:368; docs/configuration.md:533 "Priced less firmly"; #4450 closed with that text |
| m8 | reset_house | REPLACED BY | 7338107c49 (options-edit census) |
| m8 | zone helpers feeds, floors_at, sums, _emitter_need; "one zone as one group follows the older step" | REPLACED BY | one engine and per-zone emitters: eb337096eb, 444cffeedb, 01c4a99ce8. By reading |
| m8 | check: a source without a state, or unknown, counts for nothing | REPLACED BY | tests/features_surface.py:1311-1316 (no state), tests/guard_pins.py:12835 (unknown). By reading |
| m8 | check: a month stamped 6 keeps stating its saving | REPLACED BY (reversed) | tests/features.py:48317 |
| m8 | lockstep law pin | REPLACED BY | tests/features_plan.py:11301-11337 compares side-by-side starts with one after the other. By reading |
| m8 | carry files 4451, 4590, 4658 | REPLACED BY | audit: carried in wave-r12-groups.json |
| l1 | combi_direct_slab notice (legionella.py, strings, six languages), full-interval retry | **LOST** (LOST-1) | `git grep combi_direct_slab` and `_direct_slab_combi` find nothing in the target; also nothing on main 3e0d92ee |
| l1 | checks: features_dhw NOTE 2 table (three houses and a null), guard_pins legionella pin | **LOST** (LOST-1) | `_r12_dsc` not in the target |
| l1 | _best_runs scores every end's projection, pin | IN TARGET | tests/guard_pins.py:18283 |
| l1 | actuation-feedback P2 check, night-target docs sentence, r11 mutant spec | IN TARGET | tests/features_actuation.py:10554; other lines found in the target |
| l1 | structure.py: four `unsettled_caps` swap scenarios | REPLACED BY | tests/structure.py:8131 (unresolvable recorded_at), :7986 (row the merge base lacks), :7770 (unreadable main recorded_at), :8018 (merged main). By reading; the four faults were not planted |
| s0, s0w | c33 combi written space flow capped | REPLACED BY | pump_arbiter.py:806-816 with thermal_model.py:959; tests/guard_pins.py:18148. The curve-dependent cap at the user's limit went with the layered store |
| s0, s0w | c39 live readings for the arbiter | REPLACED BY | coordinator.py:3234 (`live_state`); tests/guard_pins.py:18149 |
| s0, s0w | c54(2) wood overlap | REPLACED BY | wood_fuel.py:404 (`utc_elapsed_seconds`); tests/guard_pins.py:18150 |
| s0, s0w | c51(2) disarm persisted | REPLACED BY | off_restore.py:604 (saved per key); tests/guard_pins.py:18151 |
| s0, s0w | c60(d) spiked rows rejected | IN TARGET | tests/guard_pins.py:18152 |

## LOST-2: the measurement

On a scratch copy of the target, optimizer.py:5546 `self._zone_walk(h, heat_space, optimal_dhw)` was changed to `self._zone_walk(h, heat_space)`. tests/features_plan.py, tests/features_surface.py and tests/guard_pins.py each exited 0. Other scripts were not run, and the unchanged tree was not run beside it (nothing failed).

## Carry texts for the round 13 roster

**LOST-1.** "NOTE 2 of the owner disinfection cycle group is not built. Decided there on 2026-12-25: a combi store whose slab hangs directly on it cannot complete a disinfection cycle; the cycle is never credited, and the program says that 60 °C is out of reach in this piping, why, and what helps (the pump's own programme, or closing the floor circuit while it runs). A first form is on handoff/r12-l1-phys-act-ledger 599a73b0 (`legionella._direct_slab_combi`, notice `dhw_legionella_unreachable_combi_direct_slab` in strings and six languages, checks in tests/features_dhw.py and tests/guard_pins.py); it did not merge. Do not carry it as it stands: probe/pre-t-review-l1-4bbe6752 blocked the same form. (1) The house-wide full-interval retry delays a passing fault (store reached 60.2 C but hold not credited: 24 h becomes 168 h); limit the longer spacing to a cycle the plan's own walk cannot complete. (2) The notice shows where the piping is not the cause (outlet setting 50 C hides the max-outlet advice) and not where it is; read that review's findings before the design."

**LOST-2.** "No test sees what the solve frame hands the zone walk. Planted fault: at custom_components/heatpump_optimizer/optimizer.py:5546 drop `optimal_dhw` from `_zone_walk`; features_plan, features_surface and guard_pins stay green. Add to the one-frame section of tests/features_plan.py: spy `_zone_walk` and assert it receives the shipped space draw on both paths and the hot water on the hot-water path, on a house with zone groups. The first form is the check 'the zone walk is handed the received draw, ...' on handoff/r12-move-m6-solve-frame 161aeadf; its flux part no longer applies."

## Note outside the four branches

wave-r12-groups.json (line 7037) still carries a demand that a combi store's live space set-point stop at the user's highest tank temperature. The target's design and docs (configuration.md:621) say the heating part is not held to it. Whoever plans round 13 should drop or re-word that carry. Nothing was filed.

## Limits

Verdicts marked "By reading" rest on names, call sites and history. No full gate was run. m8's inherited batch work was traced by function and check names, not line by line. No pull request, comment or branch deletion was made.
