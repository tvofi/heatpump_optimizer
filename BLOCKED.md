# BLOCKED: fixer-r11-recut-policy-budgets

Question: the budget-raise gate treats `roles.*.opens` as "a sample that may only grow", so re-pointing record's dead `.claude/workflows/wave-4-groups.json` and dropping policy's dead `tools/audit/briefs/fixer.md` read as 2 budget raises (red `budget-raise-gate` until tvofi approves at the head). Does the owner approve those two sample edits (or should the mandate 6893738184 cover them under a `## Raise justification`)? If not, should the dead paths stay and the new `checkBudgets` refusal of an absent `opens` path be dropped?

Code head: 61dfb7c59de41aff5d72294cdbcdc4df77e08eb9 (this ref's parent), on origin/main 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc.

Measured at that head (`node tools/policy/policy_lint.mjs --budgets`): no cap value changes. fixer 6295, record 7242, policy 10021, identical before and after the re-point. Each dead spelling matches the same rule globs as its present file. Dropping record's dead path alone prints record 5907: the dead spelling charged 1335 tokens, the same as `dev/programme/rosters/wave-r11-groups.json`. No cap is re-recorded.

prepr.sh (PREPR_SKIP_CLOSURES=1), rc=1, three refusals:
1. pr-body / ci predict (pr-contract BOOTSTRAP): `the diff raises 2 cap(s) ... roles.policy.opens: dropped ['tools/audit/briefs/fixer.md'] (a sample that may only grow)` plus the record re-point. budget-raise-gate is red until tvofi approves at the head.
2. machinery ratchet: `FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)`. The target refuses any non-production pull request, this one included. This is an orchestrator or owner matter, not this diff's.

A payment that avoids the raise: add the present files to the samples and keep the dead ones. That needs no raise, but the new absent-path check would then refuse it, so it means giving up the check, which is the fix.
