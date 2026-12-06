Question: body_push.sh exited 4 (REFUSED CARRY-LANDED); the relay must fold these carries onto the roster and re-run body_push.sh r11-mutation-survivor-routing-4130-merge with the body kept at handoff-wip/r11-mutation-survivor-routing-4130-merge-body 58ecb923f7c7.

Code head: handoff/r11-mutation-survivor-routing-4130-merge d6c041693ae9ff5206b8fdf064929bb1aa7c96b2

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at d6c041693ae9, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 7626d9db: not in its brief or carries: '- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R1'
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 46e19620: not in its brief or carries: '- gate-scoping.md: cost: the first `--single` derivation after the `INERT_EXCEPT` edit recorded `tes'
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-mutation-survivor-routing-4130-merge-body 58ecb923f7c770882abc3375ef7148cf869b483b
```
