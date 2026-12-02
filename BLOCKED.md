# BLOCKED: R11-ARBITER-PLANT phase 2, body_push exit 4 (CARRY-LANDED)

Code head: handoff/r11-arbiter-plant at 89f06c576cfb384bf482a24bbb0789ca1f9d221c (merge base 5b5d86ff38).
Body: handoff-wip/r11-arbiter-plant-body at 19cfe15be5a21240c4079219379e8ced5eb4949e.
prepr.sh at 89f06c576c: one refusal, the inherited machinery-ratchet target (nonproduction_merges 453 <= 430 + band 5), which the orchestrator's dispatch note assigns to main until #4012 lands.

body_push.sh output:

    review-packet handoff: R11-ARBITER-PLANT at 89f06c576cfb, 3 live, 3 dispatched carries, 0 refused
    CARRY-MISSING R11-OUTSIDE-START-APPROACH body item 858bea11: not in its brief or carries: "- p2-t2coord: #3907's `_t2_coord` in tests/features_plan.py is an alias copy of tests/plants.py's. W"
    CARRY-LANDED: 1 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED

The carry to land on R11-OUTSIDE-START-APPROACH's brief (design note item p2-t2coord): with the canonical copy guard, #3907's head 7144d7884c is refused on _dhw_ctx, _hsr_opt and _t2_coord in tests/features_plan.py, which are alias copies of tests/plants.py's bindings. The repair is to import all three from tests/plants.py; this PR moves _dhw_ctx and _hsr_opt there. Control: `python3 dev/audit/harnesses/r11_arbiter_plant_alias.py --at 7144d7884c --guard <this head>` prints copies=3; with `--guard 5b5d86ff38` it prints copies=0.
