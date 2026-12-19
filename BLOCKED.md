body_push.sh refused with CARRY-LANDED (exit 4): one carry is not in R11-DOCS-TRUTH-DELTA brief or carries; the relay folds it and re-runs body_push.sh.
Code: refs/heads/handoff/r11-docs-truth-delta at c1c842e9051e0389d536110c98e5493099f71aec. Body: handoff-wip/r11-docs-truth-delta-body.
Command: bash tools/audit/seat/body_push.sh r11-docs-truth-delta BODY.md
Last lines:
CARRY-MISSING R11-DOCS-TRUTH-DELTA body item 9c5e7f33: not in its brief or carries: '- strings.json `assistant_bad_format` (services) still says "or leave it empty to go back"; the serv'
CARRY-LANDED: 6 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-docs-truth-delta-body 7629a164a3e400e3a10ea979a5bb4c4fc5e23ea7
exit=4
