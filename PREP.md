# R13-BACKUP-HEATER, prepared for the builder

Read at main 33fe6194ce, R13-HONEST-SAVING wip 13a949ad93, R13-MESSAGE-PATH wip 0a45ec7175, R13-SEAM-FEEDS wip 12ca8d0271.
Marks: [M] measured by a probe for this file, [R] read in the code, [J] judgement. Code blocks marked "sketch" have not been run.

## 1. What the group owes

Brief, whole: "What the electric heater costs, as one line of the same settlement and one row of the message table. No signal, no line." Size S, severity low, no design, findings none, issues none, carry none.

Two hand-overs stand in the designs of its predecessors and are missing from the roster's empty carry list:

- C1, from design/r13-honest-saving: "The electric heater's own line joins as one more part, taken from 'Less electricity'. Carry: R13-BACKUP-HEATER."
- C2, from design/r13-message-path: R13-BACKUP-HEATER owes one row of the message table.

The accepted idea (RULINGS.md 2026-12-31, judge card 19) is wider than the brief: "The month's page says how many hours it ran and the extra cost, and what would avoid it. If it runs in mild weather you hear the same day." See question Q1.

## 2. True today?

- Main books heater kWh already, on lines of their own: `backup_heater`, `dhw_booster`, `immersion` (payload.py:164-173), cut out of the spot line by `pump_signals.resistive_carve_out` and printed on the month's receipt in six languages. [R]
- That line is not "what the heater costs". It holds only the draw over the latch threshold, 1.15 times the nameplate. With nameplate 3 kW, compressor 1.5 kW and element 3 kW it books 1.05 of the element's 3 kW; with nameplate 5 kW it books nothing. Both flags on: nothing. No power meter: nothing. It is the whole spot cost, without the grid fee, and not the extra over what the pump would have cost. [R]
- C1 is still owed: honest-saving's head has four parts (`cheaper_hours_sek`, `cooler_rooms_sek`, `stored_heat_sek`, `less_energy_sek`) and no heater. [R]
- C2 is still owed: no row for it in `messages.MESSAGES`. [R]
- NEW, F1: a running heater RAISES the published saving. `MonthlyLedger.meter_calibration` (ledger.py:801) divides metered kWh, the heater's included, by the plan's kWh, and `build_savings_row` scales the modelled thermostat with it. Flat price 1, 720 h, plan 1.0 kW, thermostat 1.2 kW, a 3 kW element on top of an unchanged compressor: [M, same figures at main and at honest-saving's head]

      heater hours   calibration   published saving   heater's cost
        0            1.000         144.00               0
       11            1.046         150.60              33
       24            1.100         158.40              72
       72            1.300         187.20             216
      200            1.833         264.00             600

  The rise is (thermostat kWh / plan kWh - 1) x heater kWh x price, and it fits all five rows. The probe proves the arithmetic; it does not say how often a home meets it. Not yet checked against the register.

## 3. The fix and its one owner

Owner of the figure: `ledger.py`. Take the kWh the settlement already cuts out (`Metered.resistive`); do not add a second way to measure the heater. [J] `PumpElectricHeat.split_draw` reads over the plan's ask, which #2729 showed is mostly compressor.

One memo line, `SAVINGS_HEATER_LINE = "savings_heater"`, booked per settled part: extra kWh = heater kWh x (1 - 1/COP of that step, at least 1); its money = extra kWh x the paid price of the actual draw (spot, fee and solar cover as `savings_actual` has them).

The same line answers both C1 and F1:
- Parts: the pump's own kWh and money are `savings_actual` less this line. Use those in the "cheaper hours" formula, pass `saved + heater` into `_saving_parts`, publish `electric_heater_sek` = minus the line. The parts still sum to the total.
- Calibration: `meter_calibration` takes `savings_actual` kWh less this line's kWh. 72 h above: (936 - 144) / 720 = 1.1, thermostat 950.40, saving 14.40, heater -144.00, less electricity 158.40.
- Months booked before have no such line and do not move.

Without F1's half the new line would stand beside "Less electricity 331.20" in that month, which is not true. F1 moves a published total, so it is its own commit and question Q2.

Carrying it in without growing a parameter list: one more field on `SettleTerms` (default 0.0) and one more key in the `priced` dict that `_accumulate_energy` already builds.

Message row: a notice, not an event (an event needs a name, a data row, a detector, a documentation row and six languages; a notice needs one `set_issue`, six languages and one row).

## 4. Traps

1. `messages.MESSAGES` is read by longest prefix and a `pump_` row exists: an id beginning `pump_` is swallowed by it.
2. `messages.STEADY` tells a `look` notice only after its cause has stood one hour. A cause that ends with the heater is never told: latch it.
3. The heater's extra must be added back BEFORE the cap on "cooler rooms", or it cuts that part.
4. The memo line must not join `BILLED_LINES` or `ENERGY_LINES`: it would be billed twice (R9-UX-6).
5. `month_summary` publishes every line but `scenario_` ones, so the memo line reaches the receipt's `lines`. The card prints only names in `basis`, so it does not show. [R]
6. Flags are sampled when a cycle closes and go unknown after 30 minutes without a report (ruled; #4493 stays closed). Hours are a lower bound where a pump reports only on change.
7. Both flags on: hours count once, kWh cannot be split.
8. Month change: use `part.when` and `part.hours`, never the interval's.
9. `tests/features.py` is frozen: new checks go to `tests/features_surface.py` or its siblings. Ratchets have no headroom: keep arithmetic out of `coordinator.py`.
10. No flag ever on and no carve-out: no new key in the row, so the golden files stay byte for byte.
11. Leave the message out during disinfection, a boost, a pump fault (`pump_fault_hold` says it already) and while the pump reports its capacity limited.

## 5. Waits for

- R13-HONEST-SAVING (`_saving_parts`, the row keys, the card's parts table).
- R13-MESSAGE-PATH (the table), and R13-SEAM-NOTICES and R13-CARD-HELPERS under it.
- R13-SEAM-FEEDS in practice: it moves the latch to `event_watch.ImmersionWatch` (`coord._immersion.active`), and `event_watch.py` is the home of a detector's memory.
- R13-HYBRID-SOURCE comes after this group in `sensor.py`.

## 6. Questions, each with a default

- Q1: hours and "what would avoid it" are in the accepted card and not in the brief. Default: hours yes (one meta sum), advice no.
- Q2: may the published total move by F1? Default: yes, own commit, closed months unchanged.
- Q3: the heater's kWh are a lower bound. Default: keep the carve-out and say "at least".
- Q4: what is mild weather? Default: outdoor temperature 5 degrees or more; space heater only, not the tank booster.
