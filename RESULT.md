Evaluation: 956bd5554af310f93f3767a3b83bdee907f9b03f

Round 13 start evaluation, graded at v12.0.0 (d04c3bef186f3f4df0bc8d4eead12773a32b869c). File: dev/audit/yardstick/round13/EVALUATION.json on refs/heads/eval/r13. Status pending-review; no ruling written.

Cards: 18

Objects: 233 scored (keep 220, change 13, remove 0); 208 kept on a NO-READ (0.89; round 12: 0.91).
Terms: 6 read (regret 0.0201, operation 4/1022, generality 3/28671, product_green 0.645, first_pass 0.88, lead_time p50 57.5 h p90 93.9 h), 7 NO-READ (unowned, escapes, injected, coverage, unexamined, closure_slip, tokens_per_change). Layer 1 is not shown held.
Security and privacy: none met in what was read.

The ten cards that move the objective most:

1. E13-FINDER-RECORDS: land round 12's finder reports and judge record on main: coverage, unexamined and closure_slip become readable (two of them were read after round 11 and are not now)
2. E13-ESCAPE-FIELDS: rule 16 owner and outside groups escape or not, with finder and owning dimension: escapes and unowned become readable; the ledger's `escapes 0` is an empty set
3. E13-PRODUCT-GREEN: main green on 20 of 31 concluded pushes (0.645) against the 0.9 floor; a full gate run on the merge result before a production merge reaches main
4. E13-BUNDLE: one diagnostics bundle from the owner's install: D15 examined 0 of 1 on all nine steps, and regret has no install-day half
5. E13-D16-LEDGER: D16's seats deliver the operation cell ledger: 4 of 1022 cells examined, all round 11's seed rows
6. E13-D12-LEDGER: D12's seats deliver the generality ledger, levels first: 3 of 28671 cells examined, unchanged since round 11
7. E13-CAUSE-PER-BUG: 363 of 370 bug causes were confirmed by the script that proposed them; a root-cause seat judges the 16 whose cause merged in round 12, so injected can be read
8. E13-OPEN-AT-BASELINE: 339 judged findings in groups not done and 168 in no group at the stamp; a disposition for each of the 168 before the baseline
9. E13-COVERAGE-SHORT: D5, D6, D11 and D14 stopped short of their universes (D5.M4 7593 of 14999, D6.M2 30493 of 67020); size the seats or accept sampling by card
10. E13-HELD-OUT-CHECKS: first-pass rose 0.52 to 0.88 while real catches per reviewed pull request fell 0.34 to 0.08; one small planted-defect control tells better fixes from weaker reviews

The other eight: E13-CARD-AFTER, E13-TOKEN-LEDGER, E13-GATE-RED-CAUSE, E13-ROUND-METRICS-CLOSED, E13-T-band_model_gap, E13-MERGE-GROUP-LINK, E13-RULE-LINK, E13-ROLE-CLAUSES.

Finder-gating as proposed (the owner decides): E13-BUNDLE, E13-D16-LEDGER, E13-D12-LEDGER, E13-COVERAGE-SHORT, E13-TOKEN-LEDGER.

Not read: the full test suite; mutation_table.py --scope full, stress.py, card_browser.mjs, policy_lint_mutants.mjs, archscore; job listings of 1102 of 2025 CI runs; any round-12 transcript; finding texts on the bus refs; the intake sweep's cell records; RULINGS.md beyond headings and round-13 lines; HANDOVER.md; issue and pull-request text; DX0's records. The file's `not_read` and `not_followed` give the rest.
