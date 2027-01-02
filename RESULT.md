INCOMPLETE
e-nzone-valve-houses: live design review of R13-NZONE-VALVE-HOUSES. Read: the note at 0859267645 (work in progress, not frozen). As it stands it would be `revise`. Details and rows in FOUND.md on this ref, by the same numbers.

Findings by weight
1. A home that has run a month on main's readings and then chooses control gets worse: one room at 17, +38.3 (252.1 to 290.4), coldest room -1.28 to -1.62; one small emitter at wanted, +87.2 (1285.1 to 1372.3). Note rule 6; `HALF_LIFE_H` 365 days in emitter_learning.py. Should: the learner starts over at the choice, or the right readings for every valve house from the update; this row in the proof. Proven by a run on a copy of the designer's harness. (FOUND 2)
2. The gate never opens: rule 1 asks for an empty `reason`, which is main's 0.30 bound the note itself refuses; and it flips at every hot-water run, which by C11 rewrites the thermostats. `_update_reason`, `_void_learner`. Should: stored counts. Proven by reading and by run (`total_only` after 37 days). (FOUND 1)
3. The learned split is wrong by 42 % in the designer's own row the note leaves out (one small emitter, open, one emitter -40 %); that row fails the note's rule. Proven from out/split.txt. (FOUND 3)
4. Rule 4 is multiplied by `hvac_action` through `water_moves`: on/off rooms and radiator valves that say idle are read wrong; with on/off thermostats the room at 17 is learned 56 % too strong and the law costs +12.8. `_nzone_vectors`, `_open_parts`. Proven by reading and by run. (FOUND 6, 12)
5. The sunny room clears on the readings, not on the law: with the same readings the law loses in 5 of 7 weathers. Proven from out/. (FOUND 4)
6. Equal rooms lose 4.8 in w0 with loss, emitters and curve exactly right; the mean hides it, and the floor is not the umbrella's. Proven from out/budget.txt. (FOUND 11)
7. Rules 2 to 5 act in a home that chose control and is refused it; the failure table says today's plan. (FOUND 7)
8. Rule 5 pays nothing in any row: strike it or show where it pays. (FOUND 5)
9. Every valve in the proof is set exactly right; the reading is lost at a restart while control goes on. (FOUND 9, 13)
10. `valve_evidence` in valve_store.py is an import cycle; test 7 is no test of a suite. (FOUND 10)

Followed and found right
- The note's table follows from out/ (recounted: rules 2 to 5, the last column of the sunny room, the budget line).
- The learner comes right within 7 % in ten days from a start three times too strong or too weak, where all rooms are wrong alike.
- No double count of the opening in the plan: `zone_open_parts` is set in a replay only.
- E3 and the learner read the same verdict (`group_identifiability_report`), so "admitted" and "taught its own days" do go together.
- The room law does name the last plan's ceilings as a start (part 1, point 5).

Left: my rows for the two start variants, a learner started over and a hand-set curve are running; the next version of the note is unread.
