# Note for the planner: what the six n-zone prototypes hold
Group: R13-NZONE-FULL-MODEL, which already points at them ("prepared at handoff/r13-nzone-* (6 refs), design/r13-per-room-r5"). HANDOVER.md:477-490 names each with its SHA. No new carry of the work itself.
Carry: R13-NZONE-FULL-MODEL

1. If these six become tags, that wildcard finds nothing: correct the note to `refs/tags/archive/handoff/r13-nzone-*`. The owner's word of 30 December is that every round 13 branch stays.
2. Nothing says whether the code is to be reused, replaced or dropped. The reconciled design (design-nzone-r13/) does not mention the prototypes at all.
3. `r13-nzone-integrated-v1` bffa124db3 joins the other five. Read it first. Main has none of: `zone_adjoint.py` (1081 lines), the joint pump-and-valve solver in `zone_solver.py` (`solve_joint_nzone`), `zone_actuation.py` (1025 lines, valve commands and their safety floor), the per-kind prior of the emitter learner, the one-room set-up guide with its card section, `tests/room_plant.py`, `tests/r13_nzone_p4.py`, `dev/audit/harnesses/r13_nzone_bench.py`.
4. It differs from the single parts mostly in `valve_store.py`, `zone_groups.py` and `optimizer.py`; those differences were counted, not read.
5. All six were cut on 29 December, before #5033 put every plan on one zone engine. Their engine hooks need re-doing. None was run here.
