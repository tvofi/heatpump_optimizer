# R13-MESSAGE-PATH: one table of what the owner is told

Base `d162a52a6a` (r13-hotfix-joined). Predecessor R13-SEAM-NOTICES, read at `0cae677e80` of `handoff-wip/r13-notices-wip` (handed-off head `4feb0aa9b3`). Design only; prototypes in `spike/`, `sketch.patch` applies to the predecessor and is not for merging. ADR-R13-011.

## Owners

| fact | owner |
|---|---|
| is a notice up, ignored or ended | `issues.py`: Home Assistant's repairs registry, read by a new `standing(hass, entry_id)` |
| how urgent, which group, which button | **new, pure** `messages.py`: the table `MESSAGES`, `row_of`, `due` |
| is the measured house too cold | **new, pure** `cold_watch.py`: `step(state, now, room_c, floor_c, heat_allowed)` |
| what was told, and when | `notifier.py`: `Outbox`, in the store the notifier has |
| which urgency goes out, and quiet hours | the blueprint's inputs now; rows of the settings table from R13-MESSAGE-FORM |

`messages.py` is not in the roster's file list: R13-ALL-WELL's pure module reads the table, and `issues.py` imports Home Assistant.

## Data flow

Check -> `issues.set_issue` -> registry. Payload -> the five detectors and the cold watch. Both -> `Outbox.sync` -> one event `heatpump_optimizer_message` -> blueprint -> phone. At the end of quiet hours the blueprint asks the action `heatpump_optimizer.get_messages` (`since`, `groups`; answers only) -> one message with what still stands.

Event data: `entry_id`, `id`, `urgency`, `group`, `title` (the entry's name), `message`, `url`, `button`. The sync runs on each coordinator update and on `repairs_issue_registry_updated` for our domain, so a notice raised between updates is told too; a real core fires that once for two equal raises (`spike/ha_try.out`).

## The table (`spike/messages.py`)

Urgency is one rule. **act now**: heat or hot water is failing now and the program cannot end it. **log**: the program has dealt with it and loses the owner nothing that waits for them. **look**: all else. By id, longest prefix wins:

| urgency | rows |
|---|---|
| act now | `house_cold` (new), `pump_fault_hold`, `pump_mode_cooling*`, `dhw_disinfection_switch_lost*` |
| look | every other notice, `cold_unwatched` (new) among them; the events comfort, input_stale, plan_stale, manual_plan, receipt |
| log | `solve_shortened`, `solve_worker_fallback`, `lower_floor_modelled` |

All 91 notice texts find a row: 6 act now, 82 look, 3 log. Groups: house, hot_water, pump, prices, plan, sensors, settings, money, manual.

`due`: every act-now is told; of the rest one a group, and none while the group has something more urgent; each occurrence once. Log rows leave Repairs for one log line when they begin. An act-now notice gets severity error. A notice the owner ignored is not told. An id without a row, left by an older version, falls in group `other`, which nothing sends.

Texts: a notice's message is its own title (92 characters at most in the four languages read), and the button opens Repairs with the rest. Only what has no notice needs new texts, in `strings.json` under `exceptions`: one string each, already under the language parity checks: comfort, input stale, plan stale, manual plan, and the receipt as five whole sentences (saving; with wood estimated; with wood not counted; no saving; below the meter floor), so every caveat of today's blueprint stays. `house_cold` and `cold_unwatched` are ordinary notice texts.

## The cold alarm (`spike/cold_watch.py`)

It stands when a thermometer reads more than 2 K under the floor for over 4 h and is not rising (0.2 K over the lowest of those 4 h). It ends within 0.5 K of the floor.

| rule | general reason | false alarms without it, 108 simulated house-years |
|---|---|---|
| 4 h | airing, defrost and hot water end | 625 |
| not rising | heat is arriving | 8; 1095 instead of 71 with a 4 h Off window each night |
| lowest floor of the last 48 h | a raised floor or a return from away is no fault; slabs need two days | 83 |
| the clock stands in the owner's Off windows | no heat was asked for | 215 instead of 71 |
| a reading only | a plan's value is no evidence | by contract |

With all: **0 alarms** in each of eight arms (calm, airing, open summer nights, sensor trips, raised minimum, away, a 0.5 K sensor, all together), six kinds of house, three climates. A dead pump in January is caught in 108 of 108, median 8.7 h after it stops, room 16.2 °C. The simulation is ours, with a stand-in for the plan: the tree holds no recorded year. Houses that cannot hold 2 K through an 8 h Off window do alarm (54); they are cold. Tried and dropped: 1.5 K and 3 h (12 false alarms, 2 h sooner), and a limit on the time to recover (2 false alarms, no gain).

Inputs, all existing owners: `reading_ok["upper_floor_temperature"]` with `indoor_temperature`, else `rooms.measured_c` of the cycle's readings (the sketch's shortcut through the payload does not know two zones); the payload's `min_temperature`, which away lowers; none in mode off; `quiet_windows.step_actions` for the Off window, through one predicate `quiet_reason` also uses. The 48 h of floors goes in the notifier's store.

