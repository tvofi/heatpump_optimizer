head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
features_plan rc=0 seconds=883
features_surface rc=0 seconds=97
features_actuation NOT-RUN-YET
features_inputs NOT-RUN-YET
features_cycle NOT-RUN-YET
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
VERDICT: INCOMPLETE
