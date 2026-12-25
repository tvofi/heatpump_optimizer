# BLOCKED: R12-TEXT-tools-stable (topic text-tools-stable)

body_push: REFUSED REVIEW-PACKET

The work is finished: head ad26e30f7ed0564a622475e4924f473c87b22924 at handoff/text-tools-stable, base 3ed506859c, body kept at handoff-wip/text-tools-stable-body. prepr.sh rc=0, the scoped gate (class_ratchet, doc_claims, entities) green, tests/structure.py passes at the head.

The one refusal is main's, not this diff's:

    review_packet: REFUSE structure: tests/structure.py refuses the head merged with main

The packet runs tests/structure.py on a git-less export of the merged tree. Main 1ecef44c72 alone, exported the same way, exits 2 with the same line and nothing of this branch in it:

    gain inherited_excess_loc 810 (budget 811, -1; not yet recorded -- see below)

Main 88b4b39842 did the same, and its output was byte-identical to that of its merge with this head. In a checkout with git the same command passes on 88b4b39842, so main's own runs may not show it. Every handoff packet built against these mains gets this refusal.

Question: will main record inherited_excess_loc 811 -> 810 (tests/structure.py --record, a lowering, no raise), after which this body goes out unchanged? Or shall this seat merge origin/main into the branch and record the row here, although the brief fixes the base and the improvement is not this group's?
