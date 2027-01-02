INCOMPLETE
# R13-COP-LEARNER from the side of the home
Read at 5a9e16b6c05b against origin/main 33fe6194ce6a, the watch (plan_echo.py) again at 12d788ac02de, called head below unless an item names the older commit. Probes p1 to p7 ran on one machine on both trees; they are not pushed, the recipe stands with each item.

## Findings by weight
1. The own charge of a home is called outside heat where the power meter reads the pump alone and the heater question is unanswered. Proposed as blocking: with a 3 kW element main does not do it. Sent to the builder 01:44Z.
   Who: a wood furnace and outside-heat detection switched on (off by default), a meter on the pump only, an electric element running beside the pump at full power, and Electric heater on the power meter left empty. The help text says to leave it empty if you do not know, and does not say that the answer steers this limit.
   Line: external_heat.py 350, element_metered is true whenever a meter reading exists and the answer is not no. coordinator.py _max_pump_rise then takes the pump efficiency at the tank temperature and leaves room only for draw the meter shows above the pump maximum, here none.
   What happens, charges called outside heat out of 72, main then head: no element 0 and 0; 2 kW 0 and 0 (closest 0.79 and 1.01 of the limit; these two at 5a9e16b6c05b); 3 kW 0 and 20; 6 kW 22 and 52. By reading, the plan is then handed a forecast of free heat and learning freezes.
   What should: an empty answer is unknown. With the limit of the answer no it is 0 and 22, the counts of main (run). The price: #5256 then stays as on main in every home that never answered.
   Proven by a probe (p3): real coordinator, detector and limit, simulated tank. Hot-water and buffer tank, 200 and 300 l, pump 2 and 3 kW, outdoors -7, 0 and 7 C, a reading every 10, 15 and 30 min, 45 to 60 C, no losses, no water drawn, element on all through. The answer yes was not run. It is the rest of L14 of the first reviewer.
2. A pump that does deliver the heat asked, and whose true efficiency lies past what the scale can hold (over 1.6 times the typed one, or under half of it), can be sent back to the typed one again and again.
   Line: plan_echo.py _judge. At a clamp with less than 0.15 walked since the last judged walk the scale goes back and reseeded is set. The next whole walk judged away from the clamp clears reseeded, so arriving at the clamp sends it back once more. Main holds it at the clamp.
   Measured (p2 with the true efficiency 1.25 times the typed one, 120 days from day 270, one series): hours over 15 percent off 1433 on head, 1433 on main; mean error 0.185 and 0.184; set back to the typed efficiency 2 times on head, 1 on main. By the rule set before the run (head a third worse, set back twice or more) the probe does NOT confirm it: a suspicion from reading.
3. An on/off pump, which runs the electric power the plan asks, still learns a wrong efficiency for weeks, much less than on main. #5133 is eased; its own property (a constant gain g is answered with at most 1/g) does not hold during the walk. Note.
   Who: switch or duty control, power meter, no heat meter, nominal efficiency typed right, so the true scale is 1 all along. 150 days from early October, 3600 h (p5).
   Hours with the efficiency more than 15 percent off, main then head: constant gain of 2 percent 3208 and 296 (down to 0.72, put back on day 29); radiators, draw rising 1.5 percent per degree of supply water, 2280 and 588 (found on day 73, 78, 108 and 116, void on day 75, 105 and 112, lowest 0.56); floor heating with the same rise 1912 and 130.
   A second random series, head only: radiators at 0.015 per degree: 589 h, lowest 0.66, found on day [38, 98, 112], void on day [95, 102, 141]; radiators at 0.0 per degree: 222 h, lowest 0.73, found on day [25], void on day []; floor at 0.015 per degree: 453 h, lowest 0.73, found on day [55], void on day [].
   What should: a share that moves with the water temperature through a winter is not another pump. Lines: plan_echo.py ECHO_WALK, judged only after 35 percent, and the void at _band(ECHO_BAND). The 1.5 percent per degree is an assumption of the probe, not a measured pump.
4. A ground-source pump that delivers the heat asked is at times taken for one that draws the power asked. Note. 180 days from day 270, two series (p2): refused as draw_off_ask 1 and 23 times at 5a9e16b6c05b, 1 and 3 times on head. Hours more than 15 percent off 347 and 344 on head, 318 and 326 on main; mean error 0.059 and 0.062 against 0.058 and 0.061.

## Not settled, no findings
5. Two recorded hot-water charges (public fixture dhw_short_charge) against both limits at 5a9e16b6c05b (p4). Fastest stretch as a share of the limit, head then main: every 5 min 1.29 and 0.98, second charge 1.51 and 1.15; every 10 min 1.15 and 0.87, second 1.26 and 0.96; every 30 min below 0.6. Two crossings in a row, an alarm, on head in both charges at 5 min and in one at 10 min, on main in none. This does not prove a false alarm there: the tank size was fitted so that the heat of the model explains the whole rise (719 to 1144 l), and a smaller configured tank has a higher limit. The builder reports 144 real charges without an alarm, closest 0.628.
6. Flat asks while a verdict stands: the two test levels of held rows may read as a change by another hand and restart the test without end. Suspicion from reading at 5a9e16b6c05b.

## Followed and found right
- Cold spell, heat-led air-source pump at 5a9e16b6c05b (p1): down to -20 C over 5, 7 and 3 days, four days there. Scale, folds (1237, 1426, 1041) and errors are the same as on main, no false verdict.
- Own charges with no element beside the pump: none of 72 called outside heat, closest 0.62 of the limit (p3).
- By reading only: a restart keeps the watch; stored data of v12.0.0 has none, so it starts empty, and a scale that stands at a clamp is sent back once 24 intervals are in. A snapshot put back, a corrected nominal efficiency, a new map and a removed heat meter are caught by the jump rule or by the share moving (at 5a9e16b6c05b).
- By reading only: #5274, #5116, #5256, #5257 and #5133 each have production code and a test for the case. I ran none of these tests and took no repair out to see its test fail. The full text of the first four was not found on the audit refs; they were held against the roster titles alone. L16 of the first reviewer was not checked. The roster gives the group no carries.

## Sibling places still asking the efficiency at the outdoor temperature alone, main too
coordinator.py 7952 (_battery_view, one efficiency for all stores): 2.01, 2.89 and 3.5 at -10, 0 and 7 C, where the hot-water tank itself has 1.58, 2.12 and 2.39 at 50 C and 1.48, 1.96 and 2.17 at 55 C (p6, default parameters).
Effect not measured, lines at 5a9e16b6c05b: coordinator.py 7907 (system identification); thermal_learning.py 1637 (handed to close_span); scenario_savings.py 466; optimizer.py 970, 5746 and 3799 (the last has the tank efficiency beside it); sensor.py 700 and 1785.

## Unread and left
Homes walked by probe: air-source in cold spells, ground-source through a season, on/off pump on radiators and on floor heating through a winter, wood furnace with an element. Not walked: a missing sensor, a change by the person, two or more zones, a day of 23 or 25 hours; the first day after the update from v12.0.0 by reading only.
Left: finding 2 at the lower clamp and in more series; items 5 and 6; the effect of the other siblings; the homes not walked; each test without its repair.
