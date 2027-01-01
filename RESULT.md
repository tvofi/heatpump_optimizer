Design done: 4cc3505325832649006066fe09e12e477a0f9fab
Ref refs/heads/design/r13-timed-wish: `design.md` and `spike/`. Base main 4989674191b5 and R13-FIX-BLOCK-FLOOR c4e55564b1c1, which is not merged yet: read its merged diff again before the fixer starts.
Two pull requests: boost and block (#5100, #5102, #5109, #5110, #5124, #5277), then Away (#5167).
Measured: all seven findings at their target; a boost or Away ends on its minute, not up to 20 later; 168 houses with nothing pressed show the same, except the hot-water block's text without a tank sensor (#5110). Score dS +0.5857, no budget rises.

Questions for the owner
1. In Comfort and Boost mode an empty house is today kept warm. After this, Away lowers it to the away temperature there too, also when only a presence sensor says nobody is home. Is that right for the presence sensor, or only for the Away switch? The design takes both.
2. A boost pressed while the optimizer is off heats nothing. The design accepts it, shows that it waits, and starts it if a mode is chosen before its end. Or should the press be refused? Automations that press it would then get an error.

For the plan
- The roster's `files` lack away.py, datetime.py, entity.py, legionella.py, pump_arbiter.py, solve_gate.py and store_schema.py; services.py and supply_hold.py need no edit. Places in the order on shared files are in the note.
- Floors: zone groups have no temperature of their own yet, so a block counts the lower floor of a two-floor house, and each group only when R13-NZONE-ACTUATION reads it.
- Carries: to R13-CARD-HOUSE (show a waiting boost), to R13-SEAM-LIFECYCLE (energy of a boost that starts or ends inside a cycle).

Not run or not in the prototype: the `boost_waits` text, golden drift, generality matrix, mypy. After the predecessor's new head was joined, five test scripts were run again; tests/features.py and the others ran just before it.
Slip: for about an hour the -wip branch held compiled Python files with this box's checkout path; they were replaced there, and one older snapshot on the comms ref may still hold them.
