# Round 12: #4808 (P) vs main (M) in tests/stress.py, paired measurement

Trees (detached worktrees, nothing changed in either):
- M = a1e6856484a1f321dfe4ee552ffcc39f7f9c72d3 (main)
- P = 0fb93c2a50652ffdb0c7982e35027870ee5cd3d0 (#4808)

Order M, P, P, M, M, P. One run at a time, under `tests/gate_lock.py auto-lease` (label r12-measure-stress-4808). Command: `PYTHONPATH=tests/hastub python3 tests/stress.py` from each tree. Same python3 (3.14, numpy 2.5.5) for both. Box: 4 vCPU, Intel Xeon 2.10 GHz (all runs).

Budgets from the gate: sweep 68.54x; shoulder/tariff+pv+cycle 387x.

## Rows

| run | tree | start UTC | rc | solver CPU s | reference CPU s | sweep ratio | shoulder CPU ms | shoulder ref ms | shoulder ratio | load before (1/5/15) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | M | 07:44:53 | 0 | 126.0 | 1.9 | 67.95 | 9887 | 31.2 | 316.5 | 0.39 0.22 0.09 |
| 2 | P | 07:59:03 | 1 | 134.1 | 1.9 | 71.88 | 10925 | 32.4 | 337.1 | 2.20 2.86 1.71 |
| 3 | P | 08:17:02 | 1 | 142.1 | 2.0 | 72.19 | not printed | - | - | 2.57 3.36 2.64 |
| 4 | M | 08:34:27 | 1 | 149.2 | 2.0 | 73.81 | 13905 | 31.7 | 438.6 | 2.34 3.23 2.85 |
| 5 | M | 08:52:07 | 1 | 139.1 | 2.0 | 69.10 | 14043 | 34.8 | 403.8 | 2.48 3.27 2.90 |
| 6 | P | 09:08:56 | 1 | 135.9 | 2.0 | 69.21 | 9797 | 31.3 | 313.2 | 2.41 3.20 2.88 |

nproc = 4 and CPU model = "Intel(R) Xeon(R) Processor @ 2.10GHz" for every run.

Other scenarios over budget: no scenario other than shoulder/tariff+pv+cycle was reported over budget in any run. Runs 2, 3 and 6 fail on the sweep (rc=1). Runs 4 and 5 fail on the shoulder scenario and the sweep (rc=1). Run 1 passes on both (rc=0).

Run 3's worst scenario was shoulder/pv+cycle, so its shoulder/tariff+pv+cycle figure was not printed (`stress.py` prints a full per-scenario list only for over-budget scenarios). It is not inferred here.

## Per tree (n = number of printed values)

Sweep ratio:
- M (n=3): median 69.10, range 67.95 to 73.81
- P (n=3): median 71.88, range 69.21 to 72.19

Solver CPU seconds:
- M (n=3): median 139.1, range 126.0 to 149.2
- P (n=3): median 135.9, range 134.1 to 142.1

Shoulder/tariff+pv+cycle CPU ms:
- M (n=3): median 13905, range 9887 to 14043
- P (n=2, run 3 not printed): median 10361, range 9797 to 10925

## Paired differences P minus M

Pairs as ordered: (run 1 M, run 2 P), (run 4 M, run 3 P), (run 5 M, run 6 P).

| pair | sweep ratio P-M | solver CPU s P-M | shoulder CPU ms P-M |
|---|---|---|---|
| 1 (runs 1, 2) | +3.93 | +8.1 | +1038 |
| 2 (runs 4, 3) | -1.62 | -7.1 | not computable (run 3 not printed) |
| 3 (runs 5, 6) | +0.11 | -3.2 | -4246 |

## Verdicts

- **Sweep: HOST.** P's median (71.88) lies within M's range (67.95 to 73.81). P is not above M in all three pairs (pair 2 and pair 3 are at or below M).
- **Shoulder/tariff+pv+cycle: HOST**, with a caveat. P's median (10361, from two values) lies within M's range (9887 to 14043). P is not above M in all pairs, and pair 2 cannot be computed because run 3 did not print the scenario.

No opinion, no fix, no budget proposal.

## Limits

- Pair ordering as the brief requires: (M,P), (P,M), (M,P) in time order. The paired differences above are always P minus M within the same pair, whatever the run order inside it.
- Every run came back rc=1 except run 1. The sweep failed in both trees, on different runs. M's own sweep exceeded the 68.54x budget in runs 4 and 5 (73.81x and 69.10x), so this box does not hold the sweep under budget on main either.
- The driver did not push after each pair automatically. Pair tables were pushed by hand after pair 1 (run 2), pair 2 (run 4), and after run 5; the final table includes run 6.
