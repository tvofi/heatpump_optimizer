Design review: approve f118441ebad459581172ae2176ff6c3877ecd286


R13-SEAM-POWER-LOOP, round 3, the delta since 828b056ad5. The fixer may start once the predecessors are merged. The blocking point is closed: no plan on a held level told the running pump to speed up, in any house or lead time I ran. Scripts and rows: `runs/`.

## Held
- **The push.** 44 closed loops of a day (40 plain, 4 with a 4.0 kW limit or a late meter), 14 kinds of house, solves of 0 to 400 s, 162 landings on a level: 0 ask over level and booking. With the mean rule taken out: 7 pushes in 8 loops, up to 1.11 kW. 640 single solves in ten houses (two and three zone groups, valve, second heat source, wood stove, one tank for both, two zones, on/off, with and without a 4.0 kW limit; plan in force heating, stopping next, hot water next, both at once; landing in the same or the next step): no push, no level cut, no limit passed.
- **Against main**, the 40 plain loops: kWh over the plan 241 to 169, cost -13.8 of 1018, no hour under a minimum. Second heat source, wood stove, two zones, on/off: same as main, no level held. Single loops cost from -4.2 to +2.3; the dearest are radiators with hot water, whose seven loops sum to -2.6.
- **Level read late or never.** Meter each 10 min: no push, 7.6 to 4.2 kWh over. No reading while it runs: main's loop, 18 starts both. A pump whose frequency the plan writes takes no level (read).
- **Null control.** No lead time with a level, and 180 s without one: 40 of 40 plans equal to the bit to the tree before (9c2ac66f4), in ten kinds of house.
- **Seam with R13-CAPS-AND-FLOORS.** One owner each: `run_level` says whether a solve takes the level, that group what a limit does. Both notes give the same answer for a limit between own and held level: no level, no step off. Read, not run together.

## Compressor starts: may ship
- Mine: 261 to 275 in the plain loops, 286 to 301 in all 44; by house, all 44: Radiators with hot water 21 to 28 in 7 days, radiators in two zones 19 to 23 in 3, radiators 38 to 39 in 9, floor 5 to 7 in 4, a modulating pump set up as on/off 2 to 5 in 2; buffer, heavy, valve, tank for both: level or fewer. The designer's rows: radiators 20 to 33 in 8, elsewhere small.
- Why: on a level the plan books that level or a stop, where today's trickles on at a low one the pump does not follow. In 131 of the 640 single solves the plan stops the running pump. It is the level, not the slow solve: without lead time 17 to 18, at 180 s 128 to 138, at 400 s 106 to 110.
- No house is worse off by it: three or four starts a day where there were two or three, at most 9 (from 6) in radiators with two zones; two zones on a floor have 24 on main. Running hours are equal (329 and 327). With each start at the solver's own 0.1, every house is cheaper than or within 0.4 % of main (radiators in two zones +0.36 of 111, floor +0.24 of 77).
- A start price on a level is no cure: 0.3 gives 35 starts for 33, 1.0 gives 28 but costs 3.7 more (12 loops).

## Notes for the fixer
1. **Say the starts.** One line in `docs/configuration.md`, power feedback: runs are fewer hours at a higher level, so a radiator house may start once more a day; the start cost setting weighs against it.
   Carry: R13-SEAM-POWER-LOOP (item starts)
2. **The mean rule alone does as well.** 12 loops at 180 and 400 s, three rules against `landed`'s alone: starts 36 and 40, kWh over 47.9 and 55.3, cost -10.3 and -11.9, no push in either. "The run reaches the landing" changed nothing in 8 of 8 loops; only the single solve shows it (next start at 3.2 for 1.96). Build the mean rule first; keep each of the other two only with its own failing test.
   Carry: R13-SEAM-POWER-LOOP (item one-rule)
3. **Order of the three steps.** Limits are made on the house's own parameters, then `run_level`, then `on_level`. After it `min_electrical_power` is the held level: code of R13-CAPS-AND-FLOORS that reads the pump's lowest level from a solve's parameters must read `band_low_kw` where it is set. One test with both: limit 2.5, own 1.0, held 3.2: today's plan, no step off.
   Carry: R13-CAPS-AND-FLOORS (item own-level)
4. Under a refused level (a limit below it) the gone part counts at the old ask, so that solve can still push, as on main (read). Say it under *The limit wins*.
   Carry: R13-SEAM-POWER-LOOP (item refused-level)

## Decided in the owner's place
- The rise in starts ships: no cost, comfort or running-time loss in any kind of house over its loops, by the rule that no kind of heating system may be worse off.

Not run: the second solve under the minimum and the learners' control (not in the spike), a limit that changes during a solve, the suite. Seat tokens: not reported.
