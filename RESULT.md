VERDICT: PASS

# ciproxy-d1-replay-q2: is batch D1's planner slower than main's

- D (head, #4923 batch D1): 32ae616ba0b6417f140332b352d3b14cf1afbd12
- MAIN (target): 381da76e7e8f303993c2fafa6b79775b8ae1e422
- origin/main at fetch: 659aa761a9
- tree D: 58034eacc8e68512ea78c38030f36e536b3b2253  tree MAIN: fd17abb41afd8841ec3b92ad252f29b3b6c99c42
- python: Python 3.14.7; numpy 2.5.5

## Planned commands (rc, or NOT RUN)

- warm-up D import: rc=0
- warm-up D run (synthetic-dhw-only, discarded): rc=0
- warm-up MAIN import: rc=0
- warm-up MAIN run (synthetic-dhw-only, discarded): rc=0
- run 1: D install-away: rc=0
- run 2: MAIN install-away: rc=0
- run 3: D synthetic-dhw-only: rc=0
- run 4: MAIN synthetic-dhw-only: rc=0

## Figures

| run | fixture | tree | rc | cpu_ratio | loop_cpu_ratio | ref_ms | loop_ref_ms | solver/evaluation counters |
|---|---|---|---|---|---|---|---|---|
| run1 | install-away | D | 0 | 1142.2 | 0.4067 | 32.0116 | 87.7111 | none in record |
| run2 | install-away | MAIN | 0 | 985.874 | 0.4204 | 32.6466 | 98.8703 | none in record |
| run3 | synthetic-dhw-only | D | 0 | 2.7503 | 0.2654 | 35.3788 | 122.259 | none in record |
| run4 | synthetic-dhw-only | MAIN | 0 | 3.6171 | 0.3818 | 26.0626 | 82.368 | none in record |

## D/MAIN ratios, same fixture

- install-away: cpu_ratio D/MAIN = 1.1586; loop_cpu_ratio D/MAIN = 0.9674
- synthetic-dhw-only: cpu_ratio D/MAIN = 0.7604; loop_cpu_ratio D/MAIN = 0.6951

## Notes

- Warm-up runs are discarded from the record; their raw output is kept in raw/.
- Exit 1 from a run is expected and is data: the record is still read.
- Each run prints one JSON record behind the marker line <<<replay-json>>>; the full output of every run is in raw/.
- Figures are read by key name anywhere in the record; null means the key is absent. Solver/evaluation counters are listed only where the record holds a matching key.
- Environment: the canonical CI setup approximated on this box (python 3.14.7, numpy, PYTHONPATH=tests/hastub). This is not a CI runner.
- The red-history lint was not read on this box (boxlint skip line); it is read once per head before the merge.
- One pair per fixture on one box. A difference inside this box's noise is not a measured regression.

End of record.
