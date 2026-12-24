# Architecture score study, step 0: the shared evidence set

The code read is main at `d38f3c78617cb8970231010a68a910e42bffddb5` (PIN). Complete: all three stages, 466 production trees measured.

| stage | file | state |
|---|---|---|
| 1 | `data/defects.jsonl` one row per defect instance of rounds 9 to 12: id, class, what the fix touched, cost | complete |
| 2 | `data/defects_arms.jsonl` every arm's local value, per function and module, before the fix | complete |
| 3 | `data/merges.jsonl` every production merge of rounds 10 to 12: vector before and after, review rounds, reds, conflicts | complete |

`data/COUNTS.json` holds the published and held-out row counts. 532 of 1,929 rows are held out: whole clusters, where rows that
share a pull request, a roster group or a site are one cluster. The held-out ids could be recovered by running
`scripts/join.py` against the public register and subtracting. **Do not: a seat that does so voids its own result.**

**Corrected after the first stage 2 commit (`877328c2`):** sweep sites now resolve to the functions they name (before, 182 of them read
as missing), files created by a fix no longer count as touched code, and `panel-9` is present.

**Corrected again after `a85b7a0b`: 33 links were not fixes.** A pull request body also names a finding to say it was not built, was
refused or did not reproduce, and the first join read those as fixes. Every doubtful `body` link was read by hand; the row now
carries `ruled_out` with the reason, and six findings point at the pull request that really fixed them. **Anything computed from an
earlier commit's `fixed`, `prs`, `functions` or `cost` should be run again.** The held-out rows did not change.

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

## Reading `defects_arms.jsonl` and `panel-*.jsonl`

Same rows and order keys (`round`, `id`) as `defects.jsonl`, read in the tree at `before`.

- `arms`: for each touched function, the arms with a value there; an arm that is absent is 0. `size`: `[lines, statements, branches]`,
  the size control. `modules`: the arms summed per touched file, for the arms that only exist there. `missing`: changes to the
  card, which the diff charges to the whole file. Files a fix created are in `defects.jsonl` as `new_files`, not as touched code.
- `site_level`: for a sweep site, `function` when the register's free text names functions that exist in that tree, else `file`: 139
  sites are file-level, many of them comment-style findings ("sentence over 40 words"), which say nothing about code structure.
- `panel-9`, `panel-10`, `panel-11`, `panel-12` (each round's opening tree) and `panel-pin`: **every** function with its size and
  arms, touched or not; an entry without `::` is a whole file. This is the population a defect rate needs; the defect table alone holds only functions that were fixed.

Every value comes from the scorer's own code: `scripts/arms.py` wraps its functions and keeps what passes through. Checked: the vector
equals the scorer's on three trees (the PIN, v10.0.0, v7.0.0), each local sum equals the vector where it should, and
`scripts/plant_check.py` plants one function with known faults and sees seven arms move there and nowhere else.

**Arms whose place is weak.** Do not test these by function:

- file only: `import_cycle_modules`, `layer_violations`, `unused_boundary_imports`, `unread_private_globals`;
- whole tree only: `family_splits`, `family_orphan_overrides`;
- no sum check, they count something else locally: `coordinator_multiassigned_attrs` (attributes with several writers that the function
  writes), `duplication_copies` (clone members, not members less one);
- by name match: `private_cross_module`; card arms merge functions of one name, and a card fix is charged to the whole file, so
  **the card arms cannot be tied to a defect by function**;
- `literal_clone_copies` sits mostly outside functions; `untyped_payload_keys` falls back to the producer.

## Reading `merges.jsonl`

One row per merge on main's first-parent line in rounds 10 to 12 that changed production code: 354, of which 42 are held out.
The other 1,537 of the 1,891 pull requests merged there changed no production code, so no arm can move in them, and they are not listed.

- `vector_before`, `vector_after`: all 24 arms, by the scorer of the PIN on both sides. `today`: dS and rises with today's weights.
- `change`: `structure` or `revert` by title, else the roster's own kind, else `defect` when a register row links to it, else
  `unlabelled`. About half of the merges are `unlabelled`: the roster names no class for them and none was guessed.
- `review_ci`: `verdict_comments` counts review verdicts posted as comments (re-posts and carried verdicts included, so it is
  above the number of rounds); `reviewed_heads` counts distinct commits a review names; `stated_round_max` is the largest review
  round a verdict states, null in about half. The formal "changes requested" count is always 0 because the project posts
  verdicts as comments. **No verdict found means the record is missing, not that there was no review.**
  `red_runs` is a lower bound: a rerun that passed hides the failure, and cancelled runs are left out. **Nearly every merge has
  one, so use the count or `red_workflows`, not whether there was a red.**
- `conflicts`: each merge commit inside the branch is replayed with the repository's own merge drivers; `conflicted_merges`
  counts those that do not merge cleanly. A conflict solved by a rebase leaves no trace.
- `caused_escapes`: reports whose ledger names this merge as the cause (four merges in all).

## The sample size to use

**The rows are many and the independent observations are few: the open part's 321 fixed rows come from 106 distinct pull
requests** (17, 62, 16, 11 in rounds 9 to 12). Resample by pull request, not by row. `scripts/coverage.py data` prints this.

## What the record does not hold

- **Seat hours and tokens per group are recorded nowhere in the tree.** Both fields are null in every row. The old
  weights' 5.4 hours per instance rests on n = 3; nothing here replaces it with a measured hour of work.
- The escapes ledgers cover round 10 only. Rounds 9, 11 and 12 have `escape: null`, which is not "no escape".
- The ledgers name four causing pull requests, and none of them fixes a row of this table. `refix` is therefore empty
  everywhere: read it as not recorded, not as zero re-fixes.
- 1,490 of the 1,929 rows link to no production fix: findings still open or refuted, fixes outside production code, sweep
  sites, and reports the ledger rules out. A row without a fix must not be read as a function without a defect.
- A `group` link was not read by hand: that pull request is the group's, and may have left this one finding open.
- Rounds differ in how they were linked: round 12 leans on `group`, rounds 9 and 11 on `body`. Test any result per round.
- No row of the security dimension was found in the sources read; the count dropped is 0.

## Running it again

From a full clone of the repository, with `RAW` a directory holding `m9.json` (merged pull requests from the REST API since September),
`reg12.json` and `r12g.json` (round 12's register and roster, from the branches `handoff/audit-r12-plan-late` and
`handoff/audit-r12-roster`) and the rulings: `touch.py`, `join.py`, `table.py`, `need.py`, `arms.py batch` (about 17 s per tree on one
core), `review_ci.py`, `conflicts.py`, `assemble.py`. The rulings name held-out rows, so they are kept off this branch; the second
correction above says what they changed. The planned moves and the open pull requests are not measured here:
`arms.py one ROOT` reads any tree.
