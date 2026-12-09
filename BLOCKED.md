BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4) for topic r11-outside-hybrid-source-p2

Seat fixer-r11-outside-hybrid-source-p2. Code is handed off: refs/heads/handoff/r11-outside-hybrid-source-p2 at c1935eec1148f9db3a14dd487437b6549c098a8e (parts 2 and E; part 3 not built, per the split). tools/pr/prepr.sh (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) is clean at that head. The refused body is kept at handoff-wip/r11-outside-hybrid-source-p2-body 3cf04a3322c1bf6a4ee513801db2f8e052f102d0.

The carry that must land on the round's roster before the body can push (this seat may not write the roster): the approved design 558aa60aa6's own carries to R11-OUTSIDE-HYBRID-SOURCE-P4, items p2-w6a (P4's pin of the hybrid D7 refusal with the wood group moves to part 3; P4 cites part 3's test) and p2-card (the card's fuel display lands with P4's saving).

Refusing command: bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p2 <BODY.md>
Last lines:
CARRY-STATUS R11-OUTSIDE-HYBRID-SOURCE-P2 body item cd1dfe98: a status line on its own carry, lands nothing: '- Part 3 (the freeze rows in `learning_freeze._ADDITIVE` and the `hybrid_manual` switch semantics) i'
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P4 body item 2acc8dde: not in its brief or carries: "- The P4 pin of the hybrid D7 refusal with the wood group (item p2-w6a) and the card's fuel display "
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-hybrid-source-p2-body 3cf04a3322c1bf6a4ee513801db2f8e052f102d0
