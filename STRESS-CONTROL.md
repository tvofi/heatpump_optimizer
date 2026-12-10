# Stress control for PR #4224 (head 34d04081) against main 3fe682eb

Box: one 4-core cloud container, OPENBLAS_CORETYPE=Haswell (cloud-setup.sh --check OK), venv-ci python3.
Command, from two detached worktrees: `PYTHONPATH=tests/hastub python3 tests/stress.py`. Order: main, head, main, head. Nothing else ran during the runs.
Deviation: the batch runner hit its 30-min background limit during head#2, so head#2 was rerun on its own about 2 minutes later (its load-before is after the idle gap).

| run | load avg before (1/5/15) | sweep line | worst scenario | checks |
|---|---|---|---|---|
| main#1 | 1.07 0.64 0.26 | whole sweep: 92.3 s of solver CPU against 1.8 s of reference CPU = 51.96x; budget is 52.44x | shoulder/tariff+pv+cycle 238.0x of 268x | 7 of 120 failed, all "origin/main IS this commit" no-baseline checks |
| head#1 | 2.69 2.72 1.44 | whole sweep: 89.9 s of solver CPU against 1.7 s of reference CPU = 53.10x; budget is 52.44x | shoulder/tariff+pv+cycle 208.3x of 268x | 1 of 123 failed: the sweep check |
| main#2 | 2.76 2.82 1.94 | whole sweep: 86.9 s of solver CPU against 1.7 s of reference CPU = 51.78x; budget is 52.44x | shoulder/tariff+pv+cycle 198.1x of 268x | 7 of 120 failed, same no-baseline checks |
| head#2 | 0.76 1.92 2.03 | whole sweep: 84.6 s of solver CPU against 1.6 s of reference CPU = 52.20x; budget is 52.44x | shoulder/tariff+pv+cycle 194.0x of 268x | all 123 passed |

Head over main, by ratio: pair 1 +2.19% (53.10 / 51.96), pair 2 +0.81% (52.20 / 51.78).
Head over main, by absolute solver CPU: pair 1 -2.6% (89.9 / 92.3), pair 2 -2.6% (84.6 / 86.9).

Conclusion: neither branch of the brief's rule fires. Main stayed under the budget in both runs, and the head was within 1% of main on pair 2 only, so the noise branch does not apply. The head was more than 1% over main on pair 1 only, so the regression branch does not apply either. The ratio moves with the reference denominator (1.6 to 1.8 s): the head's absolute solver CPU was lower than main's in both pairs, and its worst scenario was lower too. head#2 passed the sweep check at 52.20x. No scenario is named, because the regression branch did not fire. No baseline or budget was touched.
