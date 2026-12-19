STATUS: FINAL

# R12 pre-intake judge — D13 (process yield and cost)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`. Input: the 15 findings in `r12pre/find/D13-k1` (5), `-k2` (2) and `-k3` (8), with the verdicts in `r12pre/verify/D13-L1..L3`.

- Rulings: 15 real, 0 void, 0 duplicate. Security/privacy findings dropped: 0.
- Issues to file: 11. Grouped by seam: k1-1+k1-5 (policy_lint enumeration), k3-3+k3-4 (dora_keys merge keying), k3-6+k3-7+k3-8 (governance_cost.py).
- Disputed findings, re-measured by the judge:
  - k1-3 (L2 refute): real, narrowed. Out-of-grammar lines are dropped without a row and the ENDPOINTS sentence is false. The first-line verdict rule stays.
  - k3-4 (L3 refute): real, corrected. 76 merges with cancelled CI and no failure count as passes; 14 count as failures.
  - k3-8 (L1 refute): real, narrowed to sweep-self (13 s/merge). The arch-score half is not upheld.
- Re-runs by the judge: every k1 harness reading (stamp-skip, subject-fallback, embedded, retry with an injected 504, group-class); every k3 dora and govcost mode, and the nightly-status blocks and red-check counts, on a cache rebuilt from the API (116 merges, 0 failures); and k2-2 with its perturbation. All matched the finder's numbers, except that measured-only reads 26/0.231 (as the verifiers found) rather than 25/0.24.
- Not re-run by the judge: k2-1's v10.2.3 window fetch. Accepted on the concordant independent re-runs by L1 and L2.
- Severity changes: k3-5 high -> medium. k1-2, k1-3, k1-4 and k3-2 rated low.
- Dedup was checked against the judged issues of D4, D5, D8, D15, D16 and D17. None overlap.
