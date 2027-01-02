INCOMPLETE: live review of group R13-LEARNER-LAWS at 44c950a2109488c615dfe397ca6f7ce4d2599c3e, the newest head; the fixer has not frozen one. One blocking finding is open (L10).

Docs: none owed at this head. The pull request's text still describes 59395ad30815 (see "Text").

Findings (texts in FOUND.tsv, commands in probes/; each closed by a run on the head named)
- Open, blocking. L10 (#5137): the sun's learner is right at sample 30 and wrong after it. A house with 0.6 of the modelled sun, no surplus, exact sensor: 0.60 at n=30, 0.30 from n=35 past 100, 0.51 at 200; main 0.60 to 0.64 throughout. A right model with a 0.1 C room sensor is over 0.25 off in 43 % of homes at the first step, main in none. The learner is off by default.
- Closed, blocking: L1 buffer standby with a live air sensor, 2.05 x true (f460722349). L2 tank standby at 10 minutes, 0.56 x (f460722349). L3 drift alarm in a home with a right loss but shade or open windows (37d6044618). L4 heat of a cycling pump and of a small inverter booked at 0 to 90 % (37d6044618). L5 the false low top of #5135 booked again in mild weather (37d6044618). L7 a pump with a true low top, 9.3 degree hours under the minimum in the first days after the update (59395ad308). L8 a day without half-day promises cleared a true alarm (44c950a210). L9 the alarm's rollback took a state as wrong as today's (44c950a210).
- Note, carried by the fixer to R13-SEAM-LEARN-EVIDENCE: L6, room_source._fold_tau reads a stove's decay from two readings one cycle apart; 0.28 to 0.69 x true with a whole-degree sensor, as on main.

What each law converges to in a house whose truth is set
- Standby decay, both tanks: 0.93 to 1.02 x true at 10 to 60 minutes, steps of 0 to 1 C, still or swinging air (p1).
- Running floor: heat booked from 0.25 kW or 1.25 x the learned idle draw; 97 to 101 % of the heat of cycling pumps and inverters, slab estimate within 0.05 C (p5). The start counter is main's wherever a minimum is entered (p14).
- Top: 5.0 kW after 48 half hours for a 1.5 to 5 kW pump (p6); a true 2 kW top is kept after the update and booked at once in a new home (p10).
- House heat loss with a pump that runs itself: 0.99 (inverter) and 1.02 (on/off) after 14 days; every day equal to main's (p9).
- Drift watch: a loss 1.5 or 2 x the learned one alarms on day 5 to 9 from October to March at 30 and 60 minutes; never in summer, seldom at a 120 minute interval (p11, p13). Right model, house 2 to 4 C colder than the forecast, three house weights, or a random error of 2 C: 0.03 to 0.44 C, no alarm (p17). Fire and airing: no alarm (p3).
- Sun's learner: the true scale after 300 to 900 samples, as on main; before that see L10 (p18).

The first week after the update from v12.0.0, with months of learned values
- Kept: top, floor, idle draw, standby rates, heat loss, hot water profile, a standing alarm (it lapses after 14 days that judge nothing). Started empty: the drift days.
- Tank standby rates stored 3 to 6 x too high are at 0.98 to 2.14 x by day 7, nearer than main's every day (p7). Going back to v12.0.0, its loader reads the new store; the new fields are only logged (p16).

Read to the end and found right: quiet_windows with a frequency sensor; a deferred hot-water draw taught on release, also when away; opens_day at its four callers; the coupling sample (copied state, off the loop, once); stored promises and leads; store_schema for drift_days, top_borne, judged_c, silent_days; ask evidence judged again only after a refusal; notice texts; README 61, 990, 991. Budgets: none raised; tests/structure.py passes at this head.

Where the two neighbours meet this group
- R13-SEAM-LEARN-EVIDENCE owns the two rulings (heat loss over 3 to 5 days; a restart when a sensor is replaced or added). This head leaves HOUSE_LOSS_ALPHA per sample. Both change settle_room: there a 7th argument "passed", here "state"; a merge must keep both. Conflicts: accuracy.py, coordinator.py, structure_budgets.json.
- The COP learner's group conflicts in draw_range.py (ask_evidence, asks_state), features_model.py, closures.json, structure_budgets.json.

Text: Known limit 2 is stricter than the code (a new home books a low top at its 12th probe sample); limit 3 and the paragraph on drift say a short day is judged one hour ahead, which L8 changed.

Not read or not run: emitter_learning and zone_learning (searched for the same patterns only); scoped gate, mutation table, closures and the null-control harness at this head.
