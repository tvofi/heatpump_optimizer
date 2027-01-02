# State: design of R13-SEAM-POWER-LOOP, round 2 (2 January 2027, 00:16Z)

Spike: `refs/heads/design/r13-power-loop-wip`. The note is still the one of round 1.

The shape now:
- `solve_record.run_level` gives the planner the held level only where no step of the horizon is capped under it, by the
  solver's own test `runs.off_under_floor`; otherwise the solve is today's, on the same objects. `solve_record.on_level` applies it.
- The pump's own band stays beside the level (`ThermalParameters.band_low_kw`), so its part-load efficiency and the curve
  displacement are not moved by it.
- The record of a solve is the house's own. Only the optimizer of the plan, and of a what-if about this moment, is built on
  the level. The fuse advisor and the price tiles are not, and the advisor asks nothing while the plan in force carries one.

Measured:
- One solve (`r13_power_loop_solve.py`, level 3.2 kW): floor, radiators, both with hot water, light, two zones. With a limit
  under the level in any step the plan is today's, step for step; round 1 booked 0.0 kWh there (floor 15.8 to 0.0 at 3.0 kW all
  day, as the review found). With a configured part-load loss of 0.2 round 1 planned 16.0 instead of 12.8 kWh; now 12.8.
- A limit close over the level (4.0 kW): two zones plan the colder zone 0.16 K lower than today (16.84 C, minimum 17.0). Not
  judged in the closed loop yet.
- Real coordinator (`r13_power_loop_asks.py`): the advisor's and the power tile's solves are the house's own; on round 1's
  shape the same check fails three times, at 3.2 kW. A what-if that changes nothing answers 0.0, with and without a level.

Running: closed loop with round 1's rule on `source` and `wood_4way`, then `combi`; one solve per limit on the valve houses.

Open: whether houses with a throttling valve take the level at all (the solver's own repair of a full tank can switch a step
off under it); the capped closed loop on the new rule; the null houses and the finder's harness; then the note.
