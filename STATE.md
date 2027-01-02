INCOMPLETE
R13-BACKUP-HEATER made ready for a cheaper builder: PREP.md, with the tests written out and a sketch of the fix. Read at main 33fe6194ce, with R13-HONEST-SAVING 13a949ad93, R13-MESSAGE-PATH 0a45ec7175 and R13-SEAM-FEEDS 12ca8d0271 in flight.

Findings by weight
1. A running electric heater raises the published saving. Who: a home whose power meter also sees a resistive heater. Line: ledger.py:801 `meter_calibration`, used by `build_savings_row`. What happens: the heater's kWh count as the pump drawing more than modelled, so the modelled thermostat is scaled up. What should: the heater's extra kWh stay out of the calibration. Proven by a ledger probe at main and at honest-saving's head: 72 heater hours that cost 216 move the saving from 144.00 to 187.20. The month is made up: it proves the arithmetic, not how often a home meets it. NEEDS A DECISION: the fix moves a published total (PREP.md Q2).
2. The group's own line cannot ship without that fix: in the same month the heater would stand at -144.00 beside "Less electricity" 331.20, where 158.40 is right.
3. The receipt's heater line on main is not what the heater costs: 1.05 kWh of 3 at nameplate 3 kW, nothing at nameplate 5 kW (probe); nothing without a power meter or with both flags on, and no fee (read).
4. Two hand-overs to this group stand in its predecessors' designs and are missing from its roster entry, whose `carry` is empty: the heater as one more part of the saving, and one row of the message table.
5. The brief is narrower than the accepted idea: hours and "what would avoid it" are not in it (PREP.md Q1).
6. The group need not touch `sensor.py`, so its place in that file's order can go and R13-INPUT-RANKING need not wait for it there.

Followed and found right
- The heater lines sum with spot to the metered energy, and the receipt and the contract comparison count them (read, with their tests).
- The card prints only the receipt lines named in `basis`, so a memo line does not show (read).
- With no heater, no key appears and no figure moves (null check, before and after the sketch).
- The 30-minute limit on heater flags is ruled and stays.

Run: the ledger probe, the carve-out probe, and the tests in PREP.md. The eight money checks: seven fail at honest-saving's head and the null passes; all eight pass with the sketch.
The wiring test and the message's detector test pass with the sketch too.
Not run: any suite, gate, type check, or the existing tests over the edited functions. Nothing in the product was changed.
Left: the decision on finding 1; the card's and the docs' sentences about the parts; the remaining separate designs, not searched for heater hand-overs; the message text in four languages.
