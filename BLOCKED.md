Stop: body_push.sh exited 4 (REFUSED CARRY-LANDED). The code head is pushed to refs/heads/handoff/r11-outside-hybrid-source-p3b at 1cb0f971b0476b0d9c70bcce5105cead71447c38; the body is kept at handoff-wip/r11-outside-hybrid-source-p3b-body 337b1789add. The three carries below land on the round's roster, which this seat may not write; the relay folds them and re-runs body_push.sh with that body (source: the -body ref).

Refusing command: bash tools/audit/seat/body_push.sh r11-outside-hybrid-source-p3b <BODY.md>

```
fill-red: `## Red checks` already names tests / mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-OUTSIDE-HYBRID-SOURCE-P3B at 1cb0f971b047, 7 live, 6 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P3C body item e0286625: not in its brief or carries: '- A stored mode that a later change refuses is inert here (no source); D7\'s "reason published" is a '
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P3C body item 528634e4: not in its brief or carries: '- The what-if solve (`coordinator._whatif_solve`, `horizon.series(...)` with the wood forecast only)'
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE-P3C body item 7d496432: not in its brief or carries: "- The hybrid freeze rows now raise on a delivering interval; design 558aa60aa6's dr3-loop (the outle"
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-hybrid-source-p3b-body 337b1789addddbbb4481d4533db834a036d56709
EXIT 4
```

Seat fixer-r11-outside-hybrid-source-p3b. prepr.sh (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) at this head: PRE-PR rc=0.
