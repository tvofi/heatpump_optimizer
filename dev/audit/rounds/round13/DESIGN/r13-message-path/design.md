# R13-MESSAGE-PATH: one table of what the owner is told

Base `d162a52a6a` (r13-hotfix-joined). Predecessor R13-SEAM-NOTICES, read at `2c5945a0f7` of `handoff-wip/r13-notices-wip` (not handed over whole). Third round, after the review of `b40ec0032e`. The cold alarm's floor is read at `7d5c8ecada` of `handoff-wip/r13-hotfix-block-floor`, which merges cleanly with the predecessor at `35f79af358`. Design only; prototypes and their output in `spike/`; `sketch.patch` applies to those two merged and is not for merging. ADR-R13-011.

## Owners

| fact | owner |
|---|---|
| is a notice up, ignored or ended | `issues.py`: Home Assistant's repairs registry, read by a new `standing(hass, entry_id)` |
| how urgent, which group, which button | **new, pure** `messages.py`: the table `MESSAGES`, `row_of`, `due` |
| is the measured house too cold | **new, pure** `cold_watch.py`: `step(state, now, room_c, floor_c, heat_allowed)` |
| what was told, when, and whether it has ended | `notifier.py`: `Outbox`, in the store the notifier has; the cold watch's state beside it |
| which urgency goes out, and quiet hours | the blueprint's inputs now; rows of the settings table from R13-MESSAGE-FORM |

`messages.py` is not in the roster's file list: R13-ALL-WELL's pure module reads the table, and `issues.py` imports Home Assistant.

## Data flow

Check -> `issues.set_issue` -> registry. Payload -> the five detectors and the cold watch. Both -> `Outbox.sync` -> one event `heatpump_optimizer_message` -> blueprint -> phone. At the end of quiet hours the blueprint asks the action `heatpump_optimizer.get_messages` (`since`, `groups`; answers only) -> one message with what still stands.

Event data: `entry_id`, `id` (the first one's, where a message holds several), `urgency`, `group`, `title` (the entry's name), `message`, `url`, `button`. The sync runs on each coordinator update and on `repairs_issue_registry_updated` for our domain, so a notice raised between updates is told too; a real core fires that once for two equal raises (`spike/ha_try.out`).

**Nothing is told before Home Assistant has started.** It arms the automations as the last step of its start, while the entry is set up, and solves, before that. So the first sync runs 60 s after the started event (`ARMED_S`), and at once where Home Assistant already runs: a reload, an entry set up late. Until then `tell` returns before it reads anything: nothing is fired, **nothing is marked told**, while `handle`, the cold watch and Repairs work as ever. The state to ask is `CoreState.running`; `hass.is_running` is true while it still starts. The 60 s are for Home Assistant before 2026.12 (the manifest allows 2025.6), which arms on the started event itself: a listener older than the automation's is called before it.

The whole integration in a real core, set up by Home Assistant's own bootstrap (`spike/start.py`): room 15, floor 20, cold 2 h, down 2.5 h, and a look notice raised in the set-up.

| start | rule | 2026.12.0 | 2025.6.0 |
|---|---|---|---|
| normal | the sync from the set-up on (second round) | fired before the start, marked told, **never on the phone** | the same |
| normal | 60 s after the started event | **on the phone**, both messages | **on the phone** |
| normal | at the started event, its listener older than the automation's | on the phone | marked told, never on the phone |
| a start task that never ends (Home Assistant goes on after 15 s) | as designed, 3 s for 60 | on the phone | on the phone |
| stopped while it starts | as designed | nothing fired, **nothing marked told**; the next start tells | the same |
| the entry reloaded, already told | as designed | nothing again | the same |
| the entry set up while Home Assistant runs, not told | as designed | told at once | the same |

Before the started event no automation hears anything, so a start that never completes loses nothing by waiting; `house_cold` stands in Repairs meanwhile.

## The table (`spike/messages.py`)

Urgency is one rule. **act now**: heat or hot water is failing now and the program cannot end it. **log**: the program has dealt with it and loses the owner nothing that waits for them. **look**: all else. By id, longest prefix wins:

