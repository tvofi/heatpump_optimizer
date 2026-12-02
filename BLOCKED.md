# R11-INSTR-mutation-proof: body_push REFUSED CARRY-LANDED

Code is handed off: refs/heads/handoff/r11-instr-mutation-proof = b1ffebeb56494e8ac328be20f6b1e4efa8066e87 (no conflict with origin/main b622014654 by `git merge-tree`). The machinery target red is named in `## Red checks` as inherited from main and cleared by #4012, as answered.

The body (Carry 1 now named; review packet `0 refused`) is kept at handoff-wip/r11-instr-mutation-proof-body 9d304453b0d6e8ecfede9369d8997c5b9bbde9d0. body_push.sh exited 4:

```
review-packet handoff: R11-INSTR-mutation-proof at b1ffebeb5649, 3 live, 3 dispatched carries, 0 refused
CARRY-MISSING R11-CARRY-FIXER-CONTRACT body item 7da00127: not in its brief or carries: '- The `fixer.md` step 2 sentence the new operator and probe need is policy and R11-CARRY-FIXER-CONTR'
CARRY-MISSING R11-CARRY-MACHINERY-CHECK body item 9491f0e4: not in its brief or carries: '- `--pin-only` is built and self-tested, but the review-event gate does not call it yet. Wiring it i'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
```

Question: none. For the relay: fold the two forward-carries above onto the roster, then re-run `body_push.sh r11-instr-mutation-proof` on the kept body.
