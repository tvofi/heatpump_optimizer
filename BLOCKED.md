# R11-CARRY-LOOP-LEDGER: nothing left to build at main 2bccf085c1

Question: every carry of this group is discharged at origin/main 2bccf085c1 (measured 2026-12-03 UTC), so the seat has no diff to hand off and opens no pull request; does the orchestrator mark the group's roster row `done` on #4022 (merged 927836a5be) with carry 5 dismissed as below, or name what it still wants built?

## Carries 0-4 (items 6889317b, 4b4efd12, b812bd42, a2d06372, 5fb56126)

Built or discharged by PR #4022, merged as 927836a5be24d076241e572ba0212b2417678444: `git merge-base --is-ancestor 927836a5be origin/main` exits 0 at 2bccf085c1. The superseded BLOCKED.md below this commit (machinery ratchet target) predates that merge and no longer applies.

## Carry 5 (PR 3611, item 32047af0): dismissed, no longer reproduces

Rule re-run at 2bccf085c1, the record's own count command (`dev/audit/yardstick/round10/OBJECTIVE.json`, `terms.injected.by_hand.count_command`):

    awk -F'\t' '!/^#/ && $1 != "group" && $9 != "-"' dev/audit/rounds/round10/objective/escapes_hand.tsv | wc -l   -> 4
    null control, same awk without the cause filter                                                               -> 98 rows

The R10-HOTFIX-SAV-ESTIMATE row's cause column reads `2411 2887`, and `by_hand.bugs` names it ("2411 and 2887 (dev/audit/rca/R10-RCA-SAV-ESTIMATE.md; both merged in the window)"), `bugs_with_a_named_cause` 4, `per_100` 2.58. Control: at 7f0a55487c (the record before 119b5cb851, both in PR 3611) `by_hand` read `named_causes` 3, `per_100` 1.94, with no SAV-ESTIMATE entry: that is the undercount the item reported, and 119b5cb851 ("count four injected bugs") closed it before #3611 merged.

The RCA's third named cause, 8420922dc2 (v3.15.0, 2026-08-25, the wood branch), is outside the record's window v7.0.0..v10.0.0: `git merge-base --is-ancestor 9cb735dfc6 8420922dc2` exits 1 (BEFORE_WINDOW), against exit 0 for 55f48c0a4 (#2411) and a0cfb763e (#2887). The window rule (decision 0018 section 2) excludes it, so its absence is not an undercount.

Carry: dismissed: the record at main names R10-RCA-SAV-ESTIMATE.md's in-window causes (count 4, control 3 at 7f0a55487c); its pre-window cause is excluded by the window rule.
