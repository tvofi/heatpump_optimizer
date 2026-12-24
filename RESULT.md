VERDICT: FAIL
reason: one or more planned scripts exited non-zero on head 85896546; see the lines below and the base reruns (the scripts are judged against base, not here).

# ciproxy-job-solver-tank-credit-r6-suites: round-12 suites, head 858965462243bf857608ee04154ce03711103231

head=858965462243bf857608ee04154ce03711103231
base=72bbd506fb82a6de13ddf0c3c8f19e3e35a40bc1 (72bbd506, worktree of the one commit below head)
tree=9a10e87d00b1881e967f894a51e32b789e322830
stage=final
env: PYTHONPATH=tests/hastub, python3 Python 3.14.7, homeassistant not installed

## Planned commands
- tests/features_plan.py: rc=1 ok=0 FAIL-lines=0
- tests/features.py: rc=1 ok=0 FAIL-lines=0
- tests/features_model.py: rc=1 ok=0 FAIL-lines=0
- tests/guard_pins.py: rc=1 ok=0 FAIL-lines=0
- tests/optimality.py: rc=0 ok=0 FAIL-lines=0
- tests/manual_plan.py: rc=0 ok=0 FAIL-lines=0
- tests/entities.py: rc=1 ok=0 FAIL-lines=0
- tests/golden.py: rc=1 ok=0 FAIL-lines=0

## Base 72bbd506 reruns of the reds
- base tests/features_plan.py: rc=0 ok=0 FAIL-lines=0
- base tests/features.py: rc=0 ok=0 FAIL-lines=0
- base tests/features_model.py: rc=0 ok=0 FAIL-lines=0
- base tests/guard_pins.py: rc=0 ok=0 FAIL-lines=0
- base tests/entities.py: rc=1 ok=0 FAIL-lines=0
- base tests/golden.py: rc=1 ok=0 FAIL-lines=0

## Reds on head: FAIL lines with the 3 lines after, and the last 40 lines of the log

### tests/features_plan.py (rc=1)
```

last 40 lines:
    |   ok   space-only solve: a priced fire lowers the planned saving by price x the burn's kWh, and doubling the price doubles the drop
    |   ok   space-only solve: the firewood price moves no plan: schedules and objective equal the unpriced solve's
    |   ok   space-only solve: no price, or a price with no fire forecast, keeps the saving bit for bit
    |   ok   hot-water joint solve: a priced fire lowers the planned saving by price x the burn's kWh, and doubling the price doubles the drop
    |   ok   hot-water joint solve: the firewood price moves no plan: schedules and objective equal the unpriced solve's
    |   ok   hot-water joint solve: no price, or a price with no fire forecast, keeps the saving bit for bit
    | 
    | -- The descent's capacity threshold (R11-HOTFIX-SOLVE-COST)
    |   ok   the descent's softplus width is the design's 0.002 kW: on each of four BLAS kernels it cuts shoulder/tariff+pv+cycle's committed evaluations to at most 0.76x the hard hinge's, where 0.0005 kW leaves 1.10x on one; a wider one moves more plans further
    |   ok   the descent's threshold excess is the hard hinge but for at most hinge_kw * ln 2, reached at the threshold
    |   ok   peak_cost_batch is peak_cost_smooth on every row under the descent's softplus threshold, bit for bit
    |   ok   the scored capacity term keeps the hard threshold, and a descent's takes the softplus, scalar and batch alike
    |   ok   the objective twins agree row for row, bit for bit, on a descent
    |   ok   and that walk reaches the threshold, where a descent prices differently from the scored objective
    | 
    | -- R11-SEAM-solver-coopt: a first solve publishes at most each descent arm alone
    |   ok   a first solve with a stop priced publishes at most each descent arm run alone through every stage call (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)
    |   ok   the branched solve scores the operand and the unpriced arm exactly as each runs alone, descends once from the first call's starts, one descent and its result per single-arm stage call, and ships the winning arm's availability and hot-water requirement (R11-SEAM-solver-coopt)
    |   ok   each descent arm starts from the solve's entry availability, requirement and combi hot-water fraction, the lowest ships with its own, and an unbranched solve runs the both arm alone (R11-SEAM-solver-coopt, R11-SEAM-combi-split)
    |   ok   the all-off arm ships, with its own state, only where it scores lower than every descended arm by more than the 1e-9 tie margin; a tie ships the descended plan (D0-s3-02)
    |   ok   a branched combi solve keeps the shipped arm's hot-water fraction, not the last arm's, and publishes the last solve's (R11-SEAM-combi-split)
    |   ok   a branched first solve publishes at most the same solve unbranched, and only the first solve branches (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)
    |   ok   a first solve under a space-power cap that does not throttle still branches over the descent arms and publishes at most each arm run alone (R11-SEAM-solver-coopt; Bankaifan, pull request 3529)
    |   ok   no solve branches over the descent arms under a manual pin, a throttled cap, no priced stop or no priced start, and each ships today's plan bit for bit (R11-SEAM-solver-coopt)
    | Traceback (most recent call last):
    |   File "/home/user/heatpump_optimizer/tests/features_plan.py", line 4168, in <module>
    |     _sco_box = {arm: [end.tolist() for p in _sco_om._relaxed_plans(
    |                                             ~~~~~~~~~~~~~~~~~~~~~~^
    |         _sco_box_opt, lambda start: (np.array([1.0, 2.0, 0.5]), _sco_box_scope), _sco_box_scope,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         np.full(3, 2.5), [np.zeros(3)], np.zeros(3), arm)[1] for end in p] for arm in ("both", "operand", "unpriced")}
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 315, in _relaxed_plans
    |     res = descend(scope, starts, _RELAXED)
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 310, in descend
    |     return _descend(opt, at, begin, dhw_plan, descent, memo)
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 275, in _descend
    |     opt._evaluations += res.evaluations
    |                         ^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'evaluations'
```

