STATUS: FINAL
# R12 pre-intake judge, D3 (test-suite gaps)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Inputs: r12pre/find/D3-k1 (8), -k2 (9), -k3 (7) = 24 findings; r12pre/verify/D3-L1, -L2, -L3; the 17 dimensions already judged (r12pre/judge/*, 351 issues) for dedup. Security or privacy findings dropped: 0.

## Rulings: 18 real (grouped into 14 issues), 5 void, 1 duplicate
- Duplicate: D3-k3-5 (scenario_offer.py:369 Wh scaling) -> D7 "[D7] scenario_offer._scale_stat_value keeps its own partial unit table". The D3 mutant moves the D7 harness (M8-B_parse_agreement.py disagreements_unit 12 -> 13); same seam, and the D7 fix removes the line.
- Void, suite kills it: D3-k1-6. tests/dst_checks.py (run by features.py:29615) goes rc=0 -> rc=1 ZeroDivisionError under the mutant, re-run by the judge.
- Void, equivalent from production (the harness moves only on an input no production path produces; flat at the production entry): D3-k3-3 (away.py:550, stored_instant always returns an aware time), D3-k3-6 (pv.py:67, caller guard plus a peak_kw factor), D3-k2-4 (accuracy.py:274, InputReader refuses non-finite at inputs.py:956), D3-k2-8 (const.py:1631, NaN volume unreachable through config, finite_float and storage).
- Grouped (one seam, one fix): ledger receipt freeze (k2-1, k2-6); accuracy tracker (k2-3, k2-5, k2-7); DHW planner work shortcuts (k1-2, k1-3, hygiene).
- Severity set by the judge: high 2 (k1-5, k1-7), medium 9, low 3 issues. Class I1 (a guard whose deletion leaves the gate green) for every real finding; stop_rule_class hygiene for k1-2, k1-3 and k1-4, bug for the rest.

## Re-measurement (load1 0.2-0.6, thread_factor 1, OMP_NUM_THREADS=1)
- Re-ran every disputed finding's harness, its perturbation and its null: k1-6 (plus dst_checks.py on the mutant), k3-3, k3-6, k2-4, k2-8. Every harness moved and every null stayed flat. The voids rest on the suite kill (k1-6) or on the production-path reading (the other four), which the judge checked in the code (drift.py:138, coordinator.py:9549-9551, pv.py:70-75, inputs.py:956-957, const.py:1628-1631).
- Spot-checked confirmed findings: k1-1, k1-5, k1-7, k1-8, k2-1, k2-2, k2-6, and every k3 probe (dhwl510, away293, freq165, scen369, presets264) on both arms. Each one reproduced.
- Not re-run by the judge: the full GATE_SCOPE=full gate, entities.py, stress/edge/backtest. Suite survival rests on the verifiers' grouped features.py, features_plan.py and env_drift --all runs, and on the finders' tier-A pre-screens. The quiet window owns the full gate.

## Files
JUDGE.json (every finding id and its ruling), issues.jsonl (14 issues), build.py (the generator; run it with the scratch inputs it reads).
