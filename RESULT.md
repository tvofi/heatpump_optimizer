Ready: 33e2da68713ca20c1ddd967d29b511bd2b4ebfea

Branch: refs/heads/handoff-wip/r13-evaluation. BODY.md and TITLE.txt beside this file. No pull request opened.

- Joined main (718a1296a7); no conflict. 39df9e3498359090889f76c38d31ca8b4080880b is an ancestor. EVALUATION.json unchanged.
- The four files are inert by the dev/audit/ prefix. The three scripts added to inert_reads of class_ratchet.py and harness_headers.py (derive_closures.sh --single).
- entities.py: all 3498 checks passed. closure.py no-copies: pass. closure.py check --partial: pass over a class_ratchet.py recording only (harness_headers.py was derived, not checked).
- check_scopes --round 13: 0 gaps, 17 cards beside the finders.
- prepr.sh scoped rc=0, code steps skipped. brief_lint rc=0, policy_lint --budgets rc=0.
- Red history not read in this box (UNCHECKED).
- The owner's approving review is owed (dev/audit/yardstick/ is code-owned).
