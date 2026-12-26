Fix review: merge 266b007092f0f92ba9a32388a397227a610d4a72
pending-ci: gate
unsigned: no pull request and no bus nonce yet

Batch F, its members reviewed at their own shas before. This verdict is about the join: the merges with main (last 4fe49cec), what they lose or add, and the repairs made after them. The content is that of b747001e, tree bf742a9d; the runs named below at b747001e are therefore runs of this head.

Merge, no condition left. `tests/closure.py check` is rc 0 on the recordings made at this content: the committed closures cover every file the run touched (`ciproxy/batchf3-b747001e`, logs/004.log and logs/005.log).

## The merges with main

- No production line changes in the merge with v11.2.0 but the version, and one comment line in the merge with the tools batch. Nothing of main is lost.
- No row of `tests/structure_budgets.json` is above main's; one, `coordinator_module_reach`, is new with this batch.
- The solver is main's: `optimizer.py` differs in one comment.
- The moved ledger rows were checked one by one; none hides a line of its own.

## The repairs after the merge

- `tests/doc_claims.py` was red: four entry parameters were typed `Any`. They have their types now; rc 0.
- `tests/harness_headers.py` was red: the importer list of documentation claim C35 lacked `pump_slots.py`. Re-recorded; rc 0 at 65b93716.
- `tests/arch_score.py` was red at 662463de: three planted cheats (rt_58, rt_58b, rt_58c), which came to main while the batch was built, no longer raised `literal_clone_copies`. The batch's own change to that counter let a respelled value hide a nested copy: 107 copies before the cheat and 106 after it, where main's counter reads 107 and 108. That change and its test are taken out; the counter is main's again to the byte. In the box at this content the script passes, rc 0, 1694 s.

## Runs at this content

`structure`, `arch_score`, `arch_score_head`, `entities` and `closure.py check`: rc 0, `ciproxy/batchf3-b747001e`.

`replay`, both sides on one machine (`ciproxy/batchf2-2dffeb3f-replay`): the same two `cycle_cost` rows are over their recorded budget on main and on the batch. Milliseconds a cycle costs differ by 1.6 % on the larger, where the budget was recorded on another machine.

## Runs that carry from earlier heads of the batch

rc 0: the feature scripts, `doc_claims`, `env_drift --all`, `card`, `card_drift`, `edge`, `rolling`, `optimality`, `validate`, `cycle_lane`, `finite_boundary`, `class_ratchet`. Home Assistant 2026.12.3 passes all 67 checks at ac02a021. What came after them is the score tool, its tests, the claims files and main's tools batch, which these scripts do not read. GitHub's gate runs them again at the pull request.

## Reds that are not this batch's

- `tests/stress.py`: `winter/tariff+cycle` and `winter/tariff+pv+cycle` go over the cost recorded for them on another machine. In the same run main solved all 54 scenarios on the same machine: no plan differs, no solver work grew, and the whole solve costs 1.017 times main's at the median and 1.054 times over the sweep, where 1.414 is allowed.
- The oldest supported Home Assistant: `hb:positive_control` fails because the box may not attach the sampler. `log:no_worker_exit` was red once in three runs: a race when Home Assistant stops, in code that is main's, and it costs two log lines.

## Notes

- Note: a copied call nested in another copied call is counted twice again by `literal_clone_copies` (finding D7-s1-06), since the change that cured it let the three cheats pay. Carry: R12-SEAM-structure-counters-F
- Note: the replay that starts when Home Assistant is stopping logs that its worker is gone; it could stay silent there. Carry: dismissed: main behaves the same and no plan or write depends on it, a one-line repair may ride with the next change of that function
