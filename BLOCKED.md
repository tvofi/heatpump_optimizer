Seat fixer-r11-owner-two-tank-coupling-cop-r4-1217 stopped at body_push.sh exit 4 (CARRY-LANDED), as the brief orders: the carry lands on the roster this seat may not write.

Code tip: 9a5286a91c4d17bba3f1e859c22b7f5828edb12c, pushed to refs/heads/handoff/r11-owner-two-tank-coupling-cop-r4-1217 (merges #4301 f9d80df3c7 as c1bf18dbcb, then origin/main d42a3b3010 as 9a5286a91c). prepr.sh (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) clean at it: PRE-PR: 9a5286a91c4d 00000000000000000 rc=0. The body is kept at refs/heads/handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217-body (BODY.md); it is the finished body for this tip.

The two carries to fold onto R11-OWNER-TWO-TANK-COUPLING-COP (the design's named split parts P2 and P3, from the body's ## Forward-carry), then re-run body_push.sh r11-owner-two-tank-coupling-cop-r4-1217 with that BODY.md.

Refusing command: bash tools/audit/seat/body_push.sh r11-owner-two-tank-coupling-cop-r4-1217 BODY.md

fill-red: `## Red checks` already names tests / mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 9a5286a91c4d, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OWNER-TWO-TANK-COUPLING-COP body item c43bbab5: not in its brief or carries: "- P2 (coupling keys, provenance; the group's brief in `dev/programme/rosters/wave-r11-groups.json` o"
CARRY-MISSING R11-OWNER-TWO-TANK-COUPLING-COP body item 7667dca2: not in its brief or carries: '- P3 (setup-tab editor) after P2. Carry: R11-OWNER-TWO-TANK-COUPLING-COP'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217-body 5f82bb911b0eaf284662980b32ca67155cc6ca0d
exit=4
