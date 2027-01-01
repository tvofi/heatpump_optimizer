| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D16-s2-01 | wrong_minutes_control |  | 365 | by-hand | to_zero |  | by-hand |  |  | 0.23 | 1.000 | perturb rc=2; null rc=2 |
| D16-s2-02 | owed_minutes |  | 548 | by-hand | down |  | by-hand |  |  | 0.35 | 1.000 | perturb rc=2; null rc=2 |
| D16-s2-03 | lost_writes |  | 524 | by-hand | down |  | by-hand |  | by-hand | 0.45 | 1.000 | perturb rc=2 |
| D16-s2-04 | off_minutes |  | 246 | by-hand | to_zero |  | by-hand |  |  | 0.50 | 1.000 | perturb rc=2; null rc=2 |
| D16-s2-71 | step10_mean_err_kw |  | 0.960 | by-hand | down |  | by-hand |  |  | 0.54 | 1.0000 | perturb rc=2; null rc=2 |
| D16-s2-72 | wrong_supply_on_base |  | 5 | by-hand | to_zero |  | by-hand |  |  | 0.54 | 1.0000 | perturb rc=2; null rc=2 |
| D16-s2-73 | total_stuck_off_ticks |  | 66 | by-hand | to_zero |  | by-hand |  | by-hand | 0.57 | 1.0000 | perturb rc=2 |
| D16-s2-74 | exit_err_c |  | 10.0 | by-hand | to_zero |  | by-hand |  | by-hand | 0.57 | 1.0000 | perturb rc=2 |
| D16-s2-75 | offset_drift_unavail_k |  | 0.8400 | by-hand | to_zero |  | by-hand |  |  | 0.57 | 1.0000 | perturb rc=2; null rc=2 |
| D16-s2-76 | unavail_writes_made |  | 2 | by-hand | to_zero |  | by-hand |  |  | 0.57 | 1.0000 | perturb rc=2; null rc=2 |