| urgency | rows |
|---|---|
| act now | `house_cold` (new), `pump_fault_hold`, `pump_mode_cooling*`, `dhw_disinfection_switch_lost*` |
| look | every other notice, `cold_unwatched` (new) among them; the events comfort, input_stale, plan_stale, manual_plan, receipt |
| log | `solve_shortened`, `solve_worker_fallback`, `lower_floor_modelled` |

All 91 notice texts find a row: 6 act now, 82 look, 3 log. Groups: house, hot_water, pump, prices, plan, sensors, settings, money, manual.

`due`: every act-now is a message of its own. What else is new at that moment goes out as one message a group, a line for each. Each occurrence is told once. **A standing notice silences nothing**, with one exception, a second small table `EXPLAINS`: `house_cold` says what `plan_below_comfort_floor` and `comfort` say, and `plan_below_comfort_floor` what `comfort` says; the lower one is sent if it still stands when the upper has ended. Over all 9900 ordered pairs of ids only those three are silenced (`spike/check_rule.py`). The phone's tag is the message's `id`, not its group: a tag per group would let the second dead sensor replace the first on the screen.

Log rows leave Repairs for one log line when they begin. An act-now notice gets severity error. A notice the owner ignored is not told. An id without a row, left by an older version, falls in group `other`, which nothing sends.

Texts: a notice's message is its own title (92 characters at most in the four languages read), and the button opens Repairs with the rest. Only what has no notice needs new texts, in `strings.json` under `exceptions`: one string each, already under the language parity checks: comfort, input stale, plan stale, manual plan, and the receipt as five whole sentences (saving; with wood estimated; with wood not counted; no saving; below the meter floor), so every caveat of today's blueprint stays. `house_cold` and `cold_unwatched` are ordinary notice texts.

## When an occurrence has ended

`told` keeps an id until one of these holds; only then can it be told again.

