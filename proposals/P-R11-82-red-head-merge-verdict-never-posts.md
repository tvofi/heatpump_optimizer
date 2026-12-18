# P-R11-82: a merge verdict at a red head can never post, which breaks the carry path

Observed: #3608, 2026-11-19. The merge verdict at 731ceaa3 was confirmed, but `post_verdict` refuses under card C8 because that head has concluded reds. Both `merge_train.py queue` and `merge_train.py add` need a posted verdict before they carry to a later head. The later head 8ad37dc9 is GREEN, and `review_carry.py` answers CARRY from 731ceaa3. Even so, every route refused: dispatch said CARRY, train add said the newest posted verdict is not the tip, and confirm cited C8.

Workaround used: `bus.sh dispatch --reviewed-head <the last blocked head>` dispatches, because `review_carry` answers FRESH-REVIEW from that head. A real delta review followed, posted at the green head. It cost one deadlock seat (about 8 min) and one delta review.

Proposal: when a merge verdict cannot post under C8 and the head now open is GREEN and carries from it, `bus.sh confirm` posts it at the carried head instead (or the train accepts the confirmed review tip). Triage at round end.
