head=86a1a3054b96dc21b381faa8eed9b2cb17489507
features rc=1 seconds=877
FAIL lines for features:
    | 1262:  FAIL combi flux exchange: a plan that stops moving ends the rounds before a raised cap; one still moving is published after exactly twelve plan builds  [builds per exchange: converging [6, 16, 5, 16, 16, 12, 12, 11, 5, 0, 4, 12, 12], moving [12, 12, 12, 12, 12, 12, 12, 0, 12, 12, 0, 12, 12, 0, 12, 12, 12, 12, 12, 0, 12, 12, 12]]
    | 1263-  ok   two-zone combi: a 2 kW hot-water flux warms the store in the scalar walk and the batch twin alike; behind no valve the same series moves no output of either
    | 1264-
    | 1265--- R10-COMBI-TANK: the combi option, seed, learners and legionella default
tail of features:
    |   ok   the model spends a measured heat output instead of inferring one from the draw, and None is byte-identical to omitting it
    |   ok   the two-zone step spends it too, on the same rule (null control: None byte-identical to omitting it)
    |   ok   a planted 15 L/min over a 5 K drop reaches the house heat-loss replay as 5.22 kW
    |   ok   and the lower-floor replay, which is the two-zone step's own learner
    |   ok   observe_water folds the SUPPLY reading (45.0), not the return (40.0), into the flow-bias holder
    |   ok   a stale, negative, unreadable, unknown-unit, hot-water or nothing-commanded interval reaches no learner input (null controls: 20 min old, the hot water at zero, a power entity and a frequency sensor all reach one)
    |   ok   null control: with the key unset the replay is handed no measured heat and the prediction is byte-identical to a meter that read nothing
    |   ok   a replay that raises costs the sample and nothing else, through the helper both learners now share
    |   ok   the two-zone house replay predicts a different upper floor on the measurement than on the commanded draw it replaces
    | 
    | -- early cut-off — a warm room stops a space-heating pump inside the interval
    |   ok   _planned_room reads the first step's end (the i == 0 bound is inclusive)
    |   ok   _planned_room holds no reading past a trajectory shorter than its timestamps
    | Traceback (most recent call last):
    |   File "<repo>/tests/features.py", line 84277, in <module>
    |     _ec_hot = _ec_fire(22.0)
    |   File "<repo>/tests/features.py", line 84243, in _ec_fire
    |     c.room(value)
    |     ~~~~~~^^^^^^^
    |   File "<repo>/tests/features.py", line 84234, in room
    |     action(ev)
    |     ~~~~~~^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/early_cutoff.py", line 202, in _changed
    |     on_room_event(held, held.wiring, event)
    |     ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/early_cutoff.py", line 352, in on_room_event
    |     limit = threshold(inp, now)
    |   File "<repo>/custom_components/heatpump_optimizer/early_cutoff.py", line 288, in threshold
    |     return max(_targets(inp, now)[0], *_planned_room(inp.plan, now, bool(inp.opt_config.zones))) + MARGIN_K
    |                ~~~~~~~~^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/early_cutoff.py", line 278, in _targets
    |     for own in zone_configs(inp.opt_config) or (inp.opt_config,)]
    |                ~~~~~~~~~~~~^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/zone_solver.py", line 210, in zone_configs
    |     own = tuple(replace(config, **_zone_fields(config, zone, entry)) for zone, entry in zip(config.zones, _entries(config)))
    |                                                                                                           ~~~~~~~~^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/zone_solver.py", line 150, in _entries
    |     if config.zone_bands:
    |        ^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'zone_bands'
features_dhw rc=0 seconds=76
features_inputs rc=1 seconds=62
FAIL lines for features_inputs:
    | 13:  FAIL combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed, the settled one, bitwise -- and that day's first round and its sign-flipped flux each give another fraction, so the pin tells them apart  [builds=115 published=0.5095538647619023 settled=0.4511079081980683 first=0.25934153807898086 flipped=0.42171043954136106]
    | 14-  ok   combi recount: a co-optimization pass that raises after a build publishes no fraction, since the plan it returns is the pre-exchange one
    | 15-  ok   combi recount null control: a separate tank carries no fraction and its published figures are bitwise one with exchange rounds and without
    | 16-
