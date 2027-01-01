| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1-s1-01 | stale_step |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.76 | 1.094 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-02 | on_solves_in_setup |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.46 | 1.085 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-03 | reload_lost |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.22 | 1.087 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-71 | clobbered_mutations |  | 3 | by-hand | to_zero | 0 | moved | False | by-hand | 1.19 | 1.308 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-72 | race_failures |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.17 | 1.450 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s1-73 | unguarded_seams |  | 4 | by-hand | to_zero | 0 | moved | False | by-hand | 1.16 | 1.104 | tree unchecked; re-take: thread_factor > 1.05 |
