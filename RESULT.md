INCOMPLETE

Checkpoint pushed before host restart. 54 of 117 unpinned sites (51 ledger anchor files) are pinned and committed on refs/heads/handoff-wip/r13-learn-evidence-pins-agy at a9ba9cdb6d3271752c561b09a752612daaa38553 (base 03f78fe6c094bc634310a764eee63642e752718a).

## Completed runs
- `logs/fm-base.log`: `tests/features_model.py` whole baseline — RC=0 (`ALL 1326 FEATURE CHECKS (MODEL SEAM) PASSED`, 1556s).
- `logs/fm-s1.log`: `tests/mutation_table.py --pin-killed --base origin/main --shard 1/4 --jobs 4 --scripts tests/features_model.py` — RC=1 (28 pinned, 2 survived: `heat_energy.py:236 GUARD_OFF`, `heat_energy.py:631 RETURN_DEL`).
- `logs/fm-s4b.log`: `tests/mutation_table.py --pin-killed --base origin/main --shard 8/8 --jobs 4 --scripts tests/features_model.py` — RC=0 (14 pinned, 0 survived).
- `logs/pin-u2.log`: `tests/mutation_table.py --pin-killed --base origin/main --shard 2/2 --jobs 2 --scripts <13 fast scripts>` — RC=1 (18 pinned by `tests/features_inputs.py` and `tests/guard_pins.py`, 38 survived; 6 anchors overlap shard 8/8, faster driver kept).

## Survivors seen so far (still to be checked against remaining scripts / tests)
- `custom_components/heatpump_optimizer/heat_energy.py:236 GUARD_OFF` (survived `features_model.py` shard 1/4; not yet tested against all quick/long scripts).
- `custom_components/heatpump_optimizer/heat_energy.py:631 RETURN_DEL` (survived `features_model.py` shard 1/4; not yet tested against all quick/long scripts).

## Detached runs still in flight
- shard 3/4 (`tests/features_model.py`, 31 sites) — running detached.
- shard 4/8 (`tests/features_model.py`, 14 sites) — running detached.
- shard 2/4 (`tests/features_model.py`, 28 sites) — running detached.
- shard 1/2 (13 fast scripts, 61 sites) — running detached.

## Not yet run
- Final `python3 tests/mutation_table.py --scope changed --max 0`, `tests/structure.py`, and `tests/features_model.py` after merging all shards and fixing any true survivors.
