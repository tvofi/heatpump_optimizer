STATUS: FINAL

# R12 pre-intake judge: D10

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree, `PYTHONPATH=tests/hastub`, load1 0.1-0.7, thread_factor 1.000. All metrics are counts.

Input: 22 findings (k1 11, k2 9, k3 2). Votes: L1 22 confirm; L2 22 confirm; L3 21 confirm and 1 refute (k1-10).

## Rulings
- real: 17, filed as 17 issues (3 medium, 14 low). No two of them share both an owning seam and a fix, so none were grouped.
- duplicate-of: 1. D10-k2-1 duplicates D8 "A second config entry repeats the first entry's friendly names and entity_ids": the same perturbation moves both harnesses.
- void: 4 (D10-k1-2, k1-9, k1-10, k1-11). Every harness moved under its perturbation; I re-ran k1-10 in full (4 -> 0 -> 4). Each is void because the claimed property is not a statement of the rule page, read from upstream developers.home-assistant docs on 2026-12-19 (D10-criteria: a finding names the statement it fails).
- security/privacy dropped: 0.

## Re-measurement
- Refuted finding (k1-10): baseline, perturbation, revert and nulls re-run by the judge.
- Spot-checks re-run in full, baseline and perturbation: k1-4 (4 -> 0, with the real production edit), k2-1, k2-2, k2-3, k2-4, k2-5, k2-6, k2-7, k2-8, k2-9.
- Baseline only: k1-1, k1-3, k1-5, k1-6, k1-7, k1-8, k3-1, k3-2. Each matched the finders' and verifiers' numbers.
- Cross-dimension dedup checked against the already-judged D4, D5, D8, D15 (no issues) and D16, D17. Related but distinct: k2-6 vs D8 ENUM 'unknown'; k2-7 vs D8 Finalize Debug enabled-default; k2-9 vs D8 hybrid_source name. Each issue body names the related one.
