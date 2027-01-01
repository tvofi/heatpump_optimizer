Fix review: request_changes 622f26324e742902cf99f57f342de660d9579a85 behaviour

Judged by the accepted limits (a) to (e) against main 080843615d. The arbiter files and tests/plants.py are the same in
main and in 2c64fe34, where the three-day main rows were made.

## Block: limit (b), repeated starts where the meter does not show the stop

Starts (worst hour), main -> head; plan 0.5 kW, one outside stop at 60 min.

| step | meter | pump starts / stops | hysteresis | load | hours | main | head |
|---|---|---|---|---|---|---|---|
| 0.5 K | every 5 min | 1 / 0.5 K | not read | 3.5 kW | 4 | 2 (2) | 17 (7) |
| 0.5 K | every 5 min | 2 / 0.5 K | read | 2.5 kW | 4 | 2 (2) | 5 (5) |
| 1 K | 5 min late | 1 / 0.5 K | not read | 2 kW | 4 | 1 (1) | 4 (4) |
| 2 K | 5 min late | 2 / 0.5 K | not read | 3 kW | 3 | 1 (1) | 11 (6) |
| 2 K | 5 min late | 2 / 0.5 K | not read | 3 kW | 12 | 1 (1) | 27 (8) |

Width: 7 of 216 cells at 0.5 and 1 K (`small5.py`); 12 of 216 at 0.5, 1 and 2 K (`small3.py`), none with a prompt meter there.
Three days, 0.5 K step, hysteresis read, 5 min late, lowest draw 0.45 kW over the plan: day 1 20 -> 42, in all 80 -> 98.
A hold limited to steps of at most 1 K leaves the first three rows.

Cause, correcting the interim note: `low` being cleared as the reading falls is a part only. Kept for 15 min it repairs 1 of 12
cells. With a draw under 0.8 of the lowest power also read as a stop, 6 of 12 stay over. Not traced: a stop of about three
minutes can end before such a meter shows it.

One prompt-meter case, hot water and restarts, 2 K step, pump 2 / 0.5 K: starts a day 2, 33 on main and 31, 30 on the head.

## Block 2: limits (c), (d) and (e), #3380's house with a prompt meter

`house3380_cloud.py`, 3 days, plan 32.98 kWh, mild, hysteresis not read, no events. kWh / highest / starts, main -> head:

- 1 K step: 50.61 -> 68.63 / 36 -> 40 / 9 -> 12. House loss varied over five values: 5 of 5 use more than 3 % more, mean
  59.1 -> 69.3 kWh. On day 1 three of the five have two starts more.
- 0.5 K step: 48.39 -> 52.04 / 40 -> 40 / 9 -> 10. Loss varied: 3 of 5 over 3 %, mean 51.1 -> 52.0. With events
  46.08 -> 56.61 kWh, 11 -> 15 starts.

Cold: total energy within 3 % in all ten. Hysteresis read, 0.1, 0.5 and 1 K: starts equal, energy within 0.1 kWh in all 12.
0.1 K step without events: the same writes as main.
`house3380v.py` holds the varied houses.

## Checked

- (a) Reporting house, 3 days, highest: exact 45 (main 45), +0.5 K 45 (55), +0.8 K 46 (55). No climb.
- tests/features_actuation.py at the head: all 761 pass. The new section alone: 18 of 18 on the head; on main 10 of the 11
  checks that can run fail; on 9e06b7bb 7 of 17 fail.
- 32 mutants of the changed lines: 30 caught. `low` not cleared on a pass survives; so does the wait clock kept while over
  the plan, which moves the wait by one pass at most.

## Not finished

- The three-day rows, of which only the first part has run.
- BODY.md for this head was not found: the newest on the fixer's ref is older than the head.

## Notes

- No check fails where `low` is not cleared on a pass that keeps nothing. Carry: r13-hotfix-setpoint-climb
