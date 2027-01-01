# hotfix-r13-store-save (D1-s2-71, #5143)

INCOMPLETE: code and tests are done and pushed; the scoped gate, the mutation table, closures and the scenario null control are still running. Review can start.

- Branch: handoff-wip/r13-hotfix-store-save, on handoff-wip/r13-hotfix-joined (f7caa76e9c).
- Fix: `QuarantiningStore.async_save` calls a function argument after the wait; 11 savers pass one; boost (scheduled path) and room source also wait for the session restore.
- Proof: new checks in tests/features_cycle.py: red on the base (11 savers clobbered; never-ending read check fails), green at the head.
- The finder's harness (`dev/audit/rounds/round13/D1/s2-twin/h_m2_races.py`) is on no branch reachable from origin, so it was NOT run at either end; the checks above reproduce its method (hold the startup read, save, read the disk).
- Passed: tests/structure.py (three improved rows recorded), tests/closure.py no-copies, tests/doc_claims.py (493).
- Test edits: fake stores that record the saved document now call a function argument; `tests/features.py` stays under its frozen line count.
- Not covered: at an unload where the session restore never finished reading the room source, the last room-source save still writes what the cycles hold, as the base does.
- Release note: "A save made while the integration was still starting could replace stored data, such as learned hot-water habits or a running boost, with empty values; it now waits until the stored data has been read."

Fix done: f18e685fe34e39622ea273a71079d103f9166a6f
