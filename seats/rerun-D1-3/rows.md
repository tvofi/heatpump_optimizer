| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1-s3-01 |  |  |  | by-hand | to_zero |  | by-hand |  | by-hand | 0.40 | 1.000 | tree unchecked |
| D1-s3-02 | warn[circulation.command] |  |  | by-hand | down |  | by-hand |  |  | 0.50 | 1.000 | tree unchecked |
| D1-s3-03 | cleared_undelivered |  | 2 | by-hand | to_zero | 0 | moved | False | 2 | 0.64 | 1.000 | tree unchecked |
| D1-s3-71 | crash_count | 7 | 7 | yes | to_zero | 0 | moved | False | by-hand | 0.64 | 1.002 | tree unchecked |
| D1-s3-72 | misclassified_count | 3 | 3 | yes | to_zero | 0 | moved | False | by-hand | 0.64 | 1.002 | tree unchecked |
| D1-s3-73 | nonfinite_refused_count | 2 | 2 | yes | to_zero | 0 | moved | False | by-hand | 0.64 | 1.001 | tree unchecked |
| D1-s3-74 | nonfinite_bundles | 2 | 2 | yes | to_zero | 0 | moved | False | by-hand | 0.64 | 1.001 | tree unchecked |
| D1-s3-75 | admitted_implausible | 1 | 1 | yes | to_zero | 0 | moved | False | by-hand | 0.64 | 1.000 | tree unchecked |
| D1-s3-76 | bool_matrices_accepted | 1 | 1 | yes | to_zero | 0 | moved | False | by-hand | 0.67 | 1.000 | tree unchecked |
| D1-s3-77 | overflow_crashes | 14 | 14 | yes | to_zero | 0 | moved | False | by-hand | 0.67 | 1.000 | tree unchecked |

| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1-s3-78 | silent_sub_failures | 1 | 1 | yes | to_zero | 0 | moved | False | by-hand | 0.67 | 1.003 | tree unchecked |
| D1-s3-79 | unwarned_arm_failures | 2 | 2 | yes | to_zero | 0 | moved | False | by-hand | 0.67 | 1.001 | tree unchecked |
| D1-s3-80 | pool_guard_gaps | 3 | 3 | yes | to_zero | 0 | moved | False | by-hand | 0.67 | 1.000 | tree unchecked |
| D1-s3-81 | recurrence_warnings | 0 | 0 | yes | up | 1 | moved | False | by-hand | 0.70 | 1.005 | tree unchecked |
| D1-s3-82 | stale_success_returned | 1 | 1 | yes | to_zero | 0 | moved | False | by-hand | 0.70 | 1.001 | tree unchecked |
| D1-s3-83 | uncaught_keyerror | 1 | 1 | yes | to_zero | 0 | moved | False | by-hand | 0.70 | 1.000 | tree unchecked |
| D1-s3-84 | stop_returned_within_cap | 0 | 0 | yes | up | 1 | moved | False | by-hand | 0.70 | 2.640 | tree unchecked; re-take: thread_factor > 1.05 |
| D1-s3-85 | leaked_state_count | 3 | 3 | yes | to_zero | 0 | moved | False | by-hand | 0.72 | 1.001 | tree unchecked |
| D1-s3-86 | overflow_crashes | 7 | 7 | yes | to_zero | 0 | moved | False | by-hand | 0.72 | 1.000 | tree unchecked |
| D1-s3-87 | defect_count | 4 | 4 | yes | to_zero | 0 | moved | False | by-hand | 0.72 | 1.005 | tree unchecked |
| D1-s3-88 | escaped_from_except | 1 | 1 | yes | to_zero | 0 | moved | False | by-hand | 0.72 | 1.000 | tree unchecked |
