Fix review: request_changes 37189b668be2f4740db09331922e66b3302cb4f9 class-open

Round 3, the difference from 366ae4ed9e only. Merge base 2c64fe34c4. B3 and B4 of the last round are settled. One new fault, B6, blocks; its cure is one condition. The gate runs are still going and follow in the next commit.

## Blocking

**B6. A pump whose start hysteresis is read, and which stops nearer its set-point than that, starts up to 8 times an hour for as long as the run lasts.**
`ArbiterState.coarse_gap_k` takes the start hysteresis read as the one the pump stops at. Where the pump stops sooner it stops on a target under the water. `note_low_stop` keeps that stop, but the one-day bar it starts is looked at only when no hysteresis is read, so the next run does the same.
Head's own plant, 4 h, plan 0.5 kW, 90 cells (three steps, ten pairs of start and stop hysteresis, three loads):

| | starts in 4 h |
|---|---|
| merge base | 0 in all 90 |
| head, hysteresis read | more than 2 in 25 of 90; up to 34 |
| head, the same pumps, hysteresis not read | at most 2 |
| head, the bar applied with a hysteresis read too | at most 2 |

| step, start, stop hysteresis, load | merge base | head, read | head, not read | head with the cure |
|---|---|---|---|---|
| 0.5 K, 2, 0.5, 4.5 kW | 0 | 30 | 1 | 1 |
| 1 K, 1.5, 0.5, 4.5 kW | 0 | 34 | 1 | 1 |
| 1 K, 2, 1, 3 kW | 0 | 29 | 1 | 1 |
| 1 K, 5, 1, 3 kW | 0 | 13 | 1 | 1 |
| 2 K, 3, 1, 4.5 kW | 0 | 25 | 0 | 1 |
| 2 K, 3, 2, 3 kW | 0 | 7 | 0 | 1 |

Where the pump stops at the hysteresis read (2/2, 4/4) there is no start, and the cure changes none of those cells.
`docs/configuration.md` tells the owner of just such a pump to give *Heating start hysteresis* to avoid the extra starts; that turns one stop a day into 7 or 8 an hour. The sentence needs the cure to be true.
No test sees it: the plant's `hyst` argument always gives the start hysteresis, and every read case that stops sooner than it starts is absent.
Harness: `harness/asym.py <tree> <head tree>`; also `harness/extra.py`, cases A.
Carry: #5064
