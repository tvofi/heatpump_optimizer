Fix review: blocked 2b14a32de4accfe296e647f0700cbe9eb01a9ab7 architecture-unsound: the tick's wc -l is 6204 at part (c)'s head against 6140 at its base, departing from design 780a64c4a8 sections 0 and 6 (carry 12)

bus-nonce: ceb5298bdc8ff8ffafcecd4ddf932c8d

## Block

- The approved design (design.md at 780a64c4a8, section 0, the L5 decision, and the "size" row of section 6) requires `wc -l tools/audit/seat/orchestrator_tick.py` at part (c)'s head to be below part (c)'s base, 6140 at 5b5d86ff38. Section 3 restates it as an invariant: "the tick's `wc -l` falls". Carries 5 and 7 complete part (c) in this PR. At head 2b14a32de4 the file is 6204 lines: +64 against part (c)'s base, and +37 against this PR's merge base a5ce51741d (6167). Production lines (above `def self_test`) fell from 3037 to 3013. All of the growth is in the tick's self-test: the carry 5 arm (about 25 lines), the carry 7 arm (about 16) and the carry 8 stub and arms (about 12). The design gives carry 5's arm to `owed_watch.py` and carry 7's to `ledger.py`/`cloud_relay.sh`, and both of those already hold arms. Carry 12 explicitly owed this decrease to this part. The body's "the producing group keeps that measurement" names this group itself, so it is not a deferral. Repair: bring the tick below 6140, for example by moving the tick-side integration arms into the owning modules' self-tests or by extracting further. Alternatively, the design's measure must be changed by its design review before the merge (fix-review.md step 15).

## Findings

- Carry 10 (one fire-stamp grammar) is unbuilt at this head: `sweep_gantt.recent_fired` (sweep_gantt.py:78) and `verdict_audit.recent_lines` (verdict_audit.py:26 `STAMP`, :34) still parse the stamp with their own regex, and neither reads `owed_watch.fired`. The design names this as split part (b), and the body does not mention it. Carry: R11-CARRY-TICK-OWED
- Carry 11 (ROSTER-MODEL-ONE-READER): the body neither builds nor dismisses it. At the head, a roster group's `model` is read at cloud_dispatch.py:184, cloud_dispatch.py:204 and review_strength.py:312: three readers. It came after the design and is still in the group's brief. Carry: R11-CARRY-TICK-OWED

## Evidence

- RESULT: self-tests at the head, all rc 0: ledger 131/0 failed, orchestrator_tick 421/0, owed_unactioned 61/0, open_driver 114/0, owed_watch 80/0, roster_lib 132/0, plan_page 154/0, replan 0 failed, gate_priority 22/0.
- RESULT: hand mutants on the carries this PR adds (ev/mutants.txt), each one restored afterwards. Killed: M5 UNBLOCKED seat suppression, M5 UNDISPATCHED suppression, M5 seat-listing memo, M7 tick order (`for row in level`), M7 ledger rank, M7 ledger class, M7 cloud_relay class word, M8 `type:comment` restored, M9 kind-bug clause restored (killed by roster_lib, open_driver and plan_page; the gate_priority and replan self-tests stay green under it). owed_watch's `mut:udseat` and `mut:afteropens`, and an unreadable-after-merge mutant, were killed by the owed_watch self-test (ev/size.txt).
- RESULT: figure `13 9 11 True` re-derived at the head. The figures, self-test counts and the mutation proof in the body were measured at c733eabefd, for carries 0-4. Those carries are already on main via #4023, and the body does not cover this PR's own diff, carries 5, 7, 8 and 9 (see Notes).
- RESULT: `git merge-tree --write-tree origin/main 2b14a32de4` exits 0, so the PR merges cleanly. VERSION, the manifest version, RELEASE_NOTES, golden fixtures and claim files are untouched. The role-contract diff against main is empty.
- CI: the last classify line was `WAIT 2b14a32de4accfe296e647f0700cbe9eb01a9ab7 pending: gate red: none` (ev/classify.txt). The `gate` and `tests / nightly-status` runs read failure while instrument-self-tests and closures were still running. The block above does not depend on CI.

## Notes

- Note: stale-body: the body describes "part 1 of 2: carries 0-4", which merged as #4023. Its figures and mutation proof are at c733eabefd, it says nothing about carries 10, 11 and 13, and its Forward-carry is `none`.
- Note: carry-13: settled in code. `relay_owed`'s `rank` and `group_of` share the single `roster()` read.
