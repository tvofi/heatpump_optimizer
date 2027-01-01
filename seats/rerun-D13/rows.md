| id | metric | expected | got | reproduced | direction | perturbed | perturbation | void | null_value | load1 | thread_factor | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D13-s1-01 | flipped_prs |  | 27 | by-hand | to_zero | 0 | moved | False | 0 | 1.28 | 1.09 | re-take: thread_factor > 1.05 |
| D13-s1-02 | carried |  | 17 | by-hand | down | 16 | moved | False |  | 1.28 | 1.07 | re-take: thread_factor > 1.05 |
| D13-s1-03 | double_posts |  | 16 | by-hand | down | 15 | moved | False | 16 | 1.26 | 1.07 | re-take: thread_factor > 1.05 |
| D13-s2-01 | unseen_blocked_rounds |  | 161 | by-hand | down | 160 | moved | False | 0 | 2.10 | 1.000 |  |
| D13-s2-02 | bus_real |  | 13 | by-hand | up | 14 | moved | False | by-hand | 2.10 | 1.000 |  |
| D13-s3-01 | gov_all_share_delivered |  | 0.172 | by-hand | up | 0.339 | moved | False | 0.172 | 1.25 |  | load1 from batch; no thread_factor |
| D13-s3-02 | cancelled_cfr_merge_keyed_delivered |  | 0.574 | by-hand | down | 0.352 | moved | False | 0.574 | 1.23 |  | load1 from batch; no thread_factor |
| D13-s3-03 | mainrow_merges_landed_inside_another |  | 8 | by-hand | up | 8 | not-moved | True |  | 1.23 |  | load1 from batch; no thread_factor |
| D13-s3-04 | pins_cancelled_seconds_share |  | 0.41 | by-hand | down | 0.368 | moved | False | 0.133 | 1.21 |  | load1 from batch; no thread_factor |
| D13-s3-05 | late_merges_whose_red_set_moves |  | 81 | by-hand | up | 81 | not-moved | True | 1 | 1.27 |  | load1 from batch; no thread_factor |
