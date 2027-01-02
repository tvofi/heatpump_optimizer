# State of fix-r13-one-engine-end

Work: handoff-wip/r13-one-engine-end-wip. Base: handoff-wip/r13-step-kernel-wip at 696222f63b, merged in; main 4989674191 is in it.

Done
- One list for the learner, the quarter rule, the valve's draw and the slabs; the special cases named in BODY.md are gone.
- Repairs of houses with zone groups, each red at the base: BODY.md's table.
- Live review F1 (learned emitter strengths lost at the update): repaired by leaving the strengths' unit alone; the reviewer's probe keeps 0.11 and 0.14 kW/K in all four houses.
- Measured again after the last merge of the base: r13_step_kernel_equal.py (0 of 76 houses move), --time (0.99 to 1.03), env_drift against the base, pins.
- 87 mutation rows of deleted lines retired, every new site pinned.

Next
- the scoped gate at the head, prepr, handoff.

Ruled out
- Removing `ZoneActuationSlot` again: the approved design r13-per-room-r5 needs it stored (its decision C1), and two checks keep a stored one.
- A new first emitter figure for groups beside two floors here: it is the unit of what a house has learned. R13-EMITTER-KNOWN changes it and converts the samples.
- Repairing the wrong house level of zone groups behind a valve here: r13_group_level.py reads 1.18 and 1.44 at the nameplate conductance, 1.02 and 1.00 at the first figure, 1.00 without a valve. The cause is the nameplate.
- A night allowance for a group that follows the house's night: kept as the night-minimum branch decided.
