# RESUME: #4125 remerge (r11-mutpin-drift-4125-remerge) and #4120 body refusal

Code sha: this commit's parent, 5f3932b3b2605cec8c408e5b022fde6b5a947698 = merge of origin/main f119b8260f into PR head 715bda27f1.

## #4125 done
- Conflict tests/features_model.py: HEAD's "CUSUM latch edges" section and main's "R11 D12 P2-G4 zone emitters" section, both kept whole (HEAD first). Identical in content to handoff/r11-mutpin-drift-4125-conflict 6c24ec8a46 bar one blank line.
- Scoped gate (GATE_SCOPE=auto, base origin/main) was interrupted by the seat-cap move: tests/features_model.py ok (41s) before the stop; the rest unrun. tests/structure.py unrun.

## #4125 left
- Re-run scoped gate + tests/structure.py at 5f3932b3, write ## Head note, push code as handoff/r11-mutpin-drift-4125-remerge, body via body_push.sh.
- Note: handoff/r11-mutpin-drift-4125-conflict (6c24ec8a, another fixer) already holds the same resolution; decide which one carries.

## #4120 body refusal (coordinator: use 1a26c5c1, topic r11-d12-no-indoor-house-4120-conflict)
- git merge-tree --write-tree origin/main(f119b8260f) 1a26c5c1: CLEAN.
- handoff-wip/r11-d12-no-indoor-house-4120-conflict-body REFUSAL: body_push REFUSED CARRY-LANDED (exit 4): CARRY-MISSING R11-D12-no-indoor-house body item bb1d93cc, the ## Forward-carry line "- Carry 0: this group's entry in dev/programme/rosters/wave-r11-groups.json (branch handoff/audit-r11-roster, 95c7cb51) ...". body_push.sh:345 runs tools/audit/carry_audit.py --roster-ref origin/main landed; origin/main's roster lacks that carry for the group.
- Fix: land it with carry_audit.py land-ops (on the round's roster branch / main roster), or reword the item so it is not a carry claim, then body_push.sh r11-d12-no-indoor-house-4120-conflict <BODY.md> from a checkout at 1a26c5c1. Not done yet.
