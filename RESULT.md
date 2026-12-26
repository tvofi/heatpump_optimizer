VERDICT: PASS

# ciproxy-disinfection-57c-arms-v1120

Decision: whether the 57 C pump's missed hot water comes from the ordinary plan (a D2 row) or from r6's rules.

Tree: v11.2.0 (ab7f45c2ad693af71ac60614e56cfc76a5e91581). Harness: r6 2c4d51f60e0283d16a77a14e8c31b80d39da5e40 (dev/audit/harnesses/disinfection_cycle.py, patched per brief; patched copy in harness/).
Windows (DHW): 06:00-08:30, 17:00-22:00. Command: HPO_SEED=<s> python3 dev/audit/harnesses/disinfection_cycle.py --tree <tree> --hours 168 --only week --jobs 4.
Python 3.14.7, numpy 2.5.5. Seconds per row: column s.
bill = price-weighted running hours at equal power (not money). peak = store temperature reached. credited = not set in these rows.
Seed 0 = unmoved price; seeds 1+ = price perturbation of at most 1e-6 relative (noise draw).

## Results

| seed | house | disinfection | missed_in | missed_out | water_short | water_short_days | tank_starts | pump_starts | bill | peak | credited | s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | room-to-spare | on | 0.568 | 0.0 | 0.57 | [0.6, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] | 200 | 163 | 84.502 | 57.0 | None | 433 |
| 0 | room-to-spare | off | 6.482 | 42.443 | 49.56 | [3.5, 5.4, 2.4, 8.8, 11.4, 7.3, 10.8] | 102 | 126 | 74.645 | 54.5 | None | 459 |
| 0 | taps | on | 0.568 | 0.0 | 0.57 | [0.6, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] | 247 | 30 | 131.675 | 57.0 | None | 496 |
| 0 | taps | off | 0.761 | 19.485 | 20.58 | [4.4, 5.4, 0.9, 1.1, 1.0, 4.7, 2.9] | 103 | 33 | 127.38 | 56.8 | None | 608 |
| 1 | room-to-spare | on | 1.012 | 0.045 | 1.07 | [0.6, 0.4, 0.0, 0.0, 0.0, 0.0, 0.0] | 198 | 161 | 83.032 | 57.0 | None | 457 |
| 1 | room-to-spare | off | 5.869 | 40.697 | 47.16 | [2.1, 7.9, 3.2, 8.2, 7.4, 7.8, 10.6] | 102 | 129 | 75.066 | 55.2 | None | 476 |
| 1 | taps | on | 0.627 | 1.376 | 2.04 | [2.0, 0.1, 0.0, 0.0, 0.0, 0.0, 0.0] | 255 | 31 | 131.653 | 57.0 | None | 550 |
| 1 | taps | off | 0.692 | 16.554 | 17.54 | [5.2, 0.9, 0.9, 1.2, 1.4, 4.2, 3.8] | 99 | 33 | 127.622 | 57.0 | None | 639 |
| 2 | room-to-spare | on | 0.568 | 0.0 | 0.57 | [0.6, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] | 200 | 159 | 83.253 | 57.0 | None | 431 |
| 2 | room-to-spare | off | 6.915 | 36.267 | 43.76 | [2.1, 5.7, 4.0, 7.5, 8.6, 7.5, 8.4] | 101 | 130 | 74.746 | 55.1 | None | 457 |
| 2 | taps | on | 0.568 | 0.0 | 0.57 | [0.6, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] | 254 | 32 | 131.738 | 57.0 | None | 507 |
| 2 | taps | off | 0.696 | 17.976 | 19.02 | [4.1, 0.0, 2.2, 2.6, 1.3, 4.4, 4.3] | 104 | 37 | 127.556 | 57.0 | None | 615 |

seed 0: rc=0 rows=4 ok=True
seed 1: rc=0 rows=4 ok=True
seed 2: rc=0 rows=4 ok=True

Logs: logs/seed<N>.log. The houses are 'taps' and 'room-to-spare' (row names in the harness).
VERDICT: PASS
