# State (second seat)

Done: main merged (4989674191); equality re-measured per commit (refactor 0 of 76 houses, #5114 only one-zone houses, #5406 0, #5254 only houses with a capped source);
finders' harnesses at both ends; archscore dS +17.8556 (duplication_copies 3 -> 0); `_zone_balance`, `_curve_circuits` and `emitters.through_slabs` folded too (7cff53f5ae, 0 of 76 moved), with a registry entry in tests/entities.py.
features_model, guard_pins, structure: pass at 7cff53f5ae.
Next: scoped gate, the new checks red on the base, mutation pins (`--pin-killed`, `--max 0`), step time, body, handoff.
Ruled out: clamping the tank's share at 0 for a source without a limit (the water side says the return warms the tank, and existing checks pin it).
Ruled out: `slab_at_rest` for the experiment's linear branch and `thermal_model.lower_zone_at_rest` (another last bit; another quantity).
