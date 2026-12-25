# RESULT: pinfast-c-79676ccd-last

head=79676ccdc0c1c6ec6f6a15619e385ca2af0e18e9
main=ba761dca0eb1a6d86cfaad6dbaa9696eb397ae89
shard=1/1
state=partial
written=67
survivors=0

78 site(s): 73 killed, 5 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 9 min on 4 workers.

pinned   custom_components/heatpump_optimizer/config_flow.py:785 GUARD_OFF -- killed by tests/features_inputs.py: a figure off its field's grid is moved to it; one that is the declared value, or has no grid, stays
pinned   custom_components/heatpump_optimizer/coordinator.py:1097 GUARD_OFF -- killed by tests/features_cycle.py: no interval is settled without a prediction, its time, an opening state and time, or over a gap or no time at all; the half hour a predictio
pinned   custom_components/heatpump_optimizer/coordinator.py:2827 BOOLOP -- killed by tests/features_inputs.py: MODE_ENTITY fee unavailable/stale returns None for fee, price, and view; _input_health tracks the slot; rules mode and live 0.40 remain fini
pinned   custom_components/heatpump_optimizer/coordinator.py:2827 GUARD_OFF -- killed by tests/features_inputs.py: MODE_ENTITY fee unavailable/stale returns None for fee, price, and view; _input_health tracks the slot; rules mode and live 0.40 remain fini
pinned   custom_components/heatpump_optimizer/coordinator.py:8192 GUARD_OFF -- killed by tests/features_cycle.py: a gap in the heartbeat starts the staggered recovery; a short one, and none told, does not
pinned   custom_components/heatpump_optimizer/coordinator.py:9114 GUARD_OFF -- killed by tests/features_inputs.py: while a room source releases, the lead-time settlement (accounted) and the defrost settlement (excluded) still run
pinned   custom_components/heatpump_optimizer/coordinator.py:9134 BOOLOP -- killed by tests/features_cycle.py: an interval no meter read has no actual cost; a metered one costs its energy at the interval's price
pinned   custom_components/heatpump_optimizer/dhw_charges.py:128 CLAMP_DROP -- killed by tests/features_cycle.py: a step pays the extra price of refilling at the cheapest hour within six that has room for it
pinned   custom_components/heatpump_optimizer/duty_legs.py:415 CONST -- killed by tests/features_cycle.py: a plan with unserved heating is solved again without it, at most three times, and one without is kept as it is
pinned   custom_components/heatpump_optimizer/duty_legs.py:429 GUARD_OFF -- killed by tests/features_cycle.py: a plan with unserved heating is solved again without it, at most three times, and one without is kept as it is
pinned   custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND -- killed by tests/features_cycle.py: a hot-water leg runs its minimum before the pump changes over and yields at that minute; a clock set back keeps nothing
pinned   custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND -- killed by tests/features_cycle.py: a hot-water leg runs its minimum before the pump changes over and yields at that minute; a clock set back keeps nothing
pinned   custom_components/heatpump_optimizer/duty_switch.py:801 CMP_BOUND -- killed by tests/features_cycle.py: the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps
pinned   custom_components/heatpump_optimizer/duty_switch.py:802 CMP_BOUND -- killed by tests/features_cycle.py: the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps
pinned   custom_components/heatpump_optimizer/duty_switch.py:802 GUARD_OFF -- killed by tests/features_cycle.py: the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps
pinned   custom_components/heatpump_optimizer/duty_switch.py:804 CLAMP_DROP -- killed by tests/features_cycle.py: the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps
pinned   custom_components/heatpump_optimizer/duty_switch.py:804 CLAMP_DROP -- killed by tests/features_cycle.py: the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps
pinned   custom_components/heatpump_optimizer/duty_switch.py:804 RETURN_DEL -- killed by tests/features_cycle.py: the minutes the plan keeps a duty are counted to the next leg that ends it, idle time with it, over the steps
pinned   custom_components/heatpump_optimizer/external_heat.py:295 CMP_BOUND -- killed by tests/features_inputs.py: wood provenance: account_provenance credits the coupling over an interval within one hour, the hour itself inside; an anchor at the same ins
pinned   custom_components/heatpump_optimizer/external_heat.py:295 CMP_BOUND -- killed by tests/features_inputs.py: wood provenance: account_provenance credits the coupling over an interval within one hour, the hour itself inside; an anchor at the same ins
pinned   custom_components/heatpump_optimizer/external_heat.py:295 GUARD_OFF -- killed by tests/features_inputs.py: D6-s1-88: joined tanks credit the pump's heat over a cycle five seconds past its interval at every interval, so it is no longer booked as fi
pinned   custom_components/heatpump_optimizer/external_heat.py:299 GUARD_OFF -- killed by tests/features_inputs.py: R11-D12-no-indoor-house: one real input read writes the house to the room and the upper floor; the climate entity's flag stays the indoor th
pinned   custom_components/heatpump_optimizer/external_heat.py:310 BOOLOP -- killed by tests/features_inputs.py: wood provenance (d): fading, joined, pump heat into the wood tank while it is debited: the booking is below the f = 1 one and sums to the fi
pinned   custom_components/heatpump_optimizer/external_heat.py:310 GUARD_OFF -- killed by tests/features_inputs.py: wood provenance: a joined plant keeps its split through one cycle without any one of the four readings, and credits again after it (D14-s3-9
pinned   custom_components/heatpump_optimizer/external_heat.py:602 GUARD_OFF -- killed by tests/features_inputs.py: external heat: a clock set back 60 minutes restarts the fade at full confidence, never above it, and it ends one window later (D1-s2-10); nu
pinned   custom_components/heatpump_optimizer/fabric_learning.py:99 CONST -- killed by tests/features_cycle.py: a room up to 1 K off its forecast teaches the heat loss, one further off either way does not; the lower floor's loss follows its own tempera
pinned   custom_components/heatpump_optimizer/fabric_learning.py:116 RETURN_DEL -- killed by tests/features_cycle.py: a room up to 1 K off its forecast teaches the heat loss, one further off either way does not; the lower floor's loss follows its own tempera
pinned   custom_components/heatpump_optimizer/fabric_learning.py:330 CMP_BOUND -- killed by tests/features_cycle.py: the joint fit folds an interval only after one that opened before it and no more than a cycle and a quarter back
pinned   custom_components/heatpump_optimizer/fabric_learning.py:330 CMP_BOUND -- killed by tests/features_cycle.py: the joint fit folds an interval only after one that opened before it and no more than a cycle and a quarter back
pinned   custom_components/heatpump_optimizer/fabric_learning.py:330 GUARD_OFF -- killed by tests/features_cycle.py: the joint fit folds an interval only after one that opened before it and no more than a cycle and a quarter back
pinned   custom_components/heatpump_optimizer/fabric_learning.py:344 GUARD_OFF -- killed by tests/features_cycle.py: the joint fit needs 192 samples and an outdoor swing, and then reads the house's loss and its gains
pinned   custom_components/heatpump_optimizer/fabric_learning.py:396 GUARD_OFF -- killed by tests/features_cycle.py: an hour with its own fit moves to it, one without moves with the level, and neither leaves the gains' bounds
pinned   custom_components/heatpump_optimizer/fd_gradient.py:36 GUARD_OFF -- killed by tests/features_cycle.py: a descent is run once for one objective, start and bound arguments, each caller with an answer of its own; without a batch each time
pinned   custom_components/heatpump_optimizer/ledger.py:301 BOOLOP -- killed by tests/features_cycle.py: a price known at capture is what the interval pays, whatever is quoted at settlement
pinned   custom_components/heatpump_optimizer/ledger.py:301 GUARD_OFF -- killed by tests/features_cycle.py: null control: the same interval without a price at capture pays that quote; a price unpublished at capture is read at settlement
pinned   custom_components/heatpump_optimizer/ledger.py:905 CMP_BOUND -- killed by tests/features_cycle.py: a quarter the sun covers whole buys nothing and books no grid fee; half covered it pays the fee on the other half
pinned   custom_components/heatpump_optimizer/ledger.py:913 GUARD_OFF -- killed by tests/features_cycle.py: an interval still unpriced takes its kWh and no cost
pinned   custom_components/heatpump_optimizer/ledger.py:1052 GUARD_OFF -- killed by tests/features_cycle.py: a solar reason explains the covered share alone, only where a cover was read, and an undrawn channel nothing
pinned   custom_components/heatpump_optimizer/off_restore.py:291 GUARD_OFF -- killed by tests/features_cycle.py: a key stays marked as written until its last writer is done, and not after
pinned   custom_components/heatpump_optimizer/optimizer.py:745 GUARD_OFF -- killed by tests/features_cycle.py: an engaged solve plans the served heating as runs, and keeps it served where that fails; any other descends from it
pinned   custom_components/heatpump_optimizer/optimizer.py:747 RETURN_DEL -- killed by tests/features_cycle.py: an engaged solve plans the served heating as runs, and keeps it served where that fails; any other descends from it
pinned   custom_components/heatpump_optimizer/optimizer.py:1563 BOOLOP -- killed by tests/features_cycle.py: a run's answer is shared only where it takes its gradient from the batch and its objective is a solve's own
pinned   custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND -- killed by tests/features_cycle.py: hot water is planned again where it shares a step with heating at a part-load derate, both over a millionth of a kW
pinned   custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND -- killed by tests/features_cycle.py: hot water is planned again where it shares a step with heating at a part-load derate, both over a millionth of a kW
pinned   custom_components/heatpump_optimizer/plan_slots.py:33 CLAMP_DROP -- killed by tests/features_cycle.py: #4398: a cycle runs the hand-back exactly once, from its actuation where that ran and from the finally where the plan overlay raised before 
pinned   custom_components/heatpump_optimizer/process_plant.py:222 BOOLOP -- killed by tests/features_cycle.py: a floor that is not drawn stands on the first zone drawn, a lower one on the second where there is one
pinned   custom_components/heatpump_optimizer/process_plant.py:222 CMP_BOUND -- killed by tests/features_cycle.py: a floor that is not drawn stands on the first zone drawn, a lower one on the second where there is one
pinned   custom_components/heatpump_optimizer/pv.py:126 GUARD_OFF -- killed by tests/features_cycle.py: an interval no meter read has no actual cost; a metered one costs its energy at the interval's price; the surplus at an instant is its own q
pinned   custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND -- killed by tests/features_cycle.py: the surplus at an instant is its own quarter's, and none before the series, after it, without one or without panels
pinned   custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND -- killed by tests/features_cycle.py: the surplus at an instant is its own quarter's, and none before the series, after it, without one or without panels
pinned   custom_components/heatpump_optimizer/pv.py:153 CLAMP_DROP -- killed by tests/features_cycle.py: one hour over surpluses 0, 1, 2, 3 kW books what its four quarters book; a quarter the sun covers whole buys nothing and books no grid fee; 
pinned   custom_components/heatpump_optimizer/scenario_savings.py:599 CMP_BOUND -- killed by tests/features_cycle.py: a month's backfilled totals are spread over its priced hours and cost their rates; hours of nothing cost nothing
pinned   custom_components/heatpump_optimizer/slab_seed.py:128 BOOLOP -- killed by tests/features_cycle.py: the slab a stopped house starts from is its slab groups' where they have been stepped, else the house's own
pinned   custom_components/heatpump_optimizer/sysid.py:1730 GUARD_OFF -- killed by tests/features_cycle.py: a sweep's first level counts from its first command, the next follows a cycle later, and the last one stands; a sweep holds each level for a
pinned   custom_components/heatpump_optimizer/thermal_model.py:273 GUARD_OFF -- killed by tests/features_cycle.py: a house whose groups changed starts their learned ratios again, and no group's air or slab weighs nothing; a batch over a house of two group
pinned   custom_components/heatpump_optimizer/thermal_model.py:2113 GUARD_OFF -- killed by tests/features_cycle.py: a step's measured heat stands for the pump's in a house of groups, and a second source never cools a tank
pinned   custom_components/heatpump_optimizer/thermal_model.py:4059 GUARD_OFF -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share
pinned   custom_components/heatpump_optimizer/thermal_model.py:4064 RETURN_DEL -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share
pinned   custom_components/heatpump_optimizer/valve_store.py:167 GUARD_OFF -- killed by tests/features_cycle.py: the pump's heat into the wood tank is a figure where the tanks are joined and all three are read, else none
pinned   custom_components/heatpump_optimizer/valve_store.py:464 GUARD_OFF -- killed by tests/features_cycle.py: the settled house behind its valve holds a temperature for each group
pinned   custom_components/heatpump_optimizer/valve_store.py:988 GUARD_OFF -- killed by tests/features_cycle.py: two floors behind a valve draw from the buffer's own capacity where none is handed in
pinned   custom_components/heatpump_optimizer/valve_store.py:1038 CMP_BOUND -- killed by tests/features_cycle.py: two floors draw what their circuits ask, at most what the tank holds over them, and nothing from one that holds none
pinned   custom_components/heatpump_optimizer/valve_store.py:1262 GUARD_OFF -- killed by tests/features_cycle.py: a second source in series lifts what a cool tank leaves short of the curve, and nothing over a hot one
pinned   custom_components/heatpump_optimizer/valve_store.py:1270 RETURN_DEL -- killed by tests/features_cycle.py: a second source in series lifts what a cool tank leaves short of the curve, and nothing over a hot one
pinned   custom_components/heatpump_optimizer/valve_store.py:1273 CLAMP_DROP -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share; one schedule of that house i
pinned   custom_components/heatpump_optimizer/zone_groups.py:417 RETURN_DEL -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share; one schedule of that house i
pinned   custom_components/heatpump_optimizer/zone_groups.py:463 CLAMP_DROP -- killed by tests/features_cycle.py: the house's two floors are the first two groups, the only one twice
pinned   custom_components/heatpump_optimizer/zone_groups.py:464 CMP_BOUND -- killed by tests/features_cycle.py: the house's air is its groups' by floor area and its slab its slabs'; a house without a slab has none
pinned   custom_components/heatpump_optimizer/zone_physics.py:177 CLAMP_DROP -- killed by tests/features_cycle.py: a horizon's heat from outside the pump counts from zero up
pinned   custom_components/heatpump_optimizer/zone_physics.py:216 GUARD_OFF -- killed by tests/features_cycle.py: without a valve a metered step's heat arrives whole, and a planned one's up to what the circuits can pass at their hottest
pinned   custom_components/heatpump_optimizer/zone_physics.py:246 GUARD_OFF -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share; one schedule of that house i
pinned   custom_components/heatpump_optimizer/zone_physics.py:273 GUARD_OFF -- killed by tests/features_cycle.py: a batch over a house of two groups gives each group its own air and slab, and heat warms the buffer they share; one schedule of that house i
pinned   custom_components/heatpump_optimizer/zone_physics.py:276 GUARD_OFF -- killed by tests/features_cycle.py: a stove's heat handed in per group stays in its group; handed in for other rooms it spreads by floor area
OPEN custom_components/heatpump_optimizer/valve_store.py:902 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 32 
OPEN custom_components/heatpump_optimizer/valve_store.py:905 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/valve_store.py:937 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/valve_store.py:941 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 
OPEN custom_components/heatpump_optimizer/valve_store.py:943 CLAMP_DROP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/entities.py']; not run: 33 

still running: custom_components/heatpump_optimizer/valve_store.py:902 CMP_BOUND tests/features_model.py for 1 min; custom_components/heatpump_optimizer/valve_store.py:905 CLAMP_DROP tests/features_model.py for 1 min; custom_components/heatpump_optimizer/valve_store.py:937 CMP_BOUND tests/features_model.py for 1 min; custom_components/heatpump_optimizer/valve_store.py:941 CLAMP_DROP tests/features_model.py for 0 min
VERDICT: INCOMPLETE
