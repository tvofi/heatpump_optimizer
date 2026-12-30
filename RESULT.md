VERDICT: BLOCKED -- the mutation table script refused to start; zero sites driven; the job is not complete

# brc-pins-6 result

Tree: d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc (preview of Batch R + Combi, refs/heads/probe/pre-t-brc-preview-1925)
Base N: a5b4956115a9a399e00bf0a157b2f22779569653 (`git merge-base origin/main d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc`)

Command:

    python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 6/6

rc: 1

Output (whole output, it is three lines):

    MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:
        - custom_components/heatpump_optimizer/zone_physics.py:simulate_nzone RETURN_DEL 52aa7d43: disposition names no site the inventory generates (old pin '    return _assemble_nzone_run(recorded, air, slab, start, shape, ops.slabs.tolist(), n_sub, full_tracks)')
    RC=1

Counts:

- sites driven: 0
- killed: 0
- surviving: 0 (none recorded; the script did not run)
- not run: not enumerated; the script refused before it inventoried shard 6/6

Survivors: none. Sites not run: none listed, for the same reason.

What the refusal says, read from the tree and not acted on: the ledger pins the line of `simulate_nzone` as it was before the stood_1d argument. At line 634 of custom_components/heatpump_optimizer/zone_physics.py on this tree the call is

    return _assemble_nzone_run(recorded, air, slab, start, shape, ops.slabs.tolist(), n_sub, full_tracks, stood_1d)

so the RETURN_DEL 52aa7d43 disposition in the ledger no longer matches the inventory. This is an observation only; no fix was attempted.

Files: the tool wrote nothing. tests/mutation_ledger/ is unchanged (killed_by, survivor_triage). No file was changed by hand. The tree is clean apart from this file.

Next step for whoever owns the ledger: re-record or re-dispose the zone_physics.py RETURN_DEL 52aa7d43 entry against the current line, then re-run shard 6/6. The frozen head carries this code, so the same refusal is expected there until that entry changes.
