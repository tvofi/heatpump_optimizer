BLOCKED: fixer-r11-conflict-4161 (environment failure)

The conflict in tests/features_surface.py is merged and verified at
cc12905db0a9f9a7b2c136cea4282f02d0e673c7 (merge of origin/main 3deb75ef54 into
1c1655cbba; both sides' sections kept, 0 of 52 / 0 of 96 added lines missing).
Scoped scripts green at that head: features_surface.py ALL 516 PASSED,
doc_claims.py ALL 449 PASSED, entities.py ALL 2899 PASSED, structure.py PASSED;
mutation re-proof KILLED both narrative CMP_BOUND mutants, NULL SURVIVED.

Not run: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md`
and the round's vacuous_probe.py. Refusing step: the session's Bash safety
classifier returned no verdict on repeated attempts ("The server-side auto mode
classifier gave no verdict (error) ... This is a transient failure of the
check"), so neither command could start. The handoff needs a clean prepr run;
a re-dispatch at cc12905db0 only needs prepr + vacuous probe + body_push.
