# BLOCKED: body_push.sh exited 4 (REFUSED CARRY-LANDED)

Code head pushed: refs/heads/handoff/r11-outside-settings-find at 7beff1983c7c2d5feaabccd64fb45e11a24618b0. Body: the refused body is kept at handoff-wip/r11-outside-settings-find-body (66e966865f837e2b824c23f37e454801720113e8); prepr.sh (PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1) rc=0 at this head.

Refusing command: `bash tools/audit/seat/body_push.sh r11-outside-settings-find <BODY.md>`, its last lines:

```
ref_privacy (body) ok: no host identity in the body
review-packet handoff: R11-OUTSIDE-SETTINGS-FIND at 7beff1983c7c, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-D12-clamped-floor body item 5b5db265: not in its brief or carries: "- The find page's fingerprint in `tests/golden/config_flow.json` (`find_setting` and `_seeded.find_s"
CARRY-MISSING R11-DOCS-SCREENSHOTS body item 58541d80: not in its brief or carries: '- The first options menu has two more rows (Find a setting, All settings as text) and two new pages.'
CARRY-MISSING R11-OUTSIDE-SETTINGS-FIND body item 5b902cd5: not in its brief or carries: "- Not measured from this seat (no device): on a phone, in the companion app, whether the text page's"
CARRY-LANDED: 3 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-outside-settings-find-body 66e966865f837e2b824c23f37e454801720113e8
```

The three carries to land on the round roster (relay: carry_audit.py land-ops, then re-run body_push.sh with the body at handoff-wip/r11-outside-settings-find-body):
- The find page's fingerprint in `tests/golden/config_flow.json` (`find_setting` and `_seeded.find_setting`) records its option list. So any later group that adds, renames or hides an options field moves that leaf beside its own page's, under the same `golden.py --record --only config_flow` and the same `config_flow` claim. Carry: R11-D12-clamped-floor
- The first options menu has two more rows (Find a setting, All settings as text) and two new pages. Screenshots of the options menu show them. Carry: R11-DOCS-SCREENSHOTS
--
- Not measured from this seat (no device): on a phone, in the companion app, whether the text page's block scrolls and selects. If it does not, `docs/configuration.md` names Download diagnostics as the copy route. Carry: R11-OUTSIDE-SETTINGS-FIND (owner's manual check, a note and not a block)