1. It was up in this run and is not now.
2. The run is 3 h old (`SETTLE_S`, on the loop's own clock) and it has not come back. Before that "not up" proves nothing: after a restart a pump fault latches after 10 min, a plan notice waits for the first plan, a silent floor sensor for 60 min and a cycle, and the longest cycle is 120 min.
3. Either way, an event's id ends only once its detector has answered in this run.

Measured in a real core (`spike/restarts.py`): a fault, a plan under the floor and a silent sensor, over two restarts: **nothing told again**; with `SETTLE_S` 0 all three each time. Cost: a fault repaired while Home Assistant was down, and a new one within 3 h, is not told; it is in Repairs as an error. Refused: taking the check's own clear as the end. The floor-return watch and the plan notice both clear at the first payload, before they can judge.

## The cold alarm (`spike/cold_watch.py`)

It stands when a thermometer reads more than 2 K under the floor for over 4 h, no gap between readings over 3 h, and is not rising (0.2 K over the lowest of those 4 h). It ends within 0.5 K of the floor.

| rule | general reason | false alarms without it, 108 simulated house-years |
|---|---|---|
| 4 h | airing, defrost and hot water end | 625 |
| not rising | heat is arriving | 8; 1095 instead of 71 with a 4 h Off window each night |
| an older, lower floor counts until the room is back within 0.5 K of the new one, 5 days at most | a raised floor or a return from away is no fault; how long the way takes is the house's | 83 with no memory; 48 h flat: see the return below |
| an Off window sets the clock back to zero | no heat was asked for | 215 instead of 71 |
| no silence over 3 h (longer than the longest cycle) | two bad readings are not four cold hours | two 12 °C readings 4.5 h apart raised it in a 21 °C house; now none |
| a reading only | a plan's value is no evidence | by contract |

With all: **0 alarms** in each of eight arms (calm, airing, open summer nights, sensor trips, raised minimum, away, a 0.5 K sensor, all together), six kinds of house, three climates. A dead pump in January is caught in 108 of 108, median 8.7 h after it stops, room 16.2 °C. The simulation is ours, with a stand-in for the plan: the tree holds no recorded year. Houses that cannot hold 2 K through an 8 h Off window do alarm (54); they are cold. Tried and dropped: 1.5 K and 3 h (12 false alarms, 2 h sooner), and a limit on the time to recover (2 false alarms, no gain).

**A long return** (`spike/houses.py`: the real `step`, 100 houses, 150 winter days, a pump that just holds 21 °C at -15 °C; a year of it is arm `awaylow` of `years.py`). Without any absence 1 of the 100 alarms.

| floor memory | 10 days at 15, back to 21: healthy alarms | at 12, back to 20 | pump dies at the return: found, median / 90 % / longest |
|---|---|---|---|
| 48 h | 21 | 25 | 100, 12.9 / 52 / 52 h |
| 72 h | 11 | 20 | 100, 12.9 / 70 / 76 h |
| **until back, 5 days at most** | **4** | **3** | 100, 12.9 / 70 / 100 h |
| the same, 10 days at most | 3 | 1 | as 5 days |

Away at 16 °C: 1. `awaylow`, 36 houses over a year: 0 alarms, 8 with 48 h. The cost is the last column: a heavy slab whose pump dies on the very day of the return is found up to two days later than with 48 h. Once the room has been back, and no new absence lowers the floor, a dead pump is found as in any other week.

**Off windows.** The clock starts anew after each, so the alarm needs a stretch of 4 h and two cycles without one. Where some day of the week has no such stretch (1 h in 4 or 2 h in 6, at any cycle; 1 h in 6 at a cycle of 60 min), a dead pump is never found, and **`cold_unwatched` says so**, in a second text that names the windows. `spike/windows.py` asks that rule and the real `step` over seven sets of windows, four cycles and three offsets: no house it calls watched goes unfound, and no house it calls unwatched is ever found. Refused: a second clock of 12, 24 or 48 h that Off windows do not stop. It finds the pump, and raises 75 to 336 alarms in 100 healthy houses with such windows, and 220 to 251 instead of 84 with one window of 8 h.

**Over a restart** the whole state is stored (floors, the readings of 4 h, `since`, `standing`): at each cycle while the house is cold, else when a floor changes. Stored and read back before every cycle of 200 random houses, the state is the same throughout; in a real core a 16 °C house restarted after 1, 3, 4 or 13 h is told once, at 4.2 h.

Inputs, all existing owners: `reading_ok["upper_floor_temperature"]` with `indoor_temperature`, else `rooms.measured_c` of the cycle's readings; the floor of this hour from `away.delivered_floors_c` (`delivered_floor_c` per zone), through the coordinator's public `comfort_floors_c(now)`; none in mode off; `quiet_windows.step_actions` for the Off window, through one predicate `quiet_reason` also uses. The state goes in the notifier's store, under `cold`; the newest floor counts as in force until the first cycle after a start.

**Which floor** (`spike/floors.py`: the 100 houses, heated to the floor the solve holds, house floor 19). The payload's `min_temperature` is lowered by away only; the floor the rails hold knows a holiday date's target and a zone's own floor too. The indoor sensor stands in the first zone, so its floor is the first zone's. Without that sensor the reading is the listed rooms' mean, and its floor the mean of the same rooms' own zones' floors (a room in no zone: the first's). One function, `measured_beside_floor`, gives both.

| house | healthy houses that alarm: payload's floor | the floor in force | dead pump found after, median / 90 % / longest |
|---|---|---|---|
| no absence | 1 | **1** | 11 / 55 / 77 h |
| three holiday dates at 16 | 80 | **1** | 11 / 54 / 77 h |
| ten days away at 15 | 1 | **1** | 12 / 65 / 95 h |
| weekday absences at 16 | 0 | **0** | 20 / 97 / 124 h |
| absences and holiday dates | 68 | **0** | 20 / 96 / 124 h |
| first zone at 16.5 (floor 16) | 100 | **0** | 12 / 62 / 89 h |
| the same, holiday dates at 16 | 100 | **0** | 12 / 62 / 89 h |
| the same, ten days away at 15 | 100 | **0** | 12 / 47 / 72 h |
| first zone at 22 (floor 21.5) | 1 | **4** | 10 / 51 / 72 h |
| room list over zones at 21 and 12 | 100 | **0**; 100 with the first zone's floor | 12 / 62 / 90 h |
| the same, holiday dates at 16 | 100 | **0**; 100 with the first zone's floor | 12 / 62 / 90 h |

