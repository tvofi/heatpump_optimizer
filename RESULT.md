INCOMPLETE

Head 4d2b45880f581946117fc3b8cec153e648504571 on refs/heads/handoff-wip/r13-step-speed. No newer head exists.

## Proven at this head
- Time of one simulate_step (typical_slab plant, medians of 5 alternating): 7.15 us at dfbf802919, 14.05 us at the base, 8.83 us with the fix (goal: at most 9).
- sysid_estimator_frontier.py processor time (medians of 5): 160.0 s at dfbf802919, 185.1 s at the base, 136.7 s with the fix.
- Bit identity: 200 random houses (1 to 3 zones, 8 store setups) and the 55 stress scenarios, base against fix. All 62 result fields equal as raw bits except solve_time_ms (wall clock). Null control: a 1e-9 change of the loss scale changed 24 of 24 houses. Run at the product code before `_editable` was rewritten to `suppress` (same results expected, not re-run).
- Structure ratchet passes without a raise (class_excess_loc and module_excess_loc down by 1, recorded). mutation_table --scope changed --max 0 passes; 11 new sites, each killed by tests/guard_pins.py.

## Not yet done
- The scoped gate ran on 4d2b45880f: one script failed, tests/golden.py. Being compared with the base tree now.
