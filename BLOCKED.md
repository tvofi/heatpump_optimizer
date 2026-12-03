Question: which of the eight friction keys should this group build a repair for, and may #3313 and #3922 stay open until their window can be measured?

Measured at 9b6fd49b53 with `node tools/policy/policy_lint.mjs --stats --since <window>`, run from a worktree at that head (all six runs exit 0):

| issue | key | window | filed | now |
|---|---|---|---|---|
| #3314 | mutation-vacuous | v10.1.8 | 3 | 10 |
| #3637 | introduced-red | v10.0.0 | 3 | 10 |
| #3656 | ci-red | v10.1.12 | 3 | 5 |
| #3706 | tools/audit/briefs/fixer.md | v10.0.2 | 5 | 18 |
| #3369 | other (untaught) (family) | v10.1.14 | 3 | 7 |
| #3961 | head-moved (rework) | v10.1.14 | 3 | 4 |
| #3313 | class-open | v10.1.4 | 4 | not measured |
| #3922 | tests-red | v10.1.4 | 3 | not measured |

- #3313 and #3922: the v10.1.4 run printed no histogram, because `curl` failed on `pulls/3952/reviews` (connection reset). That is a failed fetch, not a measured zero, so neither issue closes on it. They need a re-run in an environment whose fetch completes.
- #3706: `tools/audit/briefs/fixer.md` moved to `dev/governance/roles/fixer.md` in bc0f17ddb6 (100% similar). `frictionKey` (policy_lint.mjs:2764) keeps an unresolved id as a bare string and counts it, so bodies citing the old path form their own key. Two of the 56 merged bodies in the latest closed-PR page (#4049, #4033) still cite the old path. A keying repair would fold the retired path onto the moved file, and changes the keying rule, not future bodies.
- The other five counts are real and above their filing counts. Each repair is a rule, brief or instrument change owed a failing test first and a null control, and no single cause is yet named.

Nothing is committed beyond this file, and nothing else is pushed.
