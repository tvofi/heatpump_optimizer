# State: design of R13-SEAM-POWER-LOOP, round 2 (2 January 2027, 00:55Z)

Draft of the note: `dev/audit/rounds/round13/DESIGN/r13-power-loop/design.md` on `design/r13-power-loop-wip`, beside the spike.
`design/r13-power-loop` still has round 1's. The shape is settled; what is missing is two rows, the score and the hand-off.

The shape: `solve_record.run_level` gives a solve the held level only where no step of its horizon is limited under it, by the solver's
own test `runs.off_under_floor`; otherwise the solve is today's, on the same objects. `solve_record.on_level` applies it; the pump's own
band stays beside it (`band_low_kw`). Only the plan, and a what-if about now, are solved on a level. The fuse advisor and the price tiles
are not, and the advisor asks nothing while the plan in force is on one.

Measured since the last state:
- Houses with a throttling valve take the level: one solve at 3.2 kW moves the coldest planned zone by 0.00 (second heat source),
  -0.04 (wood stove, four-way valve) and +0.02 K (one tank for both), and a limit of 3.0 kW gives each of them today's plan.
- Closed loop: wood stove with a four-way valve, one day, equal to today's (5.8 kWh over the plan, 7 starts in both). Radiators under a
  limit of 4.0 kW, over the level: 5.1 to 2.5 kWh over the plan, cost -0.81 of 21.8, coldest 17.9 C, no hour under the minimum.
- The finder's harness: 0.960 / 0.600 / 0.080 kW at 1 / 0.5 / 0.1 K, as today and as in round 1. Null houses: 0 passes held in tenths,
  with the option off, without a meter and with a room set-point.
- The newest write door (ef20ecc172) leaves the loop's files alone; the spike meets it in import lines and one constant's place.

Running: closed loop of the second heat source (a day) and of one tank for both (to midnight); the architecture score; the new rule
against round 1's on a day without a limit; one solve per limit on the remaining kinds of house.
Next: fill the rows in, lint, hand off.
