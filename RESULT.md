Design done: d31ec044a777149217c36cc0c76c79e5b474d552

The note is `design.md` on `design/r13-speed`, the prototype beside it. Measured on `handoff-wip/r13-step-kernel-wip` 4e0551214; its head fb00892a5 does not touch these lines.

- The walk leaves the tanks' bounds out, asks them once over a whole span, and walks again by the whole law only where one binds.
- No plan moves. 23 houses are equal to the bit, and the golden output is the predecessor's in all 57 scenarios. `features.py`, `features_surface.py` and `physics_metamorphic.py` pass. `features_model.py` fails 9 of 1,227: 7 fail at 4e0551214 too, 2 are ours and named in the note.
- Time of a solve on a Pi 4 (box time times 5, an assumption): one tank of 35 l 166 to 66 s, 60 l 112 to 48, 100 l 61 to 34. Two tanks: 35 l 626 to 372, 100 l 250 to 228, 750 l 40 to 32.
- **The aim of five times is not met.** Two-tank houses with a small buffer stay far above 60 s, and the 35 l house lands on the limit.
- The reflective writes come to 12 by the design (the prototype reads 14, the predecessor 15). The replayed day falls from 4,875,765 calls to 4,602,588, under the audit baseline, not down to 23 December's 4,049,228.
- The architecture score does not change. The prototype breaks three structure budgets; the note says how the fixer pays. No raise is asked for.
- Not measured: a real quick solve, the replayed day's CPU ratio, houses with three or more zone groups, a bent emitter, a COP map, a learned defrost derate or a second source in the equality run.

Questions only the owner can answer:
1. May the two-tank houses with a small buffer stay above 60 s for now, each listed with its time, which may only fall? The note assumes yes.
2. Or may the plans of houses with a small buffer tank change, so that a 15-minute step is worked out in one go? A solve would then cost about what a 750 l tank costs today or less, 11 to 32 s. That is an estimate from that tank, not a prototype, and decision ADR-R13-007 refuses moving those plans today.
3. The quick answer for the what-if page is estimated at 6 s with one zone and a tank, 16 s with two zones, and 20 to 41 s with a wood tank. Is a listed time above 9 s acceptable there too?
