# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-outside-cop-source. The code head is pushed to refs/heads/handoff/r11-outside-cop-source at 3dea752d7281defdc9b61d25fac921a3e73ea893 (prepr.sh clean at that head, receipt written). The refused body is kept at refs/heads/handoff-wip/r11-outside-cop-source-body db35bc06da2a7b3fc69b836cf934ed0d676a2bd9. The carries land on the round's roster branch, which this seat may not write; the relay folds them and re-runs body_push.sh.

```
review-packet handoff: R11-OUTSIDE-COP-SOURCE at 3dea752d7281, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-COP-SOURCE body item 322e8486: not in its brief or carries: '- Part 2, the observed-COP sensor (`CONF_COP_ENTITY`, `flow_meter.read_cop`, the span accumulator on'
CARRY-MISSING R11-OUTSIDE-COP-SOURCE body item 4a5fd905: not in its brief or carries: "- The scale anchor's store key and rule now live in `cop_law` (`ANCHOR_KEY`, `law_moved`, `scale_key"
CARRY-MISSING R11-OUTSIDE-HYBRID-SOURCE body item 2ac4c7cc: not in its brief or carries: '- R11-OUTSIDE-HYBRID-SOURCE prices heat-pump heat through `ThermalModel.marginal_cop`, `compute_cop`'
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
```
