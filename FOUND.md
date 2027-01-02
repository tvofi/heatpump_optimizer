# R13-FIRST-HOUR, live review: read at design/r13-first-hour-wip 15a071d81c

Settled by your draft, no answer needed: the page waits for no prices, the Health checklist goes, an empty ranking has a sentence, the open page rebuilds its cards.

## 1. The first hour never says whether the heat pump is steered (revise)
Who: every new home. The last page says "Everything that is required is filled in ... starts on its first plan at once", the box lists three sensors, and the one line "Nothing steers your heat pump yet" stands on the Health tab, where the accepted idea says few look.
- Run on your prototype: a home that finishes at once has nothing to write to (`probe_install(..).writes` empty) and its box reads indoor, outdoor, floor return. With indoor and tank sensor given it reads two of three done, and still nothing reaches the pump.
- The other half: a home that chose its switch on the sensors page is steered from the first plan on, since a new home starts in Automatic (`coordinator.py` `self._mode = MODE_AUTO`). The last page does not say so before the press.
- A pump with a set-point cannot be connected in the first setup at all: `_USER_SENSORS_GROUPS` asks for the switch only.
Smallest change: one sentence with one owner (`help_page.paths`, as you chose), printed in three places: last setup page, first line of the box while nothing is steered (with its Assign), Health. Two forms: "Nothing steers your heat pump yet, so the plan is advice." / "From the first plan on it steers your heat pump through <names>. To look first, choose Off." The box must not go away as done while nothing is steered.

- `help_page.paths` (c226d3c9c0) also counts `circulation` and `disinfection` as commanded. A home that gave only its circulation pump or its disinfection switch would lose "Nothing steers your heat pump yet" though the heating is not steered. Ask for the ways that carry heat: power_switch, heat_curve, pump_control, compressor_speed, mixing_valve.

## 2. The page can stop the heating control, and the hand-back of the pump (revise)
`show_page` has no guard and now runs in `async_setup`, for every home, also one without the page (`async_remove_panel(.., warn_if_unknown=False)`). One changed argument in Home Assistant's frontend and no home's integration starts. In `async_unload_entry` (a disable) and `async_remove_entry` it stands BEFORE the restore: an error there skips `coordinator.async_shutdown(restore)` or `async_expire`, `async_let_go`, `async_forget`, and a switch held off stays off.
Smallest change: the same rule as `_register_lovelace_resource` ("never break setup over Lovelace internals") inside `show_page`; call it after the hand-back in both places; do nothing where no home ever had the page. Failing test: a frontend that raises, and the hand-back still written, the entry still loaded.

## 3. The card's own settings cannot be reached on the page (name it, or decide)
The card takes title, hours, what_if, show_stats, show_boost, show_scenario_savings, series, currency from its card configuration, and R13-FAMILY-VIEW is ruled "a setting of the same card". The page hands over two entity ids and has no editor, so a home that took the page can never have the family view there. Say who keeps these for the page, or write it into what R13-FAMILY-VIEW must know: its switch has to live on the card or in the entry, not only in the card configuration.

## 4. Smaller
- "You can take it away again in the settings, under System overview": no page has that name. The menu reads "System overview & setup", then "Your system, as configured". A renamed menu breaks it again; take the name from the menu's own key.
- "Hide" is one key for the browser (`hpo-first-steps-hidden`): with two homes on the page, hiding one hides both. Put the home in the key.
- Where the box stands against R13-ALL-WELL's line, which is ruled first on the card: for a home without an indoor sensor the line says "The room temperature is not measured" and the box says it again. Write the order down: line, house, box.