## Houses

| house | behaviour |
|---|---|
| room list, one zone | the list's mean, under its quorum rule |
| two zones | the upper sensor; the lower floor and single rooms are not watched: a room closed by choice is no fault |
| no room sensor, or a room list on a two-zone model | no alarm ever; the notice `cold_unwatched` says so, ends when a sensor is given, and can be ignored for good |
| room sensor stale | nothing starts or ends; the stale-input message goes out as today |
| no hot water, no wood, no diverter | no row of theirs can stand |
| pump set to hot water only | alarms if the house is 2 K under its minimum: the floor is still the owner's |
| mode off | silent |
| no blueprint | nothing is sent; `house_cold` shows in Repairs |
| two entries | each has its own ids, store and messages; the action answers for all |

## Null control

The five old events stay as documented. One seeded series of 4000 payloads in a real core (Home Assistant 2026.12.4) gives the same 764 events, in order, with and without the sketch (`spike/old_events.py`). Solver, plan and goldens are not touched.

## What a home sees on updating

- Nothing is announced at the first start: what stands then counts as told.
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

`notice_id(issue_id, entry_id)` as the registry's id for every notice of an entry; notices kept over a reload; `set_issue` the one writer; `translation_key` the text's key. If the id shape moves, `standing` moves with it. The coming store-save repair touches `_async_save`: keep its behaviour, add the key `told`.

## Commits, tests first

1. `messages.py`, its row in the closures, and a check that each `issues` text and each detector id has a row and each row a text. Ids are the detectors' (`receipt`, `comfort`, `manual_plan:space`), not the event names: the prototype failed on that.
2. `issues.py`: severity, log rows, `standing`. Moves with it: the checks on the three log notices in `tests/features.py`, `tests/worker_deadlines.py`, `tests/guard_pins.py`, `tests/nightly_ha.py`.
3. `cold_watch.py`, `house_cold` and `cold_unwatched` with six languages.
4. `notifier.py`: `Outbox`, the event, the registry listener.
5. The action `get_messages` in `services.py` and `services.yaml`, its strings and icon; the blueprint; `docs/automations.md` and README. The UX-4 check in `tests/features.py` that the blueprint routes five events becomes: the docs name six, the blueprint routes the message.

Failing tests: a dead pump in a stored trace raises `house_cold` once; that trace with `reading_ok` false raises none; a raised floor raises none; a look message in quiet hours is in the morning's answer, and one that ended is not; a restart repeats nothing; the first start tells nothing; an act-now beside another is told; an ignored notice is not; a shipped blueprint run in the nightly real core. Mutation targets: the four constants and each comparison of `step`, the group and urgency tests of `due`, what `Outbox` adopts, ends and holds. `years.py` becomes the healthy-year harness: 7 s an arm.

## Cost

Sketch against the predecessor: architecture score dS -0.0007 (one more reader of the coordinator, from importing `services`); registering the action from `__init__.py` should remove it. Structure: no metric above the predecessor's, which itself is 4 over `class_excess_loc`. No budget is raised. The sketch leaves out the texts, the Off window, `cold_unwatched` and the registry listener. Hot files keep the plan's order. Owes R13-MESSAGE-FORM the group and urgency names, R13-ALL-WELL `messages.row_of` and `issues.standing`, R13-BACKUP-HEATER one row.
