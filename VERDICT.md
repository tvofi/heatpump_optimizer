Fix review: merge b8a0b43762d3bf97e2e85f3be2602d3f5213dbf1

R12-CLASS-CLOSE-PRODUCT part 1, read alone on batch D de410bd70be92c4f931b5cb27d8686361d56e42a. Two production files.

The finder's harness (6472094a, unedited, READERS=1) at both ends, away with no planned return, 70 % humidity, mold guard on:
- what-if floor 16.0 before, 21.0 after; the live plan's is 21.0 at both;
- coldest room in the card's what-if 16.0 before, 20.76 after, as the live plan;
- tile one degree down 16.0 before, 19.99 after, tile one degree up 17.0 before, 20.76 after: at home the same tiles read 20.0 and 20.76;
- fuse advisor's margin 8.93 kW before, 6.04 after, as at home;
- the tiles' monthly money does not change.
Null controls: at home, and with a return in 6 hours, every figure is the same at both ends; with the guard off the whole output is byte for byte the same.

Read:
- mold_cap_c caps as the live solve does, at the configured target, when the ask names none; a card ask is the cap itself; a tile's is its one degree from the configured target. Every caller of async_simulate falls under one of the three: the card's service, the debugger, the two background readers.
- The snapshot is still taken once on the loop, so the monthly pair reads one cap.
- It merges into batch D's solver head 3db5c27d without a conflict. There a tile's cap and each zone group's move by the same degree.

Run at this head: tests/structure.py, one row improved and not recorded, the base's; features_freeze.py --check, one refusal, the base's. The fixer's gate reports tests/features_plan.py green on the same code.
Not run: tests/features_plan.py (started here and stopped unfinished; batch D's record runs it at the joined head), entities, the mutation proofs, the architecture score.
Note: the body says the carry's figures (26.77, 1.05, 8.93) were read on another tree. They are what this base gives here, so the difference to the body's 25.36, 1.01 and 9.01 is the box's, not the tree's.
Note: the body stands on handoff-wip/r12-class-close-product-p1-body because ten stale pins of batch D refuse it. Whoever drops those pins has it pushed.
