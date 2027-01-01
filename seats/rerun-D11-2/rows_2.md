| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D11-s4-02 | arms_as_expected |  | 0 | by-hand | up | 3 | moved | False | by-hand | 0.32 | 1.0 |  |
| D11-s4-04 | no_control |  | 5 | by-hand | down | 4 | moved | False | 1 | 0.99 | 1.0 |  |
| D11-s4-06 | uncounted_kinds |  | 3 | by-hand | down |  | by-hand |  | 0 | 1.01 | 1.0 |  |
| D11-s5-02 | read_survivors |  | 74 | by-hand | down | 74 | not-moved | True | by-hand | 1.01 |  | load1 from batch; no thread_factor |
| D11-s5-04 | verify_rc_when_features_timeout |  | 0 | by-hand | up | 1 | moved | False | by-hand | 1.01 | 1.0 |  |
| D11-s5-06 | unread_escalations_unwritable_state |  | 0 | by-hand | up | 3 | moved | False | by-hand | 1.01 | 1.0 |  |
