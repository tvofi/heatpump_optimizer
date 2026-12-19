STATUS: FINAL

# R12 pre-intake, D0 verifier, lens 1 of 3 (V1 reproduce: verifier.md steps 1, 3 and the perturbation)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, one detached worktree per finding. Inputs: r12pre/find/D0-k1, -k2 and -k3, one finding each, 3 in total. Security/privacy findings dropped: 0.

| finding | verdict | one line |
|---|---|---|
| D0-k1-1 | confirm | All 144 cells re-run in both arms; base grid byte-identical to the finder's; every claimed J and aggregate reproduces to 1e-6 (one cell differs by 2e-5). The patch moves 18/144 cells. Flat null holds. Scope is narrower than worded: 4/28 non-flat two-zone cells move. The wood-coil J+breach regression and the headline cell's bill rise (85.77 -> 92.40 SEK) are real. |
| D0-k2-1 | confirm | Closed-loop and one-shot readings reproduce exactly. SEEDS_OFF gives exactly 0; about 0.9 pp is price-attributable over the flat null. Confirmed as a one-cell existence proof. Caveat: the HPO_LADDER_ADD=0.8 gap closure comes mostly from the challenger arm worsening; production J moves only 0.074 %, so the proposed fix is unproven. |
| D0-k3-1 | refute | The finder's own unmodified harness at --perturb learned_min (COMFORT_WEIGHT_MIN) on winter_cold cells gives 1/3 cells worse (flat/winter_cold/single-zone/dhw/flow-setpoint-behind-valve/24h tail breach 0.0000 -> 0.0533 K-steps). That contradicts "never worsens ... across the shipped comfort-weight range". The 40-cell grid is 38/40 shoulder/summer_cool. config_flow allows comfort_weight 0.1..20. At default weight, room-only, last 8 steps, the 0 reproduces. Not void. |

A refute goes to the judge as disputed; it does not kill the finding. Per-finding readings, attacks and metric definitions are in verdicts.jsonl.

Contention: load1 rose to about 15 while the three re-runs shared a 4-core box. All metrics are objective values, deterministic and insensitive to load; per-cell lines reproduced byte-identical to the finders' recordings. The D0-k3-1 re-runs of the full 40-cell sets were stopped part-way (15-18/40, all lines matching); the refute rests on the targeted cold-cell run, which completed.
