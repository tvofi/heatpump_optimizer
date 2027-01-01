Design done: 39bbaaeb0a15c0bfd7aa99afb1bd116379bc1b6a

Group R13-SEAM-POWER-LOOP (#5064, D16-s2-71). Note: dev/audit/rounds/round13/DESIGN/r13-power-loop/design.md on design/r13-power-loop, spike beside it.
Base main 4989674191; write door read at 0978b6aaed.

What it does: a pump that was asked for less for 15 minutes and did not come down, because its set-point step has no value under the water, holds its level. The next solve gets that level as its lowest and plans whole runs. No new write, nothing stored, no setting. This is the plan's safe default alone.
First commit: the loop moves to power_loop.py with no change; 150 closed-loop cases, 18,000 minutes, none differs.

Measured, closed loop with the real solver, kWh drawn over the plan, two days each at two solve minutes:
- buffer 17.2 to 4.3 and 18.1 to 3.9; floor 8.6 to 1.6 and 9.3 to 3.4; heavy 9.7 to 1.2 and 10.0 to 1.8; radiators 8.9 to 3.3 and 11.4 to 2.8.
- Cost over these eight -2.28 of about 325; starts 26 to 28.
- Radiators with hot water, six solve minutes: 127 to 95, cost -0.79 of 54 on average, single runs from -3.20 to +1.79.
- Buffer with valve: small gain in draw, cost +0.06 to +0.09 of 21.
- Finder's cells: 0.960 kW over a fixed plan, as today; 0.120 over the lowest level the next solve may book.
- Equal to today: tenths of a degree, light house, two zones, floor with hot water, shoulder season. Never reached: no loop.
Score against the door dS +0.0014; no structure row over its cap.

Not done: the learners' control (commit 3) is specified and its need measured, not built. The repository's own tests were not ported to the new places; features_actuation.py ran clean only as far as the first check that names an old one.
The write door is still moving; at 0978b6aaed only two import blocks clash with the spike. The note must be read again against its merged form.

Questions for the owner: none.