### tests/features.py (rc=1)
```

last 40 lines:
    |   ok   the measured-COP fold refuses an unplanned charge as frozen; no rise, or a planned hot-water share, is not frozen (null controls)
    |   ok   the energy totals book an unplanned charge as hot water, read on the settled interval's own split (the next interval's hot-water ask does not decide it); null controls: no rise books space, a planned share books by the plan (review item c4e1a3b2)
    |   ok   an unplanned charge is a rise past the band, not at it: a rise equal to UNPLANNED_CHARGE_RISE_K is no charge, a 1.5 K rise is one; a plan with no space in it (idle) is never one, whatever the tank did; no tank reading is never one (design 3.2)
    |   ok   an unplanned charge during an experiment reaches its hold as the freeze and stands it down through stand_down; no rise reaches it as no freeze (null control)
    |   ok   a counter span whose tank rise is spread under the band on every cycle but past it over the span is an unplanned charge at its close; a span with no rise is not (null control)
    |   ok   a span closed on an unplanned charge reaches neither the house learner nor the COP fold, refuses the COP as frozen and notes the freeze once; the same span with no charge reaches both (null control)
    |   ok   the draw-range window refuses an unplanned charge on the pending interval's own split (frozen=True, so no window sample and no map run commits); null controls: no rise, or a planned hot-water share, hands frozen=False
    |   ok   a ceiling sample at the floor in force (learned 1.5 kW, or the configured 1.0 kW unlearned) is ceiling-frozen and reaches neither the ceiling store nor the window; a 4.0 kW ceiling sample is kept in the store (null control) (D2-s3-09, note 9b3d1e15); a floor in force of 0 kW is no running floor, so a 0 kW draw under it is not ceiling-frozen (zero-floor null arm); a draw exactly AGREE_TOLERANCE above the learned floor is still at it (the band is closed)
    |   ok   the coordinator's ceiling ask freezes a draw at the floor in force and keeps a 4.0 kW draw and an unread one (null controls)
    |   ok   the interval's space power is None on an unplanned charge; no rise, or a planned hot-water share, gives the commanded space draw (null controls)
    |   ok   the coordinator's own cycle read hands the tank sensor to the meter: a rise past the band over an unobserved, plan-space-only cycle leaves the interval no space power; the same cycles with the tank flat give the commanded space draw (null control)
    |   ok   a stale first tank read is no evidence: the meter's tank span opens on None and the interval keeps its commanded space draw; the fresh rise and fresh flat arms above are its controls (review of 3d8679b765)
    |   ok   a cycle heated the house alone only by its attribution: an unplanned charge did not, nor a planned hot-water share, an idle plan, no split, or an observed hot-water dwell the plan called space; null controls: no rise, and an observed space dwell whatever the tank did
    |   ok   the room history counts a cycle as space heating on the settled interval's own split through the meter: an unplanned charge is not, a settled hot-water interval is not though the next plan asks space; null controls: no rise counts, and a settled space interval counts though the next plan asks hot water (review of fab2d371ed, class E3)
    |   ok   an unplanned charge pauses the house and lower-floor learners as frozen on it, the reason each records; the same cycle with no rise records nothing (null control), and neither arm closes an interval
    |   ok   a 60-minute charge whose start dip reaches a heated sample books no draw (the interval ending on it is charge-open: no unheated rise ever takes the dip back) (D2-s3-08); null control, the same 4 K fall with no charge flag books it
    |   ok   an unheated fall over an interval outside the sample window (30 s, or past DHW_COOLING_MAX_SAMPLE_HOURS) teaches neither a draw nor the usage hours; null control, the same 4 K fall over 10 minutes teaches both
    |   ok   the defrost inference folds no ratio once the probe reads the ask ignored; pending folds it (null control), and so does a defrosting interval, the derate's own evidence (#944, note 9b3d1e16)
    | 
    | -- #3616 R11-OUTSIDE-ROOMS-3B: the room lift on the solve's record, the why-now row and the narrative
    |   ok   R11-OUTSIDE-ROOMS-3B: a heating step within 0.15 K of the lifted floor but above the floor less the lift is room_floor (19.95 and 20.0 against 20.15 and 19.65); one within 0.15 K of both stays comfort_floor (19.6), one above both keeps today's label; null control, no lift labels steps 0-2 comfort_floor
    |   ok   R11-OUTSIDE-ROOMS-3B: the last step is judged on the trajectory's last temperature and a step exactly at the floor less the lift plus 0.15 K is not the lift's; null control, step 1 (19.95) is room_floor
    |   ok   R11-OUTSIDE-ROOMS-3B: with a trajectory as long as the steps the last step reads its last temperature (20.1: room_floor); null control, step 1 reads 19.6 and stays comfort_floor
    |   ok   R11-OUTSIDE-ROOMS-3B: the narrative groups room_floor apart and its kWh plus comfort_floor's equals the unsplit run's comfort_floor (1.5 kWh = 0.5 + 1.0), one sentence per language naming the room lift; null control, the unsplit run has no room_floor group
    |   ok   R11-OUTSIDE-ROOMS-3B: with a lift the drivers carry a room_lift row after comfort_floor, its push the lift over the half band (0.5 / 1.5 on steps 1-3), and comfort plus room_lift equals today's comfort push where nothing clips; null control, step 0 (no lift) has a zero room_lift push and today's comfort push
    |   ok   R11-OUTSIDE-ROOMS-3B: a 3 K lift under a 0.5 K half band reads a room_lift push of 1 (clipped), the comfort push against the unlifted floor 1 (clipped); null control, the lift is 6 half bands unclipped
    |   ok   R11-OUTSIDE-ROOMS-3B null control: room_lifts None gives the five pre-3B codes and the room_lift row is absent; a zero lift array gives the same five weights byte-equal and a 0.0 room_lift; floor_limits with a zero or absent held lift, or a 0.5 K lift the band clips to zero at every step, hands back the base and no room lifts
    |   ok   R11-OUTSIDE-ROOMS-3B: floor_limits' margins are the P2 solve's array and its room lifts the margins less the base, and a what-if's room lifts equal the baseline's after the readings change; null control, the lift is 0.2 K (the 0.5 K day band less the 0.3 K base) once the ramp from 0 has caught up
    |   ok   R11-OUTSIDE-ROOMS-3B: the solve's room lifts are the held floor less the floor without the lift (0.5 on the open band), 0 where the mold floor (22.0) or the ceiling clip (19 + 4.1 and 19 + 3.6 both past 22.5) covers the lift, and None without the input; the held floor is clipped to the ceiling less 0.5 (22.5) and raised to the mold floor, and with no adjustment at all is the configured band unclipped (22.8 under 23.0); null control, the held floor is the same array with and without room_lifts, and a zero margin clips the 22.8 floor to 22.5
    |   ok   R11-OUTSIDE-ROOMS-3B: the room lifts never exceed the margins that carry them (0.2 and 0 of a 0.5 K lift over margins 0.2 and 0; 0 with no margins), and a lift longer than the horizon is cut to it; null control, margins carrying the whole lift attribute 0.5
    |   ok   R11-OUTSIDE-ROOMS-3B: a margin series shorter than the horizon raises only its own steps, and a negative margin raises nothing (0.3 then 0; 0 then 0.3); null control, the same margins at full length raise both
    | 
    | -- R11-OWNER-CARD-EXTERNAL-HEAT: the binary sensors the card reads by id suffix
    |   ok   each binary sensor suffix the card derives an id from is the slug of its sensor class's en.json name (_external_heat_source, _input_problem); null control, the suffix with its last letter dropped does not match
    |   ok   a stored true where a number is declared loads as absent at each of the six loaders the P1 sweep named and at the accuracy tracker's pending leads; the numbers beside it load as stored (null control)
    |   ok   every declaration in store.DOMAINS that declares a number (a real, an int, a choice of numbers) loads a stored true as absent and in_domain refuses it; every other declaration keeps it; a numeric choice's member loads as stored; the census placed every declaration and drove each numeric kind
    |   ok   a stored energy-totals start that is empty or not text is no start; an ISO day is (D3-g03)
    |   ok   a stored sample count of 0 or exactly 2**31 is kept; -1 and 2**31 + 1 are refused (D3-g12)
    | 
    | 7 of 6489 FEATURE CHECKS FAILED
```

