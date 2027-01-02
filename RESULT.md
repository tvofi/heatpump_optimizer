INCOMPLETE
# R13-COP-LEARNER from the side of the home
Read and measured at 5a9e16b6c05b against origin/main 33fe6194ce6a. The branch now stands at 468253f56a80. Nothing below was measured again there; external_heat.py, the file of finding 1, is identical there.
Probes p1 to p4 ran on both trees on one machine. They are not pushed; the recipe stands with each item.

## Findings by weight
1. The own charge of a home is called outside heat where the power meter reads the pump alone and the heater question is unanswered. Proposed as blocking: with a 3 kW element main does not do it.
   Who: a wood furnace and outside-heat detection switched on (off by default), a meter on the pump only, an electric element running beside the pump at full power, and Electric heater on the power meter left empty. The help text says to leave it empty if you do not know, and does not say that the answer steers this limit.
   Line: external_heat.py 350, element_metered is true whenever a meter reading exists and the answer is not no. An empty answer so counts as a meter that would show the element. coordinator.py _max_pump_rise then takes the pump efficiency at the tank temperature and leaves room only for draw the meter shows above the pump maximum, here none.
   What happens, charges called outside heat out of 72, main then head: no element 0 and 0; 2 kW 0 and 0 (closest 0.79 and 1.01 of the limit); 3 kW 0 and 20; 6 kW 22 and 52.
   By reading the callers and the docs, the plan is then handed a forecast of free heat and learning freezes. Not run.
   What should: an empty answer is unknown and gets the limit that the answer no gets. By reading that is the outdoor-temperature limit main has; not run.
   Proven by a probe (p3): real coordinator, detector and limit, simulated tank. Hot-water and buffer tank, 200 and 300 l, pump 2 and 3 kW, outdoors -7, 0 and 7 C, a reading every 10, 15 and 30 min, 45 to 60 C, no losses, no water drawn, element on all through. Only the empty answer was run.
   It is the rest of L14 in the list of the first reviewer: that repair covers a home without a meter and a home that answered no.
2. A ground-source pump that does deliver the heat asked is at times taken for one that draws the power asked. Note.
   Who: a heat-led pump whose true efficiency does not follow the outdoor temperature as the model does. 180 days from day 270, two random series (p2).
   What happens: refused as draw_off_ask 1 and 23 times. Hours with the efficiency more than 15 percent off: 340 on head and 318 on main, then 355 and 326. Mean error 0.059 and 0.058, then 0.063 and 0.061. By reading the scale goes back to the configured one and is learned again; the probe did not isolate that event.
   What should: no refusal on a pump that follows. Line: plan_echo.py _judge. Two series only, so the size is rough. By its title the next commit, 2d43d3299c, changes this watch.

## Not settled, no findings
3. Two recorded hot-water charges (public fixture dhw_short_charge) against both limits (p4). Fastest stretch as a share of the limit, head then main: every 5 min 1.29 and 0.98, second charge 1.51 and 1.15; every 10 min 1.15 and 0.87, second 1.26 and 0.96; every 30 min below 0.6 on both. Two crossings in a row, which is an alarm, come on head in both charges at 5 min and in one at 10 min, on main in none.
   This does not prove a false alarm in that home. The tank size was fitted so that the heat of the model explains the whole rise, which gave 719 to 1144 l; a smaller configured tank has a higher limit. The builder reports 144 real charges without an alarm, closest 0.628.
4. #5133 during the walk, by calculation only: the watch judges once the log scale has moved 0.3, which is 35 percent. With a constant gain of 2 percent and learning rate 0.03 that is about 500 folds, 10 to 17 days at an assumed 30 to 50 folds a day.
5. A fixed-speed pump whose draw against the ask drifts more than 7 percent with water temperature or season: by reading the verdict is dropped when the mean share leaves its band and the walk starts over, so the scale could walk off again and again. Not run.
6. Flat asks while a verdict stands: the two test levels of held rows may read as a change by another hand and restart the test without end. Suspicion from reading.

## Followed and found right
- Cold spell, heat-led air-source pump (p1): down to -20 C over 5, 7 and 3 days, four days there. Scale, folds (1237, 1426, 1041) and errors are the same on head and main, no false verdict.
- Own charges with no element beside the pump: none of 72 called outside heat, closest 0.62 of the limit on head (p3).
- By reading only: a restart keeps the watch (stored under measured_cop/echo). A snapshot put back, a corrected nominal efficiency, a newly entered map and a removed heat meter are caught by the jump rule or by the share moving.
- By reading only: #5274, #5116, #5256, #5257 and #5133 each have production code and a test for the case. I ran none of these tests and took no repair out to see its test fail. The full text of the first four was not found on the audit refs, so they were held against the roster titles alone. #5133 is open at 5a9e16b6c05b by L16 of the first reviewer, which I did not check.
- The roster gives the group no carries.

## Sibling places still asking the efficiency at the outdoor temperature alone
Read at 5a9e16b6c05b, effect not measured: coordinator.py 7952 (_battery_view, all stores and the hot-water tank among them) and 7907 (system identification); thermal_learning.py 1637 (handed to close_span); scenario_savings.py 466; optimizer.py 970, 5746 and 3799 (the last has the tank efficiency beside it); sensor.py 700 and 1785.

## Unread and left
Three of eight homes were walked: air-source in cold spells, ground-source through a season, wood furnace with an element. Not walked: a missing sensor, a change by the person, the first day after the update from v12.0.0, two or more zones, a day of 23 or 25 hours.
Left: send finding 1 to the builder (not sent); run it at the newest head and with the answers no and yes; finding 2 at the newest head; items 3 to 6; the effect of the siblings; the five homes; each test without its repair.