tail of features_inputs:
    |   ok   the frequency slot is judged on the feedback sensor, as resolve_reading reads it, never on the number's echo
    |   ok   a floor return two days old clears the held value the payload and the room history take; a live one is read
    | Input heat_pump_defrost_entity (binary_sensor.d) has a last-reported stamp ahead of the host clock; treating as stale rather than age 0
    |   ok   only a live defrost flag exempts the pump from the early cut-off (D1-s2-78)
    |   ok   a clock set back by 1 min, 1 h or a day makes the plan stale no later than a steady clock does
    |   ok   null: a stamp in the past, at the clock, or absent is kept
    |   ok   a stored away target or lowest temperature that is no number, a boolean included, reads as its default where the entry is parsed, so the plan and the published floor never hold 1 degree (D7-s3-05); a setback publishes both floors
    |   ok   the evening window ending at 24:00 is the pump's from 11:00 to midnight, the morning one's otherwise
    |   ok   null: a single window, one ending before midnight and one across it keep their answers
    |   ok   a whole day is no window the registers hold: the next one that is stands, and a row of it alone is not enforced
    | Input heat_pump_capacity_limited_entity (switch.silent) has a last-reported stamp ahead of the host clock; treating as stale rather than age 0
    |   ok   a pump outside silent mode, one whose silent flag is unread and one on standby leave the configured 0.9 x 4 kW; a silent running pump's draw is the ceiling, floored at 0.6
    |   ok   the what-if's snapshot carries the silent flag the ceiling reads
    |   ok   meter unread and nothing commanded, a warming tank teaches no external heat; a meter at 0 still counts it
    |   ok   the frequency sensor answers where no meter does, the meter wins over it, and a commanded draw reads as running
    |   ok   pump_idle: a meter at the idle draw is off and above it on, then the frequency class, then a commanded draw is on; nothing measured and nothing commanded is unknown
    |   ok   a rise past what the pump can deliver is evidence with the pump unknown, and a slower one is not
    |   ok   an unknown pump is no evidence against a fire either: a rise holds it, and a tank that stops warming, or one a running pump warms, releases it
    |   ok   the coordinator hands the detector the frequency sensor's class: 0 Hz off, 60 Hz on, else unknown
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   without Open-Meteo, or before its first answer, no step time is worked out for the overlay; with it humidity and snowfall are overlaid
    | Input house_power_entity (sensor.house) has a last-reported stamp ahead of the host clock; treating as stale rather than age 0
    |   ok   a meter event stamped ahead or three hours old on a polling meter is no reading; a live one folds, signed (#4490)
    |   ok   on each supported setup lost inputs are named and hold no value, live ones are read, and with none configured nothing is said
    | 
    | -- R12-SEAM-actuation-lifecycle: an unreadable record is told once, and a fee notice goes with its fee
    |   ok   the grid fee's notices follow the stored fee: the mode set to none (#3796)
    |   ok   the grid fee's notices follow the stored fee: no rule and no fixed fee (#3796)
    |   ok   the grid fee's notices follow the stored fee: control: a plausible fee (#3796)
    |   ok   the grid fee's notices follow the stored fee: control: the same fee (#3796)
    |   ok   an inactive fee layer reads no fee entity; control: the entity mode reads it once a series
    |   ok   a duty-switch record a newer release wrote, or one that cannot be read, is read and told once, and the learner starts from nothing without touching the file; null: a healthy one is read once and told of never (#4485)
    |   ok   the room history, which reads again each cycle, tells its unreadable version once too
    | heatpump_optimizer_al_snap_newer_duty_switch: it was saved by a newer release than this one; no migration reads it, so its loader starts afresh
    |   ok   the weekly snapshot takes no learner that stands in for an unread record; null: it takes one that was read
    |   ok   a version told once is told again after a read that landed; null: not while it stands
    | 
    | 1 of 288 FEATURE CHECKS (inputs) FAILED
features_cycle rc=0 seconds=1
features_surface rc=0 seconds=77
features_model rc=1 seconds=185
FAIL lines for features_model:
    | 647:  FAIL D2-s2-04 null: with no outlet entered the tank passes 55 C, bit for bit the walk of one it never reaches
    | 648-  ok   D2-s2-04: with a fire burning the batch twin still walks the scalar step's tank
    | 649-  ok   D2-s2-04: a wood fire still heats a shared tank past the pump's outlet, and the pump then adds nothing to it
    | 650-  ok   D2-s2-04, joined tanks at or over the outlet: the pump never leaves the buffer colder than with it off while less crosses than it makes, nor hotter than it started
tail of features_model:
    | Update gap of 240 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    | Update gap of 240 minutes reads as an outage; staggered recovery active for 2.0 h (hot water queued 45 min behind space heating)
    |   ok   ... a restart inside one long cycle is no outage: at 120 min a save up to 150 min old opens no recovery window; null controls, past 1.25 intervals, past 90 min at 72 min and under, and after four hours it does, and with recovery off none does
    |   ok   ... a defrost window of an experiment's half-hour cycle, and the configured one that closes at its start, teach the derate; null control, a stub, a short window outside an experiment and one three intervals long do not
    |   ok   #4666: a drift fit whose error is not finite widens nothing; null control, a fit that explains the night does
    |   ok   the ECL110 state subscription asks for the configured quality of service
    |   ok   D7-s2-01: a night whose heat was not metered is adopted at a weight of at most 0.5; null control, a metered one at 1.0, and a wide interval's own lower weight stands either way
    |   ok   ... a fit is metered where every heating sample was, the relax's zero needing no meter; one estimated sample leaves it unmetered, a faint one too
    |   ok   D3-s1-03: the told half-width of the #4564 night is 0.0266 unmetered and 0.0192 metered, within 5 %, which a COP prior or an outdoor prior halved or doubled leaves
    |   ok   #4666: a drift whose F is exactly the 95 % bar widens nothing; null control, a hair above it, the whole intercept difference
    |   ok   a tariff with no price, a negative one or no finite threshold bills nothing, plan by plan and in the batch
    |   ok   a priced tariff bills the windows over the threshold at their hour's factor, bit for bit alike in the batch
    | 
    | -- D6-s1-88, D6-s11-10: an experiment runs on its own interval, never longer than the configured one
    |   ok   D6-s1-88: at every interval from 10 to 120 min each of a sweep's five levels stands half an hour, the last one too, and it says five of five
    |   ok   ... a second sweep counts its own levels, not the first one's: cut after two, it says two
    |   ok   ... the interval in force is the longest of 10, 15 and 30 min not above the configured one, in the settle, the step and the relax alone; null control, armed, done, aborted and idle keep the configured one
    |   ok   ... the command an experiment ended on stands one interval of it, a re-run inside that included; null control, from then on, before any command, and by a clock set back, the configured interval holds
    |   ok   D6-s1-88: a probe commands the hours it was sized for, states them, and ends by the close of the cheap night at every interval; armed at 04:00 it waits and names the short night
    |   ok   ... the start gate asks each kind for its own fewest cycles: two are left at 02:30, enough for both, and a probe that needed three would wait while the sweep starts
    |   ok   ... a probe with exactly two cheap cycles left runs both
    |   ok   ... and a probe whose cheap hours shrank during the settle ends with that reason, unmissed
    |   ok   D6-s1-88, driven: at 120 min the coordinator updates every 30 min while the experiment runs and every 120 after it ends, is aborted or is frozen; the published next update, the cut-off's cycle end and the quiet credit all say so, the credits sum to the time elapsed, and no next-room temperature is filed for a shortened cycle
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T04:01:10+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T02:00:50+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_60_finish_slab_state: stored instant 2026-01-16T04:01:00+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_60_finish_slab_state: stored instant 2026-01-16T02:00:40+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_90_finish_slab_state: stored instant 2026-01-16T05:01:00+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_90_finish_slab_state: stored instant 2026-01-16T03:00:40+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T04:00:55+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T04:00:55+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    | heatpump_optimizer_xi_120_finish_slab_state: stored instant 2026-01-16T02:00:35+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    |   ok   D6-s1-88, driven: the last command of every experiment kind stands half an hour like the others at 60, 90 and 120 min, so each commands as long as at 30 min, the null control, and none runs past the cheap night
    | heatpump_optimizer_xi_30_finish_slab_state: stored instant 2026-01-16T02:00:50+00:00 is ahead of the clock; bounded to 2026-01-15T21:00:00+00:00
    |   ok   ... null control, at 30 min nothing shortens
    | 
    | -- R12-SEAM-solver-tank-credit: the comfort bounds' corner, rounded or sharp
    |   ok   a rounded corner is the hinge outside its width, w/8 above it at the bound, its slope continuous; width 0 is the hinge bit for bit
    | 
    | 1 of 658 FEATURE CHECKS (MODEL SEAM) FAILED
features_actuation rc=0 seconds=76
VERDICT: FAIL
