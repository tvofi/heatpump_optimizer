Fix review: merge a7cab08725760747916a61aaefcc4506c9d02097

bus-nonce: 208bc0105824a111e2ddf7950a7a2e82
pending-ci: gate

## Scope

Round 1, full review of the three-dot diff at `a7cab08725760747916a61aaefcc4506c9d02097` (merge base `7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c`). The PR changes tests only: no file under `custom_components/`. `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files are untouched. `dev/governance/roles/` has no diff between the merge base and origin/main, so the role contract read is current.

## Evidence

- RESULT mutation-proof: `bash dev/audit/rounds/round11/D3/pins-actuation/run.sh` at the head, re-run by this reviewer: `SURVIVED NULL`, then `KILLED` for all 20 spec entries, rc 0 (`ev/mutation_proof_run_sh.txt`).
- RESULT class-closed: the group's findings in `D3-FOLD.json` at e8aefbb452 (sha1 25231ce450a8ddf169b7b56f7f6f3b05b6944900) number 23. Spec keys (20) plus the body's three non-findings (`466c95cb`, `420bcb85`, `15456e64`) cover them exactly: none uncovered, none extra, no overlap.
- RESULT relocation figure: `d3_fnstate.py ... 5b5d86ff38 --group R11-D3-PINS-actuation --ids` re-run from the git-archive export prints `same 14 changed 9 gone 0 module 0`. Both input sha1s match the body.
- RESULT ledger rows: `mutation_table.py --anchor` re-run at the head on the two non-guard_pins rows. `9f0fd699` gives `killed by tests/cycle_lane.py` and `7573e9fc` gives `killed by tests/features_plan.py`. In both runs `PIN RE-VERIFICATION: 1 reproduced` and the `NULL_COMMENT` null survived (`ev/ledger_rows_redrive.txt`). The 20 guard_pins rows are backed by the `run.sh` kills above. The body's claim that `tests/features.py` no longer kills `a550a1f3`/`7573e9fc` (`PIN NOT REPRODUCED`, about 1300 s per run) was not re-run. The new rows name a killer reproduced here, so their correctness does not depend on that claim.
- RESULT port_probes figure: `port_probes.py` at the head prints 22 RESULT lines. 10 arms moved (`20f57d1e` 1, `cd1d099e` 2, `47350804` 2, `ad8a02e5` 2, `e880fd35` 2, `420bcb85` 1) and 12 held (10 null arms plus `466c95cb`'s two cases), as the body states (`ev/port_probes.txt`).
- RESULT null control: `tests/guard_pins.py` at the head prints `ALL 407 GUARD PIN CHECKS PASSED` (14 s). The 387 figure at the base was not re-taken; 407 - 20 added pins is consistent with it.
- RESULT reviewer mutants beyond the spec (`ev/reviewer_mutants.py`, `ev/reviewer_mutants.txt`): flue threshold `> 30.0` to `> 29.95` KILLED by `218ac218`. Open-loop horizon `<= 900.0` to `<= 899.0` KILLED by `7ffebcb5`. Plan-step index `+ 1` SURVIVED (Findings).
- RESULT merge: `git merge-tree --write-tree origin/main a7cab08725` exits 0, so the head merges cleanly with origin/main `1951a954a9` (`ev/merge_tree.txt`).
- RESULT metric-earned (step 14): the moved instruments are the mutation ledger (22 rows, each re-derived by a kill above), `tests/closures.json` (two audit-tree scripts added to `harness_headers.py`'s `inert_reads`, which is how the sibling D3 pin groups record their `run.sh`), and no budget. No metric moves without the mechanism.
- RESULT actuator (step 16): no production write path is added. Not applicable.
- CI: `merge_train.py classify a7cab08725 --pr 4041`, polled every ~75 s from 02:15 to 02:48 UTC, printed `WAIT a7cab08725760747916a61aaefcc4506c9d02097 pending: gate red: none` on every run (`ev/classify.log`). No owed red at this head. `tests / nightly-status` reads failure, but it is outside the `owed-reds` set and owes no answer. The packet's `gate failure` digest entry is superseded by classify's pending `gate`. The verdict returns with `pending-ci: gate`; the relay posts it once CI is green at this head.

## Findings

- Residual: a plan-step index shifted by one (`idx = int(max(0.0, since0 / 3600.0 / dt_hours)) + 1` in `_async_drive_pumps`) survives `tests/guard_pins.py`. The `cd1d099e`/`47350804` pins probe 1.25 h and 1.5 h (steps 5 and 6, both inside the heated block 4-7) and 0.1 h (step 0 to 1, both off), so a shift of one step reads identically. The finding's own patches are killed; this is a survivor outside the wave's set, and whether another script kills it was not measured. Control: probing at 1.9 h (step 7 heated, step 8 not) separates the shifted index. Carry: #3755
- Residual: `_act_pin_375376c4`'s docstring says a fresh probe logs no warning, but the check never drives a fresh probe; it asserts only `warned == 1` over four stale cycles. The pin still kills its finding's patch (`run.sh`), so the gap is between the docstring and the assertion, not in the kill. Carry: dismissed: the pinned key is killed at this head; the docstring overstates what is checked and changes no later stage's work

## Notes

- Note: figure: the body's merge-base figures (387 guard pins at `5b5d86ff38`, the 98-run per-script matrix, the features.py `PIN NOT REPRODUCED` runs) were not re-taken here. CI's heavy runs are cited, not re-run (fix-review.md step 11). Carry: dismissed: evidence the body records; the head's own figures were re-derived above
