# brc-pins-1 RESULT

VERDICT: REFUSED (script did not start; shard 1/6 not run)

Tree: d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc (preview, probe/pre-t-brc-preview-1925)
Base N: a5b4956115a9a399e00bf0a157b2f22779569653
Command: python3 tests/mutation_table.py --scope changed --base <N> --pin-killed --shard 1/6
rc: 1

Whole output (verbatim):

```
MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:
    - custom_components/heatpump_optimizer/zone_physics.py:simulate_nzone RETURN_DEL 52aa7d43: disposition names no site the inventory generates (old pin '    return _assemble_nzone_run(recorded, air, slab, start, shape, ops.slabs.tolist(), n_sub, full_tracks)')
RC=1
```

Sites driven: 0. Killed: 0. Surviving: 0. Not run: all (refused before start).

No file was changed by hand; no tests/mutation_ledger files were written. No judgement on the refusal is made here.
