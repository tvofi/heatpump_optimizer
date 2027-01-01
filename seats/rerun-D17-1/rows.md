| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D17-s1-01 | pump_dhw_kwh_on |  | 5.58 | by-hand | to_zero | 0.0 | moved | False | 5.58 | 3.8095703125 | 1.004 | tree unchecked |
| D17-s1-02 | paused_warm_no_curve |  | 0 | by-hand | up | 22 | moved | False | 0 | 3.14013671875 | 1.006 | tree unchecked |
| D17-s1-03 | lift_max_zoned |  | 0.7 | by-hand | to_zero | 0 | moved | False | 0 | 3.00439453125 | 1.006 | tree unchecked |
| D17-s1-04 | rescues_lost_summer_fb |  | 3 | by-hand | to_zero | 0 | moved | False | 0 | 2.2158203125 | 1.005 | tree unchecked |
| D17-s1-05 | targets_changed |  | 2 | by-hand | to_zero | 0 | moved | False | 0 | 1.76171875 | 1.001 | tree unchecked |
| D17-s1-71 | one_source_invalid_config |  | 0 | by-hand | to_zero |  | by-hand |  | by-hand | 1.54 | 1.000 | tree unchecked |
| D17-s1-72 | slot_a_excess_over_rated2_kw |  | 5.869 | by-hand | to_zero |  | by-hand |  | by-hand | 1.50 | 1.000 | tree unchecked |
| D17-s1-73 | tp_sees_dhw_false_cop_samples |  | 3 | by-hand | to_zero | 0 | moved | False | by-hand | 1.50 | 1.000 | tree unchecked |
| D17-s2-01 | two_zone_38C_kwh |  | 0.00 | by-hand | up | 16.43 | moved | False | 21.28 | 1.81 | 2.429 | tree unchecked; re-take: thread_factor > 1.05 |
| D17-s2-71 | wrong_unit_suggestions |  | 4 | by-hand | to_zero | 0 | moved | False | by-hand | 2.26 | 1.000 | tree unchecked |
| D17-s2-72 | leaked_probe_keys |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 2.16 | 1.000 | tree unchecked |
| D17-s2-73 | disabled_dhw_refusals |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 2.16 | 1.000 | tree unchecked |
