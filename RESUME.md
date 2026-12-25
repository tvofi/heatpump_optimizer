# Handoff note: code pushed, body refused by a red that is main's

Code head: 35456b78f33bf9b38ccff489d4f4340f9d4c042f on handoff/gov-inherited-red. The scoped gate and scoped prepr exit 0 there.

body_push.sh refuses it with REVIEW-PACKET, structure: "refuses the head merged with main".
Cause: review_packet.structure_at_merge runs tests/structure.py in a git archive export. origin/main
771c3df737 holds inherited_excess_loc 810 against a recorded 811, a gain landed at 4c8394524d and not
re-recorded. In a checkout structure.py reads that as landed and passes; an export has no history, so it exits 2.

Measured with python3 tests/structure.py:

| tree | checkout | export |
|---|---|---|
| origin/main alone | 0 | 2 |
| this head merged with origin/main | 0 | 2 |

So every handoff over this main should meet it. This diff touches no file under custom_components/.
Not done here: re-recording the budget (another group's gain) or replacing the packet check.

Question: re-record inherited_excess_loc 811 -> 810 on main, then push this body again unchanged, or should this branch carry the re-record?
