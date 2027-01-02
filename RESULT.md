INCOMPLETE

Live review of group R13-HA-RULES at ea9b43c2ed01e77d4cdd07fdfab441192b314982, unchanged since the findings went out and not frozen at 01:39Z. Merge base 4989674191b5ee3234660bd0163b33c0d2ca9c96. None of the five findings is answered yet. Blocking and open: 1, 3, 5 and the unpinned sites.

Open, by severity (texts in FOUND.tsv)
- Finding 1 (blocking): frontend.py:47-59 and 83-89 still serve a Home Assistant older than 2025.6.0, while the new check says that no such guard is left. A shim of that kind put back elsewhere is not caught either.
- Finding 3 (blocking, harness): two harnesses that ran at the base stop at the head on the renamed async_register_services, and the finder's reads 1, not 0, for 5158.
- Finding 5 (blocking): three rows of the mutation ledger name lines the change removed (_tibber_start_reauth in coordinator.py, _record twice in debugger.py), so mutation_table.py refuses before it drives anything.
- Mutation table, once those rows are out: three added sites are unpinned (coordinator.py:4537, debugger.py:649, inputs.py:270). My run of whether the suite kills them did not finish.
- Finding 2 (note, not new): frontend.py reads lovelace.mode, which 2026.12.4 no longer has: with YAML resources a warning with a traceback at every start, the same at the base.
- Finding 4 (note): the totals line of quality_scale.yaml says 50 and 4, the file holds 47 and 7.

Followed to the end and found right
- The whole diff is read, with every caller and reader of a changed line. An existing home notices nothing: no entity, unique id, service, option or stored key changes.
- Oldest and newest Home Assistant: the real-Home-Assistant lane gives 70 of 72 on 2025.6.0 and 71 of 72 on 2026.12.4. The base fails the same one on 2026.12.4 (ffmpeg and turbojpeg are missing on the machine); on 2025.6.0 it is the sampler's own control and the exit status it sets.
- The other version guards (store.py:63-73, sensor.py:70, the ai_task import, config_flow.py:543) cover things newer than the oldest allowed version and are needed.
- Faults: nine put back one at a time (the callback, last_reported twice, start_reauth, three statuses, the interval question, a new version range) are each caught by the new section (probe/rules_mutants.py).
- doc_claims.py 502 of 502, ha_contract.py all 4 conventions, harness_headers.py 123 of 123.

Not run: the scoped gate, closures, entities.py whole, env_drift.py --all. The pull-request body does not exist yet.
