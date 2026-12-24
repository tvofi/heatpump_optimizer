# Batch B evaluations: step 1, Linux (x86_64, numpy 2.5.5, scipy 1.18.1), 2026-12-24

Main 4230235afbe0, batch B 34c7dc7bb5f9. `run.sh` of probe/r12-objective-yardstick (c54121e1), output unedited:
```
main's code
winter/tariff {'evals': 1772, 'published': 154.85033, 'own': 154.85033, 'own_peak': 36.84353}
winter/tariff+cycle {'evals': 1800, 'published': 155.20588, 'own': 155.20588, 'own_peak': 37.88316}
shoulder/tariff {'evals': 2212, 'published': 15.33618, 'own': 15.33618, 'own_peak': 4.29468}
shoulder/tariff+cycle {'evals': 2070, 'published': 18.79747, 'own': 18.79747, 'own_peak': 3.25451}
the branch's code; 'theirs' is main's plan at the branch's price
winter/tariff {'evals': 2142, 'published': 154.35492, 'own': 154.35492, 'own_peak': 36.49255, 'theirs': 155.91781, 'theirs_peak': 37.91101}
winter/tariff+cycle {'evals': 2056, 'published': 155.21982, 'own': 155.21982, 'own_peak': 36.48208, 'theirs': 156.2992, 'theirs_peak': 38.97649}
shoulder/tariff {'evals': 1870, 'published': 15.35716, 'own': 15.35716, 'own_peak': 4.30576, 'theirs': 15.4327, 'theirs_peak': 4.39119}
shoulder/tariff+cycle {'evals': 2122, 'published': 18.78067, 'own': 18.78067, 'own_peak': 3.21194, 'theirs': 18.85089, 'theirs_peak': 3.30793}
main's code; 'theirs' is the branch's plan at main's price
winter/tariff {'evals': 1772, 'published': 154.85033, 'own': 154.85033, 'own_peak': 36.84353, 'theirs': 154.35492, 'theirs_peak': 36.49255}
winter/tariff+cycle {'evals': 1800, 'published': 155.20588, 'own': 155.20588, 'own_peak': 37.88316, 'theirs': 155.21982, 'theirs_peak': 36.48208}
shoulder/tariff {'evals': 2212, 'published': 15.33618, 'own': 15.33618, 'own_peak': 4.29468, 'theirs': 15.35689, 'theirs_peak': 4.30548}
shoulder/tariff+cycle {'evals': 2070, 'published': 18.79747, 'own': 18.79747, 'own_peak': 3.25451, 'theirs': 18.78048, 'theirs_peak': 3.21175}
rc=0
```

On this Linux box batch B's plan is cheaper than main's plan at batch B's price in all four scenarios. The Mac's 5 percent at shoulder/tariff+cycle does not reproduce here.

## Cause so far (same box)
`probe.py`, eight tariff scenarios. Batch B with only the top-k tie rule put back to main's returns main's evaluation count and objective in all eight:

| scenario | main | batch B | batch B with main's tie rule |
|---|---|---|---|
| winter/tariff, +pv | 1772 | 2142 | 1772 |
| winter/tariff+cycle, +pv+cycle | 1800 | 2056 | 1800 |
| shoulder/tariff | 2212 | 1870 | 2212 |
| shoulder/tariff+cycle | 2070 | 2122 | 2070 |
| shoulder/tariff+pv | 2096 | 2152 | 2096 |
| shoulder/tariff+pv+cycle | 3170 | 3000 | 3170 |

So the difference is #4659's blend alone. #4663 is inert here: the stress cases set no billed peak for today.

# Step 2 and 3, repair on the solver join 679dbf4851ba: code at a547533d0d2809997f00379a97053f2107911e53 (this commit's second parent)

All figures: Linux x86_64. `arms.py` through `sweep.sh`: five OpenBLAS kernels (Haswell, SkylakeX, Sandybridge, Nehalem, Prescott) times two start jitters (none, 1e-7 kW), n = 10 a cell. "Against main" prices main 4230235a's plan, solved on the same kernel, with the tree's own final objective.

Cause: where a start costs, the descents run without that cost and only the lowest is committed. The tie blend only changes which one is lowest. Main has the fault too: on the Nehalem and Sandybridge kernels main itself ships 20.005 at shoulder/tariff+cycle.

Repair: (1) optimizer.py commits every descent's end, scored in one batch, with the same two re-solves; (2) tariff.py prices a descent's peak on the smooth top-k at every spread. Scoring and re-solve are unchanged.

| scenario | main evals | join evals | repair evals | main price range | join against main, worst | repair against main, worst |
|---|---|---|---|---|---|---|
| shoulder/tariff+cycle | 2320 | 1832 | 1608 | 18.787 to 20.005 | +0.25 % | -0.23 % |
| winter/tariff+cycle | 1851 | 2170 | 2044 | 155.206 to 157.487 | +0.67 % | -1.43 % |
| shoulder/tariff+pv+cycle | 3141 | 2993 | 3027 | 16.403 | +0.00 % | +0.00 % |

Open: winter/tariff+cycle stays about 10 percent above main's evaluations in the mean. Dropping the per-start polish where a start costs brings it to about 1640 with plans still better than main's, but the code records an owner ruling (#1208) that every start is polished, so that is not built.

# DONE, 2026-12-24: what landed where

This section replaces the "Open" paragraph above.

| part | ref | state |
|---|---|---|
| every descent's end is committed, and a descent prices the peak smoothly | in batch B since ac9c9d8b | reviewed merge |
| the batched peak bisection reads less | handoff/r12-fix-solver-eval-cost, 2206bc36 | reviewed merge at ff18f69f, then one test row and three ledger entries |
| the starts descend side by side | handoff/r12-fix-solver-lockstep, c3c7aabb | mechanism accepted, delta waits for its review |

Width on batch B, Linux, seven cells times four kernels, runs more than 0.1 percent dearer than main's plan: today 11 of 28, best three descents 7, every end pooled 1, every end pooled with the smooth descent 1.

Stress ratio on an idle box, three readings: winter/tariff+cycle 183.2 170.0 191.9 (budget 207.3), winter/tariff+pv+cycle 185.4 187.7 204.7 (budget about 212). A set taken beside another test had one of six over, 213.2.

Open:
- tests / closures has to measure lockstep.py.
- The full tests/stress.py was not run in this box. The solving thread's CPU share falls to about 0.94, which that script compares with its reference.
- Tank at 53 C, otherwise shoulder/tariff+cycle: 3.47 percent dearer than main's plan on one of four kernels.
- The Mac was not measured here. The room at 20.5 C, which stayed worse there, is better than main's plan on all four Linux kernels.
- handoff-wip/r12-batch-b-features-fix is a stray duplicate of 37ae88a3, to be deleted; this box may not delete refs.
