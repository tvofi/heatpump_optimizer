head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
features_plan rc=0 seconds=883
features_surface rc=0 seconds=97
features_actuation rc=0 seconds=89
features_inputs rc=0 seconds=41
features_cycle rc=0 seconds=1
## features_plan last 40 lines
    | 
    | -- R12-SEAM-plant-shape-F: the solved plan, its repair and the published store stop at the pump's outlet
    |   ok   D2-s1-04: the planner credits what the walk's coil gives at the mixed-use temperature or above, never more below it
    |   ok   D2-s2-04: the charge ceiling is the lower of the rating and the outlet, the settlement never pays above it and the published store ends there
    |   ok   the solved plan charges the tank and the combi store up to the outlet and no further; null: none entered, past it
    |   ok   D2-s1-04: the coil cell's solve re-plans hot water at the bounded credit, no pass skipped
    |   ok   D2-s2-04: the ceiling repair cuts a refusing step to the power that just fills the tank to the outlet
    | 
    | -- R12-MOVE-M2: the solved half of the payload is built outside the coordinator
    |   ok   a two-zone plan with hot water is published as these exact rows, slots and totals
    |   ok   the solver's numpy leaves are published as plain numbers and lists
    |   ok   one plan published twice gives equal slices and changes neither the plan nor the action
    |   ok   one zone, no action and no scored record: no floors, no band, nothing heating from the action, no why-now
    |   ok   past the end of a short list a price, a space power and a hot-water power each count as 0, never an error
    |   ok   a plan with no step publishes two empty plans and an empty schedule
    |   ok   the coordinator hands over its own step, plant, tank record, running action and cooling mode
    |   ok   a payload with no solve carries a solved one's keys, why_now aside, each inert but the running action's hot water
    |   ok   D9-s2-01: a solved payload at the default horizon is under 50,000 bytes and carries each planned step's time once
    |   ok   D9-s2-01: the horizon's columns are the declared ones and each is as long as the plan
    |   ok   D9-s2-01: a plan with no hot water publishes no hot-water schedule row, and 0.0 kW in the schedule
    |   ok   D9-s2-01: a hot-water plan with no tank temperature publishes every schedule row, at 0.0 degrees
    |   ok   D9-s2-01: the schedule ends with its shortest series, and a plan shorter than its steps raises nowhere
    |   ok   D9-s2-01: the diagnostics count the plan's steps for each channel, and none before a plan
    |   ok   D9-s2-01: before a plan the four row lists are empty
    |   ok   loading the published plan loads neither Home Assistant, the coordinator, the accuracy record nor the solver; loading the solver is seen by the same reading
    | 
    | -- R12 hotfix: a finished plan is published before anything else solves
    |   ok   the first cycle after a start publishes its plan before the pump is written, and adds no what-if
    |   ok   a later cycle publishes its plan first too, then runs one what-if; the next cycle is due one interval on
    |   ok   a refresh asked for during the solve is one cycle of its own after the plan is out: no second solve inside this one, and no what-if before it (#1754)
    |   ok   a refresh asked for during the what-if ends it, and follows
    |   ok   a what-if ends when the next cycle is due, which then waits no further interval
    |   ok   requests in a row end the what-if at once, not at its limit, and one made as that runs out is taken like any other
    |   ok   a cycle that solved nothing publishes nothing early, and no plan counts as out
    | Publishing the solved plan ahead of the pump's write skipped: an entity's own fault (first occurrence; repeats log at DEBUG)
    |   ok   an entity that raises on the published plan does not keep the pump from its write
    |   ok   no plan two intervals after a start is said once in the log, and whether the solve still runs; a published plan or a mode without plans says nothing
    |   ok   the card may say 'calculating the first plan' for as long as a first solve can run, and a start arms the warning
    | 
    | ALL 482 FEATURE CHECKS (PLAN SEAM) PASSED
## features_surface last 40 lines
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   one group whose calling is unknown, or a verdict other than separable: every ratio stays exactly 1.0 with no sample, each says why, and the level learns on
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   ... null control: the same house, every group reporting and separable, learns all three
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   a thermometer that does not read, or none at all, holds its own group and the neighbour that borders it; the third learns
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   no outdoor reading freezes level and ratios by the lower floor's own reason
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   behind a mixing valve with the pump's heat metered, the ratios are within 0.05
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-03T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-05T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-05T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-02T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   two floors stated as two groups that report calling learn the lower floor's own ratio to 0.06, off by 1.15 and right
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-02T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   what freezes the lower floor's ratio freezes every group's, by the same reason: defrost, a stove, a window, cooling
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   ... null control: a day without any of them teaches both, and so does one that stops neither: away, or a valve on the commanded heat
    | 
    | -- R12-SEAM-card-visual-F: the status sensor has no attributes before the first refresh
    |   ok   the status sensor publishes no attributes before the first refresh; null: with data it does
    | 
    | ALL 1320 FEATURE CHECKS (surface) PASSED
## features_actuation last 40 lines
    | The value stored to restore for circulation_space is unusable ({'entity_id': 'switch.p'}): nothing is restored
    | The value stored to restore for circulation_space is unusable ({'value': 0.0}): nothing is restored
    | The value stored to restore for circulation_space is unusable ({'entity_id': 7, 'value': 0.0}): nothing is restored
    | The value stored to restore for circulation_space is unusable ({}): nothing is restored
    | The value stored to restore for circulation_space is unusable ('abc'): nothing is restored
    | The value stored to restore for circulation_space is unusable ([]): nothing is restored
    |   ok   D1-s2-08: a stored baseline that is not a number sends nothing: a pump that was off stays off
    |   ok   D1-s2-08: the dropped entry is named in the log, and a usable one is not
    |   ok   D1-s2-08 control: a usable baseline and an earlier release's record with none restore as before
    |   ok   D16-s3-03: a circulation pump whose entity was cleared from the settings is returned to its prior state, and commanded afresh once configured again
    | No baseline readable from switch.b: not written, nothing to restore it to
    |   ok   D16-s3-04: control moved to an entity that cannot be read restores the old one once, not again after a restart
    | No baseline readable from number.b: not written, nothing to restore it to
    |   ok   D16-s3-04: the restore owner saves the move, so a restart sends the old entity no second restore
    |   ok   D16-s3-04 control: a readable new entity is captured, commanded and restored
    | No baseline readable from switch.p: not written, nothing to restore it to
    | No baseline readable from switch.p: not written, nothing to restore it to
    |   ok   D6-s6-14: a circulation pump that cannot be read is neither commanded nor switched on by the restore, and is controlled from the first cycle it reads
    |   ok   D6-s6-14 control: an earlier release's record with no state is kept, its own write never read as the baseline
    |   ok   D6-s6-13: a listed room within the margin of its floor holds the circulation pump on, in a one- and a two-zone house; null control: warm, unusable or unlisted rooms leave an idle warm step off
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    |   ok   D16-s3-05: every let-go inside a silent window returns the night-mode switch to what it read before the first write: off, a retried off, unload, removal, disable, a change of pump duty, a cleared window, a restart
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    |   ok   D16-s3-05 controls: a reload keeps the hold, an install with no window is never written, and the rest hand back
    |   ok   D16-s3-05: the own value is the reading before the first write: kept through a miss, never read over the optimizer's own standing write, and for no slot but the switch and the registers
    |   ok   D16-s3-05: a slot whose own value is back is neither owed nor held; the others stay held
    |   ok   the arbiter's own last space write is its record, else the one a loop move dropped, and letting go keeps only it
    |   ok   D16-s3-05: no write, and no reading kept, while the row's own restore is in flight; null: with none in flight both
    |   ok   D16-s3-05: the baseline row writes no silent switch, so a let-go sends its own value and nothing before it
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    |   ok   D6-s1-84: a Home Assistant stop writes back none of the moved actuators, and the three passages say so
    |   ok   D6-s1-84: Off after the next start on the same store writes back the values from before the first write
    | 
    | ALL 376 FEATURE CHECKS (ACTUATION SEAM) PASSED
## features_inputs last 40 lines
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
    | ALL 289 FEATURE CHECKS (inputs) PASSED
## features_cycle last 40 lines
    |   ok   #4398: a cycle runs the hand-back exactly once, from its actuation where that ran and from the finally where the plan overlay raised before it
    |   ok   #4398: the hand-back answers True on a stale plan, which is what stops _apply_action writing it; null control: False on a fresh one
    |   ok   #4398 with #4548: a failing cycle hands back, then follows the disinfection, both with its refresh handle still set, and clears it before take_trailing
    | 
    | -- #4492: an unavailable weather entity at the first fetch fabricates nothing
    | Error fetching weather forecast: Service call requested response data but did not match any entities. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   an unavailable weather entity at the first fetch fabricates nothing: the solve plans on the measured outdoor temperature, marked stale (#4492)
    | Error fetching weather forecast: Service call requested response data but did not match any entities. Plans continue on the last forecast, marked stale.
    |   ok   null control: an entity with a temperature still fabricates its constant trajectory under the same refusal, stale from birth (#4492)
    | 
    | -- #4446: no-forecast solar sensor supplies only step 0, never night steps
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   without a forecast, the pyranometer fills step 0 only and later steps carry 0.0 (#4446)
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   null controls: forecast present keeps forecast solar and unset sensor stays 0.0 (#4446)
    | 
    | -- R12: the coordinator books what each stretch cost
    |   ok   spot, fee and total cost follow the price step
    |   ok   a month boundary books each month its own kWh and price, the closed receipt holding its part
    |   ok   a price known at capture is what the interval pays, whatever is quoted at settlement
    |   ok   null control: the same interval without a price at capture pays that quote
    |   ok   a price unpublished at capture is read at settlement
    |   ok   an interval still unpriced takes its kWh and no cost
    |   ok   null control: no PV and a constant price book bit for bit what one price does
    | 
    | -- R12: each quarter is covered by its own surplus, never by their average
    |   ok   one hour over surpluses 0, 1, 2, 3 kW books what its four quarters book
    |   ok   a quarter the sun covers whole buys nothing and books no grid fee; half covered it pays the fee on the other half
    | 
    | -- R12: the operation score grades when the pump ran, never what the sun covered
    |   ok   a constant draw scores 0, with and without solar cover
    |   ok   a draw moved to the cheap half scores the same with and without solar cover
    | 
    | -- D3-s1-02: the fuse guard's wiring into the scheduled solve
    |   ok   D3-s1-02: a house drawing more than the fuse leaves the pump 0 kW, never a negative ceiling
    |   ok   D3-s1-02: a house below the fuse leaves the pump the rest, 5.06 less 2 kW
    |   ok   D3-s1-02: with the guard off the same fuse and house set no ceiling
    | 
    | ALL 48 FEATURE CHECKS (CYCLE SEAM) PASSED
VERDICT: INCOMPLETE
