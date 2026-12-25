VERDICT: INCOMPLETE

# ciproxy-d1-replay-pair

head=32ae616ba0b6417f140332b352d3b14cf1afbd12 (batch D1, #4923)  target=381da76e7e8f303993c2fafa6b79775b8ae1e422 (main)  main=381da76e7e8f303993c2fafa6b79775b8ae1e422
tree=MAIN:fd17abb41afd8841ec3b92ad252f29b3b6c99c42 D:58034eacc8e68512ea78c38030f36e536b3b2253

Commands planned: warm-up import + one discarded `replay.py --one install-away` per tree (2); `env PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/<fixture>` alternating MAIN, D, five pairs per fixture (20 runs).

## Per run

| tree | fixture | run | rc | cpu_ratio | loop_cpu_ratio | ref_ms | loop_ref_ms |
|---|---|---|---|---|---|---|---|
| MAIN | install-away.json | 1 | 0 | 1065.58 | 0.4142 | 28.0368 | 85.3328 |
| MAIN | install-away.json | 2 | 0 | 989.956 | 0.4024 | 29.4271 | 88.2168 |
| MAIN | install-away.json | 3 | NOT RUN | - | - | - | - |
| MAIN | install-away.json | 4 | NOT RUN | - | - | - | - |
| MAIN | install-away.json | 5 | NOT RUN | - | - | - | - |
| MAIN | synthetic-dhw-only.json | 1 | NOT RUN | - | - | - | - |
| MAIN | synthetic-dhw-only.json | 2 | NOT RUN | - | - | - | - |
| MAIN | synthetic-dhw-only.json | 3 | NOT RUN | - | - | - | - |
| MAIN | synthetic-dhw-only.json | 4 | NOT RUN | - | - | - | - |
| MAIN | synthetic-dhw-only.json | 5 | NOT RUN | - | - | - | - |
| D | install-away.json | 1 | 0 | 1299.71 | 0.402 | 29.8627 | 86.8609 |
| D | install-away.json | 2 | NOT RUN | - | - | - | - |
| D | install-away.json | 3 | NOT RUN | - | - | - | - |
| D | install-away.json | 4 | NOT RUN | - | - | - | - |
| D | install-away.json | 5 | NOT RUN | - | - | - | - |
| D | synthetic-dhw-only.json | 1 | NOT RUN | - | - | - | - |
| D | synthetic-dhw-only.json | 2 | NOT RUN | - | - | - | - |
| D | synthetic-dhw-only.json | 3 | NOT RUN | - | - | - | - |
| D | synthetic-dhw-only.json | 4 | NOT RUN | - | - | - | - |
| D | synthetic-dhw-only.json | 5 | NOT RUN | - | - | - | - |

Exit 1 is data, not a stop: rc is kept as the replay reported it.

## Per tree and fixture: median (range)

| tree | fixture | n | cpu_ratio | loop_cpu_ratio | ref_ms | loop_ref_ms |
|---|---|---|---|---|---|---|
| MAIN | install-away.json | 2 | 1027.77 (989.956-1065.58) | 0.4083 (0.4024-0.4142) | 28.732 (28.0368-29.4271) | 86.7748 (85.3328-88.2168) |
| MAIN | synthetic-dhw-only.json | 0 | - | - | - | - |
| D | install-away.json | 1 | 1299.71 (1299.71-1299.71) | 0.402 (0.402-0.402) | 29.8627 (29.8627-29.8627) | 86.8609 (86.8609-86.8609) |
| D | synthetic-dhw-only.json | 0 | - | - | - | - |

## Paired ratios D/MAIN (run i against run i)

| fixture | pair | cpu_ratio D/MAIN | loop_cpu_ratio D/MAIN |
|---|---|---|---|
| install-away.json | 1 | 1.22 | 0.9705 |
| install-away.json | 2 | NOT RUN | NOT RUN |
| install-away.json | 3 | NOT RUN | NOT RUN |
| install-away.json | 4 | NOT RUN | NOT RUN |
| install-away.json | 5 | NOT RUN | NOT RUN |
| install-away.json | **median** | **1.22** | **0.9705** |
| synthetic-dhw-only.json | 1 | NOT RUN | NOT RUN |
| synthetic-dhw-only.json | 2 | NOT RUN | NOT RUN |
| synthetic-dhw-only.json | 3 | NOT RUN | NOT RUN |
| synthetic-dhw-only.json | 4 | NOT RUN | NOT RUN |
| synthetic-dhw-only.json | 5 | NOT RUN | NOT RUN |

## Solver calls or evaluations

Not in the records: none of the JSON records carries a solver-call or evaluation count, so none is reported.

## Failures and missing runs

Runs without all four figures (NOT RUN or no record): main/install-away.json/3, main/install-away.json/4, main/install-away.json/5, main/synthetic-dhw-only.json/1, main/synthetic-dhw-only.json/2, main/synthetic-dhw-only.json/3, main/synthetic-dhw-only.json/4, main/synthetic-dhw-only.json/5, d/install-away.json/2, d/install-away.json/3, d/install-away.json/4, d/install-away.json/5, d/synthetic-dhw-only.json/1, d/synthetic-dhw-only.json/2, d/synthetic-dhw-only.json/3, d/synthetic-dhw-only.json/4, d/synthetic-dhw-only.json/5

Python used: see the run log header; the canonical environment is `PYTHONPATH=tests/hastub`, nothing else.
