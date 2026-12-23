Fix review: merge cfd6c77fc547bbcf96dfb4e1c96b83611880307f

bus-nonce: 30c72ef9545ee9da39d27efd0f4d9798
Scope: delta, second reviewer. The first reviewer's verdict on this head was refused only because no evidence file named it. I re-ran the controls below from a detached worktree at this head and reach the same verdict. Output: `ev/HEAD.txt`.

## Re-run here

- Patch against the one reviewed at `9e37c828db`: 203 files on both sides, none added or dropped, and only `tests/structure_budgets.json` differs in its changed lines; 199 also match in three lines of context. I read the import resolution in `debugger.py` and `notifier.py`: both sides are kept, and `notifier.py` no longer uses `timedelta`.
- The probe of the two resolved modules: main fails 3 of 4 checks, this head passes 4 of 4. The three mutants are killed and the comment-only control passes.
- `structure.py` passes with class_excess_loc 16362, max_class_loc 7422, module_excess_loc 21504, seam_cut_total 412. The P1 enumerator reads seams_flagged=39. The features freeze holds and `env_drift.py --claims-only` is ok. VERSION, the manifest, the notes and the goldens are untouched.
- `dst_checks.py` under Europe/Stockholm: all 161 pass. The first reviewer had not finished this one.
- `guard_pins.py` 635, `manual_plan.py` 162, `wood_advisor.py` 32, `cycle_lane.py` 25: all pass.
- Current main `0c3dbf01df` merges cleanly (rc 0). On that merged tree `class_ratchet.py` reads failed=0 and `structure.py` passes. Main has gained no `custom_components/` change since this batch's base.

## Adopted from the earlier reviewers, not re-run

- The review of the whole patch at `9e37c828db`, with its finder harnesses and full mutation proof.
- The reading that main's commits between the two bases add no local-clock arithmetic.

## Findings

- Note: red-check: `tests / fast (3.14, 4/4)` failed at this head in run 51323092554, and both `gate` failures follow from it. The one failing script is `tests/class_ratchet.py`: N-swallowed-failure reads 56 against a recorded 54. This pull request did not cause it: the base without it also reads 56, main with #4874 reads 54, and main merged with this head reads 54. The body does not answer this red, and the lane has to run again on current main before the gate can pass; run 51353138179 was queued when read. The first reviewer's verdict did not mention it.
  Carry: dismissed: inherited from main and already fixed there by #4874

`governance / instrument-self-tests` was cancelled at this head, so it is unread, not failed. No full gate or mutation table was run here.
