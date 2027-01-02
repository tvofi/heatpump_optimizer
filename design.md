# R13-FIRST-HOUR: from the last setup page to a plan you can see

Stands on `design/r13-input-ranking-wip` d095a19c76 (its prototype) over `handoff-wip/r13-settings-table-wip` ce2fe5ee84 and `handoff-wip/r13-card-helpers` 4fca91e5d5. The fixer stacks on R13-INPUT-RANKING and R13-CARD-HOUSE (76c4a1b833, whose new front is not built yet). Seam `setup`; ADR-R13-009, ADR-R13-012; the owner's ruling `clear-first-setup` and the accepted idea `first-hour`.
Beside this note: `prototype.patch` (English only), `lab/` (the scripts that drove it and what they printed).

**Today** setup ends on a picture with up to 25 lines "not configured" and no word of what is needed or what comes next. Home Assistant then shows "Device created" and an area picker, and the card must be added by hand after a hard reload of the browser.

## What a new home meets

1. **Last setup page**, "Ready to start": everything required is filled in; what would help this house most, from the ranking; the picture, folded; one ticked box, "Add a page for the heat pump to the sidebar".
2. **Home Assistant's closing page** says the first plan is being worked out, with a link to the page. Unticked, it says nothing more than today.
3. **The page**: the integration's own, at `/heatpump_optimizer`, with the card of each home that wants it. No dashboard is read or written.
4. **Three steps** under the house on the card: the three sensors that help this house most, each with what is lost without it and today's Assign button. A step that is done keeps its place with a tick. The box goes when all three are there, when it is hidden in this browser, or after 14 days.

## Measured in a real Home Assistant, 2025.6.3 (the oldest supported) and 2026.12.4

| | 2025.6.3 | 2026.12.4 |
|---|---|---|
| last page in a window of 1,000 px, picture open / folded | 1,184 / 482 px | 1,113 / 412 px: the box and the button in view |
| clicks from the last page to the plan | 2 | 2 |
| seconds from the last press to the first plan, server at 4 times its cores | 7.6 and 19.6 | 15.0 and 23.0 |
| dashboards and card files, before and after everything below | the same | the same |
| reload, also with the page open; untick and tick in the settings; second home added, ticked, removed; home disabled, enabled | as designed | as designed |
| phone: own menu button 48 px, opens the sidebar, nothing wider than the screen | yes | yes |
| someone who is not an administrator | page yes, steps no | page yes, steps no |
| a dashboard that takes the page's path | refused by Home Assistant: no hyphen | the same |

`lab/steps.py`: 14 kinds of house with every subset of the ranked sensors, 7,168 homes: each kind keeps one list of three, no step moves or is ticked wrongly, and the box is gone exactly when all three are there.

## Who owns what

| fact | owner |
|---|---|
| which sensor helps, in what order, what is lost | `input_rank.INPUTS`, `missing` (R13-INPUT-RANKING) |
| this house's three, and which are done | **new** `input_rank.first_steps(config)`: the first three `missing` would name if the house had none of them; done when `missing(config)` no longer names it |
| what is mandatory | `setting_ranges.py` |
| does this home want the page | **new setting** `card_page`, off; the setup page offers it ticked; the same box on "Your system, as configured" in the settings |
| is the page there, with which cards | **new** `frontend.show_page(hass)`, worked out from the homes each time: nothing stored |
| is this a new home | Home Assistant's `entry.created_at`; homes from before that field read 1970 |
| is the box hidden | this browser, as the card's other folds |

`show_page` runs when the integration starts, when a home is set up, disabled or removed. **The card's files are registered there too, not at the end of a home's setup as today**: with no prices at a start that setup is retried for minutes, and until it succeeds every dashboard shows an unknown card.

## What is removed

