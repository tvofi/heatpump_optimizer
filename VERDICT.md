Fix review: blocked 0339d2253b5a914cba7cd4d3d9b01b2c43db0a04 other: with a first group that has a thermometer of its own, the early cut-off judges another room's reading against that group's target

Read against 37b1d71b55b40c929bc026e57fbfbebca4f203ed merged with learner part 2 f988e0f2ecd8672e66f97a929e92cedbc01649ec: six production files.

**Blocking, early_cutoff.py.** The threshold now comes from the first group's target and plan, but arm() still listens to indoor_temp_entity alone. The approved design (75477dff, the early_cutoff.py row) has it listen to "the first group's thermometer, or the indoor one where it has none", and its table of setups says "No indoor thermometer: the first group's own thermometer carries the cut".
Measured (ev/cs.py cut), a cellar as first group on sensor.cellar, target 16, and the living room as second group on the indoor thermometer at 21.2, target 21:
- it listens to sensor.indoor, with a limit of 16.5. A living room at its target is always past that, so the pump is cut at the first reading;
- the same with the cellar at 13.0, 3 K under its own target. Nothing holds the cut, because the first group is skipped in the hold;
- with no indoor thermometer nothing is listened to, and the cut never comes.
The module's text says the first group is the one the thermometer is read for, which is not so here.
Asked for: arm() listens to the first group's own thermometer where it stores one, else to the indoor one; a test through arm() with both, and one without an indoor thermometer. Every group in the part's tests lacks a thermometer, so no check sees this. A changed first thermometer must also drop the old listener, or a reload must be shown to do it.

**Blocking, tests.** features_freeze.py --check refuses one section, this part's own: "R12-NZONE-CYCLE-SURFACE: a short room lifts the plan's floor for its own zone group" stands in tests/features_surface.py and its home is tests/features_cycle.py. The move that suited the learner's section does not suit this one. The seam map may not grow for it.

**Sound.**
- 400 random houses without groups, one zone and two floors, away, mold guard and listed rooms in the mix: power guard, space pump and its reason, comfort pin, standing loss, cut and coldest figure equal to the base, to the bit.
- 600 random houses of one to five groups, half of them away: each heated group's floor equals the design's rule written out apart, and the minimum the solve itself holds that group to. Guard, pin and pump follow. None wrong.
- The three traps of the brief each have a test: the raw flag in the factory reset, the first group skipped by its place, the coldest figure of heated groups only.

Not run at this head: the whole suites, tests/dst_checks.py, layout, entities, closures and the architecture score. The cloud jobs ordered on it decide those.
