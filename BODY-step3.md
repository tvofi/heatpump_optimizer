## The heat pump a card belongs to

With nothing configured and the home's own, renamed sensor unavailable when the page loaded, the card took another heat pump's sensor and kept it. Home Assistant's registry names the device of every entity, and one device is one heat pump. One function of the card now answers which entity belongs to which pump, and the plan, the history, the statistics, the away box and the switches all ask it. v12.0.0 has the fault.

Closes #5828

## The figures

Savings and score stood in a row of their own under four tiles, two to a row. All six figures now stand in one grid, three to a row, and in one row where the plan page is wide. Every number stands at the same height, and a column too narrow for a label shows a shorter word. One line under them says what the saving is measured against.

- **The plan by reason** totals what the figures total. It added up its own rows, which leave out what has no row.
- **A blocked hour** in that list shows its hours instead of "0.0 kWh".
- **The zoom reset's arrow** is drawn. Not every font has that character.
- **The plan page's title** keeps its width beside the tabs. At 768 px the German one ran under the notice beside it.

Every figure comes from what the integration publishes. The plan's total energy and cost are published for the rooms and for the hot water, so the card adds the two, in one place; no total for the whole plan is published.
