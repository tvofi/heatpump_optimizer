# State, R13-NZONE-VALVE-HOUSES (design)

Done
- Read: the brief, ADR-R13-013, the room law's approved design with both verdicts and its recut for valve houses, main's emitter learner and valve delivery, the notes on bare valves, known emitters and the thermostat.
- Harness: `valve_houses.py` beside the room law's own `spike.py` and `kernel.c`. Same plant, weathers and law; the product's `EmitterLearner` and `ValveCurveShift` run in the loop; a plan every 30 minutes; ten days of today's code first. Its kernel gives the same numbers as the room law's (greatest difference 0.0). On `design/r13-nzone-valve-houses-wip`.
- First rows, two weathers of nine: lifting the gate alone makes the small-emitter cell 17.6 and the sun cell 20.5 worse than today. With three readings put right (the thermostat's opening, the valve's curve from its outlet, the sun in the day's balance) the learner comes within 0-4 % of the truth in every cell; small emitter, small emitter at wanted and one room at 17 are then no worse than today, equal rooms and the sun are still open.

Next
- The five cells over the nine weathers (running), then the sun cell taken apart: the curve known exactly, the curve held longer than an hour, and the law with one figure wrong at a time.
- The note, then RESULT.md.

Ruled out
- A second learner (the decision record says no). Lifting the gate by the house's name. Main's published bound for "known" (0.30) as the gate: three of four rooms stay above it after ten days though they are right within a few per cent.

Open
- Sun cell, weather 0, a plan every 2 h: today's code matches the record, the law reads +2.68 against +1.53 on record. Cause not known; the room law's own script is queued for that row.
