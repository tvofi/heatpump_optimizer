# ciproxy-job-assistant-trysteer-b

VERDICT: PASS

- checkout: main detached at 659aa761a9d8; cloud-job extracted from 26f8cffcb6c793db349b66426711978bfeb4d154
- python: Python 3.14.7; numpy 2.5.5; scipy 1.18.1
- nproc: 4; OMP_NUM_THREADS=1 JOBS=4
- command: for n in 9 4 8 7 10: python3 sens.py n > out/house-n.jsonl; then python3 trysteer.py n > out/try-n.jsonl (judge_try.py NOT run)

| house | sens rc | sens rows | trysteer rc | trysteer rows |
|---|---|---|---|---|
| 9 | 0 | 79 | 0 | 27 |
| 4 | 0 | 63 | 0 | 27 |
| 8 | 0 | 80 | 0 | 27 |
| 7 | 0 | 64 | 0 | 27 |
| 10 | 0 | 63 | 0 | 27 |
