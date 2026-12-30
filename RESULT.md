VERDICT: FAIL

# ciproxy-brc-22fe976d-stress-before5026

- head: 22fe976d3a84ef1de4d20fa3fb600c302f7b2acc (detached, not merged with main)
- baseline (GOLDEN_REF, read at tests/stress.py:607 as WORK_DRIFT_REF): 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 -- confirmed in log line 80: 'solving 54 scenarios from 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205'
- CPU: Intel(R) Xeon(R) Processor @ 2.60GHz, 4 cores
- versions: Python 3.14.7, numpy 2.5.5
- env: GOLDEN_MODE=drift GOLDEN_REF=2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 PYTHONPATH=tests/hastub

## Commands

| # | command | rc | minutes |
|---|---|---|---|
| 1 | GOLDEN_MODE=drift GOLDEN_REF=2ac50c3b python3 tests/stress.py | 1 | 14 |

Log: logs/stress1.log (rc in logs/stress1.rc). Result: 6 of 140 stress checks failed.

## Whole-sweep figures (log line 250)

```
  whole sweep: 131.1 s of solver CPU against 2.2 s of reference CPU = 58.81x; same-host sweep CPU: 131.1 s vs baseline 164.5 s = 0.7972x over 54 scenario(s); factor is 1.414x (reference ratio 58.81x vs fallback 68.54x)
  detection on THIS machine: per-scenario ceiling 1.60x (352x x 1.1 wobble), sweep budget 1.17x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
```

Head sweep solver CPU was 131.1 s against 164.5 s at the baseline (0.7972x over 54 scenarios), so the sweep as a whole is not slower than BEFORE on this machine. The failures below are per-scenario and coverage checks.

## FAIL lines (each with the 3 lines after it)

### log line 91

```
  FAIL no scenario exceeds its own recorded cost by the budget factor  [shoulder/1z/space at 38.0x its reference vs its own budget 37.1x (recorded 12.4x x 3); confirmed at median 44.3x over 3 re-solves (min 42.5x, max 46.2x); flat/1z/dhw at 54.7x its reference vs its own budget 49.4x (recorded 16.5x x 3); confirmed at median 53.6x over 3 re-solves (min 51.6x, max 76.5x); light_new/winter at 80.9x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 59.6x over 3 re-solves (min 58.0x, max 60.7x)]
  ok   no scenario got dramatically cheaper without a re-record
  no scenario in the kernel doubt band
  ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
```

### log line 158

```
  FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
  ok   the sweep's solves did not get slower per unit of counted work, median over the covered scenarios (R10 D9-s3-01)
  ok   production calls were captured on this tree and the baseline
  production calls: 0 of 20 family members judged against 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 (2ac50c3b08bd) in 153 s; re-planned: ['heavy_old/winter', 'light_new/shoulder', 'shoulder/cycle', 'summer/1z/dhw', 'summer/1z/dhw/fuse-cap', 'summer/1z/space', 'summer/1z/space/valve', 'summer/2z/dhw', 'summer/2z/dhw/pin-off', 'summer/2z/space', 'summer/2z/space/valve-direct-slab', 'summer/2z/space/wood-two-tank', 'typical_slab/winter', 'winter/1z/space/pin-off', 'winter/pv', 'winter/pv+cycle', 'winter/tariff', 'winter/tariff+cycle', 'winter/tariff+pv', 'winter/tariff+pv+cycle']; new on this branch: []
```

### log line 164

```
  FAIL the production-call check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, typical_slab/winter, winter/1z/space/pin-off, winter/pv, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
  warm production calls: 0 of 20 family members judged; re-planned: ['heavy_old/winter', 'light_new/shoulder', 'shoulder/cycle', 'summer/1z/dhw', 'summer/1z/dhw/fuse-cap', 'summer/1z/space', 'summer/1z/space/valve', 'summer/2z/dhw', 'summer/2z/dhw/pin-off', 'summer/2z/space', 'summer/2z/space/valve-direct-slab', 'summer/2z/space/wood-two-tank', 'typical_slab/winter', 'winter/1z/space/pin-off', 'winter/pv', 'winter/pv+cycle', 'winter/tariff', 'winter/tariff+cycle', 'winter/tariff+pv', 'winter/tariff+pv+cycle']; new on this branch: []
  ok   the warm production-call meter counted every scenario on both trees
  ok   no warm scenario's production calls grew past what its work counts vouch for
```

### log line 168

