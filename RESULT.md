Fix done: 74b85c5292a3d18e67468c6443d2d9a08a99917f
On refs/heads/handoff-wip/r13-nzone-room-law, fast-forward from b868bcf976. The three blocking points are cured; each of the reviewer's probes was red first and is green at this head.

1. Ceiling: the lowest ceiling comes from the comfort fields as they stand before any mode (`OptimizationConfig.home_fields`, filled by `away.solve_bands`). Away without a return, back in 12 h or in 3 days: 21.5 as at home, on the house's figures (was 16.5) and on a room's own. Weekend wishes, economy and an open window hold too. `away_run.py`: no ceiling is taken now.
2. Thermostat: missing, fault code or too old room temperature means it does not answer, by `usable_c`, the rule every room thermometer has. The setpoint it tells beside that still counts as its last one.
3. Failing run: it pauses 1 h, doubled by each one more in a row up to 24 h; a finished run ends the row. The price tile gets 43 of 48 cycles (was 0; 44 when runs finish). Diagnostics' `reason` names the fault. One new state, the row and its last start: nothing that exists counts failed room runs.

- Checks: 7 more in tests/features_plan.py; old code fails them. Null control again: 0 of 50 golden and 0 of 134 houses move.
- The reviewer's three mutants (half the band, tomorrow's worth, giving way to a live solve) are each caught again. The 13 sites this repair touches are all killed, by these sections run alone; their rows are in the ledger.
- Whole scripts at the head, all exit 0: features_plan 769, features_model 1253, physics_metamorphic 50, features 6456, entities 3530, doc_claims 495, structure PASSED (no budget raised), mutation_table --max 0 PASSED. Beside them features_surface, features_actuation, features_inputs, features_cycle and guard_pins: exit 0. Scope check within its caps.

Notes
- The pinned typing check reports 4 errors, the same 4 at b868bcf976 (room_law.py 2, room_alloc.py 1, solve_gate.py 1); recorded budget 0. Not repaired: outside this brief. It will be red on the pull request. Carry: R13-NZONE-ROOM-LAW
- `reason` keeps a cleared refusal until the next run, as before; during a pause that can last up to a day. Carry: R13-NZONE-ACTUATION
Not run: prepr, a real Pi, a merge with main. rv/myplant.py was not repeated.
