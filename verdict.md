Fix review: merge 65b937161fa9c94ff484f9861ea13514bf45b741
pending-ci: gate
unsigned: no pull request and no bus nonce yet

Batch F, its members reviewed at their own shas before. This verdict is about the join: the merge with main 659aa761 (v11.2.0), what it loses or adds, and the repairs made after it.

Merge, on three conditions, all read before the merge and none needed before the pull request opens:

1. `tests/entities.py` rc 0 at this head (running in `batchf-65b93716-claims-four`);
2. `replay`'s `cycle_cost` no worse than main's, both run in turn on one machine (`batchf-65b93716-replay-pair`). At 0bb87ad2 it was red in a box on two fixtures; main had not been read beside it;
3. `tests/closure.py check` green at this head.

## The merge with main

- No production line changes in the merge but the version. Nothing of main is lost. The power switch at stop and the learned mean draw arrived whole.
- No row of `tests/structure_budgets.json` is above main's; one, `coordinator_module_reach`, is new with this batch.
- The solver is main's: `optimizer.py` differs in one comment.
- The moved ledger rows were checked one by one; none hides a line of its own.

## The repairs after the merge

- `tests/doc_claims.py` was red: four entry parameters were typed `Any`. They have their types now; run by the reviewer, rc 0.
- `tests/arch_score.py` was red: three planted attempts had been rewritten for the new coordinator, while they are applied to a pinned, older tree. They are main's bytes again. In the box at ac02a021 the script passes whole, 2334 s.
- `tests/harness_headers.py` was red: the importer list of documentation claim C35 lacked `pump_slots.py`. Re-recorded; in the box at this head rc 0.

## Which runs carry

From 0bb87ad2 to this head only the three planted attempts and the two claims files change, and no test but `arch_score.py`, `harness_headers.py` and `entities.py` reads them. So these runs carry, all rc 0: the feature scripts, `structure`, `doc_claims`, `env_drift --all`, `card`, `card_drift`, `edge`, `rolling`, `optimality`, `validate`, `cycle_lane`, `finite_boundary`. `class_ratchet` is rc 0 at this head. Home Assistant 2026.12.3 passes all 67 checks at ac02a021.

## Reds that are not this batch's

- `tests/stress.py`: `winter/tariff+cycle` and `winter/tariff+pv+cycle` go over the cost recorded for them on another machine. In the same run main solved all 54 scenarios on the same machine: no plan differs, no solver work grew, and the whole solve costs 1.017 times main's at the median and 1.054 times over the sweep, where 1.414 is allowed.
- The oldest supported Home Assistant: `hb:positive_control` fails because the box may not attach the sampler. `log:no_worker_exit` was red once in three runs: a race when Home Assistant stops, in code that is main's, and it costs two log lines.
- `entities.py` at 0bb87ad2 was killed by the box after 2206 s without a red check before it. It proves nothing in either direction, hence condition 1.

## Notes

- Note: the replay that starts when Home Assistant is stopping logs that its worker is gone; it could stay silent there. Carry: dismissed: main behaves the same and no plan or write depends on it, a one-line repair may ride with the next change of that function
