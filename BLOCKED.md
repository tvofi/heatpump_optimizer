Question: body_push.sh exited 4 (REFUSED CARRY-LANDED): the relay folds the four carries below onto the round roster and re-runs body_push.sh. Code head cd13f5d3680bbe985d3e9d016b02aad876534416 is on refs/heads/handoff/r11-d12-clamped-caps; the refused body is kept at refs/heads/handoff-wip/r11-d12-clamped-caps-body fbc9b89eec4b61498ea1eb3f02e4c9c3c2f94097 (prepr scoped rc=0 on it).

```
fill-red: `## Red checks` already names mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-D12-clamped-caps at cd13f5d3680b, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-D12-clamped-caps body item bf7add7b: not in its brief or carries: 'No live roster group owns `_capacity_caps`, the config-flow silent step or `_dhw_build`. `carry_audi'
CARRY-MISSING R11-D12-clamped-caps body item cdd1a448: not in its brief or carries: '- `coordinator._capacity_caps` floors the envelope at `CAPACITY_FLOOR_FRACTION × p_max`, which can s'
CARRY-MISSING R11-D12-clamped-caps body item cf3de0a9: not in its brief or carries: "- config_flow.py's silent-mode step accepts a fraction whose ceiling is under p_min on an on/off com"
CARRY-MISSING R11-D12-clamped-caps body item eadb0f39: not in its brief or carries: "- `_dhw_build`'s scalar `p_run_cap = min(caps)`: one step capped at 0.0 moves the clamped DHW plan f"
CARRY-LANDED: 4 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-clamped-caps-body fbc9b89eec4b61498ea1eb3f02e4c9c3c2f94097
```
