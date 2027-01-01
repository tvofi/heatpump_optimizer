| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D5-s1-01 | reader_troubles |  | 12 | by-hand | to_zero |  | by-hand |  | by-hand | 1.63 | 1.000 | tree unchecked |
| D5-s1-52 | long_sentence_units |  | 183 | by-hand | up | 184 | moved | False | by-hand | 1.66 | 1.000 | tree unchecked |
| D5-s1-53 | c3_fail |  | 10 | by-hand | down | 2 | moved | False | 10 | 1.71 |  | tree unchecked; load1 from batch; no thread_factor |
| D5-s1-54 | c4_fail |  | 4 | by-hand | down | 2 | moved | False | 4 | 1.76 |  | tree unchecked; load1 from batch; no thread_factor |
