Fix review: blocked c97af6895f8da698a441ceb03da5d4c8a272505a mutation-survivors: check_op triage and privacy gates and the dispatch fixer-only role filter survive their deletion

bus-nonce: ec2ff3bbaaa98eac0f0d8e391fff96e4

Round: 2 (re-fire of the first review, whose verdict on probe/rev-4036-rev4036- at 5abff025fde7 carried a malformed nonce and was never relayed). That verdict reviewed this same head, so the delta `git diff c97af6895f8da698a441ceb03da5d4c8a272505a c97af6895f8da698a441ceb03da5d4c8a272505a` is empty and none of its findings is resolved.

## Block

The three survivors of the earlier review reproduce at this head, re-run independently from a fresh detached worktree (`ev/mut-rerun.py`, results `ev/mut-rerun.txt`):

- M11 `tools/audit/seat/roster_edit.py` `check_op` (line 1658): replacing `triage_refusal(added_texts(before, roster), ruling_reader(wt, checkout))` with `None`: `roster_edit.py --self-test` rc 0, `roster_queue.py --self-test` rc 0. SURVIVED.
- M12 the same function (line 1659): replacing `privacy_refusal(added_texts(before, roster) + added_resume(before, roster))` with `None`: both self-tests rc 0. SURVIVED. The enqueue path's triage and privacy gates, which the body and docstring state, are pinned by no check; the write-path copies at lines 1400 and 1404 are tested, the enqueue copies are not.
- M3 `tools/audit/seat/cloud_dispatch.py` `stage_refusal` (line 672): `if role == "fixer" and stage in roster_lib.FINISHED_STAGES:` to `if stage in roster_lib.FINISHED_STAGES:`: `cloud_dispatch.py --self-test` rc 0. SURVIVED. No null control dispatches a non-fixer role for a finished group.

Repair: a check through `enqueue`/`check_op` for a line the triage gate refuses (a carry citing a REJECT ruling) and one the privacy gate refuses, each with its null; and a dispatch null control that passes a designer or reviewer for a finished group.

## Findings

- Residual: M6, removing the `move-finding` self-move refusal (`if dest == group`), survives `roster_edit.py --self-test` (earlier review's run, not re-taken here); under the mutant a self-move only appends a note and changes no roster field. Carry: dismissed: a near-equivalent mutant, worth pinning while the block is repaired but not owed on its own

## Evidence

- RESULT: head reviewed c97af6895f8da698a441ceb03da5d4c8a272505a (`ev/HEAD.txt`); the PR API reports the same head, open, authored by `hpo-author[bot]`.
- RESULT: `git merge-tree --write-tree origin/main c97af6895f8da698a441ceb03da5d4c8a272505a` exit 0, no conflict (`ev/mergetree.txt`).
- RESULT: policy currency: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT: M3, M11, M12 SURVIVED at this head (`ev/mut-rerun.txt`); M1, M2, M4, M5, M7 to M10 killed per the earlier review, not re-taken (head unchanged).
- RESULT: self-test figures, VERSION/manifest/notes and claim files untouched: re-derived by the earlier review at this same head, not re-taken here.
- Review packet rendered at this head: `FIGURES: 9 resolved, 4 not verified, 0 refused` (`ev/review-packet.md`).
- CI: `merge_train.py classify c97af6895f8da698a441ceb03da5d4c8a272505a --pr 4036` printed `WAIT c97af6895f8da698a441ceb03da5d4c8a272505a pending: gate red: none` (rc 3) on both reads (`ev/classify.log`). The block stands on code and tests whatever CI concludes, so this seat did not wait it out.
- Finder's harness: none named (instrument group; the body's drain figures are carried to R11-CARRY-BEAT-RECORD and not re-measured). Not re-derived here.
