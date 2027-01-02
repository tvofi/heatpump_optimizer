# R13-FIRST-HOUR: from the last setup page to a plan you can see

Stands on `design/r13-input-ranking-wip` 7cec675c63 (its prototype), over `handoff-wip/r13-settings-table-wip` ce2fe5ee84 and `handoff-wip/r13-card-helpers` 4fca91e5d5. Predecessors: R13-INPUT-RANKING and R13-CARD-HOUSE (76c4a1b833, whose new front is not built yet). Seam `setup`; ADR-R13-009, ADR-R13-012; the owner's ruling `clear-first-setup`, the accepted idea `first-hour`.
Beside this note: `prototype.patch` (English only) and `lab/` (the scripts that drove it and what they printed).

**Today** setup ends on a picture with 22 lines "not configured" in the plainest house, and no word of what is required or what comes next. The card is then added by hand, after a hard reload of the browser.

## What a new home meets

1. **Last setup page**, "Ready to start": everything required is filled in; what would help this house most, first to last, from the ranking; the picture, folded; one ticked box, "Add a page for the heat pump to the sidebar".
2. **Home Assistant's closing page** says the first plan is being worked out, with a link to the page. Unticked, it says what it says today.
3. **The page**: the integration's own, at `/heatpump_optimizer`, with the card of each home that wants it. No dashboard is read or written.
4. **Three steps** on the card, under the house: the three sensors that help this house most, what is lost without each, and today's Assign button. A step that is done keeps its place with a tick. The box goes when all three are there, when it is hidden in this browser, or after 14 days.

Where nothing steers the pump, one plain line says so on pages 1 and 4 and on Health: "Nothing steers your heat pump yet, so the plan is advice." It is no step: the ranking holds sensors only.

## Measured in a real Home Assistant, 2025.6.3 (the oldest supported) and 2026.12.4

| | 2025.6.3 | 2026.12.4 |
|---|---|---|
| last page in a window of 1,000 px, picture open / folded | 1,184 / 482 px | 1,113 / 412 px: box and button in view |
| clicks from the last page to the plan | 2 | 2 |
| seconds from the last press to the first plan, three runs, a 12-core server at load 36 to 62 | 7.6, 19.6, 13.1 | 15.0, 23.0, 15.0 |
| dashboards and card files, before and after all of it | the same | the same |
| reload, with the page open too; untick and tick in the settings; second home added, ticked, removed; home disabled, enabled | as designed | as designed |
| Assign on a step, pick, save: the tick comes on the open page | yes | yes |
| start with no prices: page and card file there while setup is retried | yes | yes |
| a home three weeks old, page ticked | page yes, steps gone | the same |
| phone: own menu button 48 px, opens the sidebar, nothing wider than the screen | yes | yes |
| someone who is not an administrator | page yes, steps no | the same |

`lab/steps.py`, 14 kinds of house with every subset of the ranked sensors, 7,168 homes: each kind keeps one list of three, no step moves or is ticked wrongly, and the box is gone exactly when all three are there. Architecture score: unchanged (the first shape cost 3.9; one builder and one row of the table took it back). Fixtures: `config_flow` gains `card_page` in four places, to be claimed; the other 56 are the same.

## Who owns what

| fact | owner |
|---|---|
| which sensor helps, in what order, what is lost | `input_rank.INPUTS`, `missing` (R13-INPUT-RANKING) |
| this house's three, and which are done | **new** `topology.first_steps`: the first three `missing` names for the house without any of them (`input_rank.without`); done when `missing` no longer names it for the house as it is |
| what is mandatory | `setting_ranges.py` |
| does this home want the page | **new row** `card_page`, stored default off; the setup page offers it ticked; the same box stands on "Your system, as configured" |
| is the page there, with which cards | **new** `frontend.show_page(hass)`, worked out from the homes each time; nothing stored |
| is this a new home | `card_page` was asked at its setup, and Home Assistant's `entry.created_at` is under 14 days old |
| what steers the pump | `help_page.paths` (R13-HELP-PAGE, wave 1) |
| is the box hidden | this browser, as the card's other folds |

`show_page` runs when the integration starts, and when a home is set up, disabled or removed.

## What is removed

