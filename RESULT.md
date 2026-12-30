INCOMPLETE

Review of everything but the engine at 948da55b12ecec673ed78b4488912f4f82f06f70. No verdict yet. Checkpoint 2.

- C cured, D cured (strict again: fails with the old fault back, 3 of 5 checks), E green (guard_pins 1094, features_model whole), F open (the old published target passes guard_pins and generality_matrix).
- #4942: no step over the limit so far (three zones, uniform and unasked, 4 cases each). More running.
- Red at this head: tests/structure.py module_excess_loc 16696 against 16693; tests/entities.py, two setting reads in pump_arbiter._effective not on its list; features_plan and features_inputs stop on stand-ins.
- Checks lost in merge fe5bc6d3ee while their code stands: being measured by mutants.
- Claims commit 3d54748ca9: captures running.
