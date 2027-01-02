Fix review: request-changes 9bcb92555c79da45c4dc2bd1aafa8123d3fd63ca

One test blocks. The product code gave no finding that blocks.

## Blocking: the new work check is red on an unchanged head
`tests/features_surface.py` ends 1 of 1495 red here, in both of two runs of the unchanged head:
`'bent emitters, two tanks, 35 l'`: 12056 calls read, 12057 held in `tests/work_budgets.json`.

- **Cause:** the count follows the last bit of a float. `_valved_flows` (zone_physics.py:339) calls `sum_circuits` only where `got.drawn is None`, and that depends on rounding. With the tank's start moved by one to three last bits (`harness/ulp.py`), three of the 56 kinds leave their record by one call: this one, `two tanks, 750 l` (2827 or 2828) and `joined tanks, 750 l` (5633 or 5632). The extra call in the last two is that line (`harness/which.py`). Sub-steps and schedules never moved.
- **Here:** an AMD Milan processor without AVX-512, numpy 2.5.5, Python 3.14.11. The same with numpy's AVX2 off, with two OpenBLAS kernels and with glibc's AVX2 and FMA off. The live review's "exact on both processor kinds" was read at 5622f51bc1, before the bent houses bent. On what machine 12057 was recorded I do not know.
- **Effect:** the check asks for equality, so a runner that rounds like this one is red whatever the change, and writing 12056 would make the other kind red.
- **Wanted:** keep sub-steps and schedules exact. Hold `calls` so that rounding cannot move it: a margin of a few calls with its reason beside it, or a count that leaves that call out. Then show it green on both processor kinds and still red with one call more per sub-step, as it is now (`one_call_more` in `harness/muts.py`). Look at the limit on the replayed day in the same way.

## Passed
1. **Same plans:** 112 own houses, 28 kinds, all solved to the end at both commits: every field of the plan is equal to the bit. Only `work_spent`, a meter, differs in 10 houses, by at most 7 %. Gradients 75,060 against 75,695. In single houses up to 60 % more (10 against 16; 177 against 266), where a start runs again under the supply ceiling.
2. **One BLAS thread:** the setting comes back after an exception, after an interrupt and after three rounds of four solves at once. The pin is red without it.
3. **Pace:** an older store reads as at most one kill; broken and empty stores do not raise. By reading only: after a downgrade v12.0.0 ignores the new field, and its first shortened solve can be too large once.
4. **The list and its gate:** a raise by one of `pi4_s`, `calls`, `sub_steps`, `sub_step_rows`, `gradients` or the replayed day is refused, as are a removed house and values that are no numbers. 1,399 planted moves in the 11 other budget files are judged as before, so no other budget can rise unseen. Free by design: `us_per_sub_step`, and the seconds of a new kind.
5. **Raises:** all 36 memory rows read again: 34 within 0.02 MiB of the record, two 0.15 and 0.17 above it. None is padded. The time row reads 3.4 to 3.6 here, the predecessor 4.2 to 4.3; recorded is 4.05, so it is a correction of an old record and not a cost of this branch.
6. **Payment I tried:** batches of 194 rows instead of 388 take 0.6 to 1.1 MiB off six rows, and cost 17 to 49 % more time in three slow houses; 97 rows cost 79 to 138 %. I see no better payment than the one made.
7. **Nine mutants**, all red in `guard_pins` or `features_surface`. `wood_ceiling` and `ask_always` also turn checks red that do not hang on the count.
8. Earlier findings of the live review and the second reader: resolved or said in the body. The design review's two notes are built. The roster's four carries are answered.

## Notes, to settle before the pull request opens
- Note: body: `BODY.md` line 4 says `Closes #5432`, and its own text says the issue is not met. Take the line out; no commit message closes it. Carry: dismissed: a line in the body, done with the repair
- Note: carry-missing: `Carry: R13-SEAM-SPEED` for the next steps of the 35 slow kinds names the group itself, which fixer.md allows only for a pending ruling or a planned part. Name a live group or the owner's ruling. Carry: dismissed: a line in the body, done with the repair
- Note: body: name the smaller batch (point 6) among the payments tried, and say that single small solves can take up to 60 % more gradients; "a few per cent" holds for `work_spent` and the sum. Carry: dismissed: text only

Not run: `tests/stress.py`, `env_drift`, the full mutation table, the architecture score of this branch, a real Pi 4. Read next time: only the change to the check and the body.
