STATUS: FINAL
# R12 pre-intake judge, D6 (README and documentation claim verification)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Inputs: find/D6-k1 (23), D6-k2 (37), D6-k3 (9) = 69 findings; verify/D6-L1..L3 confirmed all 69 (no refute, no void).

Rulings (JUDGE.json): 64 real (one weakened), 5 duplicates, 0 void. Security/privacy dropped: 0.
- Duplicates across dimensions: D6-k1-5 -> D5 'docs/configuration.md puts fields on screens that lack them; repeats a table'; D6-k2-12 -> D5 'docs/setup.md counts the finish menu as three answers; the flow renders four'; D6-k3-9 -> D17 'Grid fee rules: a rate line merges with a following line that starts with a time'.
- Duplicates within D6: D6-k3-8 and D6-k2-34 are sub-facts (12) and (1) of D6-k3-1.
- Sub-facts dropped as duplicates: D6-k1-15 (1) -> D5 how-it-works one-zone issue; D6-k3-1 (2) and D6-k3-2 (2) -> D17 'max_temperature not priced like the minimum'.
- Weakened: D6-k1-12. Its harness reads the options page's prefix register route; on the setup page (resolve_with_fallback) five undocumented keys are suggestable, not seven. This agrees with D17's pre-fill finding.
- Corrected: D6-k1-11's side remark that the fire's heat needs a throttling valve. D6-k3-1 (4) shows the heat reaches the plan without one.

Judge re-runs at baseline (load1 0.1-0.3, thread_factor 1.0): D6-k1-11, -12, -18; D6-k2-1, -7; D6-k3-1 (run_file en.json, false_rows=18), -4, -5, -6, -7; git/tree checks for D6-k1-13, D6-k2-20, -24, -25, -26. All reproduced, apart from the D6-k1-12 weakening.

Issues to file (issues.jsonl): 27 (7 medium, 20 low), grouped by owning seam and fix. Three touch policy files (dimension briefs, governance citations, HANDOVER), so the owner approves them before merging.
