# State of fix-r13-one-engine-end

Work: handoff-wip/r13-one-engine-end-wip. Base: handoff-wip/r13-step-kernel-wip at 4f22da566f, merged in; main 4989674191 is in it.

Done
- One list for the learner, the quarter rule, the valve's draw and the slabs; the special cases named in BODY.md are gone.
- Repairs of houses with zone groups, each red at the base: BODY.md's table.
- Live review F1 (learned emitter strengths lost at the update): repaired by leaving the strengths' unit alone; the reviewer's probe keeps 0.11 and 0.14 kW/K in all four houses.
- F2 and F3 (the written flow's limit and the first day's heat read the zones), F4 (the body names the houses whose plan moves) and F5 (house_plant.py and a harness asked valve_store.py for a name that left it): done.
- Measured again after the last merge of the base: r13_step_kernel_equal.py (0 of 76 houses move), guard_pins. Measured before it, at 3e0d30ef30: the first half of the scoped gate (features.py, arch_score, env_drift, card, optimality and others, all green), prepr rc 0.
- 87 mutation rows of deleted lines retired, every new site pinned.

Next
- the scoped list at 3f95b09278 is running; then prepr, step time, handoff to handoff/r13-one-engine-end. Code is final unless a suite finds something.

Ruled out
- Removing `ZoneActuationSlot` again: the approved design r13-per-room-r5 needs it stored (its decision C1), and two checks keep a stored one.
- A new first emitter figure for groups beside two floors here: it is the unit of what a house has learned. R13-EMITTER-KNOWN changes it and converts the samples.
- Repairing the wrong house level of zone groups behind a valve here: r13_group_level.py reads 1.18 and 1.44 at the nameplate conductance, 1.02 and 1.00 at the first figure, 1.00 without a valve. The cause is the nameplate.
- A night allowance for a group that follows the house's night: kept as the night-minimum branch decided.
