Fix review: merge 25e21cba8e36db9b252c6994eee083f595340870
pending-ci: gate

This verdict is on the join. It stands on main 5b44b10d9568 and holds exactly the heads the members' verdicts name:

| member | head | verdict |
|---|---|---|
| stateless-moves | 19889418 | `probe/pre-stateless-moves-19889418-local` |
| platform-rules | 8d8c15c1 | `probe/pre-platform-rules-8d8c15c1-local` |
| rca-learned-setting | 06b41ffb | `probe/pre-rca-learned-setting-06b41ffb-local` |
| c15-speed | 7d02d97e | `probe/pre-archscore-c15-speed-7d02d97e-local` |
| ledgered-survivors-p2 | 8e5be100 | `probe/pre-ledgered-survivors-p2-8e5be100-local` |

## The five merges, each made again

Four equal the automatic merge. The fifth holds one hand resolution, tests/mutation_survivors.json, and nothing else.

- I worked that list out again from the merge base, row by row (`ev/surv.py`): 366 rows at the base, 344 on main, 239 on the member, no row changed on both sides, 217 joined. The file has 215. No row is extra or altered.
- The two missing rows are `dhw_learning.py`'s CONST d186cb3a and f91e5d03. Main's scan listed them after the member had pinned them. Confirmed by running tests/features_model.py on this head with both constants changed: exactly the two checks their `killed_by` rows name fail, and nothing else does.
- No anchor is both listed as a survivor and recorded in the ledger.
- tests/closures.json is the one file two members change besides. Every set in it holds what the members added and nothing they removed, and none names a deleted file (`ev/clo.py`).

## Run on this head

tests/features_model.py (704 checks), tests/structure.py, tests/layout.py, tests/comment_ratchet.py, tests/md_tables.mjs, `closeout.py --self-test` (58), `check-wave-script.mjs` (329) and `rules_sync.mjs --check`: all pass. No file of the integration changes, and no golden, claim file, budget or version. Outside the archived records nothing still calls the two deleted tools.

## Findings

- Note: message: the last merge's message says 217 joined and 215 written, and does not name the two retired rows or why. The pull request's body should.
  Carry: dismissed: paperwork, asked of the batch owner

## Still owed before the merge

- tests/arch_score.py on a cloud box at this head or a tree with the same score tool, as the c15-speed verdict asks.
  Carry: dismissed: a condition of the merge, not of the code
- The owner's approving review for the code-owned files, `calibration/expected.json` and tests/arch_score.py among them.
  Carry: dismissed: a condition of the merge, not of the code

## Not run

tests/arch_score.py, tests/entities.py, the closures check, the mutants behind the other new ledger rows, and the rest of the gate. No body for this head was read.
