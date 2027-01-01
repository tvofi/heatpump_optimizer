| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D16-s1-01 | idle_asked_modbus_flow |  | 90 | by-hand | to_zero | 0 | moved | False | 0 | 1.03 | 1.00 |  |
| D16-s1-03 | boost_over_partial_max75 |  | 45.0 | by-hand | up | 75.0 | moved | False | 70.0 | 1.10 | 1.00 |  |
| D16-s1-05 | recorded_at_inputs | {recorded(PR, | 0 | no | up | 2630 | moved | False | 1602 | 1.25 | 1.09 | re-take: thread_factor > 1.05 |
| D16-s1-07 | writes_noted_while_unavailable | {k} | 4 | no | to_zero | 0 | moved | False | 0 | 1.32 | 1.00 |  |
| D16-s1-72 | s72_sent_c |  | 60 | by-hand | up | 65 | moved | False | by-hand | 1.37 | 1.0000 |  |
| D16-s1-74 | s74_idle_noswitch_dhw_c |  | 50 | by-hand | down | 30 | moved | False | by-hand | 1.37 | 1.0000 |  |
| D16-s1-76 | s76_persistent_band_overshoot_k |  | 0.4 | by-hand | to_zero | 0.0 | moved | False | by-hand | 1.42 | 1.0000 |  |
| D16-s1-78 | non_actuator_in_d16_writes |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.42 | 1.0000 |  |
