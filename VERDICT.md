Fix review: blocked f446f34269da02ce487dd7f3a4bf68b77e5f7ac3 metric-gamed: class_ratchet P11 23->2: 19 of the 21 lost seams left because the new resolver cannot see lambda, callback and held-object writes, not because they are guarded

bus-nonce: 5d316371740ceda4d3abca39a979b8fa

First verdict on this pull request that the seat could find, so a full review. `metric-gamed` is the contract's class name; it says the movement is not earned, not that it was intended.

## Block

1. **The P11 barrier detects less at this head than at the base.** One write is appended to `freq_control.py`, then `tests/class_ratchet.py P11` runs (`ev/p11-plants.txt`):

   | planted unguarded write that records after sending | base | head |
   |---|---|---|
   | through a lambda handed to a held object's `command()`, the shape of `_command_frequency` | 24 > 23, refused | 2, passes |
   | through a method on a held object, the shape of `LegionellaGuard._drive_switch` | 24 > 23, refused | 2, passes |
   | control: direct `services.async_call` | 24 > 23, refused | 3 > 2, refused |

   - Cause: `own()` skips lambda bodies, and `resolve_call` answers `None` for a callback parameter and for `self.<obj>.<method>`. The base matched bare names and so reached these.
   - `ev/p11-dispositions.txt`: of 23 flagged, 2 became guarded (`circulation.command`, `pump_arbiter._write`), 2 stay flagged, 19 are no longer seams at all.
   - Reading those 19: 9 write no device (weather, ai_task, learners, stores, flows) and were rightly dropped. 10 do: `_command_frequency`, `FrequencyWatchdog.command`, `ValveTarget.command`, `DisinfectionSwitch.turn_on`, `.release` and `.release_blind`, `LegionellaGuard._drive_switch` and `.async_track_cycle`, `off_restore.async_restore`, `early_cutoff.on_room_event`. Several are guarded here or in a caller; the enumerator does not establish that, it does not list them.
   - Removing `not delivers_to(...)` from `_command_frequency` leaves the head at 2 (`ev/p11-mutants.txt`). The base would not have moved either, since it already flagged that function; the lost power is on new sites.
   - The finder's own harness reads 20 once `delivers_to` is recognised (`p11_write_record_audit.py --perturb` at the base). The body gives 23 -> 2 and does not list what left.
   - Repair: resolve lambda arguments, callback parameters and held-object methods, or keep an unresolved write listed; add the two plants above as controls; record the count that results.

2. **Two defects stated in the cited findings are still present, and the body does not say so** (`ev/finder-harnesses.txt`, the finder's harnesses at both ends).
   - `D14-s2-03`: `post_write_log_escape=1` at base and head. `AVAIL.search(seg)` still reads the whole body, so a log string after the write counts as a guard. An unguarded write followed by a log line containing "unavailable" passes at the head (`ev/mutants-2.txt`).
   - `D14-s2-02`: `dup_method_dropped=1` at base and head. `n_step_grid.write_seams` still drops same-named methods in one file.

3. **The fail-closed behaviour has no committed control, which ADR-R12-039 asks for ("fail closed with a known-bad control").** Each revert below leaves the committed check at rc 0 (`ev/mutants.txt`, `ev/mutants-2.txt`):
   - `ratchet.count`'s `rc != 0` guard and `ratchet.self_test`'s null `rc != 0` guard. Both were run over `N-order-coupling P11 N-restore-race`; the all-class run exceeded my 150 s limit and gave no result. The body's KILLED line for the first rests on an `$EXPORT` probe that is not in the tree.
   - `n_step_grid`'s return-code guard, and `n_leaf_imports_solver`'s `import_errors` exit.
   - Six shapes of the new enumerators, because each `--perturb` plants one shape only: `n_order_coupling` unload-order, cancel-no-await and eager-task-register; `n_record_before_send` mutate-before-send; `n_restore_race` load-no-release-guard and unlocked-load-assign. With a shape disabled the gate prints "below its recorded: re-record" and passes, so a later re-record would lock the blindness in.
   - Repair: one planted instance per shape, and one enumerator that exits non-zero while printing `seams=0`.

## Notes

Note: figure: the `$EXPORT` harnesses the body cites for all six findings are not on origin, so those figures were not re-derived. The group brief (plan/r12, revision 14) says the text of D17-s1-06, D16-s1-05 and D1-s1-77 is off origin and that an id without readable text is named as unbuilt; the body reports all three as fixed. The body's ids may follow a different numbering from the finder files on origin.
Note: record: the N-staleness `barrier` text drops the existing `tests/features.py` arm, which is still in force; `issue: 0` on the four new classes prints `(#0)` in the refusal line; `bugclasses.json` also re-escapes unrelated characters.

## Evidence

- RESULT head: unchanged on a re-read before this verdict. `git merge-tree` with origin/main 352b31b694 is clean; `tests/closures.json` was resolved by the merge driver.
- RESULT counts: all 11 class counts in the body reproduce at the head, and are the same on the merged tree (`ev/seams-head.txt`, `ev/seams-merged.txt`). Base: `ev/seams-base.txt`.
- RESULT self-tests at the head: enumerate 167 arms, product_reads 87 arms, fold_ledger 0 violations, check-wave-script 310 passed and 0 failed.
- RESULT finder harnesses, base to head: `false_unsnapped_writes` 2 to 0, `perturb_write_assert` and `perturb_freq_assert` 1 to 0, `missing_step_grid_rc` 0 to 1, `phantom_no_clear_seams` 1 to 0, `flagged_with_delivers_to` 3 to 0. These parts are fixed. Null controls read 0 at both ends.
- RESULT mutants killed: step_grid lambda taint, p11 `delivers_to`, one staleness key, uncleared attribute lookup, enumerate sections, product_reads hold module, unbudgeted guard.
- RESULT other mutants at rc 0, not blocked on: p11 `READ_ONLY_DOMAINS` (production's weather call also sets `return_response=True`), stale-step `plan_step_index`, and the `d1solve` refusal (self-test still 167 arms; whether another refusal covers it was not traced).
- RESULT closures: since 992ff1e9 the diff is four lines in `tests/closures.json`. entities.py was not re-recorded. The stand-in's reason for discarding its first recording is consistent with the code: `strace_files` never removes an exited PID, and a synthetic trace yields an inert read with a reused PID and none with a fresh one (`ev/pid-reuse.txt`). That shows the mechanism, not that it caused that recording.
- RESULT CI: `classify --pr 4839` printed `WAIT ... pending: gate red: none`; lanes were queued. No further wait, since the block does not depend on CI. The stand-in ciproxy/4839-f446f342 reports PASS; it was read, not re-run.
- RESULT scope: the plants and mutants are the reviewer's (`ev/mut*.py`); `ev/finder/` holds the finder's harnesses from handoff/audit-r12-find-d14-s2 a6dd5f4c5d. Not run: the full gate, the mutation table, structure.py, the policy lints, agreement.mjs, env_drift. No golden, claim, VERSION or manifest file is in the diff.
