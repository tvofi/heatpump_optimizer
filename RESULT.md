Fix done: a8eb6e05bacb2da6925f3d3fe6d2c13d57388e21

R13-SEAM-POWER-LOOP on handoff-wip/r13-power-loop, stacked on the write door f7e3aeeec1 and the hold ledger 9e4fa3f13f. The plan takes up the level the running pump holds (#5064, D16-s2-71); nothing new is written to the pump. BODY.md, TITLE.txt, STATE.md beside this.

## Built
- The design's steps in its order: failing test (4.93 kW asked of a pump that holds 3.2), the pure module, the held level, the learners' control, the docs. Mean rule first; the other two landing rules each have a failing test of their own.
- Beyond the spike: the second solve under the minimum; the 15 minutes counted to the meter's last report; the defrost derate refuses a copied ask too.

## Measured
- Finder's harness, base and head: 0.960 kW over the plan at 1 K at both ends, as designed (perturbation 0.164). Over the lowest level the next solve may book: 0.960 to 0.120 (0.5 K: 0.600 to 0.120; 0.1 K: 0.080).
- Landing with the real solver, 24 solves: 0.0 kW asked over level and booking, 1.733 without the rules.
- Null control: 57 golden scenarios byte-identical; 150 closed loops, 18,000 minutes, equal value for value over the move.
- Whole at this head, exit 0: entities.py 3528, features.py 6456, features_plan.py 724, doc_claims.py 493, structure.py passed. Whole two commits before it (53ccae28c6), which differs by one line each of a dev harness and of features_plan.py: features_actuation.py 846, features_inputs.py 417, guard_pins.py 1248, features_cycle.py 124, features_surface.py 1406, class_ratchet.py, typing_ruler.py, finite_boundary.py.
- mutation_table.py --scope changed --max 0: passed. 133 sites killed by sections run alone, two triaged as equivalent. Architecture score dS 0.0000. Two budget rows lower, none raised.

## Not clean, not run
- harness_headers.py at 53ccae28c6: one red, round 4's sysid_estimator_frontier.py took 394 s CPU against 240 on this loaded box; no file of it is touched. Carry: dismissed: the box's load, CI measures it alone
- 15 unpinned sites against main are the write door's own lines; `mutation` is red until its pins are in. Carry: R13-SEAM-WRITE-DOOR
- The red history was not read here. Not run: the closed loops of several days, stress.py, the remaining scoped scripts. Carry: dismissed: CI and the final review

## Notes
- After `on_level` the lowest power is the held level; the pump's own is `thermal_model.band_floor_kw`. Carry: R13-CAPS-AND-FLOORS
- A refused level can still push at the landing, as before; `run_level` says it. Carry: dismissed: as main, named in the body
