# R13-FIRST-HOUR: from the last setup page to a plan you can see

Stands on `design/r13-input-ranking-wip` 7cec675c63 (its prototype), over `handoff-wip/r13-settings-table-wip` ce2fe5ee84 and `handoff-wip/r13-card-helpers` 4fca91e5d5. Predecessors: R13-INPUT-RANKING, R13-CARD-HOUSE (76c4a1b833, whose new front is not built yet) and R13-HELP-PAGE (c226d3c9c0). Seam `setup`; ADR-R13-009, ADR-R13-012; the owner's ruling `clear-first-setup`, the accepted idea `first-hour`.
Beside this note: `prototype.patch` (English only), `lab/` (the scripts that drove it; what they printed in `lab/out/`).

**Today** setup ends on a picture with 22 lines "not configured" in the plainest house, and no word of what is required or what comes next. The card is then added by hand, after a hard reload of the browser.

## What a new home meets

1. **Last setup page**, "Ready to start": everything required is filled in; whether the pump is steered; what would help this house most, first to last, from the ranking; the picture, folded; one ticked box, "Add a page for the heat pump to the sidebar".
2. **Home Assistant's closing page** says the first plan is being worked out, with a link to the page. Unticked, it says what it says today.
3. **The page**: the integration's own, at `/heatpump_optimizer`, with the card of each home that wants it, with the card's own defaults. No dashboard is read or written. A home that has never started has one line in its place, never another home's plan.
4. **Three steps** on the card, under the house: the three sensors that help this house most, what is lost without each, and today's Assign button. A step that is done keeps its place with a tick. The box goes when all three are there and something steers the pump, or when it is hidden for this home in this browser. Administrators only.

**One sentence on steering, one owner, three places** (last page, first line of the box, Health): "Nothing steers your heat pump yet, so the plan is advice.", with a button to the switch's picker and a word on the settings page for a set-point or a heat curve, which the first setup does not ask for; or "From the first plan on it steers your heat pump through <names>. To look first, choose Off." It is no step: the ranking holds sensors only.

## Measured in a real Home Assistant, 2025.6.3 (the oldest supported) and 2026.12.4

| | 2025.6.3 | 2026.12.4 |
|---|---|---|
| last page in a window of 1,000 px, picture open / folded | 1,184 / 482 px | 1,113 / 412 px: box and button in view |
| clicks from the last page to the plan | 2 | 2 |
| seconds from the last press to the first plan, 12 cores at load 36 to 80 | 5 to 20 | 11 to 23 |
| page and card file at a start with no prices, while setup is retried | there | there |
| a home from before this version, restarted | no page, no steps | the same |
| reload, with the page open too; untick and tick in the settings; second home added, ticked, removed; home disabled, enabled | as designed | as designed |
| the user's dashboards and card files after all of it | untouched | untouched |
| Assign on each step, pick, save: ticks on the open page, and the box goes with the third | yes | first two steps |
| phone: own menu button 48 px, opens the sidebar, nothing wider than the screen | yes | yes |
| someone who is not an administrator | page yes, steps no | the same |

`lab/steps.py`, 14 kinds of house with every subset of the ranked sensors, 7,168 homes: each kind keeps one list of three, no step moves or is ticked wrongly, and none is left exactly when all three are there. Architecture score: dS +0.0000. Fixtures: `config_flow` gains `card_page` in four places, to be claimed; the other 56 were the same before the floor loop's row, and the rerun with it had not ended.

## Who owns what

| fact | owner |
|---|---|
| which sensor helps, in what order, what is lost | `input_rank.INPUTS`, `missing` (R13-INPUT-RANKING) |
| this house's three, and which are done | **new** `topology.first_steps`: the first three `missing` names for the house without any of them (`input_rank.without`); done when `missing` no longer names it for the house as it is |
| what is mandatory | `setting_ranges.py` |
| does this home want the page | **new row** `card_page`, stored default off; the setup page offers it ticked; the same box stands on "Your system, as configured" |
| is the page there, with which cards | **new** `frontend.show_page(hass)`, worked out from the homes each time |
| does the card tell steps | the key `card_page` is there: a home set up before this version has none |
| what steers the pump | `help_page.paths`, asked for what heats only: `power_switch`, `heat_curve`, `pump_control`, `compressor_speed`, `mixing_valve`; never `circulation` or `disinfection` |

`show_page` runs at the integration's start, when a home is set up, and **last** when one is disabled or removed. It may not stop a home: what Home Assistant refuses is a warning, and where no home has the page it is never asked (`lab/guard.py`).

## What is removed

- **The checklist on Health.** Its sensor and meter rows are the ranking's; price and weather are mandatory and told by the notices and R13-ALL-WELL's line. Its control row is wrong for four of seven set-ups (`lab/steer.py`): not ticked for a heat curve, by entity or MQTT, or for a mixing valve the plan moves; ticked for a set-point while pump control is off. The Show button for sensors that are off by default stays.
- The ranking's second print inside `render_text_summary`: it becomes the placeholder `best_first` on both pages.

