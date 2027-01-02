INCOMPLETE
R13-BACKUP-HEATER made ready for a cheaper builder: PREP.md. Read at main 33fe6194ce, with R13-HONEST-SAVING 13a949ad93, R13-MESSAGE-PATH 0a45ec7175 and R13-SEAM-FEEDS 12ca8d0271 in flight.

Findings by weight
1. A running electric heater raises the published saving. Who: a home with a power meter and any resistive heater. Line: ledger.py:801 `meter_calibration`, used by `build_savings_row`. What happens: the heater's kWh count as the pump drawing more than modelled, so the modelled thermostat is scaled up. What should: the heater's extra kWh stay out of the calibration. Proven: ledger probe, flat price 1, 72 heater hours that cost 216 move the saving from 144.00 to 187.20; the same at honest-saving's head. The probe is a made-up month: it proves the arithmetic, not how often a home meets it.
2. The receipt's heater line on main is not what the heater costs: only the draw over 1.15 times the nameplate, at spot without the fee, and nothing without a power meter or with both flags on. By reading `resistive_carve_out` and `book_metered`.
3. Two hand-overs to this group stand in its predecessors' designs and are missing from its roster entry (`carry` is empty): the heater as one more part of the saving, and one row of the message table.
4. The brief is narrower than the accepted idea card: hours and "what would avoid it" are not in it.

Followed and found right
- The heater lines sum with spot to the metered energy, and the receipt and the contract comparison count them (read, with their tests in tests/features.py).
- The card prints only the receipt lines named in `basis`, so a memo line does not show.
- The 30-minute limit on heater flags is ruled and stays.

Changed: nothing in the product. Run: one ledger probe on two commits, no suite.
Left: check finding 1 against the register; run the failing tests against a sketch of the fix; the message row's exact text and its mild-weather rule; the orphan designs for more heater hand-overs.