An alarm already up when the 72 h of settling end is counted. The pump of these houses just holds 21 °C at -15 °C: a zone asked for 22 goes cold in some.

The price of an older, lower floor in memory: a pump that dies on the first of three holiday dates is found after 25 h (median), 162 h at the longest. The night's allowed offset stays out of the floor, as in the rails: at its largest, 3 K, 9 of 100 healthy houses alarm in a winter; at the default 0.5 K, 1. Giving it to the memory instead finds a dead pump after 20 h instead of 9 (the review's `rv/floors.txt`).

## Houses

| house | behaviour |
|---|---|
| room list, one zone | the list's mean, under its quorum rule |
| two zones | the upper sensor; the lower floor and single rooms are not watched: a room closed by choice is no fault |
| holiday dates with a lower target | the floor is that target on those dates; the return as after away |
| weekday absences | the floor falls and rises with them; a dead pump is found later, see "For the fixer" |
| zone groups | the indoor sensor beside the first zone's own floor, made in the options form or not; a room list's mean beside its rooms' mean floor; the other zones one by one are not watched |
| no room sensor, or a room list on a two-zone model | no alarm ever; the notice `cold_unwatched` says so, ends when a sensor is given, and can be ignored for good |
| Off windows with no open stretch of 4 h and two cycles on some day | no alarm; `cold_unwatched` says so, in its second text, and ends when the windows or the cycle change |
| room sensor stale | nothing starts or ends; the stale-input message goes out as today |
| no hot water, no wood, no diverter | no row of theirs can stand |
| pump set to hot water only | alarms if the house is 2 K under its minimum: the floor is still the owner's |
| mode off | silent |
| no blueprint | nothing is sent; `house_cold` shows in Repairs |
| two entries | each has its own ids, store and messages; the action answers for all |

## Null control

The five old events stay as documented. One seeded series of 4000 payloads in a real core (Home Assistant 2026.12.4) gives the same 764 events, in order, with and without the sketch (`spike/old_events.py`). Solver, plan and goldens are not touched.

## What a home sees on updating

- Nothing that stood before is announced. A store with `sent` and no `told` is an older version's: `told` starts as `sent` (so last month's receipt is known by its month), every notice id Home Assistant's registry still holds from before the stop, up or not, and `cold_unwatched`. That is read in `async_load`, before any sync, so a sync before the first payload does no harm and no adoption window is needed; what begins after the update is told at once. Measured with a store an older version left: a registry event before the first payload, then the receipt, the first plan's notice, a fault latched again and the floor sensor's hour: none told; a new notice: told (`spike/restarts.py`).
- A fresh install has no store: the receipt of a month that closed before it is taken as known at the first payload that carries it, as today.
- Three notices leave Repairs. A cold house raises one; a house without a room sensor has one that says it is not watched.
- An automation from the old blueprint works as before. Re-importing it keeps its inputs by name and moves it to the new event, so there are no doubles; a second automation beside the old one doubles, and the release note says so first.
- After re-import: predicted cold waits for the morning, measured cold does not. `phone_action`, empty at first, adds the button; the notify entity takes title and text only, so a button needs the phone's own notify action.

## Refused

- **Waiting inside the automation** for quiet hours to end: a stopped automation forgets it (tried), and nothing ended is dropped.
- **Sending from the integration now**: target and quiet hours would need form fields, which are R13-MESSAGE-FORM's.
- **Buttons that write**: a tap on a lock screen would be a pump write past the arbiter. Buttons open a page.
- **Hiding lesser notices in Repairs by group**: each may have its own remedy. Grouping acts on the phone only.
- **Alarm against the plan's forecast**: the plan restarts from the reading each cycle, so it follows a dead pump down.

## Needed from R13-SEAM-NOTICES

`notice_id(issue_id, entry_id)` as the registry's id for every notice of an entry; notices kept over a reload; `set_issue` the one writer; `translation_key` the text's key. If the id shape moves, `standing` moves with it. The coming store-save repair touches `_async_save`: keep its behaviour, add the keys `told` and `cold`.

## Commits, tests first

