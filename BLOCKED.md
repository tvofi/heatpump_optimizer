body_push: REFUSED CARRY-LANDED (exit 4) -- the carries land on the roster this seat may not write; the relay folds them and re-runs body_push.sh.

Code tip: 89dcd8e8b9d0104677ee035832d54e5cff478f46, pushed to refs/heads/handoff/r11-mutation-survivor-routing-4130-repair2. prepr.sh (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) rc=0 at that tip.
Refused body kept at handoff-wip/r11-mutation-survivor-routing-4130-repair2-body 79e22c9f3a35ba35420257598a44d150b615d3b0.

Refusing command:
    bash tools/audit/seat/body_push.sh r11-mutation-survivor-routing-4130-repair2 <BODY.md>
Last lines:
    CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 7626d9db: not in its brief or carries: '- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R1'
    CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 52d2ad7f: not in its brief or carries: '- fixer.md: cost: this repair was done twice. The PR branch received the same INERT_EXCEPT repair (2'
    CARRY-LANDED: 2 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED

Delta for the reviewer (from 30b672d1, the PR head that already carries the INERT_EXCEPT repair 252865378b/d2a996e720): origin/main only (0718b3c6, #4099); tests/closure.py and tests/closures.json byte-identical to 30b672d1. This seat's independent re-derivation of tests/entities.py at a main-merged tree reproduced d2a996e720's closure list exactly.
