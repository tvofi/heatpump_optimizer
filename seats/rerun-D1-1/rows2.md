| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1-s1-02 | on_solves_in_setup |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.86 | 1.082 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-71 | clobbered_mutations |  | 3 | by-hand | to_zero | 0 | moved | False | by-hand | 1.87 | 1.327 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-73 | unguarded_seams |  | 4 | by-hand | to_zero | 0 | moved | False | by-hand | 1.97 | 1.103 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-75 | failed_setup_coord_alive |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.97 | 1.038 | tree unchecked |
| D1-s1-77 | fault_log_due_after_release_spawns |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.97 | 1.033 | tree unchecked |
| D1-s1-79 | unreaped_after_shutdown |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.89 | 1.000 | tree unchecked |
