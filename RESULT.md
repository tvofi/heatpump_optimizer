head=dd75ca236c959c790246643242417391292970fa

# #4854 stress measurement: head vs main, one box, paired runs

Trees: M = 11aa1bc382dc793619841bf3cf6b18c4fb30905b (main), P = dd75ca236c959c790246643242417391292970fa (pull/4854/head). Run alone under tests/gate_lock.py auto-lease, order M, P, P, M, M, P, venv /opt/hpo/venv-ha (python 3.14.7, numpy 2.5.5, scipy 1.18.1, homeassistant). All six runs rc=0, ALL 133 STRESS CHECKS PASSED, no Traceback.

## Rows

| run | tree | start (UTC) | rc | solver CPU s | reference CPU s | sweep ratio | shoulder CPU ms | shoulder ref ms | shoulder ratio | median ref ms | load before | nproc | CPU |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1-M | M | 2026-12-23T10:43:28Z | 0 | 76.3 | 1.2 | 65.95 | 6256 | 21.8 | 286.3 | 21.5 | 0.38 0.19 0.07 | 4 | Intel(R) Xeon(R) Processor @ 2.30GHz |
| r2-P | P | 2026-12-23T10:52:25Z | 0 | 78.4 | 1.2 | 65.43 | 6588 | 22.4 | 294.1 | 22.1 | 2.90 2.49 1.23 | 4 | Intel(R) Xeon(R) Processor @ 2.30GHz |
| r3-P | P | 2026-12-23T11:01:25Z | 0 | 77.1 | 1.2 | 65.42 | 6358 | 21.8 | 291.5 | 21.8 | 2.98 2.92 1.89 | 4 | Intel(R) Xeon(R) Processor @ 2.30GHz |
| r4-M | M | 2026-12-23T11:10:24Z | 0 | 78.8 | 1.2 | 65.33 | 6685 | 22.6 | 296.3 | 22.3 | 2.87 2.95 2.24 | 4 | Intel(R) Xeon(R) Processor @ 2.30GHz |
| r5-M | M | 2026-12-23T11:19:30Z | 0 | 77.6 | 1.2 | 65.71 | 6316 | 21.7 | 290.9 | 21.8 | 2.83 2.93 2.43 | 4 | Intel(R) Xeon(R) Processor @ 2.30GHz |
| r6-P | P | 2026-12-23T11:28:33Z | 0 | 76.6 | 1.2 | 65.33 | 6459 | 21.5 | 300.1 | 21.7 | 3.02 3.01 2.56 | 4 | Intel(R) Xeon(R) Processor @ 2.30GHz |

## Per tree (median, range)

| metric | M median | M range | P median | P range |
|---|---|---|---|---|
| sweep ratio | 65.71 | 65.33 to 65.95 | 65.42 | 65.33 to 65.43 |
| solver CPU s | 77.6 | 76.3 to 78.8 | 77.1 | 76.6 to 78.4 |
| shoulder/tariff+pv+cycle ratio | 290.9 | 286.3 to 296.3 | 294.1 | 291.5 to 300.1 |

## Paired P minus M (pairs: r1-M/r2-P, r3-P/r4-M, r5-M/r6-P)

- sweep ratio: -0.52, -0.09, -0.38
- solver CPU s: +2.1, +1.7, -1.0
- shoulder ratio: +7.8, +4.8, +9.2

## Verdicts (rule: HOST if P median within M's range or below it; DIFF if P above M in all three pairs and above M's range; else UNCLEAR)

- sweep: HOST (P median 65.42 lies within M's range 65.33 to 65.95)
- shoulder/tariff+pv+cycle: HOST (P median 294.1 lies within M's range 286.3 to 296.3; P is above M in all three pairs, but its minimum 291.5 is below M's maximum 296.3, so DIFF's 'above M's range' does not hold)

Solver CPU seconds (not one of the two graded verdicts) read HOST by the same rule.
