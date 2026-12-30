VERDICT: INCOMPLETE (refused at start)

# brc-pins-3 result: mutation shard 3/6, preview head

Tree: d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc (preview: join 2508095016), checked out detached.
N = git merge-base origin/main d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc = a5b4956115a9a399e00bf0a157b2f22779569653

Command (run detached, output in a file, as the brief asks):

    python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 3/6

rc = 1

Full output (the whole of it, 3 lines plus rc):

    MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:
        - custom_components/heatpump_optimizer/zone_physics.py:simulate_nzone RETURN_DEL 52aa7d43: disposition names no site the inventory generates (old pin '    return _assemble_nzone_run(recorded, air, slab, start, shape, ops.slabs.tolist(), n_sub, full_tracks)')
    RC=1

Counts:
- sites driven: 0
- killed: 0
- surviving: 0
- not run: the whole shard. The tool refused before it drove any site, so there is no per-site line to list for survivors or for sites not run.

Files: the tool wrote nothing under tests/mutation_ledger/ (no ledger files were produced by this run). No file was changed by hand.

What stops the shard: the ledger entry for site RETURN_DEL 52aa7d43 in custom_components/heatpump_optimizer/zone_physics.py (simulate_nzone) has a disposition that names no site the inventory generates on this head. The brief says that if the script refuses to start, publish its whole output and try nothing else, so this is reported as it is and not repaired here. No judgement on the cause is made in this result.

Note for the frozen head: this refusal is on the preview tree. The frozen head brings repairs of tests and the hot-water patch 905afe72cb; whether that removes this disagreement is not known from this run.

Path check: the output above holds repository-relative paths only; no home or temporary paths of this box are in this file.
