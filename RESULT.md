VERDICT: NOT RUN -- tests/mutation_table.py refused to start (rc=1); no site was driven

Tree: d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc (preview: join 2508095016), checked out from refs/heads/probe/pre-t-brc-preview-1925 history.
Base N: a5b4956115a9a399e00bf0a157b2f22779569653 (`git merge-base origin/main d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc`).
Full history fetched (`git fetch -q --unshallow --tags origin`), rc 0.

Command:

    python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 4/6

rc: 1

Whole output (the script's full output; it is 3 lines, so this is its last 30 lines too):

    MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:
        - custom_components/heatpump_optimizer/zone_physics.py:simulate_nzone RETURN_DEL 52aa7d43: disposition names no site the inventory generates (old pin '    return _assemble_nzone_run(recorded, air, slab, start, shape, ops.slabs.tolist(), n_sub, full_tracks)')
    RC=1

Counts:
- sites driven: 0
- killed: 0
- surviving: 0
- not run: not countable from this run. The script refused before it drove any site, so it printed no inventory of sites and no survivor or not-run lines. The only site it named is the refused disposition above, `zone_physics.py:simulate_nzone RETURN_DEL 52aa7d43`.

Per the brief, nothing else was tried: no file was changed by hand, and tests/mutation_ledger/ was not written (the tool wrote no files). The refusal is for the ledger entry 52aa7d43 in simulate_nzone (zone_physics.py); the next step belongs to whoever owns that ledger entry.

Comms: `seat_comms.sh init brc-pins-4` ran; the heartbeat loop was started. The mutation-table result above is complete as far as the script allowed.
