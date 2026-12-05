# BLOCKED: R11-D12-card-buffer-label, body_push CARRY-LANDED (exit 4)

Code head 98ef429797efe8d15acd5836c288e05148baee7f is on refs/heads/handoff/r11-d12-card-buffer-label
(prepr.sh rc=0 at that head, PREPR_SKIP_CLOSURES=1). The refused body is kept at
handoff-wip/r11-d12-card-buffer-label-body 547b4441d3. For the relay: fold the two carries
below onto the roster, then re-run body_push.sh with that body.

Refusing command: `bash tools/audit/seat/body_push.sh r11-d12-card-buffer-label <BODY.md>`

Last lines:

```
review-packet handoff: R11-D12-card-buffer-label at 98ef429797ef, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-OWNER-LANGUAGES body item 7c19f793: not in its brief or carries: '- The new en/sv/de key `setup.box_system_water` needs a row in every language R11-OWNER-LANGUAGES ad'
CARRY-MISSING R11-SEAM-product-text body item 0240ce36: not in its brief or carries: "- The buffer node is still named as a tank where `is_store` is false in `render_text_summary`'s tank"
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-d12-card-buffer-label-body 547b4441d3ae103288ea6598bdbd511337a9cced
```
