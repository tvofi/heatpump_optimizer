# BLOCKED: fixer-r11-recut-prepr-receipt (group R11-RECUT-prepr-receipt)

Question: tools/pr/prepr.sh refuses this head at step "machinery ratchet" because main's first-parent history, not this diff, is past the declining target, and a non-production pull request has no answer a fixer can give: does the owner raise or re-anchor dev/governance/config/machinery_target_budgets.json, rule this group production-equivalent or exempt, or hold the group until production merges bring the count down?

## Evidence

- Head 2bfaf2380b181a766dad3e6ecae3961e59d174a0, over origin/main 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc, 2026-12-02 ~16:45 UTC.
- `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` prints:
  `REFUSE machinery ratchet ... ok nonproduction_merges 454 <= 478 + band 5; ok churn_per_kilo_product_lines 27948 <= 34898 + band 3636; FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)`.
- The target is 478 - 48 * floor(295/290) = 430 (tools/audit/machinery_ratchet.py scheduled_target; anchor and step in machinery_target_budgets.json). 295 is `git rev-list --first-parent --merges b3831ff64eca..origin/main | wc -l`: main's history alone. The arm binds only when the candidate's kind is not production (ratchet-budgets.md: "It refuses a non-production pull request past it"), so every tools-only head refuses at this main.
- Escapes read in the tree: an `exemptions` entry in machinery_budgets.json keyed on the merge's own PR number, with a >1/5 improvement and evidence. A seat cannot write one: no PR number exists before the open, and prepr passes no --pr, so locally it never matches. Nor can it show the improvement: over 2026-11-15..2026-12-02 `open_prepr_receipts.py tips` puts C1's reuse reach at 1 body and C2's at 168 `never` rows (diagnostic, no time saved). The other escape is a raise or re-anchor, which is the owner's (CLAUDE.md rule 2, ratchet-budgets.md).
- The same prepr run was then killed at the session's 30-minute background limit, after its `skip closures` line; the steps past that point were not read. Rerun it once this question is answered.

## State of the work (verified, on this ref)

- C1 and C2 built in tools/audit/seat/body_push.sh (`receipt_fault`, `prepr_trailer`); prepr.sh's four receipt arms updated; open_prepr_receipts.py splits `never` by `Prepr-absent`.
- `bash tools/audit/seat/body_push.sh --self-test`: 61 checks, 0 failed (12 of them fail against origin/main's prepr_trailer; mutants mut:parent and mut:ancestor killed).
- `bash tools/pr/prepr.sh --self-test`: 576 passed, 0 failed. `open_prepr_receipts.py --self-test`: 0 failed (parse mutant killed).
- Scoped gate MODE: SCOPED, 1 script (tests/doc_claims.py, passed); tests/structure.py passed; archscore dS +0.0000.
- The draft PR body is not on origin; the resuming seat rewrites it from the figures above.
