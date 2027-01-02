STATE: complete, 14 of 14 houses.

## One sentence for the release notes

In 14 simulated houses at -16 to -22 °C the tank's lowest temperature was the same as in v12.0.0 in 8 (within 0.3 °C), higher in 4 and lower in 2, both of them two-zone houses (5.2 and 2.8 °C lower, for 3 and 4 minutes under 30 °C).

## Three lines for the body of pull request 5814

- Lowest tank temperature over two cold days, 14 simulated houses, with this repair against v12.0.0: the same within 0.3 K in 8, higher in 4 (by 2.1, 6.5, 7.3 and 12.7 K), lower in 2 (by 5.2 and 2.8 K, both with two zones). The change goes both ways; the houses show no steady loss, and are too few to rule out a small one in two-zone houses.
- Before this repair (main) the lowest tank was lower than in v12.0.0 in 5 houses, the same within 0.3 K in 3 and higher in 6, from 7.2 K lower to 8.4 K higher. In 6 houses this repair gives up a warmer tank that main had, by 2.2 to 8.4 K: 5 of them return to v12.0.0's temperature within 0.3 K, and the sixth ends 2.8 K below it.
- Minutes under 30 °C, all 14 houses together: 185 in v12.0.0, 124 on main, 102 with this repair.

## The houses

Lowest tank in °C, minutes under 30 °C in brackets. Draw is the hot water taken at 07:00 and again at 19:00, kWh each time. Outdoors is the mean of the day. 48 hours each, one run each. "With the repair" is the late-heat repair alone, without the changes of pull request 5810 that 5814 also carries.

| zones | draw | outdoors | v12.0.0 | main | with the repair |
|---|---|---|---|---|---|
| one | 5 | -20 | 29.9 (1) | 23.4 (32) | 29.9 (1) |
| two | 5 | -20 | 34.5 (0) | 29.4 (3) | 29.4 (3) |
| one | 4.5 | -20 | 31.8 (0) | 34.0 (0) | 31.8 (0) |
| two | 4.5 | -20 | 26.8 (12) | 32.4 (0) | 39.5 (0) |
| one | 5.5 | -21 | 33.1 (0) | 32.0 (0) | 35.1 (0) |
| two | 5.5 | -21 | 35.1 (0) | 32.0 (0) | 35.1 (0) |
| one | 5 | -18 | 23.6 (71) | 27.3 (22) | 23.6 (54) |
| two | 5 | -18 | 37.1 (0) | 29.9 (1) | 37.1 (0) |
| one | 4 | -22 | 27.9 (20) | 36.2 (0) | 27.9 (20) |
| two | 4 | -22 | 27.9 (20) | 36.2 (0) | 27.9 (20) |
| one | 6 | -19 | 25.3 (31) | 25.3 (36) | 31.8 (0) |
| two | 6 | -19 | 31.8 (0) | 31.9 (0) | 29.0 (4) |
| one | 5 | -16 | 23.7 (30) | 23.8 (30) | 31.0 (0) |
| two | 5 | -16 | 31.2 (0) | 33.5 (0) | 31.0 (0) |