## Three faults of today, met on the way and cured here

- **The card's files are registered at the end of a home's setup**, which is retried for minutes when a start finds no prices. They move to the integration's start.
- **Assign opens nothing for the floor loop's return in a house with one floor**: the advisor names it, the Setup page has no row for it (`lab/slots.py`: 11 of 14 kinds). One predicate for the ranking and the row, `emitters.floor_heated`; with zone groups it asks each group's own `emitter_kind`.
- **"DHW: no entity found. Check the entity id in Developer Tools"** in a house without hot water. `hotWaterAbsent()` already knows.

## Refused

- **A dashboard made for the home.** Python cannot make one in either version (the store is a local variable of the lovelace setup), and it would write in the user's own store. Its card did show in the same visit in 2026.12.4, so a needed reload is no reason against it.
- **A page with no setting behind it.** Each in the family would have to hide it, and nobody could take it away.
- **One page per home.** In 2025.6 the setup flow does not know the home's id, so its closing link could not name it.
- **Steps that end by the calendar.** A sensor that has to be bought takes longer; Hide is there.
- **A fourth step, or one that moves up when another is done.** The box would never end.

## Every kind of house, and who is untouched

Run: the 14 kinds of `lab/steps.py`, from nothing chosen over hot water, two floors, a combi store and both kinds of valve to wood with two tanks; 2, 3 and 8 zone groups by the live review. The list differs by house (a meter second where the pump learns nothing without one; the buffer where it is a store), the shape never does. A home in Off and one without a switch get the same page.
**Null control:** a home from before this version gets no page, no steps and no new key in any payload; no plan input is read or written.
**On updating:** the Health page loses its list, and a house with one heated floor gains one row, "Floor loop return", on the Setup page.

## Failing first

1. `tests/config_flow_steps.py`: the last page names no "not configured" outside the fold, prints the ranking once in `missing`'s order, and carries the box ticked; closing text when ticked, none when not; the settings page shows the stored value and saves only a change.
2. `tests/entities.py`: the page over two homes through setup, reload, disable, enable, removal, and while setup is retried; a frontend that raises, and the switch is handed back and the home loads; `dashboards` never called.
3. `tests/features.py`: `first_steps` over the 14 kinds and zone groups, both ways on each gate, none without the key; every sensor `missing` names has a row in `describe_setup`; the steering sentence for each way, and for a circulation pump alone.
4. `tests/card.mjs`: order, ticks, Assign, Hide for one home of two, not for a non-administrator; a home that never started; no hot-water line without hot water.
5. Mutants: the key, `include_disabled`, "all done", `floor_heated`, the guard, the call's place, the stored default.

**Commits:** (1) card files and page, the row; (2) last page and closing text; (3) the steps, the floor loop's row; (4) the steering sentence, the checklist goes; (5) docs and the picture of the last page (`docs/setup.md`, `README.md`, `docs/dashboard-card.md`). **Serial:** `config_flow.py` after R13-PRICE-SOURCES, `strings.json` after R13-PAUSE, the card after R13-LOOK-BACK.

## Needs from the groups beside it

- **R13-INPUT-RANKING:** `best_first` as its own text; `floor_heated` for its own gate.
- **R13-CARD-HOUSE:** a place under the house, and `openSetupSlot` kept.
- **R13-FAMILY-VIEW:** its switch in the entry or on the card itself. The page has no card configuration, so a switch kept only there could never be reached on it.
- **Planner:** the edge after R13-HELP-PAGE; `setup_page.py` off the group's list; files beyond the group's list: `__init__.py`, `frontend.py`, `const.py`, `setting_ranges.py`, `entry_config.py`, `emitters.py`, `input_rank.py`, `topology.py`, six translations.

## The live review, answered (06a8de6e9a)

1 steering: taken, with its list of ways. 2 the page can stop the hand-back: taken, in the prototype. 3 the card's own settings: taken; title, hours and parts stay with a card the user places, the family view as above. 4 a home that never started: taken, in the prototype. 5: the menu's right name, Hide per home, no limit in days and the edge: taken; pictures: refused here, they belong to the fixer's build in the new front (`lab/lab.mjs` and `lab/page.mjs` take them). `setup_page.py`: taken, untouched; it judges ten days of history, so it has nothing to say in the first hour. 6 zone groups of radiators: taken, in `floor_heated`. 7 what the steps cost (2.3 ms each time, as the review measured): taken; they are kept with the configuration, the only thing that changes them.

## Open

- Read in code, not run: today's missing card file at a start without prices.
- Not in the prototype: the steering sentence and the checklist's removal (they need R13-HELP-PAGE's and R13-CARD-HOUSE's trees together), Hide per home, `floor_heated` for zone groups, five of six languages.
- Not run: the box in the new front; the repository's own tests and lint.
