VERDICT: INCONCLUSIVE -- the mutation table reached no verdict on any site of shard 6/6

Box: brc-pins2-6. Tree: ff5653914737eb098b188cf9931dfa50e7ae45cc (preview of Batch R + Combi).
Base N: a5b4956115a9a399e00bf0a157b2f22779569653 (`git merge-base origin/main ff5653914737eb098b188cf9931dfa50e7ae45cc`, computed after the full-history fetch completed).

Command:
    python3 tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 6/6

Return code: 0 (the script exits 0 even when it prints MUTATION TABLE INCONCLUSIVE; the verdict is the text, not the rc).

Counts:
- sites driven: 0 (the script stopped at baseline checks before any mutant verdict)
- killed: 0
- surviving: 0
- not run: 26 (shard 6/6 of 26 new unpinned site(s) against N; 173 unpinned sites of 13363 candidates, 13 at the ratchet base)

The run's own statement: "the baseline is already red" in four drivers, so no mutant's verdict means anything in this run:
- tests/typing_ruler.py: rc=1, errors grew 0 -> 2 (no-untyped-call 0 -> 2); pinned census exited 1 under HPO_TYPING_PYTHON
- tests/guard_pins.py: rc=1, IndexError: tuple index out of range
- tests/config_flow_steps.py: rc=1, failed=2 (an install from the full initial walk reloads ['building']; null control reloads ['tuning', 'building'])
- The null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived every driver (its baseline checks passed for env_drift.py and assistant.py).

Not read here: the per-site lines of the 26 sites not run. The tool printed the count only, not one line per site, so no survivor line and no not-run line can be quoted from this output. No judgement on any survivor, since there are none recorded.

Files the tool wrote under tests/mutation_ledger/: none (git status was clean after the run).
Red history of commits in the box's body lint: UNCHECKED (boxlint).

Last 30 lines of the output are in mutation_shard6_6.log (full log, 62 lines). Lines are reproduced verbatim.

Carry: none
