STATUS: FINAL

# R12 pre-intake judge: D7 (architecture and maintainability)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktree. Inputs: r12pre/find/D7-k1 (41), -k2 (5), -k3 (18) = 64 findings; r12pre/verify/D7-L1, -L2, -L3; already-judged issues of D1, D2, D4-D6, D8-D17.

## Counts
- findings: 64
- real: 62 (grouped into 41 issues by owning seam and fix)
- void: 1 (D7-k2-4)
- duplicate: 1 (D7-k3-6 -> [D1] Instant and number parsers let OverflowError escape on representable-but-huge input)
- partial overlaps carried as residual only: D7-k1-4 (arms a, b are [D14] structure.py import_cycle_modules reads only relative from-imports); D7-k3-16/-17 (dhw_approach instances are [D14] dhw_approach books episode close with naive wall-clock arithmetic across DST)
- security/privacy dropped: 0
- issues by severity: medium 7, low 34

## Refuted or voided by a verifier: judge re-measure
- D7-k1-11, -12, -16, -19 (L3 refute): harness, perturbation and null control re-run, all reproduce (hole arms 0 against controls of 1). L3 refuted the seam rule, not the measurement; ruled real with the seam rule widened as L3 measured.
- D7-k1-35, -36, -39 (L3 refute): prototype patches re-run, duplication_copies 9->8 each, null patch 9->9. Real, rescoped to the full site lists (10 entry_reader sites; optimizer.py:4227; valve_store.py:258-259), confirmed by grep.
- D7-k2-4 (L2 refute): m2_plant.py --truth-substeps 1 gives over_10pct=3 / outside_own=5; --truth-substeps 3 (converged truth, the finding's own null setting) gives 0 / 0. Void.

## Spot checks of confirmed findings (all reproduced)
D7-k1-1, -9, -10; D7-k2-1, -2, -3, -5; D7-k3-7, -11. load1 0.4-3.2, thread_factor 1.000 on every RESULT block that prints it.

## Cross-dimension notes
- D7-k2-3 (ungated setpoint override into the comfort learner) is currently unreachable in production because of [D17] Thermostat override never reaches the comfort learner: reload precedes the record; it becomes live when that is fixed. Filed low with that note.
