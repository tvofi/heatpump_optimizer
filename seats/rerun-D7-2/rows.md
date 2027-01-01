| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D7-s2-01 | wind5_admitted_over_10pct |  | 104 | by-hand | to_zero | 0 | moved | False | 0 | 1.14 | 1.000 | tree unchecked |
| D7-s2-02 | responds_x175_scale_moved_mean |  | +0.1704 | by-hand | down | +0.0479 | moved | False | +0.0028 | 1.07 | 1.000 | tree unchecked |
| D7-s2-03 | defrost_folded_mid_only |  | 14 | by-hand | down | 2 | moved | False | by-hand | 1.10 | 1.000 | tree unchecked |
| D7-s2-71 | wind_5ms_heavy_old_tz_bias_pct |  | 15.0000 | by-hand | to_zero | 0.0000 | moved | False | 0.0000 | 1.07 | 1.000 | tree unchecked |
| D7-s2-72 | upper_slab_scalar_vs_batch_diff_floor_rad |  | 26.275325 | by-hand | to_zero | 0.000000 | moved | False | by-hand | 1.05 | 1.151 | tree unchecked; re-take: thread_factor > 1.05 |
| D7-s2-73 | valve_shift_ingested_under_freeze |  | 9 | by-hand | to_zero | 0 | moved | False | by-hand | 1.04 | 1.000 | tree unchecked |
| D7-s2-74 | defrost_stale_env_ingested |  | 2 | by-hand | to_zero | 0 | moved | False | by-hand | 1.04 | 1.000 | tree unchecked |
| D7-s2-75 | track_comfort_stale_lower_ingested |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.04 | 1.000 | tree unchecked |
| D7-s2-76 | dhw_lead_away_ingested |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.04 | 1.000 | tree unchecked |
| D7-s2-77 | old_ctx_publish_clobbered_params |  | 1 | by-hand | to_zero | 0 | moved | False | by-hand | 1.04 | 1.150 | tree unchecked; re-take: thread_factor > 1.05 |