### tests/features_model.py (rc=1)
```

last 40 lines:
    |   ok   coordinator._max_pump_rise, scenario_savings._thermostat_weight, and sysid.step share the part-load law
    |   ok   sysid books the step, sizes it and tops a probe at the heat the draw delivers, derate 0 the bare product
    |   ok   a booked draw replays as itself behind a valve at derate 0, 0.2 and 0.3; unvalved the heat goes in as heat
    |   ok   the hot-water and top-up inverses undo the floored forward law, with and without the outlet's taper
    |   ok   refill_power_kwh never asks more electricity than the heat it buys, either sign; a warm refill and no heat read as before
    |   ok   the pump's heat now is the delivered heat: floored at the draw
    |   ok   every production call of a power inverse carries the COP that floors it
    |   ok   the planner's coil credit is the walk's own, a wood tank too small to give it included
    |   ok   the space solve's simulations derate at space + hot water, scalar, batch and published walk to the bit
    |   ok   a combi store's hot-water charge beside space heat is derated at the level of both
    |   ok   a walk of the hot water as planned charges the combi store at its own draw, the space leg still at the level of both
    |   ok   the buffer-cap repair replays and cuts at space + hot water: a two-leg step keeps a higher cap, no derate reads neither
    |   ok   a hot-water fill to the ceiling lands on it at derate 0 and 0.2, a floored COP included
    |   ok   the solver hands its simulations the hot-water plan's draw, and nothing where there is none
    |   ok   4769 sweep: no modelled store passes its own ceiling at full power or its floor at the tap, over every plant shape
    |   ok   4769 sweep: a wood tank stays between inlet and its 95 C ceiling, and every COP reader at or under Carnot over -25..20 C
    |   ok   no derate takes no factor, no flux asks no bound, a step takes one COP, and a light unvalved slab reads alike in the batch
    |   ok   a space-off step publishes its bare COP whatever hot water draws
    |   ok   a wood tank's batch track is the scalar walk's
    |   ok   the combi's floor is the lower of inlet and room: a room under the inlet lets the tank give more
    |   ok   flow_setpoint_for_level: idle, a missing or non-finite figure and a thin band hold the ceiling; between them it slides; a floor above the ceiling never lifts it
    |   ok   near the outlet's ceiling the taper binds the forward law, its per-COP reading, and the top-up, which never turns negative
    |   ok   a zero COP prices a refill, a battery charge and a step finitely, at the floor each reads COP at
    |   ok   the combi flux a published plan is scored on is derated at space + hot water, one and two zones; at derate 0 the level is not read
    |   ok   the flux exchange hands the space step a combi flux derated at the level of both legs
    | Traceback (most recent call last):
    |   File "/home/user/heatpump_optimizer/tests/features_model.py", line 7756, in <module>
    |     _pl_opt._combi_flux_exchange(
    |     ~~~~~~~~~~~~~~~~~~~~~~~~~~~~^
    |         _NS_P6(model=_cl_m, config=None, _pv_surplus=None, _price_known=None, _dhw_requirement=None, _space_avail=None,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     ...<2 lines>...
    |                heat_loss_factors=None, solar_gains=None, room_heat_kw=None, second_source=None),
    |                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         _NS_P6(charge_runs=None), _lx_sp, _lx_dw, np.ones(4), 5.0)
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/optimizer.py", line 1987, in _combi_flux_exchange
    |     levels.builds = planner.builds
    |                     ^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'builds'
```

