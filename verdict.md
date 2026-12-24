Design review: approve 9d73ab902f390f482dcccdb508471faf978982af (all parts: P1, P2, P3, P4, P5)

Group R12-MOVE-M2-SOLVE-PIPELINE. P4 is read here as the difference from 83ab55c2c9cf. P1, P2, P3 and P5 stand as approved in this branch's two previous commits (be3e7c325b86 for P1's conditions, 5142b3705155 for P3's); their text changed only by those conditions and by the rulings.

## P4: approved

- **Still owes.** `run_writers` answers True when its second pass did not end in the step it was cut for. My own copy of the probe on this patch: the 32 cells with two boundaries sum to 883 (base 1516), worst 58 (base 64), none above the base. The slow-device readings equal the repaired ones of the last round.
- **Release.** The loop asks before each writer, and `in_step` answers False once the entry is released. A release in each of the 10 calls, with and without the boundary: the tail sends nothing afterwards. What is left at this base is the set-points and the supply switch after calls 1 to 3, as on the base; the note's reading on the cycle-lifecycle snapshot is 0 in all 20, not repeated here.
- The pinned rule is the right one: no cell above its base count, and the sum below the base's.

Conditions for the builder:

- P4 starts on cycle-lifecycle's part 1 and not before; the release reading with a real unload is taken again there. Carry: dismissed: a condition on P4 itself (item 14)
- Structure and architecture score are read first, at the base and on the part. Carry: dismissed: a condition on P4 itself (item 15)

Not run: the converted tests, structure.py, the architecture score, P4 on the cycle-lifecycle snapshot.
