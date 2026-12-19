STATUS: FINAL

# R12 pre-intake judge, D16 (actuator writes, holds and releases)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Judge environment: load1 0.67, thread_factor 1.000.

- Findings in: 19 (k1: 3, k2: 11, k3: 5). Verifier votes: 56 confirm, 1 refute (L1 on D16-k2-2, mechanism only).
- Rulings: 17 real, 2 duplicate (D16-k3-1 of D16-k1-1; D16-k3-4 of D16-k1-3), 0 void.
- Cross-dimension: judged D5, D8, D15 issues checked; no overlap. Security or privacy dropped: 0.
- Issues to file: 15 (high 2, medium 9, low 4). Grouped by one seam and one fix: D16-k1-2 with D16-k2-9; D16-k2-5 with D16-k2-6.

## Judge measurements
- D16-k2-2 (refuted): harness 5 starts vs plan 1; nofeedback 1; null Ki 0.2 1; extra judge perturbation with _note_stop disabled 2. The stop bound binds and adds restarts; the finder's "inert" wording is replaced, the phenomenon stands.
- Spot-checks, all reproduced exactly and moved under their perturbations: D16-k1-1, D16-k3-1, D16-k1-3, D16-k1-2, D16-k2-9, D16-k3-2, D16-k2-11.