### tests/guard_pins.py (rc=1)
```

last 40 lines:
    |   ok   R12-SEAM-money-tariff coverage across DST changes
    |   ok   R12-SEAM-money-tariff interval fee by mode
    |   ok   R12-SEAM-money-tariff price plausibility bound
    |   ok   R12-SEAM-money-tariff refused price rows and their warning
    |   ok   R12-SEAM-money-tariff peak threshold and today's peak
    |   ok   R12-SEAM-money-tariff logistic, row and tie-blend kernels
    |   ok   R12-SEAM-money-tariff window thresholds on today
    |   ok   R12-SEAM-money-tariff plateau-aware top-k
    |   ok   R12-SEAM-money-tariff a descent's peak slopes under the highest window
    |   ok   R12-SEAM-money-tariff capacity envelope guard
    | Disinfection switch switch.d has been unreadable for 30 min; the optimizer can no longer turn it off, and it may still be on
    | binary_sensor.f has reported a fault since 2026-10-25T02:50:00+02:00: the optimizer stops actuating the pump until it clears
    |   ok   R12-SEAM-kernel-time accuracy replay/from_dict/_stored_promise
    |   ok   R12-SEAM-kernel-time coordinator _stored_isoformat/_outage_reading/_immersion_dhw_margin
    |   ok   R12-SEAM-kernel-time dhw_approach source_stamp/passed_minutes
    |   ok   R12-SEAM-kernel-time disinfection release boundary
    |   ok   R12-SEAM-kernel-time draw_range take_pass SEGMENT_MAX_MIN
    |   ok   R12-SEAM-kernel-time duty_switch served_leg boundary
    |   ok   R12-SEAM-kernel-time fault_hold holding boundary
    |   ok   R12-SEAM-kernel-time heat_curve _age_s
    |   ok   R12-SEAM-kernel-time plan_step covering_index DST/bounds
    |   ok   R12-SEAM-kernel-time price_tiles take bounds
    |   ok   R12-SEAM-kernel-time pump_arbiter _leased boundary
    |   ok   R12-SEAM-kernel-time snapshots due boundary
    |   ok   R12-SEAM-kernel-time supply_hold _ends_soon boundary
    |   ok   R12-SEAM-kernel-time an entry holds until the next begins
    |   ok   R12-SEAM-kernel-time an inner gap wider than its predecessor's span is still covered
    |   ok   R12-SEAM-kernel-time the last entry's end is excluded, one predecessor's span on
    |   ok   R12-SEAM-kernel-time a lone entry holds for the lone span
    |   ok   R12-SEAM-kernel-time epoch seconds read the same
    |   ok   R12-SEAM-kernel-time both ends of the UTC range are stored instants
    |   ok   R12-SEAM-kernel-time past either end is none
    |   ok   R12-SEAM-kernel-time a naive stamp kept naive is no range question
    |   ok   R12-MUTATION scenario_offer switching the scenario on over a stored entity that is gone is refused
    |   ok   R12-MUTATION scenario_offer control: a scenario already on keeps its stored entity
    |   ok   R12-MUTATION scenario_offer an entity scenario with no entity asks for no state
    |   ok   R12-MUTATION scenario_offer a flat scenario does not read the entity stored beside it
    |   ok   R12-MUTATION scenario_offer control: an entity scenario reads its entity
    | 
    | 1 of 656 GUARD PIN CHECKS FAILED
```

