Design done: 7b3d3124b0c5e19b4c32a1ec9b62f957395a4f08

The note is design.md on design/r13-emitter-known; what it rests on is measured in spike/ there. Base d162a52a6ae45f8774d5795d4018bd75d8fc53a0.

What the design says
- Behind a mixing valve, every emitter starts at the figure sized on the house's own loss, and the learner starts there too. Today's nameplate start is 1.6 to 7.6 times as strong: it has 25 C water heating a radiator house at -15 C; the new figure asks 53.5 C.
- No separate floor for the supply temperature: the emitter law gives it per house and weather.
- A learned value with no samples gives way, in one restore rule. House loss, zone splits and hot water do not follow it today.
- A return reading goes to the floor the owner names. Unanswered stays as R13-FIX-LOOP-READING has it.

Measured
- 50 golden plans: the 41 without a valve are bit-identical, the 9 with one move (more heat, warmer tank, higher predicted cost).
- If the first figure is true, today's plan leaves the coldest room up to 2.2 K below its promise. If the nameplate is true, the new plan leaves it up to 2 K warmer.
- Architecture score dS +0.0000; duplication_copies and params_over_10 do not rise. No budget raise.

Not measured or not in the prototype: the count rule in code, the form, zone groups' plans (no golden has them), combi and several kinds. The suites were not run on the prototype, which breaks checks that pin the old start. The linter passes the note's citations; its two errors come from linting this group's entry alone.

Questions only the owner can answer
1. Some homes let the integration set the valve's water temperature. On updating, it will ask for hotter water at once: radiators upstairs and floor heating downstairs go from 27 to 40 C at -15 C, never above 45 C with a floor behind the valve and 55 C without. At once, or spread over some days? The design says at once: that is a normal heating curve, and rooms get colder than promised until it is reached.

The note adds seven files or folders to the roster's list and two carries (R13-NZONE-ROOM-LAW, R13-COP-LEARNER). Re-read the merges of R13-SEAM-LEARN-EVIDENCE and R13-SEAM-STEP-KERNEL before the fixer starts.
