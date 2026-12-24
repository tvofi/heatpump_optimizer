Design review: approve 75477dff66721b2a4c3c1d412eeb45c464e00539

A delta review from ab9215da: only `design.md` moved (9 lines), `spike.patch` is unchanged. Both points of the first review are resolved, and so are its notes.

1. Room heat in the plan: `_horizon_weather` and `_day_mean_weather` are in the module table and in part 2, any number of columns. The test goes through `optimize()` with three groups and with one, and its null is two floors with a source upstairs, equal to the bit. Part 2 starts on the solver's join with batch C, still without a line of `coordinator.py`.
2. `async_factory_reset` keeps the raw two-floor flag, named in the shape and in the table of the 22 readings, with a test on `zone_loss_bases`.
3. The cut's hold skips the first group by its place, before unheated groups are filtered; the three faults of the prototype are named in the note's head.

**`target_id`:** the deviation from ADR-R12-035 is sound, and the proposed sentence says what Stage A owes. The orchestrator agrees by the note; the ADR's sentence is amended before part 1's fixer starts. The mold cap is ruled out of this group and is measured apart. No decision is open.

Read: the delta and the first review's sources. Run: nothing new. Not run: the prototype, the suites, archscore.

## Notes for the fixer

- `spike.patch` still has the three faults the note names. Take the note where they differ.
  Carry: R12-NZONE-CYCLE-SURFACE (item spike-faults)
- The plan's file list for this group needs `optimizer.py`, for part 2 alone.
  Carry: R12-NZONE-CYCLE-SURFACE (item part2-files)
