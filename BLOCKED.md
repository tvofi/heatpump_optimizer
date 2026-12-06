# BLOCKED: body_push.sh exit 4 (REFUSED CARRY-LANDED)

Code head 84837b5bff9042789ca47fa4843d707f3c92cdf7 is on handoff/r11-mutation-survivor-routing-4130-conflict (merge of origin/main; conflict: tests/mutation_survivors.json, resolved to main's deletion of the frontend.py:_www_dir row). Scoped prepr rc=0. The refused body is kept at handoff-wip/r11-mutation-survivor-routing-4130-conflict-body 9b5b9071. The relay folds the carries and re-runs body_push.sh.

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 84837b5bff90, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 7626d9db: not in its brief or carries: '- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R1'
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 46e19620: not in its brief or carries: '- gate-scoping.md: cost: the first `--single` derivation after the `INERT_EXCEPT` edit recorded `tes'
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 3d9aa07b: not in its brief or carries: '- fixer.md: cost: the register at the authored head d2a996e7 already held 132 rows, 24 of them with '
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-mutation-survivor-routing-4130-conflict-body 9b5b9071ae44a76fbc597380e3d2050368226e47
```
