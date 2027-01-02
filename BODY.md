A new record holds what the heat pump did in each quarter hour of the last 14 days: running time, energy for rooms and for hot water, cost, price, five temperatures, and the reason for the plan. It is the recorder half of the coming look-back page, and it starts early so that the page has data on its first day.

Nothing a home sees changes on updating: no entity, notice or setting. The record is for looking. The plan, the learners and the totals never read it.

- `custom_components/heatpump_optimizer/day_record.py` is one fixed ring of 1,344 quarters and 15 columns. It hears runs from `running_signal.py`, the action as the coordinator adopts it, energy and cost from the settlement the ledger books, and temperatures from `inputs.py`.
- **A fault in the record stops at the record.** Ledger, action and start counter are untouched, and the next interval is recorded.
- **It is private.** It stays in `.storage` and in Home Assistant's backups, and is in no diagnostics file and no debug bundle. No file holds a row older than two weeks.
- It is kept when the learned values are reset, and deleted when the integration is removed (both ruled on 1 January 2027).
- A cell that is not known is empty, never 0. Without a power meter the energy is what was asked, and the column `metered` says so.

The approved design is `0fb1b3e8d2` on `design/r13-day-record`. Three things differ from it:

1. A file leaves out rows older than two weeks before the newest. The design let nothing but a new row remove an old one. In memory that still holds, so a wrong clock that is put right costs no old row; a restart while the clock is more than two weeks ahead does.
2. At a stop, the runs and the reason of the quarters since the last settlement are kept, with no energy. The design kept only the settled quarters.
3. `running_signal.py` is a file more: `held_until` says how far the settled class is known to have held.
