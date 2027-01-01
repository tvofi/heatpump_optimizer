# State: design of R13-SEAM-POWER-LOOP, round 2 (1 January 2027, 23:55Z)

Spike: `refs/heads/design/r13-power-loop-wip`. The note is still the one of round 1.

Written, not measured yet:
- `solve_record.run_level` gives the planner the held level only where no step of the horizon is capped under it, by the
  solver's own test `runs.off_under_floor`; otherwise the solve is today's, on the same objects. `solve_record.on_level` applies it.
- The pump's own band stays beside the level (`ThermalParameters.band_low_kw`), so its part-load efficiency and the curve
  displacement are not moved by it.
- The record of a solve keeps the house's own configuration and parameters. Only the optimizer of the plan, and of a
  what-if about this moment, is built on the level; the advisor, the tiles and a held start are not.

Running: the closed loop with the rule of round 1 on `source`, `wood_4way` and `combi`, which round 1 did not cover.

Next: one solve per house and cap, today against round 1 against the new rule; the capped closed loop; the three missing
houses; the null houses; the two fuse-advisor questions; then the note.
