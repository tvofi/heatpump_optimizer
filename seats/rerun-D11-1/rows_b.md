| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D11-s2-03 | diverging |  | 3 | by-hand | down | 2 | moved | False | by-hand | 2.22 |  | load1 from batch; no thread_factor |
| D11-s2-06 | rulings_entries_prev |  | 98 | by-hand | down |  | by-hand |  | by-hand | 2.22 |  | load1 from batch; no thread_factor |
| D11-s2-07 | dead_paths |  | 32 | by-hand | up | 33 | moved | False | by-hand | 2.22 |  | load1 from batch; no thread_factor |
| D11-s2-08 | critical_unpublished |  | 9 | by-hand | to_zero | 0 | moved | False | by-hand | 2.03 | 1.0 |  |
| D11-s2-09 | silent_dead_files |  | 3 | by-hand | down | 2 | moved | False | by-hand | 2.19 |  | no thread_factor |
| D11-s2-10 | decisions_lapsed_in_force |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 2.11 | 1.0 |  |
