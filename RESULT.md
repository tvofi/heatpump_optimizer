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
