| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D11-s1-01 | doubled_accepted |  |  | by-hand | to_zero |  | by-hand |  |  | 0.12 |  | rc=1; load1 from batch; no thread_factor; null rc=1 |
| D11-s1-02 | hand_only |  |  | by-hand | down |  | by-hand |  |  | 0.12 |  | rc=1; load1 from batch; no thread_factor; null rc=1 |
| D11-s1-03 | accepted_and_green |  |  | by-hand | to_zero |  | by-hand |  |  | 0.12 |  | rc=1; load1 from batch; no thread_factor; perturb rc=1; null rc=1 |
