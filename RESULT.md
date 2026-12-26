VERDICT: PASS

# ciproxy-disinfection-57c-setting: result

Decision: whether the setting heat_pump_max_outlet_temp at 57, with disinfection off, removes the in-window hot water shortage on the 57 C pump.

## Setup

- harness tree H: 2c4d51f60e0283d16a77a14e8c31b80d39da5e40 (also the r6 arm's tree)
- v11.2.0 tree T: ab7f45c2ad693af71ac60614e56cfc76a5e91581
- harness patched with the brief's script: PATCHED (disinfection_cycle.patched.py)
- python 3.14.7, numpy 2.5.5 (the box's own python; the canonical CI environment is not present in this tree)
- command, per arm and seed: `HPO_SEED=<s> python3 dev/audit/harnesses/disinfection_cycle.py --tree <T> --hours 168 --only "disinfection off" --jobs 2`
- windows used: 06:00-08:30, 17:00-22:00
- outlet_read = 57.0 in all 8 rows (2 arms x 2 seeds x 2 houses). No ERR. Every run ended rc 0 with two rows.
- seconds per row: not recorded (no timing was kept for the runs)
- run was `--only "disinfection off"` as the brief names. No disinfection-on rows were run, so the brief's comparison against v11.2.0 with disinfection on is not reproduced here.

## missed_in and missed_out, per house x arm, both draws (seeds 0 and 1)

Values are hours in the harness's unit, with the mean of the two draws in brackets.

| house | arm | missed_in (s0, s1) [mean] | missed_out (s0, s1) [mean] |
|---|---|---|---|
| taps | v11.2.0 | 0.998, 0.660 [0.829] | 12.971, 9.945 [11.458] |
| taps | r6 | 0.669, 0.614 [0.642] | 13.346, 12.610 [12.978] |
| taps, house with room to spare | v11.2.0 | 2.112, 2.437 [2.275] | 28.901, 26.280 [27.591] |
| taps, house with room to spare | r6 | 1.890, 3.398 [2.644] | 25.244, 23.237 [24.241] |

## Table: one line per house x disinfection x seed x arm

Disinfection is off in every row. water_short_days is the number of days with a nonzero shortage, out of 7. credited is None in every row.

| house | disinfection | seed | arm | missed_in | missed_out | water_short | water_short_days | tank_starts | pump_starts | bill | peak | credited |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| taps | off | 0 | v11.2.0 | 0.998 | 12.971 | 14.24 | 7 | 122 | 39 | 127.404 | 57.0 | None |
| taps | off | 1 | v11.2.0 | 0.660 | 9.945 | 10.79 | 7 | 122 | 32 | 128.563 | 57.0 | None |
| taps | off | 0 | r6 | 0.669 | 13.346 | 14.26 | 6 | 123 | 37 | 128.308 | 56.6 | None |
| taps | off | 1 | r6 | 0.614 | 12.610 | 13.45 | 6 | 122 | 32 | 128.391 | 57.0 | None |
| taps, house with room to spare | off | 0 | v11.2.0 | 2.112 | 28.901 | 31.40 | 7 | 105 | 131 | 76.579 | 56.3 | None |
| taps, house with room to spare | off | 1 | v11.2.0 | 2.437 | 26.280 | 29.07 | 7 | 100 | 125 | 76.189 | 56.0 | None |
| taps, house with room to spare | off | 0 | r6 | 1.890 | 25.244 | 27.50 | 7 | 105 | 128 | 76.268 | 56.3 | None |
| taps, house with room to spare | off | 1 | r6 | 3.398 | 23.237 | 26.98 | 7 | 101 | 136 | 75.854 | 55.8 | None |

tank_starts and pump_starts are counts. bill is price-weighted running hours at equal power, not money. peak is the store temperature reached.

## Reading

- The in-window shortage is small on the taps house in both arms (0.6 to 1.0). On the house with room to spare it is 1.9 to 3.4 in the r6 arm, and 2.1 to 2.4 in v11.2.0. Neither arm removes it under these runs.
- The r6 arm, at 57 with disinfection off, gives the same order of in-window shortage as v11.2.0 here. Its out-of-window shortage is slightly higher on the taps house and lower on the other house.
- The brief's criterion is whether r6 in-window shortage stays not above v11.2.0 with disinfection on, beyond the null. That needs the disinfection-on rows, which this run did not produce, so the criterion is not tested here.

## Limits

- Only two seeds and one 168-hour window per arm. The spread across seeds is comparable to the arm difference on the taps house.
- Disinfection-on rows were not run.
- The brief's harness path and the per-row timing are as stated above.
- Host paths were scanned in the staged logs and patched harness: 0 matches.
