Fix review: merge 3d2d5791e291da871b646329a1db16d82318166f

bus-nonce: e83a202d7592de27480393ee8c0fe440
pending-ci: gate

Round 2 (delta over the reviewed head 2b14a32de4accfe296e647f0700cbe9eb01a9ab7). The delta touches only tools/audit/seat/orchestrator_tick.py and tools/audit/seat/owed_watch.py. Neither is under custom_components/, so the scope does not widen.

## Findings

- Carry 10 (one fire-stamp grammar) is still unbuilt at this head. The body now dismisses it to split part (b) of this same group's approved design (780a64c4a8), which is dispatched at this part's handoff. That settles the previous verdict's finding as a routed deferral. Carry: dismissed: split part (b) of R11-CARRY-TICK-OWED builds it from the approved design; the body records the deferral
- Carry 11 (ROSTER-MODEL-ONE-READER, three readers of a group's `model`) is still unbuilt. The body now dismisses it to part 2 of this same group's roster brief. That settles the previous verdict's finding as a routed deferral. Carry: dismissed: part 2 of R11-CARRY-TICK-OWED builds it from its roster brief; the body records the deferral

## Evidence

- RESULT: the previous block is resolved. `git show <c>:tools/audit/seat/orchestrator_tick.py | wc -l` gives 6140 at part (c)'s base 5b5d86ff38, 6167 at merge base a5ce51741d, 6204 at 2b14a32de4 and 6134 at this head, which is below part (c)'s base as design 780a64c4a8 sections 0 and 6 require. Production lines (above `^def self_test`) are 3037 at 5b5d86ff38 and 3005 at the head. owed_watch.py grows from 759 to 792.
- RESULT: the arms moved; they were not deleted. The tick self-test drops from 421 to 414 checks, and owed_watch's rises from 80 to 83. The tick's removed rows are covered in owed_watch.cases, checked case by case: held group (`H`), old seat ref (`handoff/old`), the carries-open and start-after gates, in-progress owes nothing (`D`), every seat family and the probe/unowned null controls (`seats_of`). The carry 5 tick rows are folded into the UNDISPATCHED arm, which now drives `plan()`.
- RESULT: self-tests at the head (ev/st-*.txt), all rc 0: orchestrator_tick 414/0 failed, owed_watch 83/0, ledger 131/0, owed_unactioned 61/0, roster_lib 132/0, plan_page 154/0.
- RESULT: hand mutants at the head (ev/mutants.txt), each restored afterwards, with the worktree clean. All are killed. M1 drops a family from owed_watch.SEAT_REFS: owed_watch kills it, and the tick alone does not, by design, because the census moved. M2 drops seats_of's fixer- strip: owed_watch and the tick kill it. M3 makes the tick's `_seats` return {}: 5 tick checks fail. M4 makes the seat listing run once per call (memo off): the tick kills it. M5 makes seats_of ignore the group owner: owed_watch kills it. M6 keeps refs/heads/ in seats_of: owed_watch and the tick kill it. M5-seat-suppress and M5-owed-suppress (the body's) are both killed by the tick. M8-query was not re-applied here, because the string occurs three times in the file. Its arm changed only in the test, from a joined-argv substring match to an exact argv-element match, which can only fail, never pass, under the old query. The previous round killed M8.
- RESULT: `git merge-tree --write-tree origin/main 3d2d5791e2` exits 0. The role-contract diff against main is empty. The delta touches no VERSION, manifest, notes heading, golden file or claim file.
- RESULT: the body's head line names 3d2d5791e291da871b646329a1db16d82318166f, which is the PR head from the pulls API (ev/body.txt). It is a merge of 995ffb180f into 2b14a32de4, and 2b14a32de4 is an ancestor of 995ffb180f.
- CI: classify printed WAIT on 21 runs from 23:51:59 to 00:22:42 UTC, the last being `WAIT 3d2d5791e291da871b646329a1db16d82318166f pending: gate red: none` (ev/classify.txt, ev/classify-poll.log). No red is shown, so no `## Red checks` answer is owed. The verdict is returned with `pending-ci: gate` for the relay.

## Notes

- Note: stale-figure: the body's Figures line says `git diff --stat 2b14a32de4 HEAD` gives `orchestrator_tick.py` +37 -144 and a "net -107". At this head the stat is 144 lines changed: +37 -107, net -70 (6204 to 6134; ev/diffstat.txt). The size conclusion (6134 < 6140) stands. Carry: dismissed: paperwork in the body; the conclusion it supports re-derives
