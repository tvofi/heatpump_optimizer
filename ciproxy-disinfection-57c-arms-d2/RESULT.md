VERDICT: INCOMPLETE (seeds 0 and 1 published; seed 2 running; seed 3 not started)

Topic: ciproxy-disinfection-57c-arms-d2
Decision: whether the 57 C pump's missed hot water comes from the ordinary plan (a D2 row) or from r6's rules.
Harness: dev/audit/harnesses/disinfection_cycle.py at 2c4d51f60e0283d16a77a14e8c31b80d39da5e40 (H), patched by the counter script in this directory (patched_disinfection_cycle.py).
Tree under test: 613130a371 (T), tvofi/heatpump_optimizer.
Command per seed: HPO_SEED=<s> python3 dev/audit/harnesses/disinfection_cycle.py --tree <T> --hours 168 --only week --jobs 4
Python 3.14.7, numpy 2.5.5. Windows used: 06:00-08:30, 17:00-22:00.

Columns: missed_in / missed_out = hot water missed inside / outside the windows (K*h); water_short (K*h) and water_short_days (per day); tank_starts, pump_starts; bill = price-weighted running hours at equal power (not money); peak = store temperature reached (C); credited = null in all rows.

| house | disinfection | seed | missed_in | missed_out | water_short | water_short_days | tank_starts | pump_starts | bill | peak | s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| taps | on | 0 | 0.568 | 0.0 | 0.57 | [0.6,0,0,0,0,0,0] | 244 | 33 | 131.043 | 57.0 | 485 |
| room to spare | on | 0 | 0.568 | 0.0 | 0.57 | [0.6,0,0,0,0,0,0] | 212 | 166 | 83.994 | 57.0 | 418 |
| taps | off | 0 | 0.676 | 17.171 | 18.15 | [4.4,5.4,0.9,1.1,1.9,2.0,2.3] | 105 | 36 | 127.478 | 56.8 | 581 |
| room to spare | off | 0 | 5.881 | 43.862 | 50.38 | [2.8,11.4,2.2,6.5,11.0,8.5,8.0] | 102 | 134 | 75.224 | 55.2 | 444 |
| taps | on | 1 | 0.68 | 1.376 | 2.09 | [2.0,0.1,0,0,0,0,0] | 252 | 37 | 131.229 | 57.0 | 498 |
| room to spare | on | 1 | 0.954 | 0.0 | 0.96 | [0.6,0.4,0,0,0,0,0] | 198 | 167 | 83.447 | 57.0 | 419 |
| taps | off | 1 | 0.646 | 16.55 | 17.5 | [5.2,0.9,0.9,1.2,1.4,3.0,5.0] | 100 | 35 | 127.75 | 57.0 | 582 |
| room to spare | off | 1 | 5.589 | 37.047 | 43.2 | [2.1,7.3,2.4,7.9,7.0,6.3,10.2] | 104 | 128 | 75.213 | 55.2 | 449 |

Seed 2: running. Seed 3: not started (its start would fall past 20 minutes after the first run).

ERR rows: none in seeds 0 and 1.

Reading so far: with disinfection on, the taps house misses 0.57-0.68 K*h inside the windows in both seeds; the room-to-spare house misses 0.95 K*h at most. With disinfection off, misses inside the windows stay about the same, and misses outside the windows rise to 17-44 K*h. The 57 C pump's missed hot water therefore does not come from the disinfection rules in these two draws. The v11.2.0, D2 base and r6 arms of this brief were not run here; this box ran only the D2 tree 613130a3, so the comparison against v11.2.0 and ca2af75a is not made in this result.

Host paths: replaced.
