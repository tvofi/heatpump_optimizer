Fix review: merge 8d25d2c5647be87de4c9fffc6fdec335222a9c1d

bus-nonce: 0f9dfa9b27efbd620141bd2f4d1c7586
pending-ci: gate

## Scope

This is a delta round. The last `merge` verdict was at 7144d7884c98a7a61d14a50f4db0e3dd42a25e7e (probe `rev-3907-rev3907-`). `review_carry.py 7144d788 8d25d2c5` prints `FRESH-REVIEW`, because faa2eff8 is not the automatic merge of its parents (`ev/review_carry_from_7144d788.txt`). The delta is:
- 9d313a33: `ci: pin killed mutants`. Its 29 files are all under the mutation ledger `killed_by/`. It is a pin-only delta.
- faa2eff8: a hand-resolved main merge (v10.1.17). It conflicted in `coordinator.py` and `tests/features_surface.py`.
- 7aa51abe: one line in `tests/closures.json`, adding `approach.py` to `tests/features_actuation.py`'s closure.
- 4bcd9eea and 8d25d2c5: merges with no hand resolution. `git show --remerge-diff` prints nothing for either.

## Evidence

- faa2eff8 in `coordinator.py` (`ev/faa2eff8_remerge.diff`): the merge dropped the branch side's `compressor_running=running` and `compressor_running=duty_switch.record_for(self).solved_running` lines. Both lines are unchanged from the merge base 95e30c6d. Main removed them in c54e195c0f, in favour of `**duty_switch.solve_fields(...)`. The branch's own `approach=draw_range.solve_approach(...)` input survives at both solve sites (coordinator.py:6155 and the what-if scratch solve). No branch functionality is lost.
- faa2eff8 in `tests/features_surface.py` → `tests/features_actuation.py`: main moved the R10-DRAW-MAP-EVIDENCE part B span. The branch's two checks were re-homed into `tests/features_actuation.py` and ported to main's `span=_mr_dr.Span(...)` API in place of `experiment_s=`. The two checks are "a sweep's interval is no approach sample" and "a sweep's mark ends with its interval". `git diff 95e30c6d 9d313a33 -- tests/features_surface.py` adds exactly these two `R.check`s, so none were lost. That is the class of the 38a55674 block (`tests-lost`), and it does not recur here.
- Mutation proof at the head (`PYTHONPATH=tests/hastub`, venv-ci; `ev/baseline.log`: `ALL 103 FEATURE CHECKS (ACTUATION SEAM) PASSED`):
  - mutA (`ev/mutA.diff`): `draw_range.py:1080` changed from `sample=not sweep and (...)` to `sample=(...)`. Result: `FAIL a sweep's interval is no approach sample`, 1 of 103 failed. Killed.
  - mutB (`ev/mutB.diff`): `draw_range.py:1072` keeps the sweep mark through a charged interval. Result: `FAIL a sweep's mark ends with its interval`, 1 of 103 failed. Killed.
  - mutC (`ev/mutC.diff`), the prior `mutation-vacuous` site at 6ade1643: `coordinator.py:6155` forced to `approach=None`. Result: `tests/features_plan.py` printed `FAIL the scheduled solve record and the what-if scratch solve hand the optimizer the approach solve_approach reads ...`, 1 of 118 failed. Killed. Under the mutant, `tests/features.py` hit my local 900 s timeout (rc 124) and its result is not counted.
- 7aa51abe: the closure line is earned. Main's move put the branch's approach checks into `tests/features_actuation.py`, which imports `approach.py` through `draw_range.py`. CI's `tests / closures` lane records the Linux closure.
- `git merge-tree --write-tree origin/main 8d25d2c5` exits 0 at origin/main b7083dd4a9c5c1c8a74534a437b523badc85f360 (`ev/merge-tree.txt`), so the head merges cleanly.
- `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files are untouched in `merge-base...head` (`ev/untouched.txt`, which is empty).
- The prior block at ed81004e (`tests-red`, the features_frozen_budgets lines cap) was repaired by 20f00216 before the 7144d788 merge verdict. The 8d25d2c5 merge does not touch `tests/features_frozen_budgets.json` (no remerge diff). CI's required `tests / fast` lanes read success in the packet digest.
- CI: `merge_train.py classify 8d25d2c5... --pr 3907`, quoted in `ev/classify.txt`: WAIT 8d25d2c5647be87de4c9fffc6fdec335222a9c1d pending: gate red: none (rc 3, polled 16:09-16:42 UTC at 60 s)
- Owed reds (`merge_train.py owed-reds`) are in `ev/owed-reds.txt`. At the last classify, none of them was red at the head (`red: none`).
- Round: this is a delta review of the round-10 re-cut, not a fresh round count. The fixer's harness and the finder's harness were measured at earlier heads, and their figures carry under 7144d788's verdict because the production delta here is main's own. I did not re-take them.
