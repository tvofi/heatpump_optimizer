Design done: a0d1ee4bdde55596c71a4c2f37c3db5d5b76b07c

Second round of design.md on design/r13-emitter-known. Base d162a52a6ae45f8774d5795d4018bd75d8fc53a0; origin/main 4989674191 has the same production code. Runs: spike/ and spike/RESULTS.md there.

Points of the review
1. One house only, floors fall: settled, and the design changed. Before any sample a zone starts at the weaker of nameplate and first figure, unless every size in it is told. On the review's own grid the written flow falls in 6 / 0 / 0 / 0 of 62 cells (floor, floor over floor, radiators over floor, radiators) against 44 / 27 / 5 / 0; the 6 are flows of 45.1 to 49.8 C held at the 45 C cap. 3 kW at 0.20 keeps 39.5 C, room 21.0. Floors that fit their pump keep today's whole plan by hash (4 houses). Tables over pump and loss, direction per kind, test 1 at 3 kW, one new golden: in the note.
2. Design temperature: settled. It stays 36 K, said and costed: a house built for -30 C pays 15 % more on a -20 C day, room 0.5 K warmer; one built for -5 C falls 0.2 K short. Three other sources refused, by argument and not by a run.
3. Learned loss: settled, with the row. Not used: taking a learned 1.5 as the radiators' strength leaves the room at 15.72 for a promised 16.67 if they fit the configured loss. Not taking it costs up to 37 % on a -16 to -8 C day. Learned 0.6 falls 0.28 K short.
Decision, count rule: taken as proposed. R13-SEAM-LEARN-EVIDENCE goes first and owns it; this group keeps the table test and the values left out. The roster still lacks that edge.
Decision, owner's question: put again below.
Note, missing count key: reads as 0 and gives way; each scalar count was first saved in the same commit as its value. Tested in test 4.
Note, the valve's false shift: received as part 6. The new curve makes it worse (-2.1 to -15.0 K on radiators at -5 C), so a negative shift needs a loop seen to run.

Corrected from the first round
- The budget figures were wrong: the prototype stands 1 line over class_excess_loc and 2 over module_excess_loc, not under. The fixer pays them. dS +0.0000.

Unchanged and run again: 41 goldens without a valve equal by hash, the same 9 move.
Not run: the suites on the prototype (it breaks checks that pin the old start), combi and several kinds, plans of zone groups (conductances and curve only). Part 6, the count test and the form are not in the prototype. The note is longer than the contract's two pages.

For the owner
On updating, homes with radiators behind a valve that the integration writes are asked for hotter water at once (radiators over floor at -15 C: 27 to 40 C; never above 45 C with a floor behind the valve, 55 C without). Homes with floor heating and a pump that fits the house see no change. Cooler water is asked for only where a written floor flow stood above 45 C, or where the owner entered a floor size that says so. At once, or over some days? The design says at once.
