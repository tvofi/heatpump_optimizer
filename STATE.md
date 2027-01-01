# State (second seat)

Code is final at 31f409aaca unless the gate finds something. Main merged (4989674191).
Done: equality per commit; finders' harnesses at both ends; archscore dS +17.8556; `_zone_balance`, `_curve_circuits` and `emitters.through_slabs` folded too, with a registry entry in tests/entities.py; mypy strict clean; the delivery without the source is worked out only where a capped source leaves the circuits behind (step time 1.03 to 1.06 there, 1.0 elsewhere); 26 mutation sites pinned, `--max 0` passes; no-copies and structure pass.
Next: scoped gate at 31f409aaca, prepr, BODY.md (drafted), handoff.
Ruled out: clamping the tank's share at 0 for a source without a limit; `slab_at_rest` for the experiment's linear branch and `thermal_model.lower_zone_at_rest` (another last bit; another quantity); skipping by "the source is at its limit" (a step's mean hides capped sub-steps).
