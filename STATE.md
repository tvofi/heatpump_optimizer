# R13 outlet probe that reads low (valve curve shift), final state, 2 January 2027

Done: `handoff-wip/r13-outlet-offset` at 729488a8b6c91804e7cd83cf39f4def17392c277. Everything STATE.md owed is in RESULT.md; the figures of the closed loops are in runs.txt
(name: house A cold, B mild, C hot curve, L 72 hours with the learners; zones; rule; o = error of the probe, t = true shift of the valve).

Next: nothing of this item. The lead files the issue and puts its number into BODY.md.

Ruled out
- the condition "the planned curve would itself mix" alone: it does not learn a valve set lower while the tank is under the planned curve.
- a clause that keeps a repeated shift alive: not needed once the gap's growth counts, and it changed right-probe houses (rows `keep`).
- correcting each reading by the least gap: that gap is an upper bound of the probe's error, not the error.
- an infinite number for the unset gap: tests/finite_boundary.py refuses it in the live state.
