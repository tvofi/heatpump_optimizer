# BLOCKED: R11-D12-idle-floor, body_push CARRY-LANDED

Refusing command: `bash tools/audit/seat/body_push.sh r11-d12-idle-floor <seat scratch>/BODY.md`. It exited with `body_push: REFUSED CARRY-LANDED`.

```
review-packet handoff: R11-D12-idle-floor at f225ec452ab8, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-D12-idle-floor body item cef61ff5: not in its brief or carries: "- The compressor-start counter's meter threshold, `thermal_model.on_threshold_kw` = max(0.1, half th"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-idle-floor-body eab9d99d169602ca669a6ca26743a88766411c9d
```

State:
- The code head f225ec452ab882ca741812bc58e18bd430574fd9 is at refs/heads/handoff/r11-d12-idle-floor. `tools/pr/prepr.sh <body>` printed `PRE-PR: f225ec452a... rc=0`.
- The body is kept at handoff-wip/r11-d12-idle-floor-body eab9d99d16.
- The carry names the group itself (`Carry: R11-D12-idle-floor`). It is the start-counter seam (`on_threshold_kw`, which `running_signal.source` reads), and it waits on the orchestrator's ruling: build it in a further part, or cut a group for it.
- The relay folds the carry onto the roster and re-runs body_push.sh.
