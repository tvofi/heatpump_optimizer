| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1-s2-01 | empty_first |  | 20.0 | by-hand | to_zero | 0.0 | moved | False | by-hand | 0.41 | 1.0 | tree unchecked |
| D1-s2-02 | lost_at_close |  | 0.000 | by-hand | up | 0.750 | moved | False | by-hand | 0.64 | 1.0 | tree unchecked |
| D1-s2-03 | held_paths | 2, | 2 | no | to_zero | 0 | moved | False | by-hand | 0.85 | 1.0 | tree unchecked |
| D1-s2-71 | clobbered_savers | <n> | 10 | no | down | 8 | moved | False | by-hand | 0.93 | 1.000 | tree unchecked |
| D1-s2-72 | double_load_early_unblock | 1 | 1 | yes | to_zero | 0 | moved | False | by-hand | 0.93 | 1.000 | tree unchecked |
| D1-s2-73 | valve_target_after_loss |  | 22.5 | by-hand | to_zero | 0.0 | moved | False | by-hand | 0.94 | 1.000 | tree unchecked |
| D1-s2-74 | bwd_future_clamped_zero |  | 3 | by-hand | to_zero | 0 | moved | False | by-hand | 0.94 | 1.000 | tree unchecked |
| D1-s2-75 | uninjected_clock_readers |  | 2 | by-hand | down | 1 | moved | False | by-hand | 0.94 | 1.000 | tree unchecked |
