| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D11-s1-01 | doubled_accepted |  | 5 | by-hand | to_zero |  | by-hand |  | 5 | 1.87 | 1.12 | re-take: thread_factor > 1.05 |
| D11-s1-02 | hand_only |  | 5 | by-hand | down |  | by-hand |  | 5 | 2.70 | 4.56 | re-take: thread_factor > 1.05 |
| D11-s1-03 | accepted_and_green |  | 5 | by-hand | to_zero | 0 | moved | False | 5 | 2.41 | 1.00 |  |
