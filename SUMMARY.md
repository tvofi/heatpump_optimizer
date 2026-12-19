STATUS: FINAL
# R12 pre-intake judge — D9

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`. Inputs: `r12pre/find/D9-k1` (1 finding), `-k2` (0), `-k3` (5); `r12pre/verify/D9-L1`, `-L2`, `-L3`.
Judge box: 4 vCPU container, threads pinned, thread_factor 1.00008-1.0001, load1 0.4-2.3. Counts and bytes final; timing provisional.

## Rulings (6 findings)
| id | ruling | verdict | votes L1/L2/L3 | judge number |
|---|---|---|---|---|
| D9-k1-1 | real | weakened(medium) | confirm/confirm/confirm | msm 6 vs 1-2, drop_unpriced 6->4 in 9/9; CPU 4.9-11.4 s vs 0.1-2.5 s; B1 "11/12 main solve alone" not reproduced, carried as provisional |
| D9-k3-1 | real | verified | confirm x3 | leak:8192 lane_fails 0, leak:32768 lane_fails 5, clean 0 |
| D9-k3-2 | real | verified | confirm x3 | finite_float 2x: loop_calls = clean; coordinator 2x: lane_fails 2 |
| D9-k3-3 | void | refuted | confirm/refute/confirm | harness emulates 4 of the graded channels; on the recorded table a tariff-only 2x crosses the 387.37x per-scenario ceiling on 3 scenarios. Narrower winter-tariff residual carried as a lead, not filed |
| D9-k3-4 | real | verified | confirm x3 | code spot-check; three exact re-runs |
| D9-k3-5 | real | verified | confirm x3 | code spot-check; three re-runs incl. an independent harness |

Re-run by the judge: D9-k1-1 (h_duty_b1 base + perturbation + null arm), D9-k3-1 (lane.py leak:8192, leak:32768, clean), D9-k3-2 (lane.py outside2x x2, clean), D9-k3-3 (inj.py family2x:tariff=True and none, plus record-table arithmetic of the omitted ceiling and sweep-budget channels).

Dedup: no overlap with the judged issues of D1, D4, D5, D8, D10, D13, D15, D16, D17. Security/privacy dropped: 0.

## Output
`issues.jsonl`: 5 issues (medium: D9-k1-1, D9-k3-1, D9-k3-5; low: D9-k3-2, D9-k3-4). No grouping: findings sharing a file need different fixes.
`JUDGE.json`: every finding id with ruling, reason, votes and the judge's number.