```
  FAIL the warm production-call check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter, light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, typical_slab/winter, winter/1z/space/pin-off, winter/pv, winter/pv+cycle, winter/tariff, winter/tariff+cycle, winter/tariff+pv, winter/tariff+pv+cycle]
  ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
  ok   no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR
  FAIL the warm solver-work check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter (objective 175.2516406 here vs 175.2304536 at the baseline; 1046 evaluations vs 776), light_new/shoulder (objective 1119.589722 here vs 1131.655897 at the baseline; 26 evaluations vs 402), shoulder/cycle (objective 14.53319456 here vs 14.5365545 at the baseline; 1742 evaluations vs 1578), summer/1z/dhw (objective 6406.43856 here vs 6437.293437 at the baseline; 48 evaluations vs 58), summer/1z/dhw/fuse-cap (objective 6406.50511 here vs 6437.359986 at the baseline; 48 evaluations vs 58), summer/1z/space (objective 6404.765297 here vs 6435.620174 at the baseline; 30 evaluations vs 34), summer/1z/space/valve (objective 9124.553009 here vs 9179.34775 at the baseline; 30 evaluations vs 30), summer/2z/dhw (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/dhw/pin-off (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/space (objective 10513.85941 here vs 10597.96756 at the baseline; 26 evaluations vs 26), summer/2z/space/valve-direct-slab (objective 14472.4004 here vs 14579.90138 at the baseline; 54 evaluations vs 40), summer/2z/space/wood-two-tank (objective 22415.12636 here vs 22573.29223 at the baseline; 24 evaluations vs 24), typical_slab/winter (objective 87.43300659 here vs 87.44771391 at the baseline; 72 evaluations vs 76), winter/1z/space/pin-off (objective 60.10049226 here vs 60.10427848 at the baseline; 60 evaluations vs 58), winter/pv (objective 87.69171384 here vs 87.77947308 at the baseline; 1792 evaluations vs 1708), winter/pv+cycle (objective 91.66752705 here vs 91.06301333 at the baseline; 2414 evaluations vs 2298), winter/tariff (objective 154.0752705 here vs 153.952412 at the baseline; 1956 evaluations vs 2298), winter/tariff+cycle (objective 152.7059747 here vs 152.8045086 at the baseline; 2522 evaluations vs 2008), winter/tariff+pv (objective 154.0752705 here vs 153.952412 at the baseline; 1956 evaluations vs 2298), winter/tariff+pv+cycle (objective 152.7059747 here vs 152.8045086 at the baseline; 2522 evaluations vs 2008)]
```

### log line 171

```
  FAIL the warm solver-work check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter (objective 175.2516406 here vs 175.2304536 at the baseline; 1046 evaluations vs 776), light_new/shoulder (objective 1119.589722 here vs 1131.655897 at the baseline; 26 evaluations vs 402), shoulder/cycle (objective 14.53319456 here vs 14.5365545 at the baseline; 1742 evaluations vs 1578), summer/1z/dhw (objective 6406.43856 here vs 6437.293437 at the baseline; 48 evaluations vs 58), summer/1z/dhw/fuse-cap (objective 6406.50511 here vs 6437.359986 at the baseline; 48 evaluations vs 58), summer/1z/space (objective 6404.765297 here vs 6435.620174 at the baseline; 30 evaluations vs 34), summer/1z/space/valve (objective 9124.553009 here vs 9179.34775 at the baseline; 30 evaluations vs 30), summer/2z/dhw (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/dhw/pin-off (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/space (objective 10513.85941 here vs 10597.96756 at the baseline; 26 evaluations vs 26), summer/2z/space/valve-direct-slab (objective 14472.4004 here vs 14579.90138 at the baseline; 54 evaluations vs 40), summer/2z/space/wood-two-tank (objective 22415.12636 here vs 22573.29223 at the baseline; 24 evaluations vs 24), typical_slab/winter (objective 87.43300659 here vs 87.44771391 at the baseline; 72 evaluations vs 76), winter/1z/space/pin-off (objective 60.10049226 here vs 60.10427848 at the baseline; 60 evaluations vs 58), winter/pv (objective 87.69171384 here vs 87.77947308 at the baseline; 1792 evaluations vs 1708), winter/pv+cycle (objective 91.66752705 here vs 91.06301333 at the baseline; 2414 evaluations vs 2298), winter/tariff (objective 154.0752705 here vs 153.952412 at the baseline; 1956 evaluations vs 2298), winter/tariff+cycle (objective 152.7059747 here vs 152.8045086 at the baseline; 2522 evaluations vs 2008), winter/tariff+pv (objective 154.0752705 here vs 153.952412 at the baseline; 1956 evaluations vs 2298), winter/tariff+pv+cycle (objective 152.7059747 here vs 152.8045086 at the baseline; 2522 evaluations vs 2008)]
  FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: 54 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved the same scenarios on this same machine minutes ago -- so the golden drift gate is where a deliberate one is claimed, and this floor is the statement that so many of them leave the work check covering less than most of the sweep -- a statement about THIS DIFF, the same population tests/env_drift.py already makes a branch claim about. There is no environment variable that reaches this floor any more (#387 ruling, comment 5541519696): a branch that re-plans this much on purpose says so in its PR body -- how many plans moved and why -- the way a moved fixture is claimed, rather than reaching for a variable that no longer exists]
  ok   the solver-work floor is a literal, not an environment override
  ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
```

