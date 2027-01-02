Design review: approve e98edfe962917e06565bbb698840a4512878d2bf
All three blocking points are closed and the owner's ruling is built. Base rebuilt (tree 9f4c46e632ed, as the note says), the prototype applied, all runs mine.

The blocking points
1. Closed. Planted: round 2's prototype, told of the move as Home Assistant tells it, drops all three turns (22 after 21.5; 20 and 19 after a start at night); this head keeps all three. Carry: dismissed: closed by run
2. Closed. 60 other random houses, 1.5 to 3 K more asked: pushed 0.3 K or more past a warmest in 2 (house asked; most 0.39 K) and 0 (weakest room asked); with the bound taken out 50 and 42, most 3.45 K. The earlier review's living room: 23.6, 6.25 h over its 25 with and without the wish. The answer names Bath, its figure and Living. Carry: dismissed: closed by run
3. Closed. Pictures looked at: three of the fifteen; the files cover light and dark, phone and desktop, for house, rooms and the twelve states, with late, valve and both sentences. Carry: dismissed: closed by reading
Nothing asked: plan and action the same to the byte in 36 of 36 houses, no notice differs; only the new buttons are added. Carry: dismissed: no change found

Points 4 to 6, weighed: each stands
4. Lone schedule target stays: right, it states a schedule. Said at 23:07, 21 holds the nights too, +3.3 a day, and the card shows it. See notes b and c. Carry: R13-THERMOSTAT
5. A turn while Away: right. Shown "23 until 22:00" and "Waits until you are home"; Always is kept and acted on at the return; Away ended by hand the same afternoon, the turn is acted on at once. Carry: dismissed: least surprising answer
6. Mirror of whole degrees: right, a dropped turn was worse. First night run: 20 for 19.5, +0.7 on 22.6, gone at 07:00. Second night not finished here. Carry: dismissed: least surprising answer

Notes for the fixer
a. Two wishes with different ends: `with_loop` takes the first end for both, so one room on Always beside another until 22:00 gives a plan that is too warm after 22:00: 33 of 60 houses 0.3 K or more, 17 over 1 K, most 3.45. The rooms do not get there: replanned each half hour (9 houses without slabs, 15 h) the most is 0.28 K. But the card says it: "gets up to 28.1, over its warmest" in 11 of 30 plans, for a room that never passed 24. The cost shown is of that plan too. Wanted: the bound per step, each stretch to its own end, and a test with two ends. One longest end for both silences it, but holds the short wish 2 K lower in one house. Carry: R13-THERMOSTAT
b. `apply_schedule` with the figure already shown changes nothing: 22.5 until 22:00, then a lone target 22.5, still ends at 22:00. Section 7 says it stays. Move the end. Carry: R13-THERMOSTAT
c. Any later turn replaces a lone target or an Always for good: 21 kept, 22.5 dialled one evening, and after 22:00 it is the schedule's 19.5. By the timed wish's rule; say it in the action's text and the docs. Carry: R13-THERMOSTAT
d. `spike/events.py turns` passes on round 2 as well, since its rig never calls the thermostat's listeners. The test "two turns twenty seconds apart" must call them, or it pins nothing. Carry: R13-THERMOSTAT
Not run: structure budgets, score, F7, goldens, entities, mypy, a real Home Assistant. The note's question on the two structure rows goes to the owner before the push. Carry: R13-THERMOSTAT