- **The checklist on Health.** Its sensor and meter rows are the ranking's; price and weather are mandatory and told by the notices and R13-ALL-WELL's line. Its control row is wrong for four of seven set-ups (`lab/steer.py`): not ticked for a heat curve, by entity or MQTT, or for a mixing valve the plan moves; ticked for a set-point while pump control is off. The steering line takes its place. The Show button for sensors that are off by default stays.
- The ranking's second print inside `render_text_summary`: it becomes the placeholder `best_first` on both pages.

## Three faults of today, met on the way and cured here

- **The card's files are registered when a home's setup succeeds.** With no prices at a start that is retried for minutes, and until then every dashboard has an unknown card. They move to the integration's start.
- **Assign opens nothing for the floor loop's return in a house with one floor**: the advisor names it, the Setup page has no row for it (`lab/slots.py`: 11 of 14 kinds). One predicate, `emitters.floor_heated`, for the ranking and the row.
- **"DHW: no entity found. Check the entity id in Developer Tools"** in a house without hot water. `hotWaterAbsent()` already knows.

## Refused

- **A dashboard made for the home.** Home Assistant loads card files once per page load, so a dashboard made in the same visit shows an unknown card until the browser is reloaded; Python cannot make one in either version (the store is a local variable of the lovelace setup); and it would write in the user's own store.
- **A page with no setting behind it.** Each in the family would have to hide it, and nobody could take it away.
- **One page per home.** In 2025.6 the setup flow does not know the home's id, so its closing link could not name it.
- **"Still learning" as the sign of a new home.** A reset or a new reference brings it back.
- **A fourth step, or one that moves up when another is done.** The box would never end.

## Every kind of house, and who is untouched

Run: nothing chosen, no hot water, hot water, two floors with and without, combi store, buffer behind a hand-set and a driven valve, wood and two tanks, switch only, inverter, on/off, set-point, peak tariff. The list differs by house (a meter second where the pump learns nothing without one; the buffer where it is a store), the shape never does. Off and no-switch homes get the same page: the card says what they are.
**Null control:** a home set up before this version gets no page, no box and no new key in any payload; no plan input is read or written.
**On updating:** the Health page loses its list, and a house with one heated floor gains one row, "Floor loop return", on the Setup page.

## Failing first

1. `tests/config_flow_steps.py`: the last page names no "not configured" outside the fold, prints the ranking once in `missing`'s order, and carries the box ticked; closing text when ticked, none when not; the settings page shows the stored value and saves only a change.
2. `tests/entities.py`: the page over two homes through setup, reload, disable, enable, removal; there while setup is retried; none for a home without the setting; `dashboards` never called.
3. `tests/features.py`: `first_steps` over the 14 kinds, both ways on each gate; absent on day 15, for 1970 and without the key. Every sensor `missing` names has a row in `describe_setup`.
4. `tests/card.mjs`: order, ticks, Assign, Hide, not for a non-administrator; no hot-water line without hot water; the page rebuilds its cards when its homes change.
5. Mutants: the 14 days, the key, `disabled_by`, "all done", `floor_heated`, the stored default.

**Commits:** (1) card files and page at the integration's start, the row; (2) last page and closing text; (3) the steps, the floor loop's row; (4) the checklist goes, the steering line; (5) docs and the picture of the last page (`docs/setup.md`, `README.md`, `docs/dashboard-card.md`). **Serial:** `config_flow.py` after R13-PRICE-SOURCES, `strings.json` after R13-PAUSE, the card after R13-LOOK-BACK.

## Needs from the groups beside it

- **R13-INPUT-RANKING:** `best_first` as its own text; `floor_heated` if it lands the row first.
- **R13-CARD-HOUSE:** a place under the house, and `openSetupSlot` kept.
- **R13-HELP-PAGE:** `paths` for a home that is not running yet; it reads settings only today, so it can.
- **Planner:** files beyond the group's list: `__init__.py`, `frontend.py`, `const.py`, `setting_ranges.py`, `entry_config.py`, `emitters.py`, `input_rank.py`, `topology.py`, `coordinator.py`, six translations.

## The live review

None had arrived: at 01:34Z the branch `probe/pre-t-par-e-first-hour` (f35d68e888) held no file.

## Open

- Not run: the steering line and the checklist's removal, which need R13-HELP-PAGE's and R13-CARD-HOUSE's trees together; the box in the new front; five of six languages; the repository's own tests and lint on the prototype.
