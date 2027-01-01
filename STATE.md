# State (second seat)

Code is final at 43f5790635d15fbad63a097fa1931b96197fa49a unless the gate or the review finds something. Main merged (4989674191).
Live review F1 (the split between circuits): reproduced with the reviewer's circuit_split.py and repaired. `valve_store._at_one_water` keeps each circuit what the tank alone gives it and hands the rest out at one water temperature; the script's reference split is met in all 24 rows. The check in tests/features_model.py now reads each circuit, over 400 states with two zone groups and two floors up to 3 K apart (234 states fail on main). In the harness the coldest any floor or group gets against main went from 0.14 K to 0.007 K. Batch and single steps agree on every float of 2880 steps with a capped source.
Done: equality per commit; finders' harnesses at both ends; archscore dS +17.8556; mypy strict clean; 32 mutation sites pinned or triaged, `--max 0` passes; no-copies and structure pass.
Next: scoped gate at this head, prepr, BODY.md (drafted), handoff.
Ruled out: clamping the tank's share at 0 for a source without a limit; `slab_at_rest` for the experiment's linear branch and `thermal_model.lower_zone_at_rest` (another last bit; another quantity); skipping by "the source is at its limit" (a step's mean hides capped sub-steps); making up only the circuits' sum (F1).
