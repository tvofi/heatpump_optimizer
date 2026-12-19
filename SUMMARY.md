STATUS: PARTIAL

# R12 pre-intake finder: D3 slice 2 of 3 (seat D3-s2)

Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (detached worktree).

Slice: scopes.json D3 `seats` index 1 = `s2` (files: sensor, binary_sensor, climate, switch, button, entity,
store, ledger, snapshots, payload, inputs, topology, entry_config, diagnostics, accuracy, services, const, __init__).

Universe (D3 brief M1: unpinned sites and surviving mutants of `tests/mutation_table.py --scope full`, this seat's cells):
`PYTHONPATH=tests/hastub python3 tools/audit/enumerate.py d3-sites | grep -E 'heatpump_optimizer/(sensor|binary_sensor|climate|switch|button|entity|store|ledger|snapshots|payload|inputs|topology|entry_config|diagnostics|accuracy|services|const|__init__)\.py:' | grep -vE ' (killed|triaged)( #[0-9]+)?$'`
universe=51 (18 unrecorded + 33 debt:D3-s2) of 1292 inventory sites in these files (1222 killed, 19 triaged).

Pre-screen in progress: all 51 mutants driven in one `mutation_table.py --anchor` run over every recorded driver
whose closure contains the file, minus stress.py/edge.py/backtest.py, plus env_drift.py --all.

Checkpoint: baselines (33 drivers) and the null control (__init__.py:38 NULL_COMMENT, survived every driver) done; mutants being driven.
check that should fail); mutation drive still in its baseline phase.

Checkpoint 16:40Z: the all-51 drive was stopped at 16:18Z (projected ~5 h at ~4 mutants per 25 min on 4 cores,
verdicts printed only at the end); re-driving a consequence-ranked subset of 15 sites (13 anchors) instead.
