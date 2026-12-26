Fix review: merge abdbc16458d5510bbc7f9ced2303a442cac5e439
pending-ci: gate
pull request #4935; unsigned: no bus nonce yet

This head is fdd98843 (merge: `probe/pre-batch-f-fdd98843-local`, whose text follows) plus one commit of two lines, read in full:

- `.github/CODEOWNERS` gives `tests/solve_state.py`, a new file of this batch, its owner beside the other shared test files. It adds an owner and takes none away.
- `tests/card.mjs`: the pattern built from collected names escapes a backslash as well as `$`. For every name the test can collect (word characters and `$`) the pattern is the same string as before, so the check reads the same; a name with a backslash now matches itself (`ev/escape.txt`).

No production line changes and no measured file but `tests/card.mjs`, whose line count is unchanged. The readings below hold for this head.

Batch F, its members reviewed at their own shas before. This verdict is about the join: the merges with main (last 4fe49cec), what they lose or add, and the repairs made after them. fdd98843 is 266b0070 plus one commit that changes dev/audit/config/scopes.json alone; 266b0070 has the content of b747001e, tree bf742a9d.

Merge, no condition left. `tests/closure.py check` is rc 0 on the recordings made at 266b0070's content: the committed closures cover every file the run touched (`ciproxy/batchf3-b747001e`, logs/004.log and logs/005.log).

## The merges with main

- No production line changes in the merge with v11.2.0 but the version, and one comment line in the merge with the tools batch. Nothing of main is lost.
- No row of `tests/structure_budgets.json` is above main's; one, `coordinator_module_reach`, is new with this batch.
- The solver is main's: `optimizer.py` differs in one comment.
- The moved ledger rows were checked one by one; none hides a line of its own.

## The repairs after the merge

- `tests/doc_claims.py` was red: four entry parameters were typed `Any`. They have their types now; rc 0.
- `tests/harness_headers.py` was red: the importer list of documentation claim C35 lacked `pump_slots.py`. Re-recorded; rc 0 at 65b93716.
- `tests/arch_score.py` was red at 662463de: three planted cheats (rt_58, rt_58b, rt_58c), which came to main while the batch was built, no longer raised `literal_clone_copies`. The batch's own change to that counter let a respelled value hide a nested copy: 107 copies before the cheat and 106 after it, where main's counter reads 107 and 108. That change and its test are taken out; the counter is main's again to the byte. In the box at this content the script passes, rc 0, 1694 s.

## The one-file change after 266b0070

The finder scopes of dimension D5 are cut anew: whole files move from slices 2, 4, 6, 8 and 9 into slice 1, which carries the same four steps. `tools/audit/check_scopes.py --ref` at this head, run by the reviewer: rc 0, no cell owned twice or by nobody, every D5 slice under its cap of 4500 units (largest 4477, one file that cannot be split). No production file, no test and no closure recording changes, so the runs below carry.

## Runs at the content before that change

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
