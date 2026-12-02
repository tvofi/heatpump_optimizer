Design review: revise 66f82b3b89210f014bb647a3a5e783e81443dfd2 class-open

Reviewed design.md at 66f82b3b89 from a detached worktree, against base 95e30c6d40 (an ancestor of origin/main 5b5d86ff38, 8 commits behind). Round 1. Three revise points, two routed decisions, six carries.

## Revise

1. class-open: design.md:9 (F1) and :83 count only command-line callers; tools/audit/seat/orchestrator_tick.py:1272-1282 (`one_pr`'s red/green label through in-process `Train.classify_at` over its own `check_runs`, :405) with its own merge-state readings at :791 (CLEAN or UNSTABLE passes a merge verdict), :933 and :1375, and tools/audit/seat/proof_watch.py:250 (`classify_at` over its own `check_runs`, :219) decide red and pending their own way and are in no part. Fix wanted: name each in section 4 with a disposition (a part that calls the module at a stage, or kept with the reason it is no readiness decision), and widen F1's enumerator to in-process callers (`git grep -n 'classify_at' -- tools/audit/seat`); design.md:68's invariant "No caller re-derives red or pending" does not hold while they stand.
2. class-open: design.md:83 ends "any other is named in the body or converted", which hands the enumeration to the fixer; its own command at base also prints tools/audit/seat/body_patch.sh:136, failure_logs.sh:125, codeql-triage-poll.sh:20, ci_predict_replay.sh:35, record_row.py:856, corpus_mirror.py:653, and `mergeStateStatus` prints update_pr.sh:86. Fix wanted: one line each, listing or converted, in the note (body_patch.sh's red list is the body's `## Red checks` source that row R's "named in the body" reads, so say it stays the lister).
3. evidence plan: design.md:29 (carry 4, no-copies) cites "train.sh:512 does, in its prepr step"; at base tools/audit/seat/train.sh:512 and :28 are comments, train.sh invokes neither prepr nor no-copies, and merge_train.py has no hit. The measure-first disposition has no object. Fix wanted: cite the real runner (tools/pr/prepr.sh) and the tree it grades, and restate what the fixer measures and which result dismisses.

## Routed decisions

- decision: owner. Section 3's row R (design.md:45, :78): F3 holds at base (`grep -c 2026-11-29 dev/programme/RULINGS.md` prints 0; the one 2026-11-29 chat ruling in dev/programme/rosters/wave-r11-groups.json belongs to the group on handoff/r11-selftest-scope-p3 and decides code ownership). The table keeps today's cells until the answer is in the rulings file; no revise point.
- decision: orchestrator. Rostering and order: the group is on no roster copy, so its size is unstated and step 6's fit cannot be read; R11-CARRY-MACHINERY-CHECK has no design ref and both predecessors' work-in-progress refs moved after the note read them (merge-train 71ab1a565d -> b7a0ad712f, machinery-check 831903c6e9 -> 0662960984). Four pull requests over seven instruments reads XL. design/R11-CARRY-MERGE-TRAIN f94315c18c part B edits `one_pr`'s RED label and design/R11-CARRY-TICK-OWED 780a64c4a8 edits orchestrator_tick.py, so point 1's disposition sets an order against both.

## Checked and holding

- Seam: one new pure module owning the decision; merge_train.py keeps the reads. F1 (5 shell sites + review_packet.py:216) and F2 (4 printed + `HPO_PACKET_CLASSIFY`) reproduce at base. No open design ref claims the classify decision: design/R11-CARRY-MERGE-TRAIN part A edits `policy_refusal`'s wait accounting in `land` and part D replays `classify` unchanged; design/R11-CARRY-TICK-OWED, design/R11-INSTR-prepr-once ccaa1ac8f7 and design/R11-INSTR-roster-queue ac0a202f9b touch none of the six call sites' decision lines.
- At-base rows read true: bus.sh:597-603 (rc 0, 3, 4 post; 1 and any other refuse), :805-824 with :206-225, `dispatch_handoff` without `classify`, `confirm_locked` signing and pushing (:1030, `append_commit` :496) before `post_verdict` (:1032); cloud_relay.sh:288-299; merge_pr.sh:520-545; review_packet.py `train_boarded` :879 with `hot_file_refusals` :312; queue_pre_flight.py:147; merge_train.py :11977 and :12079.
- Shape: every changed cell traces to a carry in section 1; `classify` without the stage option stays byte-identical; nothing relies on the changed grader inside its own pull request.
- Evidence: each failing test in section 5 can fail on base code, and each null control moves under its row's perturbation.

## Notes for the fixer

- design.md:64 says `review_carry.resolve_commit` uses `git cat-file -e`; at base it is `git rev-parse --verify --quiet <rev>^{commit}` (review_carry.py:90). Reuse that function, not a second test. Carry: R11-INSTR-head-readiness (item r1)
- Line drift: `Train.admit` is :4223 (the fetch is :4242, return value unchecked), and `Train.required` reaches `gh_read.ruleset_checks` through `_checks_rule` (:4205). Carry: R11-INSTR-head-readiness (item r2)
- `Train.introduced` (:2325) scopes by `git merge-base origin/main <head>` (:2343) while the inherited class reads main's tip: the self-test pins a context red at the merge base and green at main's tip (introduced), and the reverse (inherited). Carry: R11-INSTR-head-readiness (item r3)
- bus.sh `dispatch` at rc 3 dies only when a `CHEAP_CHECKS` name is pending (:808-814) and `HPO_BUS_PENDING` (:222) is a sixth hook of the same kind; it goes with `pending_checks`. Carry: R11-INSTR-head-readiness (item r4)
- The single hook is read inside `classify`, so every caller's self-test now starts a Python process per stubbed call; measure bus.sh's and cloud_relay.sh's self-test wall time before and after. Carry: R11-INSTR-head-readiness (item r5)
- `confirm`'s signed-not-posted line: the other `post_verdict` refusals (:580 already posted, :583 unsigned, :608 replay) leave the same signed tip; the read-back's cause names each. Carry: R11-INSTR-head-readiness (item r6)

Seat tokens: subagents 222044 (three reads); the main loop's count is not reported by the harness.
