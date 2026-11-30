# BLOCKED: r11-d3-pins-fabric

Question: may R11-D3-PINS-fabric start before its three `after:` groups land, and in which seat?

1. Edges not met. The roster entry (576124696c, wave-r11-groups.json) has
   `after: [R11-ARCH-fabric-learner, R11-SEAM-cycle-reporting, R11-OUTSIDE-START-APPROACH]`,
   and its brief says "pins are derived after it lands". At origin/main
   da9dee363d none of them has merged: PR #3947, PR #3845 and PR #3907 are all open, and the
   roster shows each at `resume.stage: in-progress`. The group's own `resume.next_step` reads
   "plan review, then the owner; dispatch per the edges".
2. Seat conflict. The dispatch payload (348ad46c56) names role=fixer and hands off to
   handoff/r11-d3-pins-fabric. The brief snapshot inside it says "You are the DESIGNER seat ...
   push it to design/r11-d3-pins-fabric only". The roster brief says "Pin home and proof are fixed
   by ADR-011-survivor-pins.md: no design is owed".

No pins were written and no ref other than this one was pushed. To proceed, either re-dispatch
once all three predecessors have merged, with the seat named once, or record an owner ruling
that waives the edges.