1. `messages.py`, its row in the closures, and a check that each `issues` text and each detector id has a row and each row a text. Ids are the detectors' (`receipt`, `comfort`, `manual_plan:space`), not the event names: the prototype failed on that.
2. `issues.py`: severity, log rows, `standing`. Moves with it: the checks on the three log notices in `tests/features.py`, `tests/worker_deadlines.py`, `tests/guard_pins.py`, `tests/nightly_ha.py`.
3. `cold_watch.py`, `house_cold` and `cold_unwatched` with six languages.
4. `notifier.py`: `Outbox`, the event, the registry listener.
5. The action `get_messages` in `services.py` and `services.yaml`, its strings and icon; the blueprint; `docs/automations.md` and README. The UX-4 check in `tests/features.py` that the blueprint routes five events becomes: the docs name six, the blueprint routes the message.

Failing tests: a dead pump in a stored trace raises `house_cold` once; that trace with `reading_ok` false raises none; a raised floor raises none; a look message in quiet hours is in the morning's answer, and one that ended is not; two restarts repeat nothing, each check coming back after its own time, and with `SETTLE_S` 0 they do; an older version's store tells nothing that stood, with a sync before the first payload; a fresh install does not tell last month's receipt; for each group, a second notice beside a first is told; a house back from ten days at 15 °C raises none; windows of 2 h in 6 raise `cold_unwatched` and never `house_cold`; a cold house is told once over a restart; in the nightly real core, a house cold over a stop is told after the start, with the sync run in the set-up it is not, and a reload tells at once and nothing twice; a start that is stopped marks nothing told; holiday dates at 16 under a floor of 19 raise none, nor does a first zone at 16.5, nor a room list over zones at 21 and 12; two bad readings raise none; an act-now beside another is told; an ignored notice is not; a shipped blueprint run in the nightly real core. Mutation targets: each constant and comparison of `step`, `EXPLAINS` and the group and urgency tests of `due`, `SETTLE_S`, what `Outbox` ends and holds, each source of `told_before`, `ARMED_S` and the state test of `once_heard`, each branch of `measured_beside_floor`. `years.py` and `houses.py` become the healthy-year harness: 7 and 15 s an arm.

## Cost

Sketch against the predecessor: architecture score dS -0.0007 (one more reader of the coordinator, from importing `services`); registering the action from `__init__.py` should remove it. Structure: no metric above the predecessor's, which is within its budgets. No budget is raised. Those figures are the second round's; this round adds the registry listener, the wait and the floor to the sketch, and the fixer measures again. The sketch leaves out the texts, the Off window and `cold_unwatched`. Hot files keep the plan's order. Owes R13-MESSAGE-FORM the group and urgency names, R13-ALL-WELL `messages.row_of` and `issues.standing`, R13-BACKUP-HEATER one row.

## Ruled

The four defaults stand: a predicted cold may wait for the morning, a measured one never; 2 K and 4 h; three notices to the log; settings and offers off the phone.

1. "The plan expects the house to get too cold" is sent at night today. May it wait for the morning, so that only a cold a thermometer measured wakes the owner? Default: yes.
2. 2 K for 4 h. 1.5 K for 3 h finds a dead pump 2 h sooner and gives about one false alarm in nine house-years. Default: 2 K and 4 h.
3. `solve_shortened`, `solve_worker_fallback` and `lower_floor_modelled` leave Repairs for the log. Default: all three.
4. Settings and offers stay off the phone, with a switch to turn them on. Default: yes.

## For the fixer

- The longest delay of `house_cold` after a return from away is 124 h in milder weather, not the table's 100 h, and 170 h with weekday absences at 16 (the review's `rv/absent.txt`).
- `house_cold` can be told twice only after a restart with the sensor silent for more than 3 h (the review's `rv/boot.txt`).
- The floor's repair is not merged: read its final form first. If `comfort_floors_c` moves, `measured_beside_floor` moves with it.
- With two entries the morning message must group by entry: today's sketch joins both under the first one's name.
- A log row's line is written when its cause begins; `set_issue` in the sketch writes it at every call.
- Read the predecessor's final form first. `clear_unraised` ends only what a reload left up, not what a restart did; the 3 h above cover both.
