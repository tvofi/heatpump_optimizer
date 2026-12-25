# RESULT: pinfast-cs1-5f298b3f-s2

head=5f298b3f2dbd50efe0baae95f06e044ea5a18a7f
main=e418c45ad1fb3ca828f1c48f082181d10790b838
shard=2/2
state=partial
written=15
survivors=0

18 site(s): 15 killed, 3 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 109 min on 4 workers.

pinned   custom_components/heatpump_optimizer/away.py:407 RETURN_DEL -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold
pinned   custom_components/heatpump_optimizer/coordinator.py:979 BOOLOP -- killed by tests/features_actuation.py: a valve takes a flow target, and its supply teaches the curve, from two zones on: two floors or two groups, not one group
pinned   custom_components/heatpump_optimizer/coordinator.py:2516 CMP_BOUND -- killed by tests/features_actuation.py: a what-if's coldest figure is the coldest of the heated groups, never the unheated store, and without groups of both floors and the room
pinned   custom_components/heatpump_optimizer/coordinator.py:4737 CLAMP_DROP -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold; the standing los
pinned   custom_components/heatpump_optimizer/coordinator.py:7884 CMP_BOUND -- killed by tests/features_actuation.py: with three groups the power guard, the space pump and a comfort pin each see the group under its own floor; a cold store no emitter heats as
pinned   custom_components/heatpump_optimizer/early_cutoff.py:211 RETURN_DEL -- killed by tests/features_actuation.py: the cut-off listens to the first group's own thermometer, with or without an indoor one, and to the indoor one where that group has none or 
pinned   custom_components/heatpump_optimizer/early_cutoff.py:288 RETURN_DEL -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold
pinned   custom_components/heatpump_optimizer/early_cutoff.py:328 RETURN_DEL -- killed by tests/features_actuation.py: null control: two floors without groups keep the house's one floor and the lower floor's own hold
pinned   custom_components/heatpump_optimizer/early_cutoff.py:356 BOOLOP -- killed by tests/features_actuation.py: null control: one group on the house's figures is the house without groups, for the rails and the cut; null control: two floors without grou
pinned   custom_components/heatpump_optimizer/inputs.py:1510 RETURN_DEL -- killed by tests/typing_ruler.py: errors did not grow; by_code[return] did not grow; the pinned census passed under HPO_TYPING_PYTHON
pinned   custom_components/heatpump_optimizer/manual_plan.py:299 CMP_BOUND -- killed by tests/features_actuation.py: with three groups the power guard, the space pump and a comfort pin each see the group under its own floor; a cold store no emitter heats as
pinned   custom_components/heatpump_optimizer/pump_schedule.py:93 GUARD_OFF -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold; with three group
pinned   custom_components/heatpump_optimizer/pump_schedule.py:100 RETURN_DEL -- killed by tests/features_actuation.py: the cooling hand-back: each armed space writer restored once to its baseline, the supply switch untouched, nothing at the next cooling pass,
pinned   custom_components/heatpump_optimizer/pump_schedule.py:132 GUARD_OFF -- killed by tests/features_actuation.py: with three groups the power guard, the space pump and a comfort pin each see the group under its own floor; a cold store no emitter heats as
pinned   custom_components/heatpump_optimizer/thermal_model.py:632 RETURN_DEL -- killed by tests/features_actuation.py: R11-D12-no-indoor-house: the cold rails read a stand-in house as unknown -- below -10 degC the lease hands space heat back, the space block 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:326 GUARD_OFF -- table's own verdict: killed by tests/features_surface.py; crash: {'tests/features_surface.py': "AttributeError: 'types.SimpleNamespace' object has no attribute 'lower_floor_temperature'. Did you mean: 'outdoor_temperature'?"}; time limit: none; cannot judge: ['tests/features.py']; not run: 10 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:328 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: ['tests/features.py']; not run: 10 
OPEN custom_components/heatpump_optimizer/early_cutoff.py:341 GUARD_OFF -- table's own verdict: killed by tests/features_actuation.py; crash: {'tests/features_actuation.py': "NameError: name 'room' is not defined", 'tests/features_surface.py': "NameError: name 'room' is not defined"}; time limit: none; cannot judge: ['tests/features.py']; not run: 11 
UNCHANGED RUN RED tests/backtest.py: storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]
UNCHANGED RUN RED tests/features.py: D16-s2-01 (note 10b) null control: with no tick queued the cycle writes the action cut at the solve (step 0's displace 2); the tick is what carries the newer step  [([], [('switch', 'turn_on', {'entit

still running: custom_components/heatpump_optimizer/early_cutoff.py:341 GUARD_OFF tests/finite_boundary.py for 3 min; custom_components/heatpump_optimizer/early_cutoff.py:326 GUARD_OFF tests/features_model.py for 3 min; custom_components/heatpump_optimizer/early_cutoff.py:328 CMP_BOUND tests/features_model.py for 3 min; custom_components/heatpump_optimizer/early_cutoff.py:341 GUARD_OFF tests/features_model.py for 1 min
VERDICT: INCOMPLETE
