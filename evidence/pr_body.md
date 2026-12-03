2026-12-02T23:03:45Z
R11-RECUT-policy-budgets. The roles table of `dev/governance/config/policy_budgets.json` named two `opens` sample paths the tree no longer has: record's `.claude/workflows/wave-4-groups.json` (archived) and policy's `tools/audit/briefs/fixer.md` (moved to `dev/governance/roles/fixer.md`). `roleTokens` matches rule globs against the spelling, so a dead sample keeps charging the rules of its old home, and nothing refused it because `read()` follows `locate()` through the move.

`checkBudgets` in `tools/policy/policy_lint.mjs` now refuses an `opens` entry that `locate()` maps elsewhere or that is not on disk, with a self-test arm in `assertAcceptance` driving an absent path. record's dead path is re-pointed to `dev/programme/rosters/wave-r11-groups.json`, where a round's groups now live; policy's dead path is dropped, because its present file is already in the same sample. No cap is re-recorded: the three role figures are identical before and after, each inside its cap plus `_band`.

Carry 0 (PR 3668, item 6dc4eb15, the dead role sample paths) is closed in this diff: both absent paths are re-measured at the base and answered, and the new refusal keeps the class closed.

## Head

`b8917fd207595ae572317ad88b41b7a043749a87` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`c68474c2b769aaa59cc014ea96bcf35192f5111b`, merge base `95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc`; `git merge-tree --write-tree origin/main HEAD` against origin/main `5b5d86ff383a44e8cb40b7a95c56aad619d40c66` reports no conflict (2026-12-02 19:24 UTC). The code commit was also measured cherry-picked onto `5b5d86ff38`, with the same figures.

## Mutation proof

Deleting the `out.push(...)` line inside `if (gone.length)` in `checkBudgets` and running `node tools/policy/policy_lint.mjs` (the default run, `assertAcceptance`): rc=1, `FIXTURE VACUOUS: a role sample naming a path absent from the tree produced no finding naming that path alone`. Restored: rc=0, `FIXTURE ok`.

## Null control

The head's linter run on main's unmodified `policy_budgets.json` (`node tools/policy/policy_lint.mjs`, rc=1) prints exactly two budgets errors, one per dead path: `(role policy): opens tools/audit/briefs/fixer.md (moved to dev/governance/roles/fixer.md), absent from the tree` and `(role record): opens .claude/workflows/wave-4-groups.json, absent from the tree`. At the head's samples it prints none (rc=0). The class is enumerated by `jq -r '.roles|to_entries[]|.key as $k|.value.opens[]|"\($k) \(.)"'` over main's file with a `test -e` per path: 8 sample paths, these 2 absent, the other 6 present; the new check is the rule that enumerates the class from now on.

## Raise justification

The budget-raise gate reads `roles.*.opens` as a sample that may only grow, so the re-point of record's path and the drop of policy's path read as two raises, though no cap value moves. The orchestrator relayed the ruling that mandate 6893738184 covers re-pointing these two dead sample paths.
Payments tried: (1) keep the dead paths and add the present files beside them, which needs no raise, but the new absent-path refusal then refuses the table, so it costs the fix itself; (2) drop record's dead path without re-pointing, which leaves the record role's sample without the round's groups file that seat opens (record measures 5907 instead of 7242), under-charging the cap the finding is about; (3) re-point policy's path instead of dropping it, which would list `dev/governance/roles/fixer.md` twice in one sample. No payment improving the architecture exists: the change touches no production code, and `tools/audit/archscore/score.py --diff` reads it NULL.
Architecture score: dS +0.0000 NULL

## Figures

- Role caps at the head, before and after the re-point, identical: fixer ~6295 (cap 5852 + band 500), record ~7242 (cap 7405 + band 500), policy ~10021 (cap 9958 + band 500): `node tools/policy/policy_lint.mjs --budgets`. No cap is re-recorded: none falls more than 500 below its cap, and none exceeds cap plus band.
- Architecture score dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc HEAD`.

## Red checks

- prepr.sh's machinery ratchet `TARGET nonproduction_merges` refusal is inherited from main, not this diff: it refuses any non-production pull request at the current anchor, and PR #4012's re-anchor clears it.
- `budget-raise-gate`: the two sample edits above, under mandate 6893738184 with the `## Raise justification` section.

## Forward-carry

none

## Friction

none

