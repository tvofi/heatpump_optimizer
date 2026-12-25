# RESULT: pinfast-c-38f1c4ed-cyc

head=38f1c4ed4c3965ea92d32c08443f5b5b69b72736
main=ba761dca0eb1a6d86cfaad6dbaa9696eb397ae89
shard=1/1
state=partial
written=72
survivors=0

101 site(s): 79 killed, 22 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 6 min on 4 workers.

pinned   custom_components/heatpump_optimizer/const.py:1621 BOOLOP -- killed by tests/features_cycle.py: a number that is typed as one is read, a truth value and a text are not
pinned   custom_components/heatpump_optimizer/coordinator.py:1097 CMP_BOUND -- killed by tests/features_cycle.py: no interval is settled without a prediction, its time, an opening state and time, or over a gap or no time at all
pinned   custom_components/heatpump_optimizer/coordinator.py:1097 GUARD_OFF -- killed by tests/features_cycle.py: no interval is settled without a prediction, its time, an opening state and time, or over a gap or no time at all; the half hour a predictio
pinned   custom_components/heatpump_optimizer/coordinator.py:1278 RETURN_DEL -- killed by tests/features_cycle.py: the lower floor's loss follows its own temperature, and only an interval that may teach moves it
pinned   custom_components/heatpump_optimizer/coordinator.py:1289 GUARD_OFF -- killed by tests/features_cycle.py: the lower floor's loss follows its own temperature, and only an interval that may teach moves it
pinned   custom_components/heatpump_optimizer/coordinator.py:8192 GUARD_OFF -- killed by tests/features_cycle.py: a gap in the heartbeat starts the staggered recovery; a short one, and none told, does not
pinned   custom_components/heatpump_optimizer/coordinator.py:9134 BOOLOP -- killed by tests/features_cycle.py: an interval no meter read has no actual cost; a metered one costs its energy at the interval's price
pinned   custom_components/heatpump_optimizer/coordinator.py:9317 GUARD_OFF -- killed by tests/features_cycle.py: the next reading is compared with the plan at the end of the interval: at least one step on, and with none in an experiment's shorter interv
pinned   custom_components/heatpump_optimizer/dhw_charges.py:128 CLAMP_DROP -- killed by tests/features_cycle.py: a step pays the extra price of refilling at the cheapest hour within six that has room for it
pinned   custom_components/heatpump_optimizer/dhw_charges.py:161 CMP_BOUND -- killed by tests/features_cycle.py: a hot-water run takes four fifths of the pump, at least its minimum where that is under its top, and never none
pinned   custom_components/heatpump_optimizer/dhw_charges.py:190 GUARD_OFF -- killed by tests/features_cycle.py: the COP over the day at a tank temperature is asked once for each temperature and answers the same again
pinned   custom_components/heatpump_optimizer/duty_legs.py:415 CONST -- killed by tests/features_cycle.py: a plan with unserved heating is solved again without it, at most three times, and one without is kept as it is
pinned   custom_components/heatpump_optimizer/duty_legs.py:429 GUARD_OFF -- killed by tests/features_cycle.py: a plan with unserved heating is solved again without it, at most three times, and one without is kept as it is
pinned   custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND -- killed by tests/features_cycle.py: a hot-water leg runs its minimum before the pump changes over and yields at that minute; a clock set back keeps nothing
pinned   custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND -- killed by tests/features_cycle.py: a hot-water leg runs its minimum before the pump changes over and yields at that minute; a clock set back keeps nothing
pinned   custom_components/heatpump_optimizer/duty_switch.py:760 GUARD_OFF -- killed by tests/features_cycle.py: a hot-water leg runs its minimum before the pump changes over and yields at that minute; a clock set back keeps nothing
pinned   custom_components/heatpump_optimizer/duty_switch.py:801 CMP_BOUND -- killed by tests/features_cycle.py: the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps
pinned   custom_components/heatpump_optimizer/duty_switch.py:802 GUARD_OFF -- killed by tests/features_cycle.py: the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps
pinned   custom_components/heatpump_optimizer/duty_switch.py:804 CLAMP_DROP -- killed by tests/features_cycle.py: the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps
pinned   custom_components/heatpump_optimizer/duty_switch.py:804 RETURN_DEL -- killed by tests/features_cycle.py: the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps
pinned   custom_components/heatpump_optimizer/early_cutoff.py:213 CLAMP_DROP -- killed by tests/features_cycle.py: a cut pump may start again when its off time is up, at that minute; a cut stamped ahead of the clock counts from now
pinned   custom_components/heatpump_optimizer/external_heat.py:602 GUARD_OFF -- killed by tests/features_cycle.py: a fire's trace fades over its window; with the clock set back the fade starts again and is never over 1
pinned   custom_components/heatpump_optimizer/fabric_learning.py:96 CONST -- killed by tests/features_cycle.py: a floor teaches its loss from 6 K over the outdoor air on, in the dark only
pinned   custom_components/heatpump_optimizer/fabric_learning.py:99 CONST -- killed by tests/features_cycle.py: a room up to 1 K off its forecast teaches the heat loss, one further off either way does not; the lower floor's loss follows its own tempera
pinned   custom_components/heatpump_optimizer/fabric_learning.py:109 CMP_BOUND -- killed by tests/features_cycle.py: a room up to 1 K off its forecast teaches the heat loss, one further off either way does not
pinned   custom_components/heatpump_optimizer/fabric_learning.py:109 GUARD_OFF -- killed by tests/features_cycle.py: a room up to 1 K off its forecast teaches the heat loss, one further off either way does not; the lower floor's loss follows its own tempera
pinned   custom_components/heatpump_optimizer/fabric_learning.py:116 RETURN_DEL -- killed by tests/features_cycle.py: a room up to 1 K off its forecast teaches the heat loss, one further off either way does not; the lower floor's loss follows its own tempera
pinned   custom_components/heatpump_optimizer/fabric_learning.py:330 CMP_BOUND -- killed by tests/features_cycle.py: the joint fit folds an interval only after one that opened before it and no more than a cycle and a quarter back
pinned   custom_components/heatpump_optimizer/fabric_learning.py:330 CMP_BOUND -- killed by tests/features_cycle.py: the joint fit folds an interval only after one that opened before it and no more than a cycle and a quarter back
pinned   custom_components/heatpump_optimizer/fabric_learning.py:344 CMP_BOUND -- killed by tests/features_cycle.py: the joint fit needs 192 samples and an outdoor swing, and then reads the house's loss and its gains
pinned   custom_components/heatpump_optimizer/fabric_learning.py:344 GUARD_OFF -- killed by tests/features_cycle.py: the joint fit needs 192 samples and an outdoor swing, and then reads the house's loss and its gains
pinned   custom_components/heatpump_optimizer/fabric_learning.py:396 GUARD_OFF -- killed by tests/features_cycle.py: an hour with its own fit moves to it, one without moves with the level, and neither leaves the gains' bounds
pinned   custom_components/heatpump_optimizer/fabric_learning.py:405 CLAMP_DROP -- killed by tests/features_cycle.py: an hour with its own fit moves to it, one without moves with the level, and neither leaves the gains' bounds
pinned   custom_components/heatpump_optimizer/fd_gradient.py:36 GUARD_OFF -- killed by tests/features_cycle.py: a descent is run once for one objective, start and bound arguments, each caller with an answer of its own; without a batch each time
pinned   custom_components/heatpump_optimizer/flow_lift.py:193 CMP_BOUND -- killed by tests/features_cycle.py: the supply teaches the charge's lead from 0 K to the highest supply, both included, and never from under the store
pinned   custom_components/heatpump_optimizer/flow_lift.py:193 CMP_BOUND -- killed by tests/features_cycle.py: the supply teaches the charge's lead from 0 K to the highest supply, both included, and never from under the store
pinned   custom_components/heatpump_optimizer/flow_lift.py:269 CMP_BOUND -- killed by tests/features_cycle.py: the wood tank's rate is read over up to the longest gap, that gap included, and never over none
pinned   custom_components/heatpump_optimizer/flow_lift.py:269 CMP_BOUND -- killed by tests/features_cycle.py: the wood tank's rate is read over up to the longest gap, that gap included, and never over none
pinned   custom_components/heatpump_optimizer/ledger.py:301 BOOLOP -- killed by tests/features_cycle.py: a price known at capture is what the interval pays, whatever is quoted at settlement
pinned   custom_components/heatpump_optimizer/ledger.py:301 GUARD_OFF -- killed by tests/features_cycle.py: null control: the same interval without a price at capture pays that quote; a price unpublished at capture is read at settlement
pinned   custom_components/heatpump_optimizer/ledger.py:905 CMP_BOUND -- killed by tests/features_cycle.py: a quarter the sun covers whole buys nothing and books no grid fee; half covered it pays the fee on the other half
pinned   custom_components/heatpump_optimizer/ledger.py:913 GUARD_OFF -- killed by tests/features_cycle.py: an interval still unpriced takes its kWh and no cost
pinned   custom_components/heatpump_optimizer/ledger.py:1052 GUARD_OFF -- killed by tests/features_cycle.py: a solar reason explains the covered share alone, only where a cover was read, and an undrawn channel nothing
pinned   custom_components/heatpump_optimizer/off_restore.py:291 GUARD_OFF -- killed by tests/features_cycle.py: a key stays marked as written until its last writer is done, and not after
pinned   custom_components/heatpump_optimizer/plan_slots.py:33 CLAMP_DROP -- killed by tests/features_cycle.py: #4398: a cycle runs the hand-back exactly once, from its actuation where that ran and from the finally where the plan overlay raised before 
pinned   custom_components/heatpump_optimizer/process_plant.py:222 BOOLOP -- killed by tests/features_cycle.py: a floor that is not drawn stands on the first zone drawn, a lower one on the second where there is one
pinned   custom_components/heatpump_optimizer/process_plant.py:222 CMP_BOUND -- killed by tests/features_cycle.py: a floor that is not drawn stands on the first zone drawn, a lower one on the second where there is one
pinned   custom_components/heatpump_optimizer/pv.py:126 GUARD_OFF -- killed by tests/features_cycle.py: an interval no meter read has no actual cost; a metered one costs its energy at the interval's price; the surplus at an instant is its own q
pinned   custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND -- killed by tests/features_cycle.py: the surplus at an instant is its own quarter's, and none before the series, after it, without one or without panels
pinned   custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND -- killed by tests/features_cycle.py: the surplus at an instant is its own quarter's, and none before the series, after it, without one or without panels
pinned   custom_components/heatpump_optimizer/pv.py:153 CLAMP_DROP -- killed by tests/features_cycle.py: one hour over surpluses 0, 1, 2, 3 kW books what its four quarters book; a quarter the sun covers whole buys nothing and books no grid fee; 
pinned   custom_components/heatpump_optimizer/scenario_savings.py:599 CMP_BOUND -- killed by tests/features_cycle.py: a month's backfilled totals are spread over its priced hours and cost their rates; hours of nothing cost nothing
pinned   custom_components/heatpump_optimizer/slab_seed.py:128 BOOLOP -- killed by tests/features_cycle.py: the slab a stopped house starts from is its slab groups' where they have been stepped, else the house's own
pinned   custom_components/heatpump_optimizer/sysid.py:1486 CMP_BOUND -- killed by tests/features_cycle.py: a fit waits out its days from the last run, a run stamped now included, and not one stamped ahead
pinned   custom_components/heatpump_optimizer/sysid.py:1486 CMP_BOUND -- killed by tests/features_cycle.py: a fit waits out its days from the last run, a run stamped now included, and not one stamped ahead
pinned   custom_components/heatpump_optimizer/sysid.py:1641 CMP_BOUND -- killed by tests/features_cycle.py: a probe or a sweep is refused with a cycle too few of cheap night left, and not with just enough
pinned   custom_components/heatpump_optimizer/sysid.py:1642 RETURN_DEL -- killed by tests/features_cycle.py: a probe or a sweep is refused with a cycle too few of cheap night left, and not with just enough
pinned   custom_components/heatpump_optimizer/sysid.py:1686 CMP_BOUND -- killed by tests/features_cycle.py: a probe steps no longer than the cheap night left or its own setting, and is called off a cycle short of the least
pinned   custom_components/heatpump_optimizer/sysid.py:1730 GUARD_OFF -- killed by tests/features_cycle.py: a sweep's first level counts from its first command, the next follows a cycle later, and the last one stands; a sweep holds each level for a
pinned   custom_components/heatpump_optimizer/thermal_model.py:273 GUARD_OFF -- killed by tests/features_cycle.py: a house whose groups changed starts their learned ratios again, and no group's air or slab weighs nothing; a batch over a house of two group
pinned   custom_components/heatpump_optimizer/thermal_model.py:2113 GUARD_OFF -- killed by tests/features_cycle.py: a step's measured heat stands for the pump's in a house of groups, and a second source never cools a tank
pinned   custom_components/heatpump_optimizer/thermal_model.py:3205 GUARD_OFF -- killed by tests/features_cycle.py: a house whose groups lose more asks hotter water of its valve, and one whose rooms get heat of their own cooler
pinned   custom_components/heatpump_optimizer/thermal_model.py:4059 GUARD_OFF -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share
pinned   custom_components/heatpump_optimizer/thermal_model.py:4064 RETURN_DEL -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share
pinned   custom_components/heatpump_optimizer/valve_store.py:167 GUARD_OFF -- killed by tests/features_cycle.py: the pump's heat into the wood tank is a figure where the tanks are joined and all three are read, else none
pinned   custom_components/heatpump_optimizer/valve_store.py:381 GUARD_OFF -- killed by tests/features_cycle.py: a house of groups draws a circuit for each group, one round the valve at the tank's own temperature
pinned   custom_components/heatpump_optimizer/valve_store.py:464 GUARD_OFF -- killed by tests/features_cycle.py: the settled house behind its valve holds a temperature for each group
pinned   custom_components/heatpump_optimizer/valve_store.py:635 GUARD_OFF -- killed by tests/features_cycle.py: the plant's layout follows its valve, its wood tank and how many zones it has, groups counted where there are any; a circuit bypasses the va
pinned   custom_components/heatpump_optimizer/valve_store.py:988 GUARD_OFF -- killed by tests/features_cycle.py: two floors behind a valve draw from the buffer's own capacity where none is handed in
pinned   custom_components/heatpump_optimizer/valve_store.py:1038 CMP_BOUND -- killed by tests/features_cycle.py: two floors draw what their circuits ask, at most what the tank holds over them, and nothing from one that holds none
pinned   custom_components/heatpump_optimizer/valve_store.py:1273 CLAMP_DROP -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share; one schedule of that house i
pinned   custom_components/heatpump_optimizer/zone_groups.py:417 RETURN_DEL -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share; one schedule of that house i
pinned   custom_components/heatpump_optimizer/zone_groups.py:464 CMP_BOUND -- killed by tests/features_cycle.py: the house's air is its groups' by floor area and its slab its slabs'; a house without a slab has none
pinned   custom_components/heatpump_optimizer/zone_learning.py:51 RETURN_DEL -- killed by tests/features_cycle.py: the lower floor learns a ratio of its own only where the house has two floors and that floor a thermometer; a floor teaches its loss from 6 
pinned   custom_components/heatpump_optimizer/zone_learning.py:62 CMP_BOUND -- killed by tests/features_cycle.py: a floor teaches its loss from 6 K over the outdoor air on, in the dark only
pinned   custom_components/heatpump_optimizer/zone_physics.py:177 CLAMP_DROP -- killed by tests/features_cycle.py: a horizon's heat from outside the pump counts from zero up
pinned   custom_components/heatpump_optimizer/zone_physics.py:246 GUARD_OFF -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share; one schedule of that house i
pinned   custom_components/heatpump_optimizer/zone_physics.py:273 GUARD_OFF -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share; one schedule of that house i
pinned   custom_components/heatpump_optimizer/zone_physics.py:276 GUARD_OFF -- killed by tests/features_cycle.py: a stove's heat handed in per group stays in its group; handed in for other rooms it spreads by floor area
OPEN custom_components/heatpump_optimizer/config_flow.py:785 GUARD_OFF -- table's own verdict: killed by tests/config_flow_steps.py; crash: {'tests/config_flow_steps.py': "TypeError: unsupported operand type(s) for /: 'float' and 'NoneType'", 'tests/assistant.py': "TypeError: unsupported operand type(s) for /: 'float' and 'NoneType'"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 19 
OPEN custom_components/heatpump_optimizer/duty_switch.py:802 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/duty_switch.py:804 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/fabric_learning.py:330 GUARD_OFF -- table's own verdict: killed by tests/features_cycle.py; crash: {'tests/features_cycle.py': "TypeError: 'NoneType' object is not subscriptable"}; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/optimizer.py:745 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/optimizer.py:747 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/optimizer.py:1563 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 30 
OPEN custom_components/heatpump_optimizer/scenario_offer.py:621 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 28 
OPEN custom_components/heatpump_optimizer/sysid.py:1191 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 27 
OPEN custom_components/heatpump_optimizer/valve_store.py:902 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/valve_store.py:905 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/valve_store.py:937 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/valve_store.py:941 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/valve_store.py:943 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/valve_store.py:1262 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/valve_store.py:1270 RETURN_DEL -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/valve_store.py:1272 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_groups.py:463 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_physics.py:134 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/zone_physics.py:216 GUARD_OFF -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 

still running: custom_components/heatpump_optimizer/scenario_offer.py:621 GUARD_OFF tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/zone_groups.py:463 CLAMP_DROP tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/valve_store.py:1270 RETURN_DEL tests/features_surface.py for 1 min; custom_components/heatpump_optimizer/config_flow.py:785 GUARD_OFF tests/features_surface.py for 0 min
VERDICT: INCOMPLETE
