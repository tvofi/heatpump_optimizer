Design done: 9938aaf5c6ecda395bf5e38ee5dce7a990f676c2
Note: design/r13-caps-and-floors.md on design/r13-caps-and-floors, with prototype.patch, harnesses and rows.tsv in the folder beside it.
Measured on refs/heads/handoff-wip/r13-solve-inputs-wip 1b13ad54476aba394f127d56ca594889b59ac83e; read against the block-floor repair 7d5c8ecada03039effee1514101046a5ee2a6ebf (#5108).

- One place makes every ceiling with its reason (`ceilings.fold`); a limit from another automation is one of them and binds for as long as the plan may stay in force (90 min at least, counted from the asking).
- A limit under the pump's lowest level: off, and the lowest level from two hours before rooms or tank leave their floor (`ceilings.relieved`).
- Mold floor from a day's mean of the vapour pressure, each humidity beside its own temperature.
- Null: 94 of 94 houses unchanged with the new fields unset.
- Closed loop, 0.5 kW on a 3 kW on/off pump, two days: no added hours of cold tap water above 0.2 h; rooms at most 0.4 K under the floor.

- Zone groups, closed loop on the solver's own model: as without the limit to within the rows of the note.
- FOUND.md 1 to 7: all taken. 1, 2 and 4 are in the prototype; 3, 5, 6 and 7 are written into the shape and the tests, not prototyped.

Open: zone groups on an independent house model, a loop with failing solves, points 3, 5 and 6, notice, options page, re-plan on a change, slow machine.
Decided by the lead: 6 h and 30 min, the pump may pass a limit it cannot run under but never the fuse's, the thermometer is an optional field.
