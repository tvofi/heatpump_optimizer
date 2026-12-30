VERDICT: INCOMPLETE (refused at start: the mutation tool did not run; shard 5/6 not driven)

# brc-pins-5 result

Tree: d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc (preview: join 2508095016), checked out detached.
Base N: a5b4956115a9a399e00bf0a157b2f22779569653 (`git merge-base origin/main d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc`).

## Command and return code

    python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 5/6

rc = 1

## Output (whole; the tool printed nothing else)

    MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:
        - custom_components/heatpump_optimizer/zone_physics.py:simulate_nzone RETURN_DEL 52aa7d43: disposition names no site the inventory generates (old pin '    return _assemble_nzone_run(recorded, air, slab, start, shape, ops.slabs.tolist(), n_sub, full_tracks)')
    rc=1

## Counts

- Sites driven: 0
- Killed: 0
- Surviving: 0 (no survivor lines; none printed)
- Not run: not counted. The tool refused before it enumerated the shard, so no site-not-run lines exist to list.

## Ledger

The tool wrote no files. `git status` is clean after the refusal, so there is nothing under tests/mutation_ledger/ to commit. The refusal is the tree's own ledger: the disposition for `custom_components/heatpump_optimizer/zone_physics.py:simulate_nzone`, RETURN_DEL `52aa7d43`, names a pinned line (`return _assemble_nzone_run(...)`) that the inventory no longer generates at this tree. This was not repaired by hand, per the brief.

## Not done

Nothing else was tried. The shard was not run, so no survivor or killed-site judgement exists for this box. The rest of the shard needs a tree whose ledger agrees with the inventory.
