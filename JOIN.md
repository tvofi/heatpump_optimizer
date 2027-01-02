# The trial join, exactly
Order: R13-ONE-ENGINE-END 5a3ab74799 (holds R13-STEP-KERNEL 4f22da566f), then refs/heads/handoff-wip/r13-seam-speed 7b30ad8f5a (holds it too), then R13-COMFORT-MONEY 6b675afc88, then this branch 4e684befd1. `join.diff` beside this file is every line that git's own merge did not write, commit by commit.

## Engine with speed (not this branch's)
1. thermal_model.py, imports. Right: `from collections.abc import Callable, Mapping, Sequence` and `from dataclasses import dataclass, field, replace`. Speed's `astuple` goes: the engine removed its one use.
2. zone_physics.py, `_PreparedPlant.__slots__`. Right: `"masses_t", "floors", "worst_1t", "worst_2t", "ops_cache",` and `"limits_cache", "horizon_cache", "nzone_active", "watch", "seen",`. `floors` is the engine's; `stamp` went with speed's; speed's `two_floors_slabs` and `two_floors` are read by nothing once the engine's `zone_readings` stands.

## Comfort money onto them
3. tests/features_model.py, the end: both sections, the engine's first.

## This branch onto them
4. emitter_learning.py: neither `make_sample` nor `_exchange_matrix` survives. In `build_cycle_sample`: `exchange_kw_per_k=tuple(map(tuple, zone_arrays(params.zones).conductance.tolist())),`.
5. tests/guard_pins.py, two places: keep both sides, the kernel's and the engine's calls and functions first, then the solve record's. In the second place git shares the closing brace of the two dictionaries: write `    }` after `_r13_one_engine_pins` again.
6. tests/closures.json and tests/structure_budgets.json: the ledger driver resolves both; tests/structure.py passes on its result.

No conflict is shown for the next four; each breaks a script:
7. tests/profiles.py `make_sample`: import `zone_arrays` from `heatpump_optimizer.zone_groups` in place of `_exchange_matrix`, and the same conductance line with `p.zones`.
8. tests/features_model.py (section R13-ONE-ENGINE-END) `_oz_el.make_sample(` and tests/guard_pins.py (the exchange each sample carries) `el.make_sample(` become `make_sample(` of tests/profiles.py, which both files import.
9. tests/guard_pins.py `_r13_solve_record_pins`, `polished`: the stand-in needs `budget=None` beside `descents`, because speed's `run_in_order` reads `work.current().budget`.
10. tests/features_plan.py, section R12-MOVE-M6-SOLVE-FRAME: the engine's check spies `HeatPumpOptimizer._zone_walk`, a method this branch made a function of the tracks. Spy `(_dsp_om, "_zone_walk")`, and compare its air with `_solve_objectives`' own walk of the draw the house receives (text in join.diff). It still fails when the walk is given the shipped levels.

optimizer.py merges by itself with speed's side of `_multi_start_minimize` and `_with_continuation`; nothing of this branch is lost there.
