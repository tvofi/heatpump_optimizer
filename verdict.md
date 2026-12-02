Design review: approve 63adc2d1940ad49c74767912b8cafe15ef0857f9

Reviewed design.md at 63adc2d194 from a detached worktree, against base 5b5d86ff38 (origin/main). Round 2, answering design-verdict/R11-INSTR-head-readiness 0b1f3fe894. No revise point, one routed decision, five carries.

## Round 1's points

1. Closed. F5's enumerator (`git grep -n 'classify_at(' -- tools/audit/seat`) prints the five non-self-test sites design.md:15 lists; part E (design.md:72-75) and section 4 (:93, :96, :108-109) give orchestrator_tick.py:1282, :791, :933, :1375 and proof_watch.py:250 each a conversion or a kept-with-reason line. The cited tick lines read true at base: `_approval_owed` :1246-1263, `_classify_red` :1265, `_classify_reading` :1271-1284, the three `one_pr` lines :1331, :1335, :1340, the red-unowned bucket :1095, the level :791-802; proof_watch.py `required_state` :247-251 and `wait_green` :370-375. The invariant at design.md:77 is restated to what the tree can hold.
2. Closed. Every non-test site the note's two commands print at base (`check-runs` over tools/audit/seat, `mergeStateStatus|"mergeable"` over tools/audit/seat and tools/pr) has its line at design.md:95-112; none is left to the fixer.
3. Closed. design.md:32 cites the real runners: tools/pr/prepr.sh :4873-4887 through `copies_line` :1152-1156, and .github/workflows/tests.yml:2393; train.sh:28 and :512 are comments; the three merge instruments print no `no-copies` hit. Evidence row D (design.md:127) states the measurement, the reproducing result and the result that dismisses.

## Routed decision

- decision: owner. .claude/workflows/web-fragments.md:97-104 (`mergePrompt`, generated into web-fix-wave.js, web-decomp-stage.js, web-stamp.js and web-triage.js at :96-101) decides the merge stage in prose for a seat with no `gh`: `mergeable_state clean` and every check success or skipped. After part D, merge_pr.sh admits UNSTABLE when every red is non-required (design.md:52, :70) and that text still refuses it, so the two merge paths answer one head differently. The file is policy and no instrument call reaches a seat that has no `gh`; whether its sentence follows the table's merge column is the owner's. No revise point: section 4's enumerators are scoped to tools/audit/seat and tools/pr, where the note is complete.

## Checked and holding

- Seam: one pure module owns the decision, merge_train.py keeps the reads and one gathering method; part E adds no second gatherer and no tick arm.
- Shape: every changed cell traces to a carry in section 1 or to round 1's point 1; row R stays at today's cells pending the ruling (F3 prints 0 at base); `classify` without the stage option stays byte-identical.
- Sibling designs: design/R11-CARRY-MERGE-TRAIN f94315c18c part B edits only `one_pr`'s `RED:` label and part A only `land`'s attempt accounting on `policy_refusal`'s `wait`; design/R11-CARRY-TICK-OWED 780a64c4a8 moves the level decision (its design.md:15, :26) into one pure ledger.py function and its section 0 bounds the tick by `wc -l`, which part E's size row adopts; design/R11-INSTR-roster-queue 3cb893c130 edits cloud_dispatch.py `dispatch_group` and removes orchestrator_tick.py from its files; design/R11-INSTR-prepr-once 69ca0a1ed4 names bus.sh and merge_train.py only as callers or fixtures. None claims the classification.
- Evidence: each part E failing test fails on base code (:793 prints MERGE-READY at UNSTABLE whatever the required contexts read; `one_pr` prints NOT REVIEWABLE with no main read), and each null control moves under its row's perturbation.
- Cost: XL as stated, five pull requests over nine instruments; part E is gated behind two merged predecessors and section 6 says so.

## Notes for the fixer

- proof_watch.py `wait_green` (:370-375) today aborts `REQUIRED RED` on a gate that is red only for an owed budget-raise approval; under the merge column (design.md:51) that head reads pending: approval, so the watch would poll to its budget. State which it does and pin it in part E's self-test. Carry: R11-INSTR-head-readiness (item v1)
- Check-run readers outside tools/audit/seat, none deciding a review, verdict, train or merge stage: tools/pr/prepr.sh:1466 (ancestry reds for the body), .github/workflows/pr-contract.yml:324 and tools/policy/policy_lint.mjs:7105 (the red listing the body answers), tools/ci/ruleset_cutover.py:337 and :361 (the cutover's preconditions), tools/plan/replan.py:3433 (durations). Name them as listers in part A's body so the invariant's scope is read from the body. Carry: R11-INSTR-head-readiness (item v2)
- design.md:5 reads handoff-wip/r11-carry-machinery-check at 26dc8bf513; the ref is at a7c0c4f880. Section 6's re-validation already owes the re-read; the unread helper's name comes from the merged diff. Carry: R11-INSTR-head-readiness (item v3)
- design/R11-CARRY-TICK-OWED cites the level decision as :788-808 and this note as :791-802; part E takes the range from that group's merged head, not from either note. Carry: R11-INSTR-head-readiness (item v4)
- `_approval_owed` fetches the head (:1252) and returns None on a failed fetch, which `one_pr` reads as not reviewable; the gathering method keeps that fail-closed reading as cause unread, not as ready. Carry: R11-INSTR-head-readiness (item v5)

Seat tokens: subagents 85237 (one read of four sibling notes); the main loop's count is not reported by the harness.
