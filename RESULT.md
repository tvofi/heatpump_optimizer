Design review: revise 39bbaaeb0a15c0bfd7aa99afb1bd116379bc1b6a

Class: product-tradeoff-regression. R13-SEAM-POWER-LOOP, first round. One fault to design out (1), one of the same root (2), one gap in the matrix (3). Seam, move, rule and 15 minutes stand.

## Revise

1. **A held level over a power limit turns the whole day off.** `solve_record.band_fields` and `level_fields` hand the solver `held` as its lowest level together with `clamp_planned_levels`. `runs.off_under_floor` then marks every step whose cap is under that level as off, for heating and hot water, over the whole horizon. The caps are the fuse guard, the learned capacity, a silent window and a what-if's limit. The note names no cap anywhere.
   One solve of a winter day, no level held against 3.2 kW held (`rpl_solve.py solve`):
   - floor, 3.0 kW cap all day: 15.8 to 0.0 kWh booked, coldest planned room 19.20 to 17.68. With 2.5 kW from 22 to 06 only: 14.4 to 0.0 kWh, 19.15 to 17.68.
   - radiators, 3.0 kW all day: 10.6 to 0.0 kWh, 17.99 to 16.14. With hot water also 5.7 to 0.0 kWh for the tank.
   - control, no cap: 20.1 to 19.7 and 10.7 to 12.6 kWh, no room colder.
   Closed loop, real solver and arbiter, floor, 2.5 kW from 22 to 06, one day, one solve minute (`rpl_attack.py`): 2.54 kW held at 00:30, 0.04 over the limit, stops the cheap night run. Coldest room 18.88 to 18.67, starts 1 to 2, cost +0.17 of 18.3, kWh 17.5 to 16.1. Five other capped days: no level was held in four, and the fifth (16 to 21) gave 18.82 to 18.79 at equal cost. So it is rare, and each time it lasts until the next solve, up to 120 minutes by the setting.
   Wanted: the limit wins for the run in hand, and the level never removes a later step. State the rule, for example no level handed over while a cap in the horizon is under it, or the run stopped and the rest solved on the configured minimum. Add a failing test with a cap just under the level and one with a night window, a row in the houses table, and the closed-loop row above.
2. **A question about the house for weeks is answered from one run.** `_solve_hubs` without a band gives the held level to every what-if. `fuse_advisor` keeps its verdict seven days and the tile `power_cap_75` six hours. Radiators, 2.5 or 3.0 kW: the advisor's own rule reads feasible without the level and not feasible with it (shortfall 0.57 K). "The plan and the what-if agree" is right for the card, not for these two.
   Wanted: say which asks carry the level and which do not, with a test for the advisor.
3. **The setup matrix misses a second heat source, a wood stove and a tank that heats both** (`designer.md` step 5). The harness already has the rows `source`, `wood_4way` and `combi`. Wanted: one row each, and the capped house of 1.

## Held up
- Finder's harness: main 4989674191 and the spike both 0.960 kW at 1 K, 0.600 at 0.5, 0.080 at 0.1. Its perturbation: 0.164 on main; on the spike 0.960 unpatched, as the note says, and 0.164 once `SetpointGrid.bounded` is patched.
- The move: 40 of the 150 cases rerun, 4,800 minutes, identical. Null houses rerun: 0 held for tenths, option off, no meter, room set-point.
- A wrong or late meter, floor, one day: 1.5 kW too high and a report each 25 minutes give equal draw, room and cost; stuck at 5.0 kW gives -1.0 kWh, room end 20.29 to 20.21, cost +0.05. No colder minimum. No runaway seen.
- Restart: nothing held, known again after 15 minutes. Update from v12.0.0: no new key, `low_stop` keeps its name. Read, not run. Defrost, hot water and boost end the loop's run, and the level with it.
- Owners: no second one. The write door (read to 55db8fafbc) and the hold ledger keep writes; the level is a reading. The door's review has no verdict yet.
- The table's sums are right. Of the -2.28 in cost, -1.62 is one single run whose twin gives +0.08, so the gain shown is agreement with the plan, not money. The valve house pays 0.06 on average over five runs; acceptable.
- What it adds to #5792: the hotfix changes what is written, and only where a start hysteresis is read. This changes no write; it makes the next plan count with the draw the pump keeps. Until that solve the pump runs over its plan as on main.

## Notes for the fixer
- The 15 minutes are chosen (one plan step) and compared only with an earlier rule from the fifth minute, never with 10, 20 or 30. Say so, or sweep them. Carry: R13-SEAM-POWER-LOOP (item 15-minutes)
- The clock counts passes, not reports: a meter reporting each 20 minutes has 5.5 kW held while the pump draws 2.2 (`rpl_solve.py meter`). Measured harmless above; count from reports, as `FeedbackRun.heard` does. Carry: R13-SEAM-POWER-LOOP (item late-meter)
- A meter 1.5 kW too high raises the booked energy from 19.7 to 26.4 kWh at equal draw, so forecast and saving follow the meter. One line in the docs of commit 4. Carry: R13-SEAM-POWER-LOOP (item wrong-meter)
- The level is the space run's, yet it also becomes the lowest level of hot-water charges: booked from 3.2 kW instead of 0.6, 5.7 kWh against 5.6 without a cap. Say it in the note. Carry: R13-SEAM-POWER-LOOP (item tank-level)
- The learners' control is specified, not built; commit 3 stays in the same pull request as commit 2. Carry: R13-SEAM-POWER-LOOP (item learners)
- `solve_record.py` and `_solve_hubs` are also edited by R13-SOLVE-INPUTS and R13-CAPS-AND-FLOORS; the note names only R13-SEAM-SOLVE-RECORD. Point 1's rule is theirs to keep. Carry: R13-CAPS-AND-FLOORS (item held-level-under-cap)
- The finder's own figure stays 0.960, so the closing text of #5064 must say that the plan follows the pump, not that the pump comes down. Carry: R13-SEAM-POWER-LOOP (item closing-text)

Decisions open: none. To rerun: both files here into `dev/audit/harnesses/` of `design/r13-power-loop-wip`. Seat tokens: not reported.
