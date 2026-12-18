Question: may the stack's module_excess_loc raise stand on #4333 under mandate 7761231887 (scope all)? At 64588a885df749f4078825fcf370ff1ce49e6b5d it is 21589 -> 21603 (+14) over main 3f85f410, and `score.py --diff origin/main` prints `dS +0.8867 WORSENS (inadmissible: coord_footprint 2492->2523; params_over_10 6->8)`. Or must #4301 merge first, so that the score reads this PR's own delta?

Seat fixer-r11-owner-two-tank-coupling-cop-4333-mm-1218. The brief's step 4 says to stop with a Question when no sound payment exists and the dS is worse. The refusing command and its last line:

    $ python3 tools/audit/archscore/score.py --diff origin/main
    Architecture score: dS +0.8867 WORSENS (inadmissible: coord_footprint 2492->2523; params_over_10 6->8)

Measured, with controls:
- #4301's e0c1f89a merged with origin/main 3f85f410 (local) reads `dS +0.8884 WORSENS (inadmissible: coord_footprint 2492->2520; params_over_10 6->8)`. Both inadmissible rises are #4301's; this PR's own lines move coord_footprint 2520 -> 2523 and dS by -0.0017.
- module_excess_loc: head 21603; #4301+main 21508; main's cap 21589. The stack adds +95 module lines over #4301. class_excess_loc (16446) and max_class_loc (7449) are now below main's caps.
- The P1 and P2 payments are recorded in the body's `## Raise justification`. This seat tried none further: its brief limits it to conflict resolution and the named repairs.

Done at 64588a885df749f4078825fcf370ff1ce49e6b5d (pushed to handoff/ with the body): #4301's e0c1f89a merged (three conflicts resolved, see the body's `## Head`) and origin/main 3f85f410 merged. golden drift is clean; entities reads ALL 3222 PASSED after a tests-only repair; doc_claims passes; the stress call growth is measured and attributed under `## Red checks`.

Not done, and owed before a clean handoff if the raise stands:
- `mutation_table.py --pin-killed --base origin/main` had not finished after 75 min (143 new sites to drive); nothing is pinned.
- vacuous_probe.py (round note) prints 42 rule-C LINE-REVERT UNMEASURED lines at fe07bec5 that the body does not answer.
- scoped prepr.sh has not run.

## body_push: REFUSED CARRY-LANDED (relay folds the carry and re-runs body_push.sh)

    $ bash tools/audit/seat/body_push.sh r11-owner-two-tank-coupling-cop-4333-mm-1218 BODY.md
    review-packet handoff: no group at 64588a885df7, 0 live, 0 dispatched carries, 0 refused
    CARRY-MISSING R11-OWNER-TWO-TANK-COUPLING-COP body item 6d0132a6: not in its brief or carries: '- P3 (setup-tab editor, test (e), roster carry 3) after P2, stacked on this head; its fixer is dispa'
    CARRY-LANDED: 1 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED
    body_push: refused body kept at handoff-wip/r11-owner-two-tank-coupling-cop-4333-mm-1218-body 1c5701b3058de675146a18c5ac88bbfc3b94fd91

The code is at handoff/r11-owner-two-tank-coupling-cop-4333-mm-1218 = 64588a885d. The body is the refused one kept above, and it lints with 0 errors (`policy_lint.mjs --pr-body`).
