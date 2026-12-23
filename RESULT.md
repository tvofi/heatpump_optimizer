head=4be447b997eb4ed15da2a274957a7c49b31ef61d

# probe-4850-retention: retention probe on #4850 (P) vs main (M)

Verdict: **HOST**. The retention probe (`--memory-retain`) produced no parsable output in 0 of 6 runs, at P or at M. The original failure did not reproduce on this box. Two P runs failed a different check, the sweep-cost ratio, and only at P; that cause is not established here (see below).

| run | tree | rc | checks | peak RSS (MB) | wall (s) | failing check |
|---|---|---|---|---|---|---|
| 1 | P 4be447b | 1 | 134/135 | 213.0 | 824.4 | sweep-cost ratio |
| 2 | M 11aa1bc | 0 | 133/133 | 213.1 | 836.2 | none |
| 3 | P 4be447b | 1 | 134/135 | 213.1 | 916.1 | sweep-cost ratio |
| 4 | M 11aa1bc | 0 | 133/133 | 213.1 | 823.9 | none |
| 5 | P 4be447b | 0 | 135/135 | 213.1 | 752.4 | none |
| 6 | M 11aa1bc | 0 | 133/133 | 213.0 | 714.5 | none |

Order: P, M, P, M, P, M, one at a time, alone on the box, each under `tests/gate_lock.py auto-lease`, `PYTHONPATH=tests/hastub`, same interpreter (Python 3.14.7, numpy 2.5.5).

## Captured failures

No retention-probe failure occurred, so the failure-time capture (probe stderr, stdout tail, exit code, `free -m`, `dmesg | tail -5`) was never triggered. The local diagnostic print in `_run_memory_probe` (`tests/stress.py`, uncommitted, marked `LOCAL-DIAG`) never fired: 0 `LOCAL-DIAG` lines in any run's stderr.

The two P failures, both on the same check:

- run 1: `FAIL the sweep as a whole costs what it has always cost, relative to this machine  [113.7 s vs baseline 106.7 s = 1.0659x over 54 scenario(s), over the 1.05x same-host factor]`
- run 3: `FAIL the sweep as a whole costs what it has always cost, relative to this machine  [115.6 s vs baseline 110.0 s = 1.0508x over 54 scenario(s), over the 1.05x same-host factor]`

## Notes

- P reports 135 checks and M 133 in every run, so #4850's diff adds two checks. Both trees print the two retention-arm lines; the difference lies elsewhere and was not traced.
- The sweep-cost failure hit 2 of 3 P runs and 0 of 3 M runs. Three runs per tree is too few to call that a difference, and the cause is not named. It is a timing-ratio check, not the retention probe, and it does not decide the verdict above.
- Peak RSS is the maximum over the runner's child processes (`RUSAGE_CHILDREN`), 213 MB in every run, so memory does not look like the trigger on this box.
- Local uncommitted change in both worktrees: the `LOCAL-DIAG` block in `_run_memory_probe` of `tests/stress.py`. It is not in this commit.
