INCOMPLETE -- the mutation table refused to start; no site was driven.

## Command

    python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 2/6

Tree: d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc (preview of Batch R + Combi).
Base N: git merge-base origin/main d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc = a5b4956115a9a399e00bf0a157b2f22779569653

## rc

Script exit code 1 (RC=1).

## Last lines of output (whole output, 5 lines)

```
N=a5b4956115a9a399e00bf0a157b2f22779569653
MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:
    - custom_components/heatpump_optimizer/zone_physics.py:simulate_nzone RETURN_DEL 52aa7d43: disposition names no site the inventory generates (old pin '    return _assemble_nzone_run(recorded, air, slab, start, shape, ops.slabs.tolist(), n_sub, full_tracks)')
RC=1
wrapper rc=0
```

## Counts

- sites driven: 0
- killed: 0
- surviving: 0
- not run: all (the table never started)

## Survivors and sites not run

None produced: the script refused at start, so no survivor line and no not-run line exist.

No ledger file under tests/mutation_ledger/ was written by this seat; no file was changed by hand.

The refused site is a stale pin in the ledger (RETURN_DEL 52aa7d43 in zone_physics.py simulate_nzone): its old pin text no longer matches the deterministic inventory. Not judged here; the owner of the ledger should re-derive that disposition.

Carry: none (no verdict in this result; the refusal is the finding).
