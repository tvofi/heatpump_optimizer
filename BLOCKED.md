Blocked: body_push CARRY-LANDED (relay folds the carry and re-runs body_push.sh)

Code head: 8d74d80f22cbf969e66a27e701177b7415bace99 at refs/heads/handoff/r11-replay-cost-class-rule (p1 of design 6b3d598351, section 8: the replay_cuts verdict in tools/policy/field_coverage.mjs substitutes the perturbed first cut into the full COST_CUTS).
Body: refs/heads/handoff-wip/r11-replay-cost-class-rule-body d17e3670655ff752e23f0167be561350ca4c18ad (prepr.sh scoped rc=0 at the code head).

Refusing command: bash tools/audit/seat/body_push.sh r11-replay-cost-class-rule BODY.md
Last lines:
  body_push: REFUSED CARRY-LANDED
  body_push: refused body kept at handoff-wip/r11-replay-cost-class-rule-body d17e3670655ff752e23f0167be561350ca4c18ad
  rc=4

The carry is p2 of the approved design ((A)+(B)+(C) and controls, without the harvest under D3 (i)), a split part the plan names, `after:` p1's pull request, to group R11-REPLAY-COST-CLASS-RULE's brief in dev/programme/rosters/wave-r11-groups.json. It carries verdict notes b-kills-under-d3i and bound-vs-band-partition. p2 is not built on this branch: it needs p1's grader on main (governance.yml restores tools/policy/*.mjs from the base).