### log line 172

```
  FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: 54 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved the same scenarios on this same machine minutes ago -- so the golden drift gate is where a deliberate one is claimed, and this floor is the statement that so many of them leave the work check covering less than most of the sweep -- a statement about THIS DIFF, the same population tests/env_drift.py already makes a branch claim about. There is no environment variable that reaches this floor any more (#387 ruling, comment 5541519696): a branch that re-plans this much on purpose says so in its PR body -- how many plans moved and why -- the way a moved fixture is claimed, rather than reaching for a variable that no longer exists]
  ok   the solver-work floor is a literal, not an environment override
  ok   the room history at 32 rooms by 672 rows stores under 485 KiB at indent 2 and holds under 2.6 MiB
  ok   a doubled room history fails both room-history limits
```

## Re-planned scenarios in run 1 (20 of 20 family members), both objectives and evaluation counts

Taken from the FAIL line at log line 171 (warm solver-work check), which prints each scenario with objective here vs baseline and evaluations here vs baseline:

```
  FAIL the warm solver-work check covers at least 15 of 20 families  [0 covered; re-planned: heavy_old/winter (objective 175.2516406 here vs 175.2304536 at the baseline; 1046 evaluations vs 776), light_new/shoulder (objective 1119.589722 here vs 1131.655897 at the baseline; 26 evaluations vs 402), shoulder/cycle (objective 14.53319456 here vs 14.5365545 at the baseline; 1742 evaluations vs 1578), summer/1z/dhw (objective 6406.43856 here vs 6437.293437 at the baseline; 48 evaluations vs 58), summer/1z/dhw/fuse-cap (objective 6406.50511 here vs 6437.359986 at the baseline; 48 evaluations vs 58), summer/1z/space (objective 6404.765297 here vs 6435.620174 at the baseline; 30 evaluations vs 34), summer/1z/space/valve (objective 9124.553009 here vs 9179.34775 at the baseline; 30 evaluations vs 30), summer/2z/dhw (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/dhw/pin-off (objective 10515.53267 here vs 10599.64082 at the baseline; 30 evaluations vs 30), summer/2z/space (objective 10513.85941 here vs 10597.96756 at the baseline; 26 evaluations vs 26), summer/2z/space/valve-direct-slab (objective 14472.4004 here vs 14579.90138 at the baseline; 54 evaluations vs 40), summer/2z/space/wood-two-tank (objective 22415.12636 here vs 22573.29223 at the baseline; 24 evaluations vs 24), typical_slab/winter (objective 87.43300659 here vs 87.44771391 at the baseline; 72 evaluations vs 76), winter/1z/space/pin-off (objective 60.10049226 here vs 60.10427848 at the baseline; 60 evaluations vs 58), winter/pv (objective 87.69171384 here vs 87.77947308 at the baseline; 1792 evaluations vs 1708), winter/pv+cycle (objective 91.66752705 here vs 91.06301333 at the baseline; 2414 evaluations vs 2298), winter/tariff (objective 154.0752705 here vs 153.952412 at the baseline; 1956 evaluations vs 2298), winter/tariff+cycle (objective 152.7059747 here vs 152.8045086 at the baseline; 2522 evaluations vs 2008), winter/tariff+pv (objective 154.0752705 here vs 153.952412 at the baseline; 1956 evaluations vs 2298), winter/tariff+pv+cycle (objective 152.7059747 here vs 152.8045086 at the baseline; 2522 evaluations vs 2008)]
```

Log line 172 also reports: only 0 of 54 scenarios judged against a floor of 40; 54 re-planned by this branch, 0 without a baseline solve.

## Scenario figures

- Per-scenario recorded-cost check (line 91) exceeded its budget for shoulder/1z/space (38.0x vs 37.1x), flat/1z/dhw (54.7x vs 49.4x), light_new/winter (80.9x vs 55.0x) on this machine; the median re-solves confirmed shoulder/1z/space (44.3x), flat/1z/dhw (53.6x), light_new/winter (59.6x).
- Production-call and warm production-call checks: 0 of 20 family members judged (lines 158, 164).
- Whole-solve CPU channel: 0 of 0 judged (line 158).

Operator note: the recorded-cost FAIL (line 91) is measured against the recorded costs, not against BEFORE; the BEFORE comparison is the sweep figure above and the re-planned list.
