| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D11-s4-01 | silent_unprotected |  | 2 | by-hand | to_zero | 0 | moved | False | 0 | 0.24 | 1.0 |  |
| D11-s4-03 | moved_behind |  | 1 | by-hand | to_zero | 0 | moved | False | 0 | 0.40 | 1.0 |  |
| D11-s4-05 | survived |  | 6 | by-hand | down | 5 | moved | False | 0 | 1.14 | 1.0 |  |
| D11-s5-01 | exit_survivors |  | 67 | by-hand | down | 67 | not-moved | True | by-hand | 1.34 |  | load1 from batch; no thread_factor |
| D11-s5-03 | uncontrolled |  | 3 | by-hand | down | 2 | moved | False | by-hand | 0.39 | 1.0 |  |
| D11-s5-05 | row_failed_reads_graded_as_facts |  | 2 | by-hand | down |  | by-hand |  | by-hand | 0.78 | 1.0 |  |
| D11-s5-07 | self_test_rc_guard_deleted |  | 0 | by-hand | up | 2 | moved | False | 0 | 0.43 | 1.0 |  |
