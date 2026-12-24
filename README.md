# Architecture score study, step 0: the shared evidence set

The code read is main at `d38f3c78617cb8970231010a68a910e42bffddb5` (PIN). Published in stages.

| stage | file | state |
|---|---|---|
| 1 | `data/defects.jsonl` one row per defect instance of rounds 9 to 12: id, class, what the fix touched, cost | in this commit |
| 2 | `data/defects_arms.jsonl` every arm's local value, per function and module, before the fix | in progress |
| 3 | `data/merges.jsonl` every production merge of rounds 10 to 12: vector before and after, review rounds, reds, conflicts | in progress |

`data/COUNTS.json` holds the published and held-out row counts. 532 of 1,929 rows are held out: whole clusters, where rows that
share a pull request, a roster group or a site are one cluster. The held-out ids could be recovered by running
`scripts/join.py` against the public register and subtracting. **Do not: a seat that does so voids its own result.**

## Reading `defects.jsonl`

- `kind`: `finding` (a judged finding), `report` (an owner's or outside report, from the hand-read escapes ledgers),
  `sweep-site` (a place the class register names for a class; it has no fix of its own).
- `fixed`: a merged pull request that changed production code is linked. `link_production` says how, strongest first:
  `escape` (the ledger names it), `body` (its body names the id and it belongs to the row's group), `body-only`,
  `group` (only the group is matched), `issue`. **`group` rows are the weakest: the fix is the group's, not the row's.**
- `functions`: `file::function` to lines changed, in the tree BEFORE the fix, for the whole pull request. A pull request that
  fixes several findings gives them all the same functions, so weight a row by `1 / cost.shared`.
- `before`: the commit to read the arms at.
- `cost`: `open_h`, `work_h` (wall clock, waiting included), `lines`, `fix_prs`, `shared`.
- `escape`: true, false, or null where no ledger covers the row.

## What the record does not hold

- **Seat hours and tokens per group are recorded nowhere in the tree.** Both fields are null in every row. The old
  weights' 5.4 hours per instance rests on n = 3; nothing here replaces it with a measured hour of work.
- The escapes ledgers cover round 10 only. Rounds 9, 11 and 12 have `escape: null`, which is not "no escape".
- The ledgers name four causing pull requests, and none of them fixes a row of this table. `refix` is therefore empty
  everywhere: read it as not recorded, not as zero re-fixes.
- 1,464 of the 1,929 rows link to no production fix: findings still open or refuted, fixes outside production code, sweep
  sites, and reports the ledger rules out. A row without a fix must not be read as a function without a defect.
- Rounds differ in how they were linked: round 12 leans on `group`, rounds 9 and 11 on `body`. Test any result per round.
- No row of the security dimension was found in the sources read; the count dropped is 0.
