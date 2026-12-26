# ciproxy-disinfection-57c-arms-r6

Tree 2c4d51f60e0283d16a77a14e8c31b80d39da5e40 (harness checkout H, which is also T). Harness `dev/audit/harnesses/disinfection_cycle.py` patched with `p57.py` (counters and seeded price perturbation at most 1e-6 relative). Command per seed: `HPO_SEED=<s> python3 dev/audit/harnesses/disinfection_cycle.py --tree <tree> --hours 168 --only week --jobs 4`. Seeds 0,1,2,3, run one after another in one detached driver (rc 0 each; wall seconds per seed 575, 555, 538, 546).

Windows used: `06:00-08:30, 17:00-22:00` (DEFAULT_DHW_WINDOWS).

House A = row label `taps`; House B = `taps, house with room to spare`. `on` = disinfection on (the r6 arm); `off` = the same tree with disinfection off.

## Missed hot water inside the use windows, and outside, over the four draws (hours)

| house | disinfection | missed_in s0,s1,s2,s3 | missed_in mean (min-max) | missed_out mean (min-max) |
|---|---|---|---|---|
| A | on | 1.14, 0.851, 1.302, 1.06 | 1.088 (0.851-1.302) | 15.056 (12.601-18.729) |
| A | off | 0.676, 0.646, 0.761, 0.644 | 0.682 (0.644-0.761) | 17.191 (15.848-19.195) |
| B | on | 5.374, 5.651, 6.454, 7.378 | 6.214 (5.374-7.378) | 28.984 (25.548-35.11) |
| B | off | 5.881, 5.589, 5.781, 5.921 | 5.793 (5.589-5.921) | 43.982 (37.047-57.098) |

In-window on minus off, per draw (s0,s1,s2,s3): house A +0.464, +0.205, +0.541, +0.416; house B -0.507, +0.062, +0.673, +1.457.

## One line per house x disinfection x seed

bill is price-weighted running hours at equal power, not money. peak is the store temperature reached. credited is None in every row.

| house | dis | seed | missed_in | missed_out | water_short | water_short_days (n) | tank_starts | pump_starts | bill | peak | credited | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | on | 0 | 1.14 | 12.601 | 14.0 | 7 | 106 | 32 | 129.472 | 57.0 | None | 571 |
| A | on | 1 | 0.851 | 13.667 | 14.78 | 7 | 111 | 31 | 129.718 | 57.0 | None | 551 |
| A | on | 2 | 1.302 | 15.228 | 16.83 | 7 | 104 | 35 | 128.944 | 57.0 | None | 537 |
| A | on | 3 | 1.06 | 18.729 | 20.12 | 7 | 101 | 34 | 128.513 | 57.0 | None | 545 |
| A | off | 0 | 0.676 | 17.171 | 18.15 | 7 | 105 | 36 | 127.478 | 56.8 | None | 565 |
| A | off | 1 | 0.646 | 16.55 | 17.5 | 7 | 100 | 35 | 127.75 | 57.0 | None | 554 |
| A | off | 2 | 0.761 | 15.848 | 16.91 | 7 | 104 | 34 | 127.626 | 57.0 | None | 535 |
| A | off | 3 | 0.644 | 19.195 | 20.13 | 7 | 105 | 34 | 127.683 | 57.0 | None | 544 |
| B | on | 0 | 5.374 | 26.985 | 32.84 | 7 | 105 | 135 | 77.336 | 57.0 | None | 443 |
| B | on | 1 | 5.651 | 25.548 | 31.63 | 7 | 99 | 138 | 77.254 | 57.0 | None | 416 |
| B | on | 2 | 6.454 | 28.292 | 35.21 | 7 | 103 | 128 | 76.669 | 57.0 | None | 405 |
| B | on | 3 | 7.378 | 35.11 | 43.03 | 7 | 98 | 125 | 76.224 | 57.0 | None | 432 |
| B | off | 0 | 5.881 | 43.862 | 50.38 | 7 | 102 | 134 | 75.224 | 55.2 | None | 443 |
| B | off | 1 | 5.589 | 37.047 | 43.2 | 7 | 104 | 128 | 75.213 | 55.2 | None | 426 |
| B | off | 2 | 5.781 | 37.92 | 44.27 | 7 | 105 | 133 | 74.542 | 54.7 | None | 404 |
| B | off | 3 | 5.921 | 57.098 | 63.69 | 7 | 94 | 132 | 75.249 | 54.3 | None | 436 |

Commit 2c4d51f60e0283d16a77a14e8c31b80d39da5e40. Python 3.14.7, numpy 2.5.5. Environment: PYTHONPATH not set; the harness ran from the checkout. Logs: `ciproxy-r6/logs/seed0.log` to `seed3.log`, patch: `ciproxy-r6/p57.py`.

Not done: the intermediate push after seed 0 was not made; all four seeds finished in one detached run, and this push holds all four.

Not checked: the canonical environment (ci.yml did not show a python pin on origin/main when searched); the scoped gate was not run because the box changes only an audit harness and its logs.

VERDICT: PASS