- **The checklist on Health.** Its sensor and meter rows are the ranking's; price and weather are mandatory and told by the notices and R13-ALL-WELL's line. Its control row is wrong today for four of seven set-ups (`lab/steer.py`): not ticked for a heat curve (by entity or MQTT) or a mixing valve the plan moves, ticked for a set-point while pump control is off. What stays is one line, only where nothing is commanded, read from R13-HELP-PAGE's `help_page.paths`: "Nothing steers your heat pump yet, so the plan is advice." The Show button for the sensors that are off by default stays as a line.
- The ranking's second print inside the picture's text (`render_text_summary`): it becomes the placeholder `best_first` on both pages.
- "DHW: no entity found. Check the entity id in Developer Tools" in a house without hot water, which every such home meets in its first minutes today. `hotWaterAbsent()` already knows.

## Refused

- **A dashboard made for the home.** Home Assistant loads card files once per page load, so a dashboard made in the same visit shows an unknown card until the browser is reloaded; it cannot be made from Python in either version (the store is a local variable of the lovelace setup); and it would write in the user's own store.
- **A page with no setting behind it.** Each family member would have to hide it, and there would be no way to take it away.
- **One page per home.** The setup flow does not know the home's id in 2025.6, so its closing link could not name it.
- **"Still learning" as the sign of a new home.** A reset or a new reference brings it back.
- **A fourth step, or a step that moves up when one is done.** Then the box never ends.

## Every kind of house, and who is untouched

Kinds run: nothing chosen, no hot water, hot water, two zones with and without, combi store, buffer behind a hand-set and a driven valve, wood and two tanks, switch only, inverter, on/off, set-point, peak tariff. The list differs by house (a meter second where the pump learns nothing without one; the buffer where it is a store); the shape never does.
**Null control:** a home set up before this version gets no page, no box and no new key in any payload; no plan input is read or written. Off and no-switch homes get the same page: it shows the card, which says so itself.
**On updating:** nothing, except the Health page's list. A home made in the last 14 days sees the box.

## Failing first

1. `tests/config_flow_steps.py`: the last page names no "not configured" outside the fold, prints the ranking once and in `missing`'s order, and carries the box ticked; the closing text is there when ticked and absent when not; the settings page shows the stored value and saves only a change.
2. `tests/entities.py`: the page over two homes through setup, reload, disable, enable, removal; there when setup is retried for want of prices; none for a home without the setting. `dashboards` never called.
3. `tests/features.py`: `first_steps` over the 14 kinds, both ways on each gate; absent the day after the fourteenth and for 1970.
4. `tests/card.mjs`: the box's order, ticks, Assign, Hide, not for a non-administrator; no hot-water line in a house without hot water; the page rebuilds its cards when its homes change.
5. Mutants: the 14 days; `disabled_by`; the box's "all done"; `include_disabled=False`; the stored default.

**Commits:** (1) card files and the page at the integration's start, the setting and its row; (2) last page and closing text; (3) `first_steps`, its words and the box; (4) the checklist goes, the steering line; (5) docs and the picture of the last page (`docs/setup.md`, `README.md`, `docs/dashboard-card.md`).

## Needs from the groups beside it

- **R13-INPUT-RANKING:** `best_first` as its own text, out of `render_text_summary`.
- **R13-CARD-HOUSE:** a place under the house, and `openSetupSlot` kept.
- **R13-HELP-PAGE:** `paths` also for a home that is not running yet (it takes settings only today, so yes).
- **R13-SETTINGS-TABLE:** one row, `Row("setup_overview", CONF_CARD_PAGE, False, SWITCH)`, kept through a factory reset.
- **Planner:** files beyond the group's list: `__init__.py`, `frontend.py`, `const.py`, `setting_ranges.py`, `entry_config.py`, `input_rank.py`, `topology.py`, `coordinator.py`, six translations.

## Open

- Being measured: restart with and without prices, a home three weeks old, one from before this version, the unticked run, Assign through to a tick, architecture score, the 57 fixtures.
- Not run: the box in R13-CARD-HOUSE's new front, which does not exist yet; five of six languages.
