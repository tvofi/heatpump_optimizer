# R13 outlet probe that reads low (valve curve shift), state at 03:55Z on 2 January 2027

INCOMPLETE. Code: `handoff-wip/r13-outlet-offset-wip` (the three commits of `handoff-wip/r13-outlet-offset` and one more).

Done
- The rule changed: the condition "only where the planned curve would itself mix" did not learn a valve truly set lower while the tank was
  under the planned curve (unit.py: shift 0.0 where main has -8). Now a gap also proves mixing once it has outgrown the least gap seen by 2 K.
  One in-memory number, `least_gap_k`; nothing stored, no setting. The clause that kept a repeated shift alive is gone.
- New checks in tests/features_model.py and pins in tests/guard_pins.py: two red on main, all green on the branch.
- `rig.py`, which loop.py imports, was missing here: it is there now.

Running: 48 closed loops (curve 40 C with power to spare, cold, mild; one zone and two; rules main, keep, moved).

Next: what the stored learners took from a wrong shift; noise and lag; mutation records; ratchet; scoped gate; BODY.md.
