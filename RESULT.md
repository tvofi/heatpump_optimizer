INCOMPLETE

Review of everything but the engine at 948da55b12ecec673ed78b4488912f4f82f06f70. No verdict yet. Checkpoint 3.

- C cured, D cured (strict again: fails with the old fault back, 3 of 5 checks), E green (guard_pins 1094, features_model whole), F open (the old published target passes guard_pins and generality_matrix).
- #4942: no step over the limit so far (three zones, uniform and unasked, 4 cases each). More running.
- Red at this head: tests/structure.py module_excess_loc 16696 against 16693; tests/entities.py, two setting reads in pump_arbiter._effective not on its list; features_plan and features_inputs stop on stand-ins.
- **Checks lost in merges, list: out/lost_in_merge.md.** Seven named checks went in fe5bc6d3ee (six in features_dhw, one in features_plan) and 25 pins of guard_pins in fad140932b. No commit message gives a reason. Each name was looked up at the base, in both parents, in the merge and in every test file of the head.
  - Four of the seven were in both parents, so the merge itself dropped them: #4437 away values in the solve copy and its null control, a refused raise walked back, an unbanded solve copy.
  - On this head's product code all seven still hold (out/lost_checks_on_head.txt): protection was lost, no fault found. The pins: out/lost_pins_on_head.txt.
  - Whether another check notices each fault: mutants running.
- Claims commit 3d54748ca9: captures running.
