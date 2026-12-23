# #4808 (P) vs main (M): tests/stress.py paired runs, round 12

Order M P P M M P. Each row from run log. shoulder = shoulder/tariff+pv+cycle; printed only when it is the worst scenario or over budget, otherwise 'not printed'.

| run | tree | start UTC | rc | solver CPU s | reference CPU s | sweep ratio | shoulder CPU ms | shoulder ref ms | shoulder ratio | other over-budget | nproc | CPU model | load before |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | M | 2026-12-23T07:44:53Z | 0 | 126.0 | 1.9 | 67.95 | 9887 | 31.2 | 316.5 | none | 4 | Intel(R) Xeon(R) Processor @ 2.10GHz | 0.39 0.22 0.09 |
| 2 | P | 2026-12-23T07:59:03Z | 1 | 134.1 | 1.9 | 71.88 | 10925 | 32.4 | 337.1 | none | 4 | Intel(R) Xeon(R) Processor @ 2.10GHz | 2.20 2.86 1.71 |
| 3 | P | 2026-12-23T08:17:02Z | 1 | 142.1 | 2.0 | 72.19 | not printed | - | - | none | 4 | Intel(R) Xeon(R) Processor @ 2.10GHz | 2.57 3.36 2.64 |
| 4 | M | 2026-12-23T08:34:27Z | 1 | 149.2 | 2.0 | 73.81 | 13905 | 31.7 | 438.6 | every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 13905 ms of CPU = 439x the 31.7 ms reference measured beside it (budget 387x)]; | 4 | Intel(R) Xeon(R) Processor @ 2.10GHz | 2.34 3.23 2.85 |
| 5 | M | 2026-12-23T08:52:07Z | 1 | 139.1 | 2.0 | 69.10 | 14043 | 34.8 | 403.8 | every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 14043 ms of CPU = 404x the 34.8 ms reference measured beside it (budget 387x)]; | 4 | Intel(R) Xeon(R) Processor @ 2.10GHz | 2.48 3.27 2.90 |
| 6 | P | 2026-12-23T09:08:56Z | 1 | 135.9 | 2.0 | 69.21 | 9797 | 31.3 | 313.2 | none | 4 | Intel(R) Xeon(R) Processor @ 2.10GHz | 2.41 3.20 2.88 |

Pair ratio P-M (sweep, solver CPU s, shoulder CPU ms) computed for complete pairs only.
