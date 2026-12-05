# BLOCKED: body_push.sh REFUSED CARRY-LANDED (R11-MUTPIN-pump-arbiter)

Code head 95ab2fe801963b621b7377c91f3a1b85b85a9cc7 is on refs/heads/handoff/r11-mutpin-pump-arbiter.
prepr.sh (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) rc=0 at that head. The body is kept
at refs/heads/handoff-wip/r11-mutpin-pump-arbiter-body 3723a3b723e9d4f650c5993845eb1518d409be77.

Refusing command: `bash tools/audit/seat/body_push.sh r11-mutpin-pump-arbiter <BODY.md>` (exit 4). Last lines:

```
review-packet handoff: R11-MUTPIN-pump-arbiter at 95ab2fe80196, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 6038aa34: not in its brief or carries: '- features-freeze: unclear: the mutpin brief says to pin "in the driver script that owns that behavi'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-mutpin-pump-arbiter-body 3723a3b723e9d4f650c5993845eb1518d409be77
```

The carry to fold (the body's `## Friction` line, for R11-MUTATION-SURVIVOR-ROUTING): a mutpin seat
pins new checks in the `tests/features_<seam>.py` script its span homes to, never in the frozen
`tests/features.py` (`dev/audit/harnesses/features_freeze.py`), even where the drain's driver list and
the existing killed_by rows name tests/features.py; prepr's ci-predict does not predict that red,
and only tests/entities.py's freeze check (about 15 minutes in) refuses it.
