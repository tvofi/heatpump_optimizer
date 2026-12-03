R11-CARRY-TICK-OWED part 1 of 2: carries 5, 7, 8 and 9, each in the module the approved design (design.md at 780a64c4a8, section 1) names as its owner. The tick's `wc -l` now falls below part (c)'s base, as design sections 0 and 6 and carry 12 require. Carries 0-4 merged as #4023 and are not in this diff.

- Carry 5: `owed_watch.undispatched` owns UNDISPATCHED. A not-started group's gate opens at its `after` groups' merge. PLAN's UNBLOCKED line is not printed for a group that UNDISPATCHED names or that has a seat ref, and the seat listing (`ls-remote`) is made once per pass. This round also moves the seat-ref concept out of the tick: `owed_watch.SEAT_REFS` and `owed_watch.seats_of` (the ref-to-group parse) are now the only copy, and `Tick._seats` calls them.
- Carry 6: a design input for the tick-redesign decision that the group's design owns. It is not a build item, and no code in this pull request answers it.
- Carry 7: `cloud_relay.sh` starts a probe refusal's reason with its class word (`ledger.REFUSED_CLASSES`). `ledger.refused_order` orders the rows by class, then by the tick's critical-path rank (`_owed_rank`), read through the pass's single roster read.
- Carry 8: the tick's record search reads `is:issue in:comments`. GitHub refused the old `type:comment` query with a 422, which printed UNREADABLE on every pass.
- Carry 9: `roster_lib.is_hotfix` is true for the flag or a HOTFIX name only, never for kind `bug` alone. The hotfix fixtures in gate_priority, prepr, open_driver, plan_page and replan carry the flag, and kind `bug` alone is their null control.
- Carry 12 (the block at 2b14a32de4, `architecture-unsound`): the tick's self-test arms for the logic that `owed_watch` owns now live in `owed_watch.cases`. The carries-open and `start after #N` gates and the held and in-progress null controls moved there, as did the seat-family census, which now tests `seats_of` over `SEAT_REFS` with an fnmatch listing in place of the tick's `SeatStub`. Carry 5's tick rows were folded into the tick's existing UNDISPATCHED arm, which now drives `plan()` and adds two groups to its roster. Carries 7 and 8 keep one compact tick-side integration arm each, because the wiring each pins (`refused_order` called with `_owed_rank`; the query string) is tick code. Alternatives considered: (a) deleting the integration arms instead of moving them, which was rejected because M5-seat-suppress, M5-owed-suppress, M5-seat-memo, M7-tick-noorder and M8 live in tick code and only a tick arm kills them; (b) changing the design's size measure by design review, which was not needed because the move reaches the target.
- Carry 10 (one fire-stamp grammar: `sweep_gantt.recent_fired` and `verdict_audit.recent_lines` reading `owed_watch.fired`): not built here. It is split part (b) of the approved design, which is dispatched at this part's handoff. Its brief already holds it. Carry: dismissed: split part (b) of this same group (design 780a64c4a8), whose next part builds it; the producing group keeps the fix, so this PR routes nothing
- Carry 11 (ROSTER-MODEL-ONE-READER: a group's `model` is read at `cloud_dispatch.py` 184 and 204 and `review_strength.py` 312): not built here. It is in the group's brief for part 2, which is dispatched at this part's handoff. Carry: dismissed: part 2 of this same group builds it from its roster brief; the producing group keeps the fix, so this PR routes nothing

## Head

`995ffb180fc9fc7485177df303913b3d1c512134`, on merge base a5ce51741d5acbdb578cc77242b1d65a3e17c617 (origin/main at 180261f94a32 when measured, 2026-12-03T21:37Z). `git merge-tree --write-tree origin/main HEAD` exits 0. Every figure, self-test and mutant below was measured at this head.

## Mutation proof

Hand mutants were applied one at a time to the head. Each is a one-site string replacement; the owning self-tests are then run and the file is restored. The reviewer's M5, M7, M8 and M9 are re-run, and the MV mutants cover the moved code. The red checks are pasted:

- M5-seat-suppress, `if gid not in (owed or ()) and gid not in seats:` changed to `if gid not in (owed or ()):` (tick): KILLED. `UNDISPATCHED: a seat ref newer than the gate opening prints neither line for its group`.
- M5-owed-suppress, the same line changed to `if gid not in seats:`: KILLED. `UNDISPATCHED: a not-started group whose after group merged, with no seat, prints UNDISPATCHED and no UNBLOCKED (carry 5)`.
- M5-seat-memo, `if getattr(self, "_seat_ls", None) is None:` changed to `if True:`: KILLED. `UNDISPATCHED: one seat listing for the pass, though PLAN and UNDISPATCHED both ask`.
- M5 `mut:udseat` and `mut:afteropens` (owed_watch): its self-test's mutant table kills both. `mutant undispatched_seat killed by: undispatched: a seat ref since the gate opened is a seat: nothing owed` and `mutant undispatched_after killed by: undispatched: a not-started group whose after group merged and no seat ref is owed, aged from that merge`.
- MV-ow-carriesopen, `opened = commit_at(res.get("commit"))` changed to `opened = None`: KILLED. owed_watch fails `undispatched: a carries-open group opens at its own merge, a `start after #N` carry at #N's; null control: an in-progress or held group owes nothing`, and the tick fails `UNDISPATCHED: a carries-open group whose gate is open ... prints the line with its age`.
- MV-ow-startafter, `opened = merged_at(m.group(1))` changed to `opened = None`: KILLED. The same owed_watch row fails, and the tick fails `UNDISPATCHED: null control: a group off the critical path prints no CP mark; a `start after #N` carry whose #N merged prints`.
- MV-seats-fixer, `.removeprefix("fixer-")` dropped in `seats_of`: KILLED. `seats_of: a ref of every seat family is a seat of its topic's group` (owed_watch), plus the tick's UNDISPATCHED seat row and its census row `UNDISPATCHED:: a dispatch ref after the gate opened removes the line for its group`.
- MV-seatrefs-family, `refs/heads/fix/*` dropped from `SEAT_REFS`: KILLED. `seats_of: a ref of every seat family is a seat of its topic's group`.
- MV-seats-unowned, an unowned topic made its own group: KILLED. `seats_of: null control, a probe ref is no seat ref, and a topic no group owns is no seat`.
- M7-tick-noorder, `for row in lg.refused_order(level, rank):` changed to `for row in level:`: KILLED. `OWED probe-refused order (carry 7): the critical-path PR's refusal prints first within its class, whatever the level's order`.
- M7-ledger-rank, `rank(m.group(1)) if m else (float("inf"),)` changed to `(0,)`: KILLED. ledger's `probe-refused rows: a stale verdict first, then the critical-path PR ahead within its class, ...` and the tick's carry 7 row.
- M7-ledger-class, the class index changed to `0`: KILLED. The same ledger row.
- M7-relay-class, `*) why="retries-spent $why"` changed to `*) why="$why"` (cloud_relay.sh): KILLED. ledger's `every class cloud_relay.sh writes is a REFUSED_CLASSES word, and every word is written`, and cloud_relay's `and prints REFUSED with the ref and its reason` and `the refusal is owed in the level file, once, with its reason`.
- M8-query, `is:issue in:comments` changed back to `type:comment`: KILLED. `STATE stale: record beat owed named`, `unrecorded all-clear: the record search reads (is:issue in:comments): no UNREADABLE record search` and `unrecorded single-parent: ...`.
- M9-isbug, the `kind == "bug"` clause restored in `is_hotfix`: KILLED. roster_lib's `dispatch_rank: ...` and `is_hotfix: the flag or HOTFIX in the name only, never kind bug alone`, open_driver's `run_pass null: the same group of kind bug and no flag waits behind the outside group`, and plan_page's `hotfix mark (null): ...`.

`prepr.sh`'s `MUTANT_CMD` draw does not apply: every changed `.py` line is under `tools/`, which `mutation-autofix` does not mutate. The sites above are this diff's in-tree mutants.

## Null control

- Carry 5: a not-started group with no gate (R10-Q) still prints UNBLOCKED. A seat ref older than the gate opening is no seat (`owed_watch.cases`). An open `after` group, or no gate at all, owes nothing. An unreadable after-group merge opens no gate. An unreadable ref listing prints UNREADABLE and no UNDISPATCHED.
- `seats_of`: a `probe/` ref matches no `SEAT_REFS` pattern, and a topic that no group owns is no seat.
- Carry 7: a single refusal prints as it was and asks for no rank. With every rank equal, a class keeps the level's order.
- Carry 8: the test's gh stub answers the `type:comment` form with GitHub's 422, which the tick prints as UNREADABLE (row `unrecorded all-clear`).
- Carry 9: kind `bug` without the flag ranks with outside or other groups in roster_lib, open_driver and plan_page.

## Figures

- Tick size, `git show <c>:tools/audit/seat/orchestrator_tick.py | wc -l`: 6140 at part (c)'s base 5b5d86ff38, 6167 at merge base a5ce51741d, 6204 at the blocked head 2b14a32de4, and 6134 at this head. That is 6 below part (c)'s base. Production lines (above `^def self_test`, from `grep -n '^def self_test'`) are 3037 at part (c)'s base and 3005 at this head. Null control: the blocked head's 6204 is above its base, and the reviewer measured it the same way.
- `git diff --stat 2b14a32de4 HEAD`: `orchestrator_tick.py` +37 -144 and `owed_watch.py` +33 -0. The tick's net -107 lines is the count the move paid.
- `python3 -I tools/audit/seat/orchestrator_tick.py --self-test`: 414 checks, 0 failed (421 at 2b14a32de4: rows moved to owed_watch or folded).
- `python3 -I tools/audit/seat/owed_watch.py --self-test`: 83 checks, 0 failed (80 at 2b14a32de4).
- `python3 -I tools/audit/seat/ledger.py --self-test`: 131 checks, 0 failed. `owed_unactioned.py`: 61, 0 failed. `open_driver.py`: 114, 0 failed. `roster_lib.py`: 132, 0 failed. `plan_page.py`: 154, 0 failed.
- Gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D` prints `MODE: SCOPED -- 2 script(s) run, 36 scoped out` (`tests/doc_claims.py`, `tests/entities.py`). Run with `PYTHONPATH=tests/hastub`: doc_claims `ALL 449 checks PASSED`; entities `ALL 2856 ENTITY CHECKS PASSED`, rc 0.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tools/audit/seat/merge_train.py owed-reds` does not list `tests / nightly-status`, the one failing check at 2b14a32de4 (`gh api repos/tvofi/heatpump_optimizer/commits/2b14a32de4accfe296e647f0700cbe9eb01a9ab7/check-runs`).

## Red checks

No check has run on this head yet. The scoped `prepr.sh` run that included code (`PREPR_SKIP_CLOSURES=1`, against base a5ce51741d) predicted one red, answered here. The text-only rerun, at HEAD merged with origin/main 180261f94a32, predicts none (`CI PREDICT: no closures, fast, governance or instrument red predicted`).

- `tests / closures` SELF-TEST READS UNDER-SCOPED `tests/entities.py`: it reads `tools/audit/seat/open_driver.py` through the tick's self-test, recorded by `closure._exec_record`. The same red was predicted and named at 2b14a32de4 and is inherited from part 1's tick self-test reading open_driver. It is answered by naming it (fixer.md step 5), and the closures-autofix job owns the repair (ci-autofix.md). Cheaper detector: none beyond `ci_predict.py`, which caught it before the push. `merge_train.py owed-reds` lists `tests / closures`.

## Forward-carry

`none`

## Friction

none
