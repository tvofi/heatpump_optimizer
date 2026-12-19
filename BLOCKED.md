Blocked: body_push exit 4 (CARRY-LANDED). Repair code head is pushed at handoff/r11-4355-hh-1219 = 45413d81d357a4d724ad4d847ee4fc22be7cb352; harness_headers.py ALL 112 PASSED, scoped gate 9 scripts PASSED, scoped prepr pr-body 0 errors. The refused body is kept at handoff-wip/r11-4355-hh-1219-body. The 6 carries (Carry 1-6, R11-DOCS-TRUTH-DELTA) the body keeps are not in the group's brief or carries on the roster branch; they need landing via carry_audit.py land-ops, then body_push re-run (orchestrator).

```
fill-red: the diff adds no unpinned mutation site; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 45413d81d357, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-DOCS-TRUTH-DELTA body item d09fc7b7: not in its brief or carries: '- Carry 1 (deferred: post-#4333 follow-up): configuration.md options Thermal model (expert): the *He'
CARRY-MISSING R11-DOCS-TRUTH-DELTA body item da065cf5: not in its brief or carries: '- Carry 2 (deferred: post-#4333 follow-up): how-it-works.md: the **The charging outlet** paragraph ('
CARRY-MISSING R11-DOCS-TRUTH-DELTA body item ec6434d7: not in its brief or carries: '- Carry 3 (deferred: post-#4333 follow-up): configuration.md topology: the two-tank plumbing answers'
CARRY-MISSING R11-DOCS-TRUTH-DELTA body item 92fb8d2a: not in its brief or carries: '- Carry 4 (deferred: post-#4333 follow-up): how-it-works.md: the **Tanks joined by pipes** paragraph'
CARRY-MISSING R11-DOCS-TRUTH-DELTA body item 032452ff: not in its brief or carries: '- Carry 5 (deferred: post-#4333 follow-up): docs/img/card/setup-{dark,light}.png: re-render after #4'
CARRY-MISSING R11-DOCS-TRUTH-DELTA body item ca108bd8: not in its brief or carries: '- Carry 6 (deferred: post-#4333 follow-up): strings.json `assistant_bad_format` (services) still say'
CARRY-LANDED: 6 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-4355-hh-1219-body 4ba85da199c99f3b130f9e1e3a65a9b5a1cdd407
```
