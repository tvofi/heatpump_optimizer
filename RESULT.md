INCOMPLETE

Head 22fe976d3a84ef1de4d20fa3fb600c302f7b2acc. Lives, mutants, features_plan.py and items 7 and 8 are still running. So far:

1. `tests/guard_pins.py` stops at line 512 (9 checks run) and `tests/features_surface.py` stops too: `_combi_heat_stop_c` (pump_arbiter.py:813, 9e555824dc) reads an attribute the tests' stand-ins lack. Behind it guard_pins stops at more stale calls, then 2 of 1094 fail. `tests/features_model.py`: 1 of 1186 fails.
2. Holds so far: lone step against batch 0 of 9000 houses and 0 of 192 setups; energy books on 640 houses; valve curve on 200 houses; combi stop on 3000 sampled and 5760 of the finder's cases.
