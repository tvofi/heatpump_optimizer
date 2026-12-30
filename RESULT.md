INCOMPLETE

# audit-lost-work-c: interim

Main 5f85c2f174; running merges at 22fe976d3a, f24cf262ab, bbd66bd967, 65093fe1b9, 62b51c5ee7.

| branch | piece | verdict so far | evidence |
|---|---|---|---|
| fix/r12-seam-inputs-guards | the kw_overflow test of #4503 | SHIPPED | main's tests/features_inputs.py lines 4260 to 4359, same 1e307 litres in one second |
| r12-batch-i2-simplify-r2 | empty hot-water schedule in `_refused_heat` | SHIPPED | main's optimizer.py line 2139 |
| r12-batch-i2-simplify-r2 | four wood_share sites | SHIPPED | the three ledger rows (one covers two sites) are on main |
| r12-fix-config-validation-p3 | the setup currency check's sensors publish prices | REPLACED | main's tests/config_flow_steps.py line 11346 gives both sensors the full price series |
| r12-one-engine-cpu, -final-r3 to -r5 | engine speed-ups, one engine, slab floor | carried by engine-fixes, not on main | `_flow_balance`, `_run_span`, `full_tracks`, `zone_circuits`, the B1 checks |

Open: the harness repair of -r4, reworded checks, and the remaining lines of the engine branches.
