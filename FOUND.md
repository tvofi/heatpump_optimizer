# R13-FIRST-HOUR, live review: read at design/r13-first-hour-wip 15a071d81c

Third sending, 01:35Z. Each point says what was run and what was only read. 1 and 2 would be `revise` if this were the handoff; 3 to 5 want a sentence or a line; 6 belongs to the ranking; 7 is for the fixer.
Corrected since the second sending, where I had written more than I had looked at: the set-point in 1, the start and the switch in 2, the buttons in 4, and the kinds of house under "found right".

## 1. The first hour never says whether the heat pump is steered
Who: every new home. The last page says "Everything that is required is filled in ... starts on its first plan at once", the box lists three sensors, and the one line "Nothing steers your heat pump yet" stands on the Health tab only.
- Run (at 4456bb57c5; `first_steps` is the same at 15a071d81c): a home that finishes at once has nothing to write to, and its box reads indoor, outdoor, floor return. With indoor, power and tank sensor given, two of three are ticked and still nothing reaches the pump.
- Read: a home that chose its switch on the sensors page is steered from the first plan on, since a new home starts in Automatic (`coordinator.py`, `self._mode` is MODE_AUTO). The last page does not say so before the press.
- Read: the sensors page of the first setup has a field for the switch and none for a set-point (`_USER_SENSORS_GROUPS`). Whether the pre-fill in quick setup offers one I have not checked.
Smallest change: one sentence, one owner, three places: last setup page, first line of the box while nothing is steered (with its Assign), Health. "Nothing steers your heat pump yet, so the plan is advice." / "From the first plan on it steers your heat pump through <names>. To look first, choose Off." The box is not done while nothing is steered.
- Read: `help_page.paths` (c226d3c9c0) also counts `circulation` and `disinfection` as commanded. A home that gave only its circulation pump or disinfection switch would lose the line though its heating is not steered. Ask for power_switch, heat_curve, pump_control, compressor_speed, mixing_valve.

## 2. The page can stop the hand-back of the pump, and the start
`show_page` has no guard, runs in `async_setup` for every home, also one without the page, and stands BEFORE the restore when a home is disabled or removed. One changed argument in a later Home Assistant is enough to make it raise.
- Run, the real `async_unload_entry` and `async_remove_entry` with stand-ins for the modules around them and a frontend that raises. Disabled: no hand-back step done. Removed: `async_expire`, `async_let_go`, `async_forget` not reached. A plain reload is not touched by it.
- Read, not run: at the start the same error leaves `async_setup`, and then no home is set up.
- Not checked: whether the stop hook of `off_restore` would still hand the switch back at the next stop of Home Assistant.
Smallest change: the rule `_register_lovelace_resource` already has ("never break setup over Lovelace internals") inside `show_page`; its call last in both places; nothing at all where no home has the page and none was registered. Failing test: a frontend that raises, and the restore is written and the entry loads.

## 3. The card's own settings cannot be reached on the page
Read: title, hours, what_if, show_stats, show_boost, show_scenario_savings, series and currency live in the card's configuration, and R13-FAMILY-VIEW is planned as "a setting of the same card". The page hands over two entity ids and has no editor, so a home that took the page could not have the family view there. Write into the note who keeps these for the page, or what R13-FAMILY-VIEW must do: its switch on the card itself or in the entry, not only in the card configuration.

## 4. A home with no sensors yet gets another home's plan
- Read: `show_page` builds the card `{}` for a home that has no sensors in the registry. It takes a second home whose first start failed, and a restart.
- Run on the card, given the two configurations the page would hand it: the second home's card reads the first home's space and hot-water plan (`_resolve` falls back to any `plan_kind`). That its buttons would then act on the first home follows from that; I have not pressed one.
- Read: with one such home the closing page says "see it arrive" and the card answers that an entity id is not found.
Smallest change: leave such a home's card out and print one line in its place: "<home> has not started yet. Home Assistant tries again by itself; the reason stands under Settings, Devices & services."

## 5. Smaller, yours
- "under System overview": no page has that name. The menu reads "System overview & setup", then "Your system, as configured".
- "Hide" is one key for the browser: with two homes on the page, hiding one hides both. Put the home in the key.
- 14 days is not in the accepted idea ("goes away when they are done"). Write it under "Decided in the owner's place" with its reason; a sensor that has to be bought takes longer.
- `setup_page.py` is in the group's file list and the note does not name it. It words the "Set-up check" in the settings, a list of checks as the accepted idea describes. It judges ten days of history, so it has nothing to say in the first hour: one line in the note, and ask the planner to drop the file.
- `after` lacks R13-HELP-PAGE, whose `paths` you read: ask the planner for the edge.
- Owed by the contract before an approve: pictures of last page, page and box, light and dark, phone and desktop; what `lab/` printed (the note says it is there, only the scripts are); zone groups, listed rooms and heat curve as rows in `lab/steps.py`.

## 6. For R13-INPUT-RANKING, seen in your box
Run and read: a house of zone groups with radiators only is told as third step "floor return: the heat held in the floor is guessed". The gate asks `zone_entries`, which reads floor heating for every house of zone groups (`emitters.told_entries`: "each group carries its own kind"). Where there are groups, ask whether any of `p.zone_groups` has `emitter_kind` slab.

## 7. For the fixer
`first_steps` costs 2.3 ms of processor time on top of `describe_setup`'s 3.7 ms (one measurement, on a loaded server, not a Pi), and two places in `sensor.py` call it for a home of 14 days or less. It changes only with the settings and the age: keep it with them.

## Looked for and found right
- Run, one setting for each kind and not every subset of sensors: with 2, 3 and 8 zone groups, listed rooms, two floors by mode and by sensor, the house that is ranked is the same kind as the house that is set, and listed rooms tick the indoor step.
- Read: the page waits for no prices; the Health checklist goes; an empty ranking has a sentence; an open page rebuilds its cards; Home Assistant 2025.6.3 sets up its frontend and lovelace before us; setup checks that it can read the price sensor.
