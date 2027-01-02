INCOMPLETE

# Live design review of R13-SAFE-STOP

Design review: revise 66275b9d3bddab2eac88cc5fe33632cdb37decfb class-open

This verdict is for that head only. The branch has since moved to `f3cdc32374f99de5e9fc6bd52cca5776fa173add`, which is not reviewed.

The shape is right and stays: one owner per fact, one writer of the switch, one exit table, nothing new for a house without the field. The frozen note takes F1 to F8 of FOUND.md. Two of the rules it added for them do not work as written. Both need a sentence or two, no other shape. A second review needs S5, S7 and S9 only.

Runs: the frozen prototype on its base `b0f0e2cc516a`, with the real cycle, minute tick, arbiter pass and ledger and a simulated relay. "Read" marks a point without a run.

## What must change in the note

1. **S9 sends nothing as written.** "An orderly stop lends too, with the field: the same exit, after the switch is on." Who: every house with the field that steers mode or set-point, at each orderly stop. The prototype has no S9, so I called the exit by hand after the stop's hand-back: `timed_off` writes nothing, in a pause and in a hot-water run, with a prompt and a late reading. `_CLOSING_REASONS` names only UNLOAD, STOP and REMOVE. What worked, on the prototype of 01:17Z: the exit `STOP` on the mode and heating set-point rows, both values back in both cases. Two things go with it: `_row_waits` must let STOP pass, or a relay whose reading is late keeps the plan's mode (run); and "with the field" needs a place, because the exit table has no condition (read). Missing test: an orderly stop with a late reading.
2. **`decision: owner` in S9.** The ledger's docstring gives the ruling of 2026-12-24 as: the power switch is given back, every other hold stays on disk. S9 writes mode and set-points at a stop too. The note does not name the ruling.
3. **S5, last clause: "the next renewal lends" is true of the heating set-point only.** A renewal goes out while the switch reads off, and then `_row_waits` holds the mode back. Run: 45 sent, mode unchanged. Who: a house that steers the mode, after a relay refused an off and then took it. A crash in that pause leaves the plan's mode, which is hot water only where the pause followed a hot-water run. Should: say that this pause is not covered, or let the exit pass.
4. **S7: "one start of at least 10 min" lasts to the next cycle (F9).** Run: N 30 with a cycle of 120 min, 90 min on in the pause; N 100 with 30 min, 20. Should: the sentence says so, or the tick asks for the off again after the minimum run.

## For the builder

- S4: "no renewal while an order is owed" closes the on that is refused once: 59 of 60 min against 45 in the prototype, and the early cut-off keeps 115 of 115. Run.
- Red today in the prototype, so good first tests: a refused off gives 43 writes to the heating set-point and 41 to the tank's in 3 h, 1 and 0 without the field; a mode call that hangs means no off at all; on the autumn night N 60 is renewed after 75 real minutes, on the spring night N 30 and 60 are noted as "did not come back"; with Off chosen while the relay is away four offs go out before the on.
- The rules for these (S4, S5, S8) are designed and not run; the note says so itself.
- Carry: R13-SAFE-STOP (item F10). The disinfection switch keeps its own record outside `HOLDS`, so "one line per device by the ledger's own test" has no line for it. Read.
- Carry, group to be named (item F11). A hung solver in a house without a timer: "it is never". Read.

## Followed and found right

- Without the field the "switch only" house gets the same orders as on the base, also with a late reading and a refused on. Run.
- The lent mode is not taken for a person's choice, does not block hot water in the plan and opens no episode in the learner of the duty switch. Read.
- A switch marked unavailable causes no lend; a reload that forgets the time of the last off does no harm. Read.
- The lend ends the run of the power loop, and so does the first pass after any planned off on the base. Read.
- The place now names R13-PAUSE before it and R13-SEAM-STEP-PASS after it. In a pause nothing is renewed, which fits R13-PAUSE. Read.

## Left

The review of the design's new head `f3cdc32374f99de5e9fc6bd52cca5776fa173add`, which came after this was written: by a comparison of the text alone, the text of S7 differs there. Also not done: the other eleven houses of the null control; the actuation suite and the structure budgets on the prototype, which nobody has run; a real relay. The notes of R13-HYBRID-SOURCE, R13-THERMOSTAT and R13-NZONE-BARE-VALVES were searched for this group's names, not read whole.
