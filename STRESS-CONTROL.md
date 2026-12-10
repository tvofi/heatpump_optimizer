# Stress control for PR #4224 (head 34d04081) against main 3fe682eb

In progress. Interleaved order: main, head, main, head; `PYTHONPATH=tests/hastub python3 tests/stress.py`, one 4-core box, nothing else running.

| run | load avg before (1/5/15) | sweep line |
|---|---|---|
| main#1 | 1.07 0.64 0.26 | whole sweep: 92.3 s of solver CPU against 1.8 s of reference CPU = 51.96x; budget is 52.44x |
| head#1 | 2.69 2.72 1.44 | whole sweep: 89.9 s of solver CPU against 1.7 s of reference CPU = 53.10x; budget is 52.44x |
| main#2 | 2.76 2.82 1.94 | whole sweep: 86.9 s of solver CPU against 1.7 s of reference CPU = 51.78x; budget is 52.44x |
