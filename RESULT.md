Design done: c170d75e55b1b2db4b37925cd5f9199e25c4a6d6
R13-PAUSE: `design.md` on `design/r13-pause`, base main 33fe6194ce6a; prototype 33972c6cc8 on `design/r13-pause-wip`, on hold ledger 09b6786556c7 + timed wish 4cc350532583. It never merges.
The design: a pause is one wish in the timed wish's book; while it is there the mode in force is Off and the chosen mode is never overwritten, so the hold ledger's own Off gives everything back and taking the wish out is the whole way back.
Measured: 28 presses in 7 houses give every value back as Off does and write nothing for two hours; stops and restarts at every step; 168 houses without a press: two new entities, nothing else moves. No structure budget passed.
Parts marked (D) in the note come from the live review and are designed, not built or measured: 2, 6, 7 and 8 below, boost after a restart in a pause, the check on raw reads of the mode, `lapse` passing over a pause.

## Decided in the owner's place
1. The switch gives two hours, as a boost does; any other end by the time field. No new action to learn.
2. A mode chosen by a person ends the pause; one chosen by an automation waits until the pause is over. Reason: only a cold room ends a pause (ADR-R13-003), and nobody means a price automation to end a service visit.
3. Pressed while the optimizer is off: refused, "choose a mode first". Reason: otherwise two taps start an optimizer somebody turned off.
4. Pressed in a room already at its lowest temperature: refused, since it would end at once.
5. Without a room sensor only the clock ends a pause. Reason: only a measured room counts.
6. One false sensor reading ends nothing; ten minutes at the lowest temperature do. Reason: an ended pause does not come back.
7. The lowest temperature is a little under what the plan itself allows in the chosen mode, Economy and nights included. Reason: a house must not be cut off where it normally lives.
8. The message stays until the next mode or pause is chosen, at most a day. Reason: it must outlive the quiet hours.
9. An ended pause does not start again by itself; switching on a running one keeps its end.
10. In a pause the heat pump runs by itself and is not stopped; the name becomes "Pause the optimizer" so that nobody reads it otherwise.
11. The pause begins at once for every device that answers; one that is away gets its value back the minute it answers. Reason: one dead device must not keep the optimizer on the others.
12. For houses kept under 15 C the lowest temperature no longer lies over the temperature they are kept at; this moves the limit of a block there too.

## Weakest points
Without a room sensor nothing but the clock ends a pause. R13-TIMED-WISH's `lapse` has to pass over a pause, or a press of another wish ends it before Off has let go. The time field of Home Assistant may start a pause with its first part (day) already: try it in a browser.
Not run: a real Home Assistant, a reload in a pause, the large test files.
