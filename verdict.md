Fix review: blocked c97af6895f8da698a441ceb03da5d4c8a272505a mutation-survivors: check_op triage and privacy gates and the dispatch fixer-only role filter survive their deletion

bus-nonce: rev4036-1796252703

Round: 1 (first review of #4036).

## Block

Three new production lines whose behaviour the body states have no check that fails when they are deleted. Each mutant was applied to the head checkout, the named self-tests run, and the file restored (`ev/mut.py`, `ev/mut2.py`, results in `ev/reviewer-mutants.txt`):

- M11 `tools/audit/seat/roster_edit.py` `check_op`: replacing `triage_refusal(added_texts(before, roster), ruling_reader(wt, checkout))` with `None`: `roster_edit.py --self-test` rc 0 and `roster_queue.py --self-test` rc 0. SURVIVED.
- M12 the same function: replacing `privacy_refusal(added_texts(before, roster) + added_resume(before, roster))` with `None`: both self-tests rc 0. SURVIVED. The body says enqueue runs "the editor's own refusal at the roster tip", and the docstring names "the write path's triage and privacy gates". Neither gate is pinned on the enqueue path, so both could be lost and enqueue would still accept a line that the drain later refuses, or a privacy-bearing line. The fixer's own `check_op` mutant (the op not run at all) is killed. It does not reach these two arms.
- M3 `tools/audit/seat/cloud_dispatch.py` `stage_refusal`: `if role == "fixer" and stage in roster_lib.FINISHED_STAGES:` changed to `if stage in roster_lib.FINISHED_STAGES:`: `cloud_dispatch.py --self-test` rc 0. SURVIVED. The body limits this refusal to "a fixer for a finished group", but no null control dispatches a non-fixer role (designer or reviewer) for a finished group. Without one, a mutant that refuses every role on a done group passes.

Repair: add a check through `enqueue`/`check_op` for a line the triage gate refuses (a carry citing a REJECT ruling), one for a line the privacy gate refuses, each with its null, and a dispatch null control that passes a non-fixer role for a finished group.

## Findings

- Residual: M6, removing the `move-finding` self-move refusal (`if dest == group`), survives `roster_edit.py --self-test`. Under the mutant a self-move is a net no-op that only appends a note, so the refusal changes no roster field. Carry: dismissed: a near-equivalent mutant; worth adding while the block above is repaired, but it is not owed on its own

## Evidence

- RESULT: head reviewed c97af6895f8da698a441ceb03da5d4c8a272505a, from a detached worktree at that SHA (`ev/HEAD.txt`). The PR API reports the same head, authored by `hpo-author[bot]`.
- RESULT: `git merge-tree --write-tree origin/main c97af6895f8da698a441ceb03da5d4c8a272505a` exit 0, no conflict (`ev/mergetree.txt`).
- RESULT: policy currency: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT: self-test figures re-derived at the head, all matching the body: roster_queue 107/0, roster_edit 326/0, roster_lib 130/0, cloud_dispatch 193/0, postmerge 42/0, roster_sync 98/0, state_docs all passed, beat_jobs 282/0, r10_roster_ops_mutants 346/0 (`ev/selftest-*.log`).
- RESULT: reviewer mutants killed: M1 (set-resume --field stage arm of pending_stage_ops), M2 (resolved keys ignored), M4 (group filter), M5 (tree_gate_why regex), M7, M8 (move-finding), M9, M10 (fetch_target). Survivors: M3, M11, M12 (block) and M6 (finding).
- RESULT: VERSION, the manifest, RELEASE_NOTES.md and both claim files are untouched by the three-dot diff.
- Finder's harness: none named. This is an instrument group, and the body's drain figures (refused share, gating wait) are stated as not re-measured and are carried to R11-CARRY-BEAT-RECORD. Not re-derived here: this seat has no HPO_STATE_DIR.
- Kind vocabulary (21 words) and the archscore/structure/doc_claims/entities figures were not re-run here; the body's figures stand unverified by this seat.
- CI: `merge_train.py classify c97af6895f8da698a441ceb03da5d4c8a272505a --pr 4036` printed WAIT through the whole review (`ev/classify.log`, last line `WAIT c97af6895f8da698a441ceb03da5d4c8a272505a pending: gate red: none `). The block above stands on code and tests, whatever CI concludes. The review packet refused `introduced-red: unreadable` because instrument-self-tests was still queued (`ev/review-packet.md`).
- Red checks: the body predicts `governance / policy-docs` red from machinery_ratchet's `nonproduction_merges` target, and shows the same FAIL at origin/main. CI had not concluded, so this seat could not confirm the red.
