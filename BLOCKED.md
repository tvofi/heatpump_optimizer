# BLOCKED: R11-CARRY-TICK-OWED part 1 (carries 0-4)

Question: may this head be handed off while `prepr.sh` still refuses `machinery ratchet`? That refusal is inherited from main: `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head origin/main` prints the same `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca)` and exits 1, and this branch adds no merge commit. No seat can clear it, so no head can reach a clean `prepr.sh` until main pays it or the target moves.

Code head: c733eabefd2b8135480239dcbd10bb2b8d69a131 (the parent of this commit), base 5b5d86ff383a44e8cb40b7a95c56aad619d40c66.
Body: committed on this ref as BODY.md beside this file.

prepr.sh (PREPR_SKIP_CLOSURES=1) at that head, rc 1, 2 REFUSE lines:
- machinery ratchet: inherited, as above.
- ci predict: `tests / closures` SELF-TEST READS UNDER-SCOPED tests/entities.py (open_driver.py via the tick self-test). fixer.md step 5 lets a predicted UNDER-SCOPED red be answered by naming it, and BODY.md `## Red checks` names it. The named repair, `tests/derive_closures.sh --single tests/entities.py`, ran here and exited 0 but did not add the read, so the prediction stands.
Everything else is ok or skip: pr-body 0 errors, figures 8 resolved / 0 refused, carry audit 2 routed. The self-tests pass: ledger 127, orchestrator_tick 410, owed_unactioned 61, open_driver 114, all with 0 failed.

On an answer of yes, the remaining steps are: push the code head to handoff/r11-carry-tick-owed, run `body_push.sh r11-carry-tick-owed BODY.md`, then delete this ref.
