3e6bf8bd32448f9fac8da883d89993e0f6390f67

r13-derived-done-4. Pushed to refs/heads/handoff-wip/r13-derived-done-4, two commits on 7bd0663738878fcb7050eecd8ee77c709d2cd305. No pull request.

| item | commit | test | red without it |
|---|---|---|---|
| 1. C2: the review's `reduced_roster` and its fixture | 2e2953dd1c | `plan_audit.py --self-test`: "drops a merged group's moved carry the whole roster holds" | yes: with the condition gone (every moved carry dropped) 4 FAIL lines: this fixture and rows 1, 3, 4 |
| 1. The five rows: reduced answers as the whole | 2e2953dd1c | five "the reduced roster answers as the whole one: ..." checks over a throwaway repo, `derive_done` and `replan.dependency_graph` | yes: with the 7bd0663738 function, rows 3, 4, 5 and the fixture FAIL; rows 1 and 2 were already right there; row 1 goes red with the condition gone |
| 2. 3000 random rosters, seeds 0 to 2999 (`random.Random(seed)`), the review's harness | 3e6bf8bd32 | open-in-whole/done-in-reduced 0, done-in-whole/open-in-reduced 0; rule against its own walk 0 | null control at 7bd0663738, same seeds: 416 and 124 |
| 3. `roster_edit.py.md` names both cases for `mark-carry` | 3e6bf8bd32 | text only | n/a |
| 4. Self-tests, structure, lint | 3e6bf8bd32 | rc 0: roster_lib, plan_audit (121 checks, 0 failed), prune_refs, roster_edit, postmerge, beat_jobs, closeout, loop_ledger, orchestrator_tick, round_metrics, sweep_gantt, replan, group_costs, `tests/structure.py`, `policy_lint.mjs --budgets`. `r10_roster_ops_mutants.py`: 113 plants, without a FAIL line only T5 and W11, rc 1 as the review describes | see below |

Row 2 of the review's table (carries-open, OUT holds the text) is green at 7bd0663738 and with the condition gone; it pins the answer, not the new condition.

## One thing not at rc 0, not of this job

`dev/audit/harnesses/r10_outside_intake_p2_mutants.py` ends rc 2: "abort: mark-close-no-hold: ... occurs 0 times in tools/audit/seat/roster_edit.py". Its anchor no longer matches the line after `closed = ... close_discharged(...)` in `roster_edit.py`, so the plants from that one on do not run. The same run at 7bd0663738 gives the same FAIL, RESULT and abort lines (21 killed in each). The harness is in this branch's diff; neither it nor `roster_edit.py` was changed here ("Nothing else changes"). Whether main passes it was not run.
Carry: r13-derived-done

Not run: the gate, prepr.sh, the lint with --pr-body (red history not read here). The branch was not joined with a newer main.
