INCOMPLETE. Early reading of the big batch at the preview d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc (22fe976d3a..d3371c25c8 without ba0c4087f6)

## The repair 67048316de, by finding (checkpoint 2)

1. One-probe store read again: CURED. My probes4.py: after a restart 49.29 C kept (was 45.29 assumed); the store at 50 C is judged closed, at 30 C open, as at 22fe976d3a. One owner, `tank_memory.store_probes`, no case per kind of store. out/probes4_abc.txt.
2. Lower part after a restart: the first plan no longer buys too much. For a uniform store right. For a tank in tank it now starts at the TOP's level, which the outer tank does not have; whether that costs comfort is being lived now. Also: my own lives with restarts show the old 20 C cost nothing measurable over four days, so this finding was too strong; see the final table.
3. Sub-steps: the red check is green again. The change it takes back (d6f76350ab) was a judge's repair of something; being measured.
4. NOT in the repair: 42fc1106bf makes tests/features_plan.py stop after 2 seconds (stand-in without `one_store`, pump_arbiter.py `_effective`), and tests/features.py near line 65771 for the same reason. Hundreds of checks do not run.

