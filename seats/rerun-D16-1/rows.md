| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D16-s1-01 | idle_asked_modbus_flow |  | 90 | by-hand | to_zero | 0 | moved | False | 0 | 1.03 | 1.00 |  |
| D16-s1-02 | house_barred_stale |  | 180 | by-hand | to_zero | 0 | moved | False | 0 | 1.36 | 1.00 |  |
| D16-s1-03 | boost_over_partial_max75 |  | 45.0 | by-hand | up | 75.0 | moved | False | 70.0 | 1.10 | 1.00 |  |
| D16-s1-04 | cells_no_run_can_witness | {sum(n.values())} | 282 | no | to_zero | 0 | moved | False | by-hand | 1.33 | 1.00 |  |
| D16-s1-05 | recorded_at_inputs | {recorded(PR, | 0 | no | up | 2630 | moved | False | 1602 | 0.74 | 1.00 |  |
| D16-s1-06 | minutes_off_target_valve |  | 180 | by-hand | to_zero | 0 | moved | False | 0 | 1.28 | 1.00 |  |
| D16-s1-07 | writes_noted_while_unavailable | {k} | 4 | no | to_zero | 0 | moved | False | 0 | 1.32 | 1.00 |  |
| D16-s1-71 | s71_switch_unavail_ledger_writes |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.26 | 1.0000 |  |
| D16-s1-72 | s72_sent_c |  | 60 | by-hand | up | 65 | moved | False | by-hand | 1.37 | 1.0000 |  |
| D16-s1-73 | s73_boost_max75_ceil50_c |  | 40 | by-hand | up | 50 | moved | False | by-hand | 1.26 | 1.0000 |  |
| D16-s1-74 | s74_idle_noswitch_dhw_c |  | 50 | by-hand | down | 30 | moved | False | by-hand | 1.37 | 1.0000 |  |
| D16-s1-75 | s75_number_below_min |  | 0.1 | by-hand | to_zero | 0.0 | moved | False | by-hand | 1.24 | 1.0000 |  |
| D16-s1-76 | s76_persistent_band_overshoot_k |  | 0.4 | by-hand | to_zero | 0.0 | moved | False | by-hand | 1.42 | 1.0000 |  |
| D16-s1-77 | s77_unavail_recorded_count |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.24 | 1.0000 |  |
| D16-s1-78 | non_actuator_in_d16_writes |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.42 | 1.0000 |  |
| D16-s1-79 | s79_dhw_only_space_turn_on |  | 1 | by-hand | to_zero | 0 | moved | False | 0 | 1.30 | 1.0000 |  |
