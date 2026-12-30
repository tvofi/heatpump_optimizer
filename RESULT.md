INCOMPLETE

Review of everything but the engine at 948da55b12ecec673ed78b4488912f4f82f06f70. No verdict yet. Checkpoint 1.

- C: cured. The building page saved untouched stores no tank type in 10 houses (d3371c25c8: it stored internal_coil). out/untouched_type_head.txt
- 2: settings from v11.2.0 and v11.3.5 and learned state from both: nothing lost, no crash, one and three zones, downgrade included. out/upgrade-*, out/learned-*
- 6: card and process flow drawn for four kinds of store and separate tanks, one, two, three zones, six languages: no text outside the drawing, no raw key, no page error.
- Whole files so far: guard_pins (1094), config_flow_steps, generality_matrix, features_dhw, features_surface pass. features_plan and features_inputs stop on a stand-in that lacks the new fields; with the fields features_inputs passes.
- Running: D, #4942 per kind of store, the list of weaker checks, the list of scenarios of tests/stress.py.
