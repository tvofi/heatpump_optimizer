Fix review: request_changes f18e685fe34e39622ea273a71079d103f9166a6f two reds this diff adds: tests/mutation_table.py is refused (stale ledger row) and tests/entities.py fails (checks in the wrong seam script)

The production code needs no change. Both repairs are in tests/, each was tried here, and no other blocking fault was found.

## Blocking
1. tests/mutation_table.py: REFUSED at the head, passes at the base f7caa76e. Ledger row tests/mutation_ledger/killed_by/tank_memory.py/TankMemory.async_note.GUARD_OFF.81fa2203.json pins the `save_held` line this diff rewrote. mutation-autofix cannot repair it: `--pin-killed` is refused the same way. Repair tried: delete the row; `--pin-killed` then pins the new site (591ccf7b, killed by tests/features_dhw.py), 0 left unpinned, and the changed-scope table passes.
   Carry: #5143
2. tests/entities.py: 2 of 3533 fail, the features.py freeze and its null control, for one cause. The new checks are in tests/features_cycle.py, and the rule (dev/audit/harnesses/features_freeze.py) gives their home as tests/features_surface.py. The rule is clean at the base, refuses the head, and refuses the head merged with main 4989674191b5. A section of their own in features_cycle.py is refused too. Repair tried: move the block to tests/features_surface.py with its own R.section. Rule clean, 1482 of 1482 pass; on the base's production code exactly 2 fail, as in the old place. (entities.py as a whole was not run again after the move.)
   Carry: #5143

## Settled, no fault
3. Finder's harness h_m2_races.py (probe/r13-find-D1-s2-neon): clobbered_savers 10 at the base, 2 at the head; its perturbation wait_before_payload gives 8 at the base. The 2 left (room_history, tank_memory) are not the fault: with the load finished before the save starts they are also 2 at both ends. One seed's rows are not on the half hour, the other is overwritten by the probe's own newer reading.
4. Reviewer's probe, valid seeds, every read held while all savers run: 11 savers lose stored state at the base and at v12.0.0, 0 at the head. All ten of the finding, and room source.
5. Another saver by the finding's rule: the builder's eleventh (room source) is real; no twelfth. Read one by one: away, hybrid source, solve pace, off-restore, duty switch, slab, fault log, debug collection and scenario offer read before they save; thermal, price, ledger, accuracy and energy already wait.
6. Houses without the fault: documents after load then save are byte-equal, base and head. env_drift.py --all and card_drift.mjs pass; no claim or fixture is moved.
7. Update from v12.0.0: its saved documents, five refreshes over the first hour, unload, next boot: 18 documents, save counts and published values equal at base and head (only solve_time_ms differs).
8. Restart in the middle (reads held, all saves asked, every task killed): disk unchanged at the head; the base loses the boost document.
9. Nothing hangs: with reads that never end, or that raise, the shutdown and the last saves end and no seeded document changes. A save asked for meanwhile is written after the read (point 4).
10. Mutants, 17 drawn by the reviewer: 16 killed by tests/features_cycle.py.
11. VERSION, manifest and RELEASE_NOTES.md untouched. The head merges into main without conflict. Structure budgets: three rows go down, ratchet passes.

## Notes, not blocking
12. The survivor of point 10: boost.persist with its own payload built early. Every production caller already waits for the session restore, so no reachable path differs; the finder's harness does catch it.
   Carry: dismissed: same behaviour on every reachable path
13. Not covered, as the builder states: an unload whose session restore never reached the room-source read writes what the cycles hold. Measured the same at base and head, and only with a storage read that never returns.
   Carry: dismissed: unchanged from the base
14. Two overlapping loads of one key let a save through early (harness flag 1 at both ends). That is D1-s2-72, a separate finding.
   Carry: #5144
15. `if callable(data)` stands twice in a row in _BlockMemStore (tests/features.py) and in _sp_stops (tests/features_actuation.py); the second never acts.
   Carry: dismissed: harmless duplicate lines

## Runs the builder had not reported, done here
- Scoped gate against f7caa76e: 34 scripts, 33 pass, tests/entities.py fails (point 2). The serial run was stopped after 16 passing steps; the others were run singly on the same tree.
- Mutation table: point 1. Closures: features_cycle, features_dhw and features_actuation recorded again, the committed closures cover them; features.py was not recorded.
- Scenario null control: env_drift.py --all, point 6. The tests/scenarios.py the body names is not in the tree at either end.
- There is no pull request at this head, so there were no CI runs to read.
