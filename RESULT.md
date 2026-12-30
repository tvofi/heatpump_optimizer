INCOMPLETE

No verdict: refs/heads/handoff/r12-m1-final did not exist. I looked once a minute from 14:26 to 15:05 UTC (40 looks) and once more at 15:07.
At 15:07 pull request #5030 was still at 897ad68493c99734f24491af63b52992f74ad281 and main at 5f85c2f1743fcf3e5db7ce83e10010721040c5d1.
No ev/HEAD.txt is here, because there is no head to name.

**Needed: push the head, then queue this review again under a new job name.** This name's claim is taken, so the queue skips it.

## Measured beforehand, on 897ad68493, not on the final head

Box: 4 cores with avx512f, one BLAS thread per run.

1. The published house patch (patch.diff of 0091aa9afe) applies to 897ad68493. With it tests/features_surface.py passes whole on SkylakeX: rc 0, 1460 checks.
2. Each of that ref's three mutants of slot_drivers.judge_runs, on top of the patch, gives rc 1 on SkylakeX, and the check "the reported house heats at the dearest price ..." is among the failures.
   All three runs then stop on `KeyError: 'floor'`, so the checks after that point did not run under the mutants.
3. The numbers the exemption is to quote are true. I captured valve_storage_low_target alone, once per tree and kernel (harness/one_fixture.py, this reviewer's own):

| predicted_cost + deferred_energy_cost | SkylakeX | Haswell |
|---|---|---|
| main 5f85c2f174 | 68.604245 | 68.683662 |
| 897ad68493 | 68.689075 | 68.683662 |

   On SkylakeX the branch is 0.124 % dearer than main. Main differs from itself by 0.116 % between the two kernels. baseline_cost is 128.109572 in all four.

These carry over only if the final head has no production change and its house patch is the published one to the letter.

## Not done, because it needs the head

- The difference itself: whether it is one commit, which files it touches, and whether the house patch is identical.
- The exemption's reach, its text, the four judged keys, the corrected claim sentence, the self-test in tests/entities.py.
- Every command of item 3 of the brief at the head, both env_drift.py --all runs included.
- The red history was not read in this box.
