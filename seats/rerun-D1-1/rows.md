| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1-s1-01 | stale_step |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.71 | 1.074 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-03 | reload_lost |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.79 | 1.081 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-72 | race_failures |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.84 | 1.408 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-74 | missed_executor_sites |  | 8 | by-hand | to_zero | 0 | moved | False | by-hand | 1.84 | 1.000 | tree unchecked |
| D1-s1-76 | early_cutoff_released_wiring_leaked |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.84 | 1.042 | tree unchecked |
| D1-s1-78 | legionella_post_unload_action |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.84 | 1.049 | tree unchecked |

| D1-s1-02 | on_solves_in_setup |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.86 | 1.082 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-71 | clobbered_mutations |  | 3 | by-hand | to_zero | 0 | moved | False | by-hand | 1.87 | 1.327 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-73 | unguarded_seams |  | 4 | by-hand | to_zero | 0 | moved | False | by-hand | 1.97 | 1.103 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-75 | failed_setup_coord_alive |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.97 | 1.038 | tree unchecked |
| D1-s1-77 | fault_log_due_after_release_spawns |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.97 | 1.033 | tree unchecked |
| D1-s1-79 | unreaped_after_shutdown |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.89 | 1.000 | tree unchecked |

Re-take of rows with thread_factor > 1.05:

| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1-s1-01 | stale_step |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.76 | 1.094 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-02 | on_solves_in_setup |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.46 | 1.085 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-03 | reload_lost |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.22 | 1.087 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-71 | clobbered_mutations |  | 3 | by-hand | to_zero | 0 | moved | False | by-hand | 1.19 | 1.308 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-72 | race_failures |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.17 | 1.450 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-73 | unguarded_seams |  | 4 | by-hand | to_zero | 0 | moved | False | by-hand | 1.16 | 1.104 | tree unchecked; re-take: thread_factor > 1.05 |