### tests/entities.py (rc=1)
```

last 40 lines:
    |   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 330 seams (consumer arm 143, mutator arm 120, tripwire 139), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    | 
    | -- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    |   ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
    |   ok   enumerate.py d12-cells lists both absent and present levels for CONF_PV_FORECAST_ENTITIES
    | 
    | -- R12-SEAM-entity-metadata: #4740 and #4768 class sweeps and dr-4 enum checks
    |   ok   HybridSourceSensor and DutyStepSensor pass enum, slug, all-language translation, and ValueError checks (dr-4)
    |   ok   hybrid_source.REASON_UNKNOWN stays 'unknown' while sensor_value maps it to 'availability_unknown'
    |   ok   no entity.*.*.state key is 'unknown' or 'unavailable' in any catalogue or icons.json; freeze_reason.unknown kept (#4740, dr-7)
    |   ok   every sensor (max-config) with °C/°F/K unit declares TEMPERATURE or TEMPERATURE_DELTA (#4740, #4471)
    |   ok   every stateful binary_sensor declares a state icon map in icons.json (#4740, #4474)
    |   ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton default tracks collector (#4740, #4473, #4366)
    |   ok   no two entities share a display name in any catalogue, and device_info.name follows entry.title (#4768, #4364, #4365)
    |   ok   a chosen entry title is shown as typed, and only the default title follows the language (#4365, D8-s2-01)
    | 
    | -- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
    |   ok   const.PLATFORMS is absent from production
    |   ok   __init__._LAZY_ATTRS is absent from production
    |   ok   __init__._lazy is absent from production
    |   ok   __init__.__getattr__ is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS is absent from production
    |   ok   climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat is absent from production
    |   ok   coordinator.HeatPumpOptimizerCoordinator.dhw_temperature is absent from production
    |   ok   pump_signals.PumpSignals.dhw is absent from production
    |   ok   climate entity keeps TURN_ON and TURN_OFF supported features
    | 
    | 12 of 3338 ENTITY CHECKS FAILED
```

