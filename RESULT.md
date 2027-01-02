Fix done: 3bcb846946e032bc865ab5e4a869f553d39e9653
Branch refs/heads/handoff-wip/r13-caps-and-floors on origin/main 307d9a2dff98, four commits. BODY.md, TITLE.txt, STATE.md (with the coordinator.py edits) lie beside this.
Whole runs at the head, each exit 0: entities 3530, features 6456, features_plan 770, doc_claims 493, optimality 116, structure, class_ratchet, harness_headers, features_surface, guard_pins, setup_check, manual_plan, frontend, card.mjs, typing ruler, prepr (code steps skipped). The scoped gate's other scripts passed on a head that differs by four comments and one line of the card.
Mutants: 158 on the added lines, each run alone, the lines changed by later repairs again: 154 killed, 4 equivalent; `mutation_table.py --scope changed --max 0`: 0 unpinned.
Null control: 96 houses with both fields unset, same configuration, house and inputs of every plan to the byte on both trees. env_drift --all: 56 of 57 scenarios unmoved, config_flow moves as claimed.
A limit ends with its source: red on the base, where the three modules do not exist; green at the head; three mutants of that line redden it.
Architecture score against main: +0.0000, no metric rises. No budget raised; class_excess_loc, max_class_loc and module_excess_loc fall.
Review notes 1 to 8 of the design's third review are built.
The gate's wider scripts found defects of this branch, all repaired: a registry that kept an unloaded coordinator, zoned times ordered across the repeated hour, markers that are not finite, a cycle over its call count, a card rule written twice.

Notes
- No fuse field in SolveReadings: nothing would read it, the fuse is read each cycle into the boost state. Carry: dismissed: no reader for it
- The mean and the limit live in per-coordinator side tables, not in CoordinatorContext, which keeps the class budgets falling. Carry: dismissed: built so deliberately
- `power_limit` on the plan sensors is an object, `power_limit_gives_way_at` stands beside it. Carry: dismissed: shape chosen here
- An ask's own power cap under the lowest level gets no relief: it asks about the main fuse, which never gives way. Carry: dismissed: intended by design
- A disinfection under way keeps the supply on with a full fuse, as on main; read in the code, not decided here. Carry: dismissed: unchanged from main
- `ceilings.lowest_kw` must read the kept own level once a held level replaces `min_electrical_power`, with a joint check (limit 2.5, own 1.0, held 3.2). Carry: R13-SEAM-POWER-LOOP
- Rows for `power_limit_entity` and `indoor_humidity_temp_entity` are owed. Carry: R13-SETTINGS-TABLE
- The same two keys in the input ranking. Carry: R13-INPUT-RANKING
- Only the card's "why now" says the mold floor is raised; the away status and the savings view do not. Carry: R13-CARD-HOUSE
- Lifetime and text of the new notice follow the notices seam. Carry: R13-SEAM-NOTICES
- tests/cycle_budgets.json: main reads 12810 of 12932 loop_calls in winter/1z/space, this branch 12897; the next group that adds a read each cycle will breach it. Carry: R13-SEAM-POWER-LOOP
- The cost figures in BODY.md were measured before the last repairs, which left ceilings.py, the optimizer and the solve record alone. Carry: dismissed: no solver line changed since
- tools/audit/classes/n_staleness.py declares six hours as the longest healthy silence of both new inputs, the limit's documented contract; please check it. Carry: dismissed: for this review
- No red history read: there is no pull request. Carry: dismissed: nothing to read
