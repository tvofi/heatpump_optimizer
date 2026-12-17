# BLOCKED: body_push.sh REFUSED CARRY-LANDED

Code head: handoff/r11-docs-truth-audit at efa4c405924b2b4cfa3ebce81b3a7dae234fca42 (prepr scoped clean, PRE-PR rc=0).
Body: kept at handoff-wip/r11-docs-truth-audit-body; source of truth is BODY.md there.
Refusing command: bash tools/audit/seat/body_push.sh r11-docs-truth-audit <BODY.md>

Its output:
```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-DOCS-TRUTH-AUDIT at efa4c405924b, 1 live, 1 dispatched carries, 0 refused
CARRY-STATUS R11-DOCS-TRUTH-AUDIT body item d4dc0a54: a status line on its own carry, lands nothing: '- Carry 0 (item e428384f, the screenshot refresh carried from r11-options-flow-consolidation): `docs'
CARRY-MISSING R11-AI-SETUP-ASSISTANT-P3 body item a9eca258: not in its brief or carries: '- The setup-flow mermaid figure (`README.md` image alt text and node `M`) shows a three-entry finish'
CARRY-LANDED: 1 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-docs-truth-audit-body fb597985fd3570f4e92798cdb10166d3fca13ef0
rc=4
```

The carries to fold (from the body's Forward-carry):
- The setup-flow mermaid figure (`README.md` image alt text and node `M`) shows a three-entry finish menu. The menu has up to four (`config_flow.async_step_finish_setup`). The figure's PNGs under `docs/img/readme/` are generated from `mermaid_figures.json`, outside this group's files. The menu sentence is also edited by #4325, which owns the AI-assistant entry. Carry: R11-AI-SETUP-ASSISTANT-P3
- Carry 0 (item e428384f, the screenshot refresh carried from r11-options-flow-consolidation): `docs/img/setup/03-menu.png` and the other carried setup and card PNGs are not recaptured here. They need the post-consolidation HA UI from #4324, which has not merged. They belong to the final delta pass of this group, which the approved design's §7 names. Carry: R11-DOCS-TRUTH-AUDIT