### tests/golden.py (rc=1)
```

last 40 lines:
    | 
    |   /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all origin/main
    | 
    | ==========================================================================
    | DRIFT BASELINE CACHE MISS (no entry for this key) -- capturing origin/main from scratch
    |   key       b3e9a81df1d41e23280647ea240dc4f651415d3ed0d874ce7c24c7ff371a6b1b
    |   entry     /root/.cache/heatpump_optimizer/drift-baseline/b3e9a81df1d41e23280647ea240dc4f651415d3ed0d874ce7c24c7ff371a6b1b.json
    |     baseline_commit  2412abb61d4c
    |     baseline_tree    0e1a002a2b87
    |     cache_format     391552c099c1
    |     driver_sha256    29e6a4436cb4
    |     environment      6c0b911d7e89
    |     interpreter      2c0d5a52c59a
    |     mode             5cf7504d9781
    |     numeric_probe    554d2f4cd907
    |     numpy_build      706d9da04a53
    |     packages         bfa001fc65da
    |     platform         d18bc0c43a77
    |     sensitive        541346c5f2b4
    | ==========================================================================
    | STAMPED WITH CLAIMS: VERSION moves 11.0.6 ->
    | 11.0.7, so this tree is a release stamp, and a stamp moves no
    | fixture. tests/golden/claimed_drift.txt still claims
    |   away_setback, config_flow, cool_rainy_summer, coord_all_features,
    |   coord_dhw, coord_grid_fee, coord_minimal, coord_pv_forecast_sensor,
    |   coord_two_zone, dhw_cold_tank, everything_on, horizon_48h,
    |   shoulder_two_zone, start_above_band, summer_dhw_only,
    |   tariff_plus_two_zone, valve_storage, valve_storage_flat_prices,
    |   valve_storage_low_target, valve_storage_small_tank,
    |   valve_storage_smart_write, valve_upper_direct_slab,
    |   winter_two_zone_dhw, winter_two_zone_no_dhw, wood_coil,
    |   wood_two_tank, wood_two_tank_smart_write
    | 
    | Those claims describe the diff of the release being closed, not this
    | commit. Leaving them makes them the next branch's inherited list and
    | turns main red for whoever forks it next.
    | 
    | Empty the claim list (keep the '# claims-for:' line at
    | 11.0.7 and any '# may-drift:' lines). tools/release/stamp.py does
    | this for you, and stamping by hand is what this check exists to catch.
```

## Reds on base: the same, so that only new reds count

### base tests/entities.py (rc=1)
```
```

### base tests/golden.py (rc=1)
```
```

## end of record
