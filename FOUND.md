# R13-FIRST-HOUR, live review

## Open at the frozen note, design/r13-first-hour 5662ca188b
The note's answer to 06a8de6e9a took the steering, the hand-back, the card's own settings, the home that never started, the zone groups, Hide per home, the days and the edge. Read since then: the note, and `__init__.py`, `frontend.py` and `emitters.py` of its prototype.
- A. `async_setup` awaits `async_register_frontend` with no guard around the call (read). What `show_page` is now protected from can happen there as well: Home Assistant 2025.6.3 catches an error in `async_setup`, counts the integration as not set up and starts none of its homes (read in `setup.py` and `config_entries.py`). Smallest change: the same try and warning around the card's files; the second failing test raises in each of the two calls.
- B. The key `card_page` is now the only sign of a new home. A home from before this version that ticks the page in the settings gets the key, and with it the three steps (read in the note, and in the flow at bbc14f77d9). Say whether that is meant; the third failing test should hold it either way.
- C. `floor_heated` in the patch is still the old one, as the note's Open says. A fixer who starts from the patch carries the fault along: run at bbc14f77d9, where its text is the same, three zone groups with radiators only get the third step and the row for the floor loop.
- D. Pictures are refused in the note. `design-review.md` asks for rendered previews before an approve: that is open for whoever gives the verdict.

Seen right in the frozen prototype. Run, the real unload and remove with stand-ins for the modules around them and a page that raises: disabled, the hand-back is done; removed, `async_expire` and `async_let_go` are reached; a plain reload is not touched. Read: `show_page` catches what Home Assistant refuses and does nothing where no home has the page; a home without sensors gets its name and "waiting" instead of an empty card.

# As it stood at design/r13-first-hour-wip bbc14f77d9

Fifth sending, 01:44Z. Your note says that nothing of this had arrived at 01:34Z. That was my sending: the first one was empty. The files have been here since 01:36Z at the latest. Each point says what was run and what was only read. 2, 3 and 4 are as they were in 15a071d81c.
Taken in your new draft: the line "Nothing steers your heat pump yet" stands on the last page, on the card and on Health; what `lab/` printed is there; the floor loop's row exists where the steps name it.

## 1. Steering: the other half, and who counts as steered
- Read: a home that chose its switch on the sensors page is steered from the first plan on (a new home starts in Automatic, `coordinator.py`, `self._mode`). The last page does not say so before the press. One sentence from the same owner: "From the first plan on it steers your heat pump through <names>. To look first, choose Off."
- Read: `help_page.paths` (c226d3c9c0) also counts `circulation` as commanded, the hot-water loop's pump included, and `disinfection` where its mode writes. A home that gave only one of these would not get the line, though its heating is not steered. Ask for power_switch, heat_curve, pump_control, compressor_speed, mixing_valve.
- Write down whether the line on the card stays when the box goes (all three there, hidden, day 15). It should, or the home that did every step is the one that is no longer told.

## 2. The page can stop the hand-back of the pump, and now every home's start
`show_page` has no guard and stands before the restore in `async_unload_entry` and `async_remove_entry`. One changed argument in a later Home Assistant is enough to make it raise.
- Run again on your new patch: the real unload and remove with stand-ins for the modules around them and a frontend that raises. Disabled: no hand-back step done. Removed: `async_expire`, `async_let_go`, `async_forget` not reached. A plain reload is not touched.
- Read in Home Assistant 2025.6.3: an error in `async_setup` is caught, the integration counts as not set up, and none of its homes is started. Your draft puts both the card's files and the page there, unguarded, for every home, also one without the page.
- Not checked: whether the shutdown job of `off_restore` would still hand the switch back at the next stop.
Smallest change: the rule `_register_lovelace_resource` already has ("never break setup over Lovelace internals") around both; `show_page` last in unload and remove; nothing at all where no home has the page and none was registered. Failing test, for your list: a frontend that raises, and the restore is written and the entry loads.

