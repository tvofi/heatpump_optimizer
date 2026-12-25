# batch D1 features_plan

head=66f87cfed2132e7a22e5eb67ac97433572ef3cfe
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
tree=d591570f47cb50583b579cc92b572aff9096327b

features_plan rc=0 seconds=847

## FAIL lines (with 3 lines after)

## last 40 lines of log
    |   ok   a month with hourly data but no settled hour books no scenario line, hours or eligible hours
    |   ok   the hourly backfill leaves alone a month that is missing, has no savings baseline, or is already done
    | 
    | -- One solve repeats neither a descent nor a COP column (D9-s1-01, D9-s1-02)
    |   ok   one solve runs each distinct descent once (D9-s1-01)
    |   ok   a solve computes a store temperature's COP column once, the plan unmoved (D9-s1-02)
    |   ok   neither a descent nor a COP column crosses a solve: a second solve at other prices is a fresh optimizer's (D9-s1-01)
    | 
    | -- #4724: away's unknown state, calendar return time and local comfort
    |   ok   #4724: a person or device tracker with no state reads unknown, never away
    |   ok   #4724: a calendar's return time is the first of end_time, end and next_event_end that parses; a later key never overrides it
    |   ok   #4724: comfort at a return is read on the home's clock: 06:30Z is day comfort in Stockholm
    |   ok   #4724 null control: with the home in UTC the same instant reads the night comfort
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
    | ALL 472 FEATURE CHECKS (PLAN SEAM) PASSED

VERDICT: PASS
