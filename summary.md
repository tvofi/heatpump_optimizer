# Pin Shard 3/4 Summary: r12-post1500-p0-pin-4952-r9g-shard3

- Status: FAIL (MUTATION TABLE INCONCLUSIVE; command exit code 0)
- Head: `d036fe5100e05b4aa099b8363e0c4679839b8335` (`handoff/r12-pr4952-r9g-p1`)
- Base: `8eb4a0f4f7608feb81ee015a876dcdebb7dad08f`
- Shard: `3/4` (`136` of `532` new unpinned site(s) across `32` production file(s))
- Inventory: `775` unpinned site(s) of `12232` candidate sites (`247` at base)
- Command: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f --pin-killed --shard 3/4` (`TMPDIR=/var/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`)
- Pins ref (`refs/heads/handoff/r12-pr4952-r9g-pins-s3`): NOT pushed (0 `tests/mutation_ledger/killed_by/*.json` files written)

## Cause

`mutation_table.py` aborted before evaluating any mutants:

```text
baseline tests/env_drift.py: rc=1 failed=2 129s

MUTATION TABLE INCONCLUSIVE
  - the baseline is already red in tests/env_drift.py, so no mutant's verdict means anything.
```

Diagnostic run (`PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f`):

1. Unclaimed drift (`1`): `dhw_cold_tank` (2 leaves moved)
   - `dhw_cold_tank.power_schedule[24]: 0.324267 vs 0.324266`
   - `dhw_cold_tank.slab_temp_trajectory[34]: 24.463999 vs 24.463998`
2. Stale claim (`1`): `start_below_band` (no drift observed on this runner; `#996` runner-conditional class)
   - `start_below_band: D2 solver float rounding on SkylakeX (32 leaves, deferred_energy_cost -13.579748 -> -13.579749, power_schedule ~1e-6 kW): R12-SEAM-solver-tank-credit`

Note from `git log -p -n 3 -- tests/golden/claimed_drift.txt`: commit `e0222dce6b` removed the `dhw_cold_tank` claim and added the `start_below_band` SkylakeX claim.

## Killed

None (0 evaluated; baseline check failed before mutant execution).

## Survived

None (0 evaluated; baseline check failed before mutant execution).
