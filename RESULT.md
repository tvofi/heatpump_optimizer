INCOMPLETE
# Live review, R13-COP-LEARNER (independent reader, while the fixer builds)

Head read whole: 1073da0d36ca, production, tests and docs, against 4989674191b5. Each finding with its state: FOUND.tsv. Probes: probes/ (PYTHONPATH=custom_components:tests:tests/hastub).

## Open at this head, by severity (sent at once, L-numbers as in FOUND.tsv)
- L8 blocking, worse than main: one kind's open question stops the other kind's learner. Hot water at a small pump's maximum: heating folds 0 in 60 winter days (main 0.77-0.80, true 0.8).
- L9 blocking, worse than main: a restart with one question parked and one open stops both for good, the scale 7.2 % off.
- L10 blocking, worse than main: the open question puts the old scale back after the nominal COP is corrected or a snapshot restored: 1.306 one interval after a load at 1.000.
- L5 blocking, worse than main: the scatter of the half-hour draw takes the contrast from 1 to 0.5 and under; a fixed-speed pump on its own thermostat with 200 or 300 l folds nothing in 40 days (main 0.74-0.84).
- L6 note: an electric element beside the pump is called outside heat in 3 of 12 own charges (3 kW) and 8 of 12 (6 kW); main 0 and 2.
- L7 note, a Docs line is owed: a stored map typed upside down is dropped at the update and its learned scale with it; only an INFO log line says so.

## Settled by my own runs
L1 and L2 at 882b1a8b7275, L3 and L4 at 1073da0d36ca.

## Where two of the three groups decide the same thing (cop-learner 1073da0d, learner-laws c60b43c8, learn-evidence a6fa3a3c, merged two by two)
1. Does the draw follow the ask. cop-learner's `asks_state` and learner-laws' `_asks_state` are one function under two names (draw_range.py, conflict). Taking cop-learner's side loses the exclusion of asks under the learned floor (D2-s4-79); taking the other breaks cop-learner's import. `HeatAsk.evidence` is a second window by the same rule, without that exclusion. Read by `_admits`, `release`, `sets_own_power` (cop-learner), `settle_room` (learner-laws, which does not ask the experiment's verdict) and `ask_ignored` in `_settle_defrost` (learn-evidence).
2. `_interval_space_power` (coordinator.py, conflict): cop-learner prices the element at the buffer's marginal COP, learn-evidence returns 0.0 for a resting pump beside the old `compute_cop` line. Both are needed; learn-evidence's side alone brings #5257 back.
3. The pump's top and floor answer nothing: cop-learner's `near_top` (conflict beside `ceiling_contradicted`, whose signature learner-laws changes) is a third rule beside learner-laws' stored `top_borne` and `_near_floor`. `near_top` reads `learned_max_kw`, which those two decide; asks at the floor still vote in the experiment.
4. Is the pump running: `above_standby_kw`, `running_kw` (learner-laws), `RUNNING_FLOOR_KW`, `at_rest` (learn-evidence), `judge_floor`, `power_floor_kw` (cop-learner).
5. Who owns frost's loss: learn-evidence lets a metered heat reading fold an ended defrost into the COP and re-gates `_settle_defrost`; cop-learner keeps drawn over asked as frost loss for a pump that follows the electrical ask.
6. Which interval teaches the COP, and whose duty it was: learn-evidence's `cop_sample` kinds and its changed attribution against cop-learner's held, admitted and capped rows; `CopInterval.hot` comes from that same attribution.
7. What a reset clears: learn-evidence's `taught(count)` sends a count of 0 to `reset_cop`, which clears the scale alone; cop-learner's stored questions put the scale back (L10).
8. Outside heat: cop-learner's `_max_pump_rise` decides the flag, learn-evidence's `Stood` holds it for the whole interval, learner-laws' `off_plan` drops the day's promises on it: one false flag (L6) costs in all three.
9. learner-laws against learn-evidence, `settle_room` (accuracy.py 315-341, coordinator.py 6993-6997, conflict): both add an argument, and `DriftDays.follow` gets a "clean" flag from the one and an "off plan" flag from the other in the same place. The wrong line turns the drift watch round.

## Followed to the end and found right
The held rows and their release; the verdicts' store, load and schema; the contrast's sign; the map's refusal at the form and its six translations; the Carnot limit at the map's edges, under a learned scale and at a missing temperature; the rise of a tank from its own water; the element's price in the replay; frost's derate under both verdicts; installs that measure heat or have no power meter.