## 3. The card's own settings cannot be reached on the page
Read: title, hours, what_if, show_stats, show_boost, show_scenario_savings, series and currency live in the card's configuration, and R13-FAMILY-VIEW is planned as "a setting of the same card". The page hands over two entity ids and has no editor, so a home that took the page could not have the family view there. Write into the note who keeps these for the page, or what R13-FAMILY-VIEW must do: its switch on the card itself or in the entry, not only in the card configuration.

## 4. A home with no sensors yet gets another home's plan
- Read: `show_page` builds the card `{}` for a home that has no sensors in the registry. It takes a second home whose first start failed, and a restart.
- Run on the card of the earlier draft, given the two configurations the page would hand it: the second home's card reads the first home's space and hot-water plan (`_resolve` falls back to any `plan_kind`). That its buttons would then act on the first home follows from that; I have not pressed one.
Smallest change: leave such a home's card out and print one line in its place: "<home> has not started yet. Home Assistant tries again by itself; the reason stands under Settings, Devices & services."

## 5. `floor_heated` says yes for a house without a heated floor
Run on your new draft: a house of three zone groups with radiators only reads `floor_heated` True, is told as third step "floor return: the heat held in the floor is guessed", and gains the row "Floor loop return" on the Setup page. The predicate asks `zone_entries`, which reads floor heating for every house of zone groups (`emitters.told_entries`: "each group carries its own kind"). Where there are groups, ask whether any of `p.zone_groups` has `emitter_kind` slab. Zone groups, listed rooms and the heat curve are still missing from `lab/steps.py`. I ran them over 110 to 353 of their 512 subsets: one list of three and no wrong tick (printed below).

## 6. Smaller
- "Hide" is one key for the browser: with two homes on the page, hiding one hides both. Put the home in the key.
- 14 days is not in the accepted idea ("goes away when they are done"). Name it as decided in the owner's place, with its reason; a sensor that has to be bought takes longer.
- `setup_page.py` is in the group's file list and the note does not name it. It words the "Set-up check", a list of checks in the settings as the accepted idea describes. It judges ten days of history, so it has nothing to say in the first hour: one line in the note, and ask the planner to drop the file.
- The steering line and commit 4 stand on R13-HELP-PAGE: name it among the predecessors, not only under "needs".
- Owed by the contract before an approve: pictures of last page, page and box, light and dark, phone and desktop.
- For the fixer: the steps cost 2.3 ms of processor time on top of `describe_setup`'s 3.7 ms (measured once on the earlier draft, loaded server, not a Pi), for a home of 14 days or less, at every state write of two sensors. They change only with the settings and the age: keep them with those.

## Looked for and found right
- Run on the earlier draft, one setting for each kind: with 2, 3 and 8 zone groups, listed rooms, two floors by mode and by sensor, the house that is ranked is the same kind as the house that is set.
- Read: the page waits for no prices; one checklist is left; an empty ranking has a sentence; an open page rebuilds its cards; Home Assistant 2025.6.3 sets up its frontend and lovelace before us; a home whose box was unticked still gets the steps, since the answer is stored either way.

## Printed on the new draft (subsets of the ranked sensors, as many as the time allowed)
```
3 zone groups, radiators only: 181 homes, 1 list(s) ['indoor_temp > outdoor_temp > floor_return_temp'], gone 15, wrong 0 []; floor_heated True, row for the loop 1
3 zone groups, one heated floor: 173 homes, 1 list(s) ['indoor_temp > outdoor_temp > floor_return_temp'], gone 15, wrong 0 []; floor_heated True, row for the loop 1
8 zone groups, one heated floor: 110 homes, 1 list(s) ['indoor_temp > outdoor_temp > floor_return_temp'], gone 8, wrong 0 []; floor_heated True, row for the loop 1
listed rooms: 337 homes, 1 list(s) ['indoor_temp > outdoor_temp > floor_return_temp'], gone 49, wrong 0 []; floor_heated True, row for the loop 1
two floors by its sensor: 353 homes, 1 list(s) ['indoor_temp > outdoor_temp > floor_return_temp'], gone 30, wrong 0 []; floor_heated True, row for the loop 1
heat curve: 284 homes, 1 list(s) ['indoor_temp > outdoor_temp > floor_return_temp'], gone 16, wrong 0 []; floor_heated True, row for the loop 1
```
