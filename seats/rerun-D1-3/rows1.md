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
