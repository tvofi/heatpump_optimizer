# RESULT: d2-1a1ffae6-gate-2of4

head=1a1ffae66528975692628821187f5be7e50d9f2c
target=1a1ffae66528975692628821187f5be7e50d9f2c
main=659aa761a9d82437857193287e2270798c9fe431
tree=bbab5654b6d7020ab63e604602055de208552c0e

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=1 (47 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=1 (178 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py rc=1 (294 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/assistant.py rc=0 (3 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/ha_contract.py rc=0 (0 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/guard_pins.py rc=0 (13 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/layout.py rc=0 (9 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_drift_replay.py rc=0 (252 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1 (625 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/closure.py selftest rc=0 (4 s, logs/010.log)
instrument self-tests rc=0 (1 of 1 steps)

    FAIL combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed, the settled one, bitwise -- and that day's first round and its sign-flipped flux each give another fraction, so the pin tells them apart  [builds=28 published=0.496107779
    ok   combi recount: a co-optimization pass that raises after a build publishes no fraction, since the plan it returns is the pre-exchange one
    ok   combi recount null control: a separate tank carries no fraction and its published figures are bitwise one with exchange rounds and without
    
    the last lines:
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
    | 1 of 289 FEATURE CHECKS (inputs) FAILED
    FAIL a combi store's plan that fills the store to its limit pays for no heat the full store refuses  [0.000 kWh refused in 96 steps, store to 53.69 C]
    FAIL with no disinfection cycle due neither side of the pump charges a combi store over the user's limit, hot water that would coast through an idle step before a window included  [cheap night 53.69 C, one price 53.69 C]
    ok   where a combi store's hot water, charged in the cheap night, takes the rooms over their maximum, the plan that charges as late as the tap allows ships: rooms less over, less heat bought, a lower price and no more hot water missed, for at most 80 more walks
    ok   and it leaves no room longer under its minimum: with the minimum close under the target the rooms stand no colder than the plan it replaces allows, found in as few walks
    FAIL with no disinfection cycle due neither side of the pump charges a combi store over the user's limit, hot water that would coast through an idle step before a window included  [cheap night 53.69 C, one price 53.69 C]
    ok   where a combi store's hot water, charged in the cheap night, takes the rooms over their maximum, the plan that charges as late as the tap allows ships: rooms less over, less heat bought, a lower price and no more hot water missed, for at most 80 more walks
    ok   and it leaves no room longer under its minimum: with the minimum close under the target the rooms stand no colder than the plan it replaces allows, found in as few walks
    ok   null controls: with a separate tank no latest-charge plan is built and the plan is the same to the bit; where every descent failed the one built never ships in place of the plan that stood
    FAIL and serves every step of the day where the limits leave it a way; null: with no hot water allowed none is made  [{'free': 0.005, 'hot water held off': 0.004, 'hot water held on': 0.005, 'heating held off': 0.005, 'heating held on': 0.005, 'an Off window': 0.004, 'a cap under the least draw': 0.
    ok   with a disinfection cycle due the latest charge takes the store to 60 C and holds it there for the cycle; null: without one it stays at the limit
    ok   a step no charge can serve is passed over: with hot water held off through the morning window that one is missed and the evening's is served in full
    ok   where the store takes less than a start brings, the pump starts and the step after it brings that much less: the day is served, no limit broken (one start lost missed 0.3 to 1.3 K)
    the last lines:
    |   ok   a floor circuit piped straight to a store that also makes the hot water is told so, as the lower floor or as a zone group
    |   ok   null control: with a valve before the floor, a hot-water tank of its own, one zone or no hot water nothing is said
    |   ok   where the emitters need water over the user's limit the pump's space heat goes to that and no further, never over the pump's outlet or the buffer's maximum; a need under the limit moves nothing
    |   ok   small radiators that need 47.8 C water keep the rooms as warm under a hot-water limit of 40, 45 or 50 C as without one (0.94, 0.52 and 0.21 kelvin-hours a day under the minimum, each within 0.1, where a strict limit of 40 gives 1.20), and the store goes no higher than they need or the limit
    |   ok   emitters that need cooler water than the limit leave the store at the limit through the cheap night
    |   ok   at a step whose hot water asks for a disinfection cycle's 60 C the pump's space heat goes to that and no further, never over the pump's outlet; null: a need of 50 C, or none, leaves the user's limit
    |   ok   the scalar, the batched and the joint walk of a plan let the pump's space heat take a combi store over the limit of 55 C at the steps a cycle asks for it, and at no other step; null: without the request none does
    |   ok   at -8 C, where the radiators take nearly all the pump makes, a due disinfection cycle in a combi store with a limit of 55 C reaches 60 C and holds it on no more than the pump's 6 kW, missing no hot water, with one efficiency for heating and hot water; the published hour is the shipped cycle
    |   ok   every step that asks the store for more than the limit is hot water with the cycle's reason, which writes 60 C to the pump, and no other step has it
    |   ok   a cycle that waits for a cheap spell on a day at -8 C starts its run-up in time: from 50 C the store meets what every step of it asks, reaches 60 C and holds it
    |   ok   a cycle that waits for a cheap spell on a day at -8 C starts its run-up in time: from 45 C the store meets what every step of it asks, reaches 60 C and holds it
    |   ok   a plan whose cheapest steps open on an Off hour runs its due disinfection cycle where the whole hold fits: 60 C for three steps, asked of the store at no Off step, and the pump rests through the Off hour
    |   ok   with a disinfection cycle due, every plan of a combi store keeps to the mode, the user's pins, the off windows and the pump's 6 kW, and lifts the store over the limit at no step the cycle may not run at
    |   ok   a mode without hot water plans no cycle and claims none, pinned or not, and releases nothing; nor does an Off window release a step
    |   ok   a manual plan holds a cycle's time only: beside the held slots where a stretch before its deadline fits, releasing none; else it takes the fewest of them, says so in released_dhw and reaches 60 C
    |   ok   nor does heating pinned on hold a cycle back past its deadline, and beside it the cycle takes other steps
    |   ok   no step of a combi store's plan asks a 6 kW pump for more than 6 kW, heating and hot water together: at one price, pinned on for both, with a least draw, and through a disinfection cycle
    |   ok   where every third step is Off no stretch holds a cycle: none is planned, none is claimed, and nothing goes over the user's limit; the timer still runs, so it stays due
    |   ok   a cycle is placed where the pump may run for its whole hold: with steps 3 and 7 Off a hold of two more steps starts at 0 or 4 alone; a tank already hot may finish its hold at step 0; no such stretch, no start; null: a tank of its own, or no Off window, is asked as before
    |   ok   the batch walks a combi store to the same limit as the scalar step, one zone, two and zone groups: over the user's only for small radiators in the cold
    |   FAIL a combi store's plan that fills the store to its limit pays for no heat the full store refuses  [0.000 kWh refused in 96 steps, store to 53.69 C]
    |   FAIL with no disinfection cycle due neither side of the pump charges a combi store over the user's limit, hot water that would coast through an idle step before a window included  [cheap night 53.69 C, one price 53.69 C]
    |   ok   where a combi store's hot water, charged in the cheap night, takes the rooms over their maximum, the plan that charges as late as the tap allows ships: rooms less over, less heat bought, a lower price and no more hot water missed, for at most 80 more walks
    |   ok   and it leaves no room longer under its minimum: with the minimum close under the target the rooms stand no colder than the plan it replaces allows, found in as few walks
    |   ok   null controls: with a separate tank no latest-charge plan is built and the plan is the same to the bit; where every descent failed the one built never ships in place of the plan that stood
    |   ok   a pump that runs at its least draw of 2 kW or not at all, with a price on each start and with the least one there is, is offered the latest charge as any other: no step of the plan that ships runs under 2 kW, and it costs no more, starts included, and misses no more hot water than without t
    |   ok   the latest charge keeps every limit of the horizon on both sides: a mode, an Off window, a cap under the pump's least draw and the user's pins, with hot water and with heating
    |   FAIL and serves every step of the day where the limits leave it a way; null: with no hot water allowed none is made  [{'free': 0.005, 'hot water held off': 0.004, 'hot water held on': 0.005, 'heating held off': 0.005, 'heating held on': 0.005, 'an Off window': 0.004, 'a cap under the least draw'
    |   ok   with a disinfection cycle due the latest charge takes the store to 60 C and holds it there for the cycle; null: without one it stays at the limit
    |   ok   a step no charge can serve is passed over: with hot water held off through the morning window that one is missed and the evening's is served in full
    |   ok   where the store takes less than a start brings, the pump starts and the step after it brings that much less: the day is served, no limit broken (one start lost missed 0.3 to 1.3 K)
    |   ok   a walk taken up at the first step its plans change equals the whole walk to the bit, in one zone, two, two groups, with a cycle due and with the pump derated, for well under all the steps
    | Traceback (most recent call last):
    |   File "./tests/features_dhw.py", line 1152, in <module>
    |     _lim_passed = {k: _lim_pass(*plans, limits, **house) for k, (plans, limits, house) in {
    |                       ~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./tests/features_dhw.py", line 1148, in _lim_pass
    |     need[:96] > opt.model.params.dhw_store.charge_max_temp + 1e-6, got[3])
    |                                                                    ~~~^^^
    | IndexError: tuple index out of range
    FAIL every surface has its home, or a reasoned exemption that still names one  [repair 'combi_store_direct_slab' (Hot water can run short: the floor is piped straight to the tank): no home on README.md: no bold lead names its title]
    (650 surface(s), 648 homed, 1 exempt: python3 tests/doc_claims.py --surfaces lists them)
    ok   red fixture: a service planted in services.yaml with no home is the one finding
    ok   red fixture: a Default cell that disagrees with the shipped default (away_dhw_min_temperature) is a finding
    FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE custom_components/heatpump_optimizer/coordinator.py: long units 68 -> 69; new: "Open-loop propagation (R9 D12-s1-01): a plant-state field whose probe is omitted must ..."; REFUSE custom_compon
    
    -- fault-slot help and Fault alarm rows carry the fault hold (R11-OWNER-FAULT-HOLD)
    ok   every fault-slot help without the option beside it, and every Fault alarm row, names Fault hold and its 10 minutes
    the last lines:
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | Heat-curve entity number.curve_offset is unavailable: not written
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    |   ok   the null-control row: a plan is published on every install --installs prints
    | No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | No weather forecast available — using current conditions. Predictive optimization will be limited.
    | Optimization failed: planted solve failure
    | Traceback (most recent call last):
    |   File "./custom_components/heatpump_optimizer/coordinator.py", line 5675, in async_run_optimization
    |     record = self._solve_record(solve_now, horizon)
    |   File "./tests/doc_claims.py", line 6050, in <lambda>
    |     coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
    |                                           ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./tests/doc_claims.py", line 6050, in <genexpr>
    |     coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
    | RuntimeError: planted solve failure
    |   ok   the observable reads false when the solve raises (its null control)
    |   ok   every options-field gate is a row's or a declared not-user-facing one
    |   ok   a new gated field no row names is red (null control)
    |   ok   every row's gate is still referenced in its owning module
    |   ok   a gate its module no longer references is red (null control)
    |   ok   enumerate.py --self-test --production: the d12-installs arms, which the bare --self-test leaves out because they import the integration
    | 
    | 2 of 488 checks FAILED
    FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [summer/2z/space/valve-direct-slab: 373066 production calls against the baseline's 429807 = 0.868x on work the counts vouch at 0.530x, over the 1.05x allowance (thermal_model.py +73400, valv
    ok   the production-call check covers at least 15 of 20 families
    warm production calls: 20 of 20 family members judged; re-planned: []; new on this branch: []
    ok   the warm production-call meter counted every scenario on both trees
    FAIL no warm scenario's production calls grew past what its work counts vouch for  [summer/2z/space/valve-direct-slab: 392562 production calls against the baseline's 429614 = 0.914x on work the counts vouch at 0.558x, over the 1.05x allowance (thermal_model.py +78373, valve_store.py +31507, zone_sol
    ok   the warm production-call check covers at least 15 of 20 families
    ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
    FAIL no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR  [summer/2z/dhw stepped the simulation 145663 step-equivalents against the baseline's 80536 = 1.81x, over the 1.80x factor, on an unchanged plan (objective 10599.64082); summer/2z/dhw/pin-off stepped the simulation 144223 step-equ
    FAIL no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR  [summer/2z/dhw stepped the simulation 145663 step-equivalents against the baseline's 80536 = 1.81x, over the 1.80x factor, on an unchanged plan (objective 10599.64082); summer/2z/dhw/pin-off stepped the simulation 144223 step-equ
    ok   the warm solver-work check covers at least 15 of 20 families
    ok   the solver-work check still covers most of the sweep
    ok   the solver-work floor is a literal, not an environment override
    FAIL the probed scenarios' memory peaks stay within their recorded budgets  [flat/1z/dhw traced peak 5.7 MiB vs recorded 2.0 MiB (x1.5); flat/1z/space traced peak 4.4 MiB vs recorded 1.7 MiB (x1.5); flat/2z/dhw traced peak 11.2 MiB vs recorded 1.8 MiB (x1.5); heavy_old/shoulder traced peak 6.0 MiB v
    ok   no probed scenario's memory got dramatically cheaper without a re-record
    ok   every memory-pass scenario has recorded peaks
    ok   the memory pass retains less than 512 MiB of RSS in the parent
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 91.7 s of solver CPU against 1.7 s of reference CPU = 52.85x; same-host sweep CPU: 91.7 s vs baseline 122.0 s = 0.7517x over 54 scenario(s); factor is 1.414x (reference ratio 52.85x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.83x (352x x 1.1 wobble), sweep budget 1.30x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
    |   ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
    |   thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.093 -- these must match for the ratio above to be a pure work ratio that travels to another machine
    |   ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
    |   ok   no scenario hits the absolute pathological-solve ceiling
    | 
    | -- Economics
    |   ok   winter: cheaper than holding the setpoint
    |   ok   winter_extreme: cheaper than holding the setpoint
    |   ok   shoulder: cheaper than holding the setpoint
    |   ok   a flat price curve produces no fictitious saving
    |   ok   a flat price curve still respects comfort
    |   ok   a wider price spread yields a larger saving
    |   ok   a higher comfort weight is warmer, across the documented range
    |   ok   a higher comfort weight saves less, across the documented range
    |   ok   the README's comfort-weight table still holds
    |   ok   solver noise under an economically nil perturbation stays small
    |   ok   a capacity tariff lowers the projected peak
    |   ok   and does not wreck comfort doing it
    |   ok   a cycling cost reduces compressor starts
    |   ok   PV surplus is self-consumed
    |   ok   a more efficient heat pump is never worse, and is better somewhere
    |   ok   a leakier, larger house costs more to heat
    | 
    | -- Edge conditions
    |   ok   all 17 edge conditions produce a sound plan
    |   ok   an undersized pump runs flat out rather than giving up
    |   ok   negative prices are exploited rather than ignored
    |   ok   the baseline scenario plans electric hot water inside the 2 h horizon
    |   ok   an external heat source suppresses electric hot water
    |   ok   suppression lowers total electric DHW energy, not just moves it
    | 
    | 4 of 136 STRESS CHECKS FAILED
NOTE the plan names no closures, no coverage, no mutation: ask another record or GitHub for these
BOX: missing memory (a command was killed with signal 9)
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=1: FAIL combi recount (solve): the published fraction is heat_energy's rule over the space flux the last hot-water build was handed, the settled one, bitwise -- and that day's first round and its sign-flipped flux each give a
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_dhw.py rc=1: FAIL a combi store's plan that fills the store to its limit pays for no heat the full store refuses  [0.000 kWh refused in 96 steps, store to 53.69 C]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/doc_claims.py rc=1: FAIL every surface has its home, or a reasoned exemption that still names one  [repair 'combi_store_direct_slab' (Hot water can run short: the floor is piped straight to the tank): no home on README.md: no bold lead names its t
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/stress.py rc=1: FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [summer/2z/space/valve-direct-slab: 373066 production calls against the baseline's 429807 = 0.868x on work the counts vou
VERDICT: INCOMPLETE
