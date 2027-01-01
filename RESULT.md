Design done: 49ce89f2dc18dd8a2fe29e6e0269b36125617d59

Note: design.md on refs/heads/design/r13-day-record, with the prototype (spike/prototype.patch, applies on d162a52a6a) and its harness.
- Shape: one fixed ring of 1,344 quarters in the new day_record.py. It hears runs from running_signal, the reason from adopt_action, and energy, cost and temperatures from the settlement.
- Measured over ten kinds of house at 10, 30 and 120 minutes: kWh and cost agree with the ledger's totals within 0.0002; totals are identical to the untouched base; every seven-minute run is found.
- Budgets: about 1 to 3 bytes a cycle of 199 (B4), no entity attribute (B6), at most 29 ms of 100 on the loop with the Pi factor. File 64 KB, four writes a day. No structure budget is raised; the architecture score moves by -0.0104.
- One fault of the first prototype changed the shape: a single reading from a clock a year ahead emptied the record. Now only a settled interval opens or drops rows.
- Compared once with honest-saving (its wip at bb51d1b0bb): patches apply together, budgets hold. The saving's parts are month figures of the ledger and do not read this record.
- For the roster: the group also edits ledger.py, room_history.py and __init__.py. ledger.py is shared with R13-HONEST-SAVING.
- Not run: the full gate; tests/stress.py and tests/features.py on the prototype. features_surface, features_dhw and features_model pass; features_cycle needs one field on a stub; entities needs the census lines the note lists.
- brief_lint.mjs reads only JSON, so it could not check the note's paths.

Questions only the owner can answer:
1. The record shows, for two weeks, when the heat pump and the hot water ran. That can tell when somebody was home. It stays in Home Assistant's own folder and its backups and is never sent or put in diagnostics. Is it right that it has no switch to turn it off? The note says no switch.
2. "Reset everything" keeps the two weeks of room temperatures today. Should it keep this record as well? The note says yes.
