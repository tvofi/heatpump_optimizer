| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D12-s2-01 | saving_equal_energy_mean | %.2f | -27.91 | by-hand | to_zero | 1.52 | wrong-direction | True | -10.82 | 1.67 | 1.0 | tree unchecked |
| D12-s2-02 | entity_empty_told | {len(ferr)+told(res['entity_empty'])} | 0 | no | up | 2 | moved | False | 4.62 | 1.73 | 1.0 | tree unchecked |
| D12-s2-03 | homes_subscribed_second_planned |  | 0 | by-hand | up | 1 | moved | False | 1 | 1.36 | 1.0 | tree unchecked |
| D12-s2-04 | two_kinds_unplanned |  | 20 | by-hand | to_zero | 0 | moved | False | 0 | 2.44 | 1.0 | tree unchecked |
| D12-s2-05 | unobservable | {sum(u.values())} | 41 | no | down | 36 | moved | False | 4 | 2.48 | 1.0 | tree unchecked |
| D12-s2-71 | inactive_issues |  | 3 | by-hand | to_zero | 0 | moved | False | 3 | 2.36 | 1.000 | tree unchecked |
| D12-s2-72 | disabled_slot_problems |  | 7 | by-hand | to_zero | 0 | moved | False | 0 | 2.25 | 1.000 | tree unchecked |
| D12-s2-73 | mislabeled_sensor_problem |  | 1 | by-hand | up | 1 | not-moved | True | by-hand | 2.25 | 1.000 | tree unchecked |
| D12-s2-74 | multihome_rows_home0_empty |  | 0 | by-hand | up | 192 | moved | False | 192 | 2.25 | 1.000 | tree unchecked |
| D12-s2-75 | nan_gets_in_3_cycles |  | 6 | by-hand | down | 2 | moved | False | 2 | 2.25 | 1.000 | tree unchecked |
| D12-s2-76 | missing_entity_axes |  | 3 | by-hand | up | 246 | moved | False | by-hand | 2.15 | 1.000 | tree unchecked |
| D12-s2-77 | blocked_currencies |  | 13 | by-hand | to_zero | 0 | moved | False | 0 | 2.15 | 0.999 | tree unchecked |
| D12-s2-78 | dhw_off_issues |  | 1 | by-hand | to_zero | 0 | moved | False | 1 | 2.06 | 1.000 | tree unchecked |
