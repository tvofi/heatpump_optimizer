R11-RECUT-policy-budgets. The roles table of `dev/governance/config/policy_budgets.json` named two `opens` sample paths the tree no longer has: record's `.claude/workflows/wave-4-groups.json` (archived) and policy's `tools/audit/briefs/fixer.md` (moved to `dev/governance/roles/fixer.md`). `roleTokens` matches rule globs against the spelling, so a dead sample keeps charging the rules of its old home, and nothing refused it because `read()` follows `locate()` through the move.

`checkBudgets` in `tools/policy/policy_lint.mjs` now refuses an `opens` entry that `locate()` maps elsewhere or that is not on disk, with a self-test arm in `assertAcceptance` driving an absent path. record's dead path is re-pointed to `dev/programme/rosters/wave-r11-groups.json`, where a round's groups now live; policy's dead path is dropped, because its present file is already in the same sample. No cap is re-recorded: the three role figures are identical before and after, each inside its cap plus `_band`.

Carry 0 (PR 3668, item 6dc4eb15, the dead role sample paths) is closed in this diff: both absent paths are re-measured at the base and answered, and the new refusal keeps the class closed.

## Head

`b8917fd207595ae572317ad88b41b7a043749a87` is this PR's head, unchanged since the review at this SHA: this handoff changes only the body's `## Red checks`. Code commit `c68474c2b769aaa59cc014ea96bcf35192f5111b`; merge base `7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c`; `git merge-tree --write-tree origin/main HEAD` against origin/main `a7c5b6e5d94410425241a6a51053317d6d28eca6` reports no conflict (2026-12-03 04:10 UTC).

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

- `budget-raise-gate / budget-raise-gate` (job 143909016305 at this head): `RESULT budget_raises=2 count`, `REFUSED: no decisive review by tvofi (id 70032254) on this pull request`. Cause: the two `roles.*.opens` sample edits read as raises, by design (`## Raise justification`, mandate 6893738184). It goes green on the owner's or the mandate's approving review at this head, which is the gate working, not a defect. Cheaper detector: none exists; the gate reads a review that can only follow this handoff, and `prepr.sh` already predicted the raise before the PR opened.
- `governance / policy-docs` (job 143805569274, red on `758f0f0704` in this range, green at this head, job 143852968894): `FAIL target nonproduction_merges 453 <= 430 + band 5`, `machinery_ratchet: refused`. Cause: inherited from main, not this diff; the ratchet refused every non-production pull request at the anchor then current, and PR #4012's re-anchor cleared it, so the head's run passes. prepr.sh's machinery ratchet printed the same `TARGET nonproduction_merges` refusal locally. Cheaper detector: that local ratchet is it, and it ran; no further one exists for a refusal main's own state produces.
- `pr-contract / pr-contract` (job 143896973022): `PR-BODY: 2 error(s)`, because this section named the two checks above in short form or not at all. Cause: this body, fixed by this edit. Cheaper detector: `node tools/policy/policy_lint.mjs --pr-body`, with `--base`, `--head`, `--paths-file` and one `--red` per check above, run offline on this body before the push: `PR-BODY: 0 error(s)`, rc=0. Its standing cost is about three minutes with `--base` (it re-measures the budgets at both ends), and the remedy for this class is running it at every body edit, not a new detector.
- `tests / nightly-status` (job 143852968829, not a required context): `NIGHTLY FAILED: slow failed last night`, scheduled run 46784374957 on main at `590abfb`. Cause: main's nightly `slow` lane, outside this diff, which touches nothing that lane runs; owned by the lane's own fix on main. Cheaper detector: none for this pull request; the check grades main.
- `code-scanning alert 70 (py/overly-permissive-file)`: open on `main` at `tests/case_select.py:1368` since 2026-11-30, a file this diff does not touch. Cause: main's test helper, outside this diff; owned by a fix on main. Cheaper detector: none for this pull request; the alert grades main's tree.
- `gate`: red only by aggregation of `budget-raise-gate / budget-raise-gate` and `pr-contract / pr-contract` above (jobs 143909015051, 143909003480, 143902593703); answered by those two lines.

## Forward-carry

none

## Friction

none


