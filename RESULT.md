INCOMPLETE
# Live review, R13-COP-LEARNER (independent reader, while the fixer builds)

Newest head read: 12d788ac02de, the head the builder paused on: its whole production change against 4989674191b5 and its model tests. No head is handed in, so there is no verdict. Every finding with its state and how it was checked: FOUND.tsv. Probes: probes/ (PYTHONPATH=custom_components:tests:tests/hastub; the last word `real` drives the real coordinator).

## Open at this head
- None of my blocking findings is open: L16 and L17 are mended here, by my own runs (FOUND.tsv). 160 of 160 random homes, mean |log(scale/true)|, main / 5a9e16b6c05b / now: power-led heating alone 0.291 / 0.199 / 0.044, beside hot water at its own power 0.330 / 0.102 / 0.035, both power-led 0.384 / 0.128 / 0.098; the 117 heat-led and cycling homes 0.108 / 0.098 / 0.095; the worst home against main is off by 0.018 more. L12 came back for one cut (2d43d3299cf5: a true scale stepping from 0.74 to 1.15 stood at 1.000) and is gone here (1.150).
- Found by the builder, not run by me, worse than main: random home 284 (a pump on its own thermostat, true 1.3, 30 % scatter, flat asks) is called an echo at a scale of 1.38, the configured scale comes back, and the ask window then lets no row in to take the finding back.
- Note, no worse than main: hot water at its own 0.6 kW after a winter of heat-led heating. Through a 60-day summer the scale swings between 1.00 and 1.60 (main 1.60 throughout); the winter after it reads 0.90 within 5 days.
- L7 note, a Docs line is owed: a stored map typed upside down is now kept through the update and its scale read under it, with no word to the owner; only the form refuses a new one.
- Note: 80 mutation sites this branch added have no row in the ledger; no stale row.

## Suspected, not run
The watch puts the COP scale back alone. The house loss was fitted on the heat that scale gave, so the error that cancelled while both stood at 1.6 no longer does until the loss has been learned again; an update from v12.0.0 with both stored is the exposed case. main's probe does the same, in fewer homes.

## Where two of the three groups decide the same thing (cop-learner 12d788ac, learner-laws 44c950a2, learn-evidence d7981fe6, merged two by two; read whole up to 5b442009)
1. Does the draw follow the ask: `PlanEcho` (cop-learner), `ask_evidence` and `ScaleProbe` (main), `_asks_state` (learner-laws), and their readers `settle_room` and `ask_ignored` in `_settle_defrost`. None of the others reads the watch's finding, so a pump it calls an echo is still a heat-led one to the drift watch and to frost's loss.
2. `_interval_space_power` (coordinator.py, conflict): cop-learner prices the element at the water it heats, learn-evidence returns 0.0 for a resting pump beside the old `compute_cop` line. Both are needed; learn-evidence's side alone brings #5257 back.
3. The pump's top and floor answer nothing: learner-laws leaves both out by what it learned (`top_borne`, the learned floor); the watch now leaves out a draw within 3 % of the entered maximum, not the learned one, and keeps the floor.
4. Is the pump running: `above_standby_kw`, `meter_on_kw`, `running_kw` (learner-laws), `at_rest`, `RUNNING_FLOOR_KW` (learn-evidence), `judge_floor`, `power_floor_kw` (the COP fold).
5. Which interval teaches the COP, and whose duty it was: learn-evidence's `cop_sample` and attribution decide the rows; the watch mixes heating and hot water in one mean (the summer note above).
6. What starts over together: learn-evidence's reset table voids COP, house loss and sun as one and does not name `measured_cop/echo`; the watch throws the COP back alone (the suspicion above) and sees a reset only by a jump over 6 %.
7. Who puts an old scale back: learner-laws' rollback now takes a snapshot its drift watch judged in band, which a walked scale and its matching loss are; the watch then takes the scale out again and leaves the loss.
8. Outside heat: cop-learner's `_max_pump_rise` raises the flag, learn-evidence's `Stood` holds it for the interval, learner-laws' `off_plan` drops the day's promises on it.
9. Text conflicts besides: thermal_learning.py, the import lines; tests/closures.json. learner-laws against learn-evidence: none left, the second stands on the first.

## Followed to the end and found right
The map's refusal at the form and in six translations; the Carnot limit at the map's edges, under a learned scale and at a missing temperature; a tank's rise from its own water, with and without a meter on the element; the element's price in the replay and its batch twin; the watch's store, load and schema, and a v12.0.0 store without it; a corrected nominal COP and a step of the true efficiency, both ways; installs that measure heat or have no power meter; a pump written by frequency.

## What is left
Not read: the docs beyond the paragraph on the scale, and the dashboard text. A snapshot put back (L15) was last run at 5655a6c17a05.
Left: the verdict once a head is handed in; home 284 and the homes from 160 on, on both trees; the house loss beside a scale put back (suspected above); the new tests against mutants of the watch; the mutation ledger's missing rows.
