BLOCKED: body_push.sh exited 4 (CARRY-LANDED) at code head aef5e4afa6ad19cbe79cf8e9944e320e32a7108f; the carries land on the roster, which this seat may not write. The relay folds them and re-runs body_push.sh.

Command: bash tools/audit/seat/body_push.sh r11-mutation-survivor-routing BODY.md
Code: refs/heads/handoff/r11-mutation-survivor-routing = aef5e4afa6ad19cbe79cf8e9944e320e32a7108f (prepr scoped rc=0)
Body: refs/heads/handoff-wip/r11-mutation-survivor-routing-body = ee71903f07df784e617ceec47adc73565e6fa3b8

```
CARRY-MISSING R11-MUTPIN-binary-sensor body item 7c405ce9: not in its brief or carries: '- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R1'
CARRY-MISSING R11-MUTPIN-pump-arbiter body item 7c405ce9: not in its brief or carries: '- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R1'
CARRY-MISSING R11-MUTPIN-frontend body item 7c405ce9: not in its brief or carries: '- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R1'
CARRY-MISSING R11-MUTPIN-drift body item 7c405ce9: not in its brief or carries: '- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R1'
CARRY-MISSING R11-MUTPIN-name-match body item 7c405ce9: not in its brief or carries: '- To R11-MUTPIN-binary-sensor, R11-MUTPIN-pump-arbiter, R11-MUTPIN-frontend, R11-MUTPIN-drift and R1'
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item 864d574d: not in its brief or carries: '- fixer.md: cost: the brief says `After: R11-CI-MUTATION-BUDGET`, but that predecessor has not merge'
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item d660df31: not in its brief or carries: '- fixer.md: cost: merge order with R11-MUTPIN-pump-arbiter (`handoff/r11-mutpin-pump-arbiter` 95ab2f'
CARRY-MISSING R11-MUTATION-SURVIVOR-ROUTING body item dcf71ffa: not in its brief or carries: '- finding-propagation.md: cost: design §7 adds `tests/entities.py` and `tools/audit/enumerate.py` to'
CARRY-LANDED: 8 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-mutation-survivor-routing-body ee71903f07df784e617ceec47adc73565e6fa3b8
```
