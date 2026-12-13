Question: body_push.sh's review packet refuses this head on main's own unrecorded structure gain; should this seat merge origin/main and record it, or does main record it first?

Seat fixer-r11-d12-tank-ambient-entity-4154-repair, topic r11-d12-tank-ambient-entity-4154-repair.

Code head 22fcf21673d04f8b3209c0bbe9b5f4c53808dcbe is pushed to refs/heads/handoff/r11-d12-tank-ambient-entity-4154-repair (descendant of the PR head c330432a). It repairs block probe/rev-4154-6957f47c: merge of origin/main f5c94d305a, config_flow re-recorded (find_setting option building/buffer_room_temp_entity in both renders), config_flow claim restated to 5 leaves, and features_inputs.py's closure gains settings_index.py (tests / closures red at c330432a). Scoped prepr at 22fcf216: rc=0. The body that body_push refused is kept at refs/heads/handoff-wip/r11-d12-tank-ambient-entity-4154-repair-body.

Refusing command: bash tools/audit/seat/body_push.sh r11-d12-tank-ambient-entity-4154-repair BODY.md (rc 1)
Last lines:
  review_packet: REFUSE structure: tests/structure.py refuses the head merged with main: table with this change, and say in the commit which rows moved.
  review-packet handoff: no group at 22fcf21673d0, 0 live, 0 dispatched carries, 1 refused
  body_push: REFUSED REVIEW-PACKET

Cause, measured: origin/main moved to 2c6ade6f92 (#4179) after the prepr run. At 2c6ade6f92 alone, `python3 tests/structure.py` reads `gain class_excess_loc 16811 (budget 16814, -3; not yet recorded)`, `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED`. The head merged with it reads the same -3 (16812 against the ledger-merged 16815). The gain is main's, not this branch's. `git merge-tree --write-tree origin/main HEAD` is clean, so the brief gives no warrant to merge main, and recording main's gain here would be main's change made on this branch.
