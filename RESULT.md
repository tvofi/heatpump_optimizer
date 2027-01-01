INCOMPLETE: review of f18e685fe34e39622ea273a71079d103f9166a6f; one red found, the rest of the scoped gate still running

RED: tests/mutation_table.py is REFUSED at the head and passes at the base f7caa76e: the ledger row TankMemory.async_note.GUARD_OFF.81fa2203.json pins a tank_memory.py line this diff rewrote. mutation-autofix cannot repair it (--pin-killed is refused the same way). With that row deleted, --pin-killed pins the new site (591ccf7b, killed by tests/features_dhw.py), 0 left unpinned.
Production code: no fault found so far.
