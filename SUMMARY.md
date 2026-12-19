STATUS: FINAL
# R12 pre-intake D3 verifier, lens 3 of 3 (V3: reach and class)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, four detached worktrees, opus subagents in four batches (k1-1..4, k1-5..8, k2-1..9, k3-1..7). Inputs: r12pre/find/D3-k1 (8), -k2 (9), -k3 (7) = 24 findings, all examined. Security or privacy findings dropped: 0.

## Method per finding
1. The finder's probe was re-run on the baseline, the mutant (its own perturbation) and a null arm (a comment-only rewrite of the same line). Every one of the 24 harnesses moved under its perturbation, and every null arm matched the baseline. None is `void`.
2. Suite side, cheaply: the mutant was applied and the gate scripts that ought to catch it were run (guard_pins.py, features_inputs.py, features_model.py, features_dhw.py, features_surface.py, features.py), GATE_JOBS=1. No env_drift.py, entities.py, stress.py, edge.py or backtest.py runs; lens 1 and the quiet window own those.
3. Lens V3: production caller chain from a Home Assistant entry point (file:line); whether the distinguishing input is producible in real HA; severity by consequence; whether the seam rule enumerates sibling seams; class.

## Verdicts (verdicts.jsonl)
- confirm (20): D3-k1-1..8, D3-k2-1, -2, -3, -5, -6, -7, -9, D3-k3-1, -2, -4, -5, -7.
- refute (4): each goes to the judge as disputed. The harness moves, but the distinguishing input is not producible in real HA, and the mutant matches the baseline on every reachable input. Readings are executed.
  - D3-k2-4 accuracy.py:274: every caller filters non-finite values upstream (finite_float; InputReader returns not_numeric for nan/inf states, executed).
  - D3-k2-8 const.py:1631: 303 config-reachable volumes give identical bounds in both arms. A NaN volume is excluded by the config flow (10..1500 L), by finite_float and by JSON storage.
  - D3-k3-3 away.py:550: every return time passes parse_return_time -> stored_instant, which localises naive values. Naive calendar and typed inputs at UTC+2 read base 2.0 / mutant 2.0.
  - D3-k3-6 pv.py:67: the only caller is guarded at coordinator.py:9550. Reachable inputs read differs=0.
- Severity weakened (confirm, lower severity_v3): D3-k1-6 high->medium (reached only with two config sliders at the ends of their ranges, and it fails loudly with a workaround); D3-k2-3 medium->low (the rate of a bounded, capped margin); D3-k2-5 medium->low (a missing plan_replay panel on tank installs with a short hour-0 plan; frequency in real HA not established).
- Class set to hygiene against the finder's bug: D3-k1-2 (plan bit-identical, CPU only: DHW LP 36864 -> 82944 cells), and the four refutes. D3-k2-7 stays hygiene and moves to the k2 finder's class field (unset).

## Seam-rule gaps (sibling seams not enumerated)
k1-5 (thermal_model.py:171-172 fallback); k1-7 (COP_REFUSED_MODELLED, and the NaN arm is not probed); k3-1 (store loader dhw_learning.py:473-476); k3-7 (presets.py:246/266); k2-6 (ledger.py:375, wear.py:193); k2-9 (read_bool inputs.py:1338); k3-5 (normalize_price_per_kwh scenario_offer.py:591). Details are in each row's seam_rule_note.

## Coverage caveats
- tests/features.py completed under the mutants for k2 set A (rc=0, 6488/6488), k2 set B (one unrelated FAIL: the #363 recorded_at check reads git rev-parse 'unknown' in a git-archive copy) and k3 (all 7 mutants together, rc=0, 6488/6488).
- For k1 it did not complete under contention (load1 5-9): a combined k1-1..4 mutant passed 6273 checks to about source line 97800 of 106226, and the k1-5/6/8 runs were stopped at about output line 1714 with output identical to the baseline.
- The k2 and k3 features.py runs applied mutants together. Single-mutant attribution there is inferred, since in principle one mutant could mask another.
- All timings are provisional, taken on a shared 4-core box.
