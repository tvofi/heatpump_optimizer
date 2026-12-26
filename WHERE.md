# Where the replay rise since 638ef80f sits

VERDICT: in the coordinator. The solver costs the same per evaluation on all three trees; the coordinator asks for more of them, and builds its payload more often.

Trees, all on one box: ref 638ef80f, main fa4cebecc8, head 5227631d76 (part 2). Houses: install-away, synthetic-dhw-only.

## Cycle CPU, install-away: calls times cost per call

Evaluations are scipy's `nfev` (`count.py`). They do not depend on the clock. "Timed" is the seven cycles whose CPU makes `cpu_ratio`.

| evaluations | ref | main | head |
|---|---|---|---|
| timed, all | 11430 | 17012 (x1.49) | 15850 (x1.39) |
| timed, live plans | 7990 | 7990 | 7990 |
| timed, fuse advisor | 0 | 3364 (3 solves) | 2202 (2 solves) |
| timed, degree tiles | 3440 (5) | 5658 (5) | 5658 (5) |
| whole day | 30945 | 35272 (x1.14) | 32335 (x1.04) |
| whole day, live plans | 17780 | 17780 | 17780 |

Cost per evaluation (`pereval.py`): the live plans of updates 2, 3 and 5 have equal evaluation counts on every tree (727, 798, 880). Solved alone, trees interleaved, three rounds:

| ms an evaluation, median | ref | main | head |
|---|---|---|---|
| plan of 727 | 11.76 | 11.93 | 11.56 |
| plan of 798 | 13.19 | 13.04 | 13.37 |
| plan of 880 | 11.14 | 10.76 | 10.95 |

No tree is dearer beyond the spread within one tree (up to 20 %). Main's 727 and 880 each lost one reading of 83 to 88 ms, taken by a leftover process that had memory tracing on; the medians above are without them.

So the cycle CPU rise is calls, and all of it is background what-ifs:

1. **The fuse advisor, 2202 timed evaluations.** Its three solves fell on an untimed cycle at 638ef80f. Since the first what-if of a start waits one cycle, they fall on a timed one. The cap it asks (13.8 kW) is over what the pump can draw (4 kW), so the solves cannot change anything.
2. **The degree tiles, 2218 timed evaluations.** The away what-if keeps the live plan's mold floor since v11.2.0 (refs/heads/probe/diag-r12-d1-speed). It answers a question that was answered wrongly before, so it stays.

The day as a whole rose 4 % at head, against 39 % in the timed half: the replay times every second cycle, and the what-ifs moved between the halves.

synthetic-dhw-only: 48 solves of one evaluation on every tree, equal counts throughout. Nothing of its rise is the solver's.

## Loop thread: calls times cost per call

`loop.py` keeps the solver's answers on disk, so only the loop's own work runs. Plain runs, trees interleaved, five each:

| house | figure | ref | main | head |
|---|---|---|---|---|
| install-away | loop ms a cycle | 20.3 | 29.8 | 23.6 |
| install-away | ruler ms | 84.3 | 83.5 | 80.3 |
| install-away | loop share | 0.2393 | 0.3569 | 0.2937 |
| synthetic-dhw-only | loop ms a cycle | 14.9 | 22.7 | 16.7 |
| synthetic-dhw-only | ruler ms | 77.1 | 84.3 | 79.7 |
| synthetic-dhw-only | loop share | 0.1935 | 0.2696 | 0.2114 |

The lane's limits are 0.2503 (install-away) and 0.1838 (synthetic-dhw-only).

The cause is `_build_data_dict` (per cycle, `loop-away.txt` and `loop-synthetic.txt`; those milliseconds are under the profiler):

| builds a cycle | ref | main | head |
|---|---|---|---|
| install-away | 1.0 | 3.0 | 2.9 |
| synthetic-dhw-only | 1.0 | 3.0 | 2.0 |

- One build publishes the plan before the pump's write, one what the cycle knows before a background solve, one ends the cycle.
- Within the builds: the price list is parsed 10.6 times a cycle at head against 6.7 at ref, and the power meter's reader copies the whole configuration 39 times against 29.

## What the head already holds of the earlier cure

The second half of the steady pair is no longer solved for a cap over the pump's maximum (`whatif._can_bind`): 2937 evaluations less a day, 1162 of them timed. The ask itself and the live half of the pair were still solved.

## What follows

The solver group gets nothing from this. Part 2b removes the work above in the coordinator.
