Three batches. For 01, 03, 04, 05 the later table (ids 01,03,04,05 only) supersedes the first.

| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D14-s2-01 | planted_accepted |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 2.17 |  | rc=1; load1 from batch; no thread_factor; perturb rc=1 |
| D14-s2-02 | misread_as_class |  | 1 | by-hand | to_zero | 0 | moved | False | 0 | 2.91 |  | load1 from batch; no thread_factor |
| D14-s2-03 | missed_by_gate |  | 0 | by-hand | to_zero | 0 | not-moved | True | by-hand | 1.08 |  | no thread_factor |
| D14-s2-04 | dead_commands |  | 3 | by-hand | down | 3 | not-moved | True | 1 | 1.46 |  | load1 from batch; no thread_factor |
| D14-s2-05 | planted_accepted |  |  | by-hand | to_zero |  | by-hand |  |  | 1.79 |  | rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
| D14-s2-71 | torn_alive |  | 5 | by-hand | to_zero | 0 | moved | False | 0 | 1.79 | 1.000 |  |
| D14-s2-72 | leaked_attrs |  | 3 | by-hand | to_zero | 0 | moved | False | 0 | 1.73 | 1.001 |  |
| D14-s2-73 | class_count |  | 25 | by-hand | to_zero | 0 | moved | False | 0 | 1.73 | 1.000 |  |
| D14-s2-74 | drift |  | 8 | by-hand | to_zero | 0 | moved | False | by-hand | 1.73 | 1.000 |  |

| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D14-s2-01 | planted_accepted |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 2.59 |  | no thread_factor |
| D14-s2-03 | missed_by_gate |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.05 |  | no thread_factor |
| D14-s2-04 | dead_commands |  | 3 | by-hand | down | 3 | not-moved | True | 0 | 1.50 |  | load1 from batch; no thread_factor |
| D14-s2-05 | planted_accepted |  | 1 | by-hand | to_zero | 0 | moved | False | 0 | 1.90 |  | load1 from batch; no thread_factor |

| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D14-s2-75 | stale_plants |  | 3 | by-hand | to_zero | 0 | moved | False | 0 | 0.40 | 1.000 |  |

