# State of fix-r13-one-engine-end

Base: handoff-wip/r13-step-kernel-wip at 31f409aaca (main 4989674191 is in it). When that branch moves (its review found a capped source taking heat from the colder circuit), merge it in and run again: r13_step_kernel_equal.py, guard_pins, features_model, mutation table.
Work: handoff-wip/r13-one-engine-end-wip.

Done
- One list: `SplitZone.air_c`, `house_slab_c`, `inputs_set`, `emitter_under_quarter`, `_group_node_temp`, `_circuit_heat_kw`, `zone_emitter_heat_kw`, `_state_tuples`, `_exchange_matrix`, `floor_kinds`, `setup_heat_share` gone; owners are `valve_store.zone_draws_kw`, `zone_groups.zone_readings`, `zone_groups.house_slabs`.
- Null control: r13_step_kernel_equal.py base against head, 0 of 76 houses move in step, batch, held, top, 0 of 28 capped and uncapped, 0 of 4 plans; a nudge of 1e-12 moves 76.
- Behaviour, each red at the base: a zone loss set to 0 keeps the measured loss of the house; a group's own night target gets the night allowance; an unknown key with an empty value is refused; a group without a thermometer is off and not frozen; first emitter figure and learner loss of groups beside two floors; battery view and tank memory of groups; weather no longer copied per hot-water trajectory.
- Checks added: the zone walk's input (spy), zones saved by the form through one real plan and one cycle.

Next
- full suites, archscore, mypy, closures, pins, prepr, BODY.md, handoff.

Ruled out
- Removing `ZoneActuationSlot` again: design/r13-per-room-r5 needs it stored (its decision C1), and two checks keep a stored one.
- Repairing the wrong house level of zone groups behind a valve here: measured 1.20 and 1.51 of the true level at the nameplate conductance, 1.03 and 1.00 at the emitters' first figure, 1.00 without a valve. The cause is the nameplate, which R13-EMITTER-KNOWN replaces.
- An own night allowance for a zone that follows the house's night: kept as the night-minimum branch decided.
