INCOMPLETE

R13-PRICE-SOURCES, trial before its time. Head stood on: handoff-wip/r13-seam-feeds-wip 9e7bf466d976. Home Assistant read at 2025.6.0 (oldest supported) and 2026.12.4 (newest), beta 2027.1.0b0 equal but for strings.

Read so far (source, not yet tried):
- The action is nordpool.get_prices_for_date: config_entry and date required, areas and currency optional. Answer {area: [{start, end, price}]}, start and end in UTC, price per MWh although every sensor of the same integration says per kWh.
- Before tomorrow is out it answers an empty list, not an error.
- 2025.6.0 takes one area as text only; a list is refused there. 2026.12.4 takes both.
- omie.get_prices_for_date has the same name and answers per kWh.
