Fix review: blocked 2a6d5846fddaf71f6361e6d1a7b8c54ed9c9e455 product-tradeoff-regression: a cycle just credited can open again on the old plan's next step and is then held for twelve hours, and the four combi rows short of hot water are short a little longer than on main
pending-ci: gate

The disinfection group, combined head r4. Against 3a502952, where the tables below were run, the production code differs only in reading the sensor data once.

## The word

It ships in the same release as D2 and not before, with one repair first.

## What is right, with the tree's own guard in the loop

Planned again every half hour, walked on the tree's own model, the real `LegionellaGuard` reading the store each quarter. 28 lives, 28 finished.

| House | main | this head |
|---|---|---|
| the cold combi house at -4 C, due in 8 h | two tries given up, 185 kWh | done after 7.5 h, 142 kWh |
| the same, due in 28 h | two tries given up, 233 kWh | done after 6.75 h, 162 kWh |
| combi 300 l at -8 C | done after 6.0 h | done after 6.25 h |
| combi 500 l at -8 C | done after 8.0 h | done after 6.75 h |
| row 893 | done after 0.5 h | done after 1.0 h |
| a separate tank, due in 28 h | done after 5.0 h, 63.6 kWh | done after 24.0 h, in time, 64.0 kWh |

No house loses a cycle that main completes. The cycle starts by itself, before it is due. With no cycle due, plans and hot water are the same as on main to the last digit.

## The findings

- Finding 1. `LegionellaGuard._may_open` asks whether the plan says disinfection, not whether one is still owed. When the credit falls in a step the plan leaves idle, the latch that stops a second opening is not set, and the same plan's next disinfection step opens a new cycle, which this group then holds until it is credited or twelve hours have passed. `ev/reopen.py` shows it: credited at 30 minutes, opened at 45, still held at 6 hours, closed at 12 with a false "could not be confirmed" to the user. Main opens it too and closes it when the plan moves on. The refresh asked for after a held cycle ends makes the window short, but a tank made hot by anything else, a boost, a wood coil, a heater, asks for none, and the old plan stands for up to an hour. In the table rows 165 and 413 are held 16.25 h for a cycle done after 5.0 h: 128 kWh against 95. The cure is to open only when the credit is older than the plan that asks. Carry: this group's next head.
- Finding 2. Hot water short of its need, in K*h, with a cycle due: rows 165 and 413 21.7 against 17.7, row 413 due in 28 h 22.7 against 20.6, rows 301 and 53 89.8 against 84.5, row 853 70.7 against 52.8, the cold house 1.6 and 1.1 against 0.0 and 0.2. The need itself is not met on main either: without a cycle both are at 67.8 and 127.6. D2's build alone brings the same rows to 0.0 and 36.6 with the cycle, 3.0 and 36.8 without, and completes the cycle on all four, on 301 and 53 where neither main nor this head does. Carry: D2, whose release this group ships in.
- Finding 3. Where the pump cannot reach the target, two twelve-hour holds cost more than main's two tries and complete nothing either: row 413 due in 28 h 210 kWh against 122, rows 301 and 53 222 against 202. The harness gives a held cycle the pump's whole hot-water power, so this is the upper end. Run these three rows on the join with D2; if they still miss, a hold that has stopped climbing must end. Carry: this group's next head, on the join with D2.

## The harness

For a tests-only commit: `guarded.py`, `guarded.sh`, `guarded_table.py`, `guarded.json`, `cycle.py`, `reopen.py`, and `solve.py` with `rule.py` beside it. The first three live a house with the guard in the loop; `reopen.py TREE` is the proof of finding 1 and takes a second.
