# Attack: moves, score, dates

1. **The round is already inadmissible; PLAN.md says only the spread rule fails.** `reflective_writes` (gate-only) is 13 at baseline 9b111749abb and 15 at 080843615d9; I ran the counter on both trees. Both new ones are in `zone_physics.py`. `architect-planner.md` "admissible" forbids any tripwire worsening across the round. `holdouts/fork.json` holds 13; the plan never mentions the rise.
   *Goes wrong:* the target fails at closing whatever dS reads, and choice A records the wrong exception.
   *Change:* section 3: "two rules are unmet: spread, and `reflective_writes` 13 to 15 from the merged step-speed work". Give R13-SEAM-SPEED the fitness function "`reflective_writes` back to 13", or ask the owner for that exception too.

2. **Choice C's "+6.6 without the duplicated blocks" is false.** 6.6174 (D7-s4-76) is a 30 % fall over all nine non-zero measures, duplication included. Recomputed from `weights.json` and the fork vector: duplication 3.28, the other eight 3.33. From this plan's own end values it is about 2.3.
   *Goes wrong:* the owner would set a round 14 floor about twice to three times what the stated rule gives.
   *Change:* section 3, "on every other measure together gives 6.6" to "on all nine non-zero measures gives 6.6, of which 3.3 is duplication"; choice C "+6.6" to "about +3.3 at today's counts, about +2.3 after this round".

3. **"The rule needs 13.3" is wrong for the move planned.** 13.3 is 60 % of the floor and fits stopping at one copy. With 3 to 0 (+17.86) the others must give 26.8 (D7-s4-76, field `perturbation` and `proposed_fix_scope`; 17.86/0.4 - 17.86). PLAN.json `short_of_target` repeats it. The judge also weakened that finding: "`Conflicts` is too strong ... possible and dear".
   *Change:* "needs 26.8 beside 3 to 0, or 13.4 beside 3 to 1; 8.3 is planned". Say "not met by moves we call honest", not "cannot be met".

4. **+26.2 is gross: one new copy loses the target.** The weight of `duplication_copies` is 8.93, so 0 to 1 costs 8.93 and leaves 17.2, under 22.2. One new signature over ten parameters costs 1.0. `gate.py` lets a rise through when the body explains it, so "each pull request is judged on its own" does not protect the sum. Most features land afterwards.
   *Change:* section 3: call +26.2 "before features". Add to every product group: "`duplication_copies` and `params_over_10` may not rise, explained or not, once their move has landed". Add a mid-round `score.py --diff` at each release cut.

5. **The date model leaves out the coordinator cap.** PROJECTION.json pins `coordinator_cap: 2`; `closing_mc.py` knows only 20 slots, while 15 groups edit `coordinator.py`. Adding cap 2 to the same script (1200 runs, same seed): P50 22 to 24 January, P80 25 to 26 January, v12.2 14 to 17 January. At cap 3 the shift is 6 hours.
   *Change:* put the cap in the model, or state that the cap is 3 and re-pin the projection.

6. **Design notes cost no allowance in the model.** 24 groups owe one, each with a review. Charging 1 weight each (my assumption, an S group) moves P50 by 30 hours, later. With point 5: P50 25 January, P80 28 January. The 8 hours are also added after the predecessor, although the docstring says the designer works meanwhile; removing them gains only 7 hours.
   *Change:* charge the notes; publish P50/P80 again.

7. **Late work is probably low.** The model draws 12 to 35 groups in seven days. The only measured inflow, `durations.json` `inflow_groups_per_hour` 0.4 (round 10), gives 67. With 55 to 80: P50 24 January. R12-CLASS-CLOSE-GOV's 107 carries are priced linearly (30 h), though the same file caps a part at 22 carries; priced as parts, P50 moves 27 hours later.
   *Change:* add an inflow row to section 6's table; split that group or reroute its carries.

8. **"Settings table and card helpers land before them" (section 10) is not in the edges.** R13-HONEST-SAVING, R13-SEAM-ENTITIES and R13-INPUT-RANKING edit the card without waiting for R13-CARD-HELPERS. R13-PRICE-SOURCES, R13-HELP-PAGE and R13-MESSAGE-PATH edit `config_flow.py` without waiting for R13-SETTINGS-TABLE; HOT-FILES.md puts the last two before it.
   *Change:* add these six edges. Simulated cost: 5 hours at P50, 19 hours on v12.1.

9. **Honest counters are not first.** ADR-014 says so, but only R13-ONE-FACT-ONE-OWNER waits for R13-MEASURES-HONEST. The fixes change scored counts: literal copies 97 to 90 (D7-s4-72), multi-assigned 70 to 74 (D7-s1-75), private reach 2 to 18 (D7-s4-71). ADR-014 also calls the scorer "untouched" while the group edits `archscore/counters.py`.
   *Change:* edge to the other nine scored moves (17 hours at P50), or state that predictions are re-read when it lands. Correct "untouched", and get the owner's word for the scorer edit, which `architect-planner.md` forbids the planner.

10. **Work built to be deleted.** R13-SEAM-SOLVE-RECORD's prototype (py-4) builds `GapTerms` for `topology.rank_sensor_gaps`; R13-INPUT-RANKING then removes "the three rankings". No edge joins them.
   *Change:* move that part to R13-INPUT-RANKING; R13-SEAM-SOLVE-RECORD then claims 6 to 4 (+0.49).

11. **v12.1 promises calendar and blueprints**, but its `needs` omit R13-CALENDAR-AND-SMALL and R13-BLUEPRINTS. *Change:* add both.

**Held up (parts 1, 2).** Kernel and notices transfer real ownership; pins is real but small for +1.59. I found no missed move worth 1 or more; the nearest, an owner for the operating mode, needs a design to be more than D7-s4-71's respelling.

**Not looked at:** the other patches (py-4, 5, 7, 8, card) beyond their surveys, so those seven moves are not confirmed; prototype behaviour; the 0.65 median; round 12's pace.
