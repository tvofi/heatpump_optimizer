# RESULT: pinfast-cs1-5f298b3f-s1

head=5f298b3f2dbd50efe0baae95f06e044ea5a18a7f
main=e418c45ad1fb3ca828f1c48f082181d10790b838
shard=1/2
state=partial
written=16
survivors=0

18 site(s): 16 killed, 2 open, 0 crash only, 0 timed out, 0 skipped, 0 survived every driver. 16 min on 4 workers.

pinned   custom_components/heatpump_optimizer/away.py:404 GUARD_OFF -- killed by tests/features_actuation.py: every row of the matrix: the space writers write outside cooling and not in it (mode Cool and Cool + DHW), the null control rows (Heating, A
pinned   custom_components/heatpump_optimizer/coordinator.py:979 GUARD_OFF -- killed by tests/features_actuation.py: a valve takes a flow target, and its supply teaches the curve, from two zones on: two floors or two groups, not one group
pinned   custom_components/heatpump_optimizer/coordinator.py:4737 RETURN_DEL -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold
pinned   custom_components/heatpump_optimizer/coordinator.py:6872 BOOLOP -- killed by tests/features_actuation.py: every row of the matrix: the space writers write outside cooling and not in it (mode Cool and Cool + DHW), the null control rows (Heating, A
pinned   custom_components/heatpump_optimizer/coordinator.py:7884 RETURN_DEL -- killed by tests/features_actuation.py: with three groups the power guard, the space pump and a comfort pin each see the group under its own floor; a cold store no emitter heats as
pinned   custom_components/heatpump_optimizer/early_cutoff.py:192 GUARD_OFF -- killed by tests/features_actuation.py: a first group on another thermometer drops the old one at the next cycle
pinned   custom_components/heatpump_optimizer/early_cutoff.py:288 CLAMP_DROP -- killed by tests/features_actuation.py: the cut listens to the first group's target; any other heated group under its own target holds it, a store does not
pinned   custom_components/heatpump_optimizer/early_cutoff.py:299 BOOLOP -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold
pinned   custom_components/heatpump_optimizer/early_cutoff.py:323 GUARD_OFF -- killed by tests/features_actuation.py: the cut listens to the first group's target; any other heated group under its own target holds it, a store does not
pinned   custom_components/heatpump_optimizer/early_cutoff.py:325 CMP_BOUND -- killed by tests/features_actuation.py: the cut listens to the first group's target; any other heated group under its own target holds it, a store does not
pinned   custom_components/heatpump_optimizer/early_cutoff.py:325 RETURN_DEL -- killed by tests/features_actuation.py: the cut listens to the first group's target; any other heated group under its own target holds it, a store does not
pinned   custom_components/heatpump_optimizer/early_cutoff.py:356 GUARD_OFF -- killed by tests/features_actuation.py: null control: two floors without groups keep the house's one floor and the lower floor's own hold; the cut listens to the first group's targ
pinned   custom_components/heatpump_optimizer/inputs.py:1508 GUARD_OFF -- killed by tests/features_inputs.py: R11-D12-no-indoor-house: one real input read writes the house to the room and the upper floor; the climate entity's flag stays the indoor th
pinned   custom_components/heatpump_optimizer/manual_plan.py:299 BOOLOP -- killed by tests/features_actuation.py: with three groups the power guard, the space pump and a comfort pin each see the group under its own floor; a cold store no emitter heats as
pinned   custom_components/heatpump_optimizer/pump_schedule.py:95 CMP_BOUND -- killed by tests/features_actuation.py: a house without groups and one with three each have a floor for every heated zone, a standing loss and a cut-off threshold; with three group
pinned   custom_components/heatpump_optimizer/pump_schedule.py:98 GUARD_OFF -- killed by tests/features_actuation.py: null control: two floors without groups keep the house's one floor and the lower floor's own hold
OPEN custom_components/heatpump_optimizer/pump_schedule.py:132 CMP_BOUND -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 30 
OPEN custom_components/heatpump_optimizer/thermal_model.py:632 BOOLOP -- table's own verdict: undecided; crash: none; time limit: none; cannot judge: none; not run: 35 
UNCHANGED RUN RED tests/backtest.py: storage pays where the spread is wide, beyond any arm asymmetry  [typical +1.98 vs flat null +1.02 SEK/day at 750 L]

still running: custom_components/heatpump_optimizer/pump_schedule.py:132 CMP_BOUND tests/features_actuation.py for 0 min; custom_components/heatpump_optimizer/thermal_model.py:632 BOOLOP tests/features_actuation.py for 0 min; custom_components/heatpump_optimizer/pump_schedule.py:132 CMP_BOUND tests/guard_pins.py for 0 min; custom_components/heatpump_optimizer/thermal_model.py:632 BOOLOP tests/guard_pins.py for 0 min
VERDICT: INCOMPLETE
