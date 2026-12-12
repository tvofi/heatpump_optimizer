# BLOCKED: body_push.sh REFUSED CARRY-LANDED (exit 4)

Seat fixer-r11-outside-settings-find-4256-redact. Code is handed off: refs/heads/handoff/r11-outside-settings-find-4256-redact = 67627f39e28f63a9a48129b33833ea90f2b48c8f (scoped prepr rc 0 at that head).
The refused body is kept at refs/heads/handoff-wip/r11-outside-settings-find-4256-redact-body cb15f90c29b1eb25857c800b7459354884623e18. The relay folds the carry onto the roster and re-runs body_push.sh with that body.

Refusing command: bash tools/audit/seat/body_push.sh r11-outside-settings-find-4256-redact <BODY.md>

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 67627f39e28f, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OUTSIDE-SETTINGS-FIND body item 7a9e086f: not in its brief or carries: "- Not measured from this seat (no device): on a phone, in the companion app, whether the text page's"
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-settings-find-4256-redact-body cb15f90c29b1eb25857c800b7459354884623e18
```

The missing carry is a body item that predates this seat (the phone/companion-app check, Carry: R11-OUTSIDE-SETTINGS-FIND), not added by this repair.
