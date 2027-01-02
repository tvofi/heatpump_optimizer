# R13-FIRST-HOUR, live review: read at design/r13-first-hour-wip 15a071d81c

Second sending, 01:28Z. Each point was run or read on your prototype over the ranking's. 1 and 2 would be `revise` at the handoff; 3 to 5 want a sentence or a line; 6 is for the ranking.
Right in your draft, looked for and found: the page waits for no prices (Home Assistant sets up its frontend and lovelace before us, stage 0); the Health checklist goes; an empty ranking has a sentence; the three steps hold still for 2, 3 and 8 zone groups, listed rooms, two floors by mode or by sensor; listed rooms tick the indoor step; setup refuses a price sensor it cannot read.

## 1. The first hour never says whether the heat pump is steered
Who: every new home. The last page says "Everything that is required is filled in ... starts on its first plan at once", the box lists three sensors, and the one line "Nothing steers your heat pump yet" stands on the Health tab, where the accepted idea says few look.
- Run: a home that finishes at once has nothing to write to and its box reads indoor, outdoor, floor return. With indoor and tank sensor given, two of three are ticked and still nothing reaches the pump.
- The other half: a home that chose its switch on the sensors page is steered from the first plan on; a new home starts in Automatic (`coordinator.py`, `self._mode = MODE_AUTO`). The last page does not say so before the press.
- A pump with a set-point cannot be connected in the first setup at all: `_USER_SENSORS_GROUPS` asks for the switch only.
Smallest change: one sentence, one owner, three places: last setup page, first line of the box while nothing is steered (with its Assign), Health. "Nothing steers your heat pump yet, so the plan is advice." / "From the first plan on it steers your heat pump through <names>. To look first, choose Off." The box is not done while nothing is steered.
- The owner needs care: `help_page.paths` (c226d3c9c0) also counts `circulation` and `disinfection` as commanded. A home that gave only its circulation pump or disinfection switch would lose the line though its heating is not steered. Ask for power_switch, heat_curve, pump_control, compressor_speed, mixing_valve.

## 2. The page can stop the heating control and the hand-back of the pump
`show_page` has no guard, runs in `async_setup` for every home, also one without the page, and stands BEFORE the restore when a home is disabled or removed. Run with a frontend that raises (one changed argument in a later Home Assistant is enough):
- disabled: raises, hand-back steps done: none. Removed: raises, `async_expire`, `async_let_go`, `async_forget` not reached. A switch held off stays off, and nothing is left that would switch it on.
- start: `async_setup` raises, so no home is controlled.
Smallest change: the rule `_register_lovelace_resource` already has ("never break setup over Lovelace internals") inside `show_page`; its call last in both places; nothing at all where no home has the page and none was registered. Failing test: a frontend that raises, and the restore is written and the entry loads.

## 3. The card's own settings cannot be reached on the page
Title, hours, what_if, show_stats, show_boost, show_scenario_savings, series and currency live in the card's configuration, and R13-FAMILY-VIEW is ruled "a setting of the same card". The page hands over two entity ids and has no editor: a home that took the page can never have the family view there. Write into the note who keeps these for the page, or what R13-FAMILY-VIEW must do: its switch on the card itself or in the entry, not only in the card configuration.

## 4. A home with no sensors yet gets another home's plan
`show_page` hands a home whose sensors do not exist the card `{}`. Run with your page's cards: villa set up, cottage never set up since its first start failed: the cottage's card reads `sensor.villa_plan_space_heating` and its hot-water plan, so its buttons would act on the villa (`_resolve` falls back to any `plan_kind`). With one home the closing page says "see it arrive" and the card answers that an entity id is not found.
Smallest change: leave such a home's card out and print one line in its place on the page: "<home> has not started yet. Home Assistant tries again by itself; the reason stands under Settings, Devices & services."

## 5. Smaller, yours
- "under System overview": no page has that name. The menu reads "System overview & setup", then "Your system, as configured".
- "Hide" is one key for the browser: with two homes on the page, hiding one hides both. Put the home in the key.
- 14 days is not in the accepted idea ("goes away when they are done"). Write it under "Decided in the owner's place" with its reason; a sensor that has to be bought takes longer.
- `after` lacks R13-HELP-PAGE, whose `paths` you read: ask the planner for the edge.
- Evidence still owed by the contract before an approve: pictures of last page, page and box, light and dark, phone and desktop; what `lab/` printed (the note says it is there, only the scripts are); zone groups, listed rooms and heat curve as rows in `lab/steps.py`.

## 6. For R13-INPUT-RANKING, seen in your box
A house of zone groups with radiators only is told as third step "floor return: the heat held in the floor is guessed". The gate asks `zone_entries`, which reads floor heating for every house of zone groups ("each group carries its own kind", `emitters.told_entries`). Where there are groups, ask whether any of `p.zone_groups` has `emitter_kind` slab.
