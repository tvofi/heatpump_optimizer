An owner whose house went cold, or whose pump had stopped, could hear nothing: the notification blueprint listened to five events, none of them for a trouble in Repairs, and a message fired while Home Assistant was starting, or held back by quiet hours over a restart, was gone. Other messages came that asked for nothing.

Now one table says for each trouble how urgent it is, which group it belongs to and what its button opens. A new alarm tells of a house that a thermometer measures as too cold. Each message is told once, and kept until an automation can hear it. What the program deals with by itself is a line in the log and no repair.

Builds on R13-SEAM-NOTICES, whose shapes in `issues.py` are kept, and follows the approved design in `dev/audit/rounds/round13/DESIGN/r13-message-path/design.md` but for the one figure named below.

## What changed

**The table** (`messages.py`). Every notice and event has a row: act now, look, or log. `issues.set_issue` takes the severity from it; the texts come from `strings.json`, in all six languages. Three notices become log lines: a shortened solve, a solver process that cannot start, and a lower floor without a thermometer.

**The cold alarm** (`cold_watch.py`). `house_cold` stands when a thermometer has read more than 2 K under the minimum in force for over 4 hours and the room is not rising. It uses readings only, never the plan. A minimum that has just risen counts from when the room has reached it, or has stopped gaining. A house where nobody can watch is told so: at set-up without a thermometer, or with Off windows that leave no room for the rule; after an hour in which no indoor thermometer could be read; and when Tibber refuses the saved token, as Home Assistant then asks for no update more; the text says that the pump stays as it was last set and may be off. A zone without an emitter is left out of the reading and of its minimum.

**What is told, and when** (`notifier.py`).

- What needs the owner now is told at once, each by itself. What only asks for a look is told once it has stood an hour, one message a group: a price read that fails every other cycle is no message. A released manual step and a receipt are one instant, and do not wait. A plan that rides the minimum is no message; one that goes half a degree under the floor in force at its coldest step (away, holiday dates, mode Economy) is, and names that floor. The event keeps its own rule.
- The hour runs on a clock of its own, and the cold is watched from the cycle's own read of the rooms, because Home Assistant calls no listener from the second failed update on.
- A cold house goes through quiet hours twice. What is said after that is a reminder and waits for the morning.
- A restart repeats nothing: what was told is kept until the run had the time to find it again, for a silent sensor its own limit longer.
- Nothing is fired before an automation can hear it: 60 s after Home Assistant has started.
- `heatpump_optimizer.get_messages` needs an administrator (an automation runs it) and answers what was held back and still stands. A reader that gives its name gets each message once, what a restart has not found again yet is told when it is, and a night the reader missed is made up for.

**The blueprint** sends one message an entry, with a button on the phone, holds all but the urgent through quiet hours, and takes the phone's action with or without `notify.`.

## The design's open points

| point | settled |
|---|---|
| a standing `house_cold` is said again | after 1 h, then every 12 h while it is measured: 3 messages in the first 24 h, 5 in 48 h, 15 in a week, the first two through quiet hours |
| a pump that dies on the first holiday date | found after 113 h at the longest, was 163 h. The rule counts a room that gains nothing for **36 h**, not the reviewer's 24 h: 24 h gives a false alarm on healthy weekday absences in three winters of four, 36 h none |
| the mold guard's moving floor | read down to half a degree: 178 store writes in 1440 cycles, was 555 |
| `issues.standing` | is `issues.up_now` |

What stays slower: a pump that dies on the first day of a ten-day absence is found after up to 189 h, within the absence, where the minimum itself is low.

## The night findings of the roster entry

| point | answer |
|---|---|
| the event for a stale plan is not sent while updates fail | carried to R13-HELP-PAGE, whose page measures the plan's age when asked; the event needs that same measure. Until then the cause is told: the price notice or the refused token an hour after it went up, and the cold alarm goes on |
| an unavailable thermometer is never told | fixed: notice `cold_unread` |
| notices of a newer store version never reach the phone; the 12 h repeat comes at night | fixed: `issues.up_now` has them; from the third message on the repeat is no urgent one |
| a restart repeats the message about a silent sensor | fixed: kept for that sensor's own limit past the start |
| a line of the automations page is wrong about what is told | fixed: every notice in Repairs is told now; the page says which messages wait, and for how long |
| on the joined surface every update fails, and three settings notices have no row | carried, see Forward-carry: both lines exist only once the other group is in |

## Head

`04b1515cfc1898970e51d47c228030ee41f2e3e3`. Figures below that name no run of this round were measured at `6b587fdfbd2d2e3cd067600029e980ad5929cdcf`; the cold alarm's code is unchanged since.

## Figures

Each figure with the command that prints it, from the repository root.

| figure | command |
|---|---|
| alarms in 100 healthy houses, hours until a dead pump is found | `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_cold_alarm.py --seed 7` and `--seed 11` |
| messages of a cold day, two days and a week | `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_cold_alarm.py --messages` |
| what is on the phone after a start, a reload, a night and a missed morning, in Home Assistant 2026.12.0 | `python3 dev/audit/harnesses/r13_message_start.py normal`, `reload`, `night`, `missed`, `stopped` |

Healthy houses that alarm, of 100, over 150 winter days. The 36 h rule changes none of these counts (`--old` is the run without it).

| winter | seed 7 | seed 11 |
|---|---|---|
| plain | 1 | 0 |
| holiday dates at 16 | 1 | 0 |
| two weeks of dates at 16 | 1 | 0 |
| dates inside a trip at 15 | 1 | 0 |
| 10 days away at 15 | 1 | 0 |
| weekday absences at 16 | 0 | 0 |
| weekday absences at 18 | 0 | 0 |
| every weekend at 16 | 0 | 0 |
| absences and holiday dates | 0 | 0 |
| first zone at 16.5, away | 0 | 0 |
| first zone at 22 | 4 | 1 |

Messages on the phone in the real core (cold alarm, another notice):

| start | told |
|---|---|
| normal, the phone named with and without `notify.` | 1, 1 |
| reload, already told | 0, 0 |
| quiet hours | 1, 0; when they end 0, 1 for each of two entries |
| Home Assistant off when quiet hours ended | 1, 1 |
| stopped while it starts | 0, 0, and none marked told |
| told from the set-up on (`--early`, the null control) | 0, 0, and both marked told |

The warning against the floor in force, the reviewer's two harnesses (`week_hol.py`, `week_floor.py` on `probe/pre-t-review-r13-message-path-final`), `comfort` messages at `6b587fdf` and at the head, the old events equal at both:

| house | 6b587fdf | head |
|---|---|---|
| holiday dates at 16 | 1 | 0 |
| mode Economy | 2 | 0 |
| no dates; night drop 1 K and 2 K | 0 | 0 |

## Null control

- `python3 dev/audit/harnesses/r13_notice_house_null.py --before <tree of the base>`: 48 houses, one floor or two, a separate tank with and without disinfection, a combi store or no hot water, a mixing valve none, watched or controlled, with and without a buffer tank. Every published value, every sensor and every field of the plan is the same, but for two fields in the 24 two-floor houses: the notice that the lower floor is not measured, which is a line in the log now.

- Golden fixtures: `python3 tests/env_drift.py --all` passes, and no claim is added for this change.
- The cold alarm without the 36 h rule (`--old`) finds the pump that died on a holiday date only when its memory of the old minimum ends.

## Mutation proof

Each planted by hand at the head, with the first check of `tests/features_surface.py` (section R13-MESSAGE-PATH) that refuses it. The unbroken tree passes all of them.

| planted | refused by |
|---|---|
| a room that is rising alarms too | a room that gains 0.2 K in the 4 h raises none |
| an older, lower minimum is forgotten at once | a floor raised from 15 to 21 raises none while the room is on its way |
| a stalled room is excused for ever | a pump that died on a holiday date is found a day and a half after the floor rose again, not five |
| the minimum is not rounded | a floor that follows the outdoor reading is kept in half-degree steps, rounded down |
| a zone without an emitter counts | a zone without an emitter is left out of the reading and its floor, the first zone too, whose sensor then tells nothing |
| the cold is watched from the listeners alone | a house that turns cold while no update succeeds is told of as in any other, and again |
| the cycle does not say that the rooms are read | every cycle that has read the rooms hands them to the watch, before a price that is missing ends it |
| the hour has no clock of its own | the suite stops: no timer, or no wait for the start, is there |
| a look is told at once | the suite stops: no timer, or no wait for the start, is there |
| a released step waits the hour | a step safety releases from a manual plan is told at once, as is a month's receipt: neither waits for what may end |
| told before Home Assistant has started | the suite stops: no timer, or no wait for the start, is there |
| a standing cold is said once | a house that turns cold while no update succeeds is told of as in any other, and again |
| every repeat is urgent | a cold house is told twice through quiet hours |
| what a restart has not found again has ended | each reader gets a message once, over a restart too |
| a silent sensor is kept no longer than others | a restart does not repeat the message of a sensor that was silent before it and goes stale again at its own limit |
| a reader is not owed what was not found again | a message quiet hours held back is not lost to a restart: what the morning's reader asks for before its check has found it again is told when it is fo |
| a missed night is not made up for | each reader gets a message once, over a restart too |
| a silent thermometer is not said | a thermometer that gives no reading for an hour is said, as the house is not watched then |
| a refused token is not said | a refused token is said, as Home Assistant asks for no update more |
| a dip under the minimum is a message | a plan that rides its minimum is no message, one half a degree under it is, once while it stays under |

Checks of this round in `tests/features_surface.py`, each planted alone:

| planted | refused by |
|---|---|
| a held value feeds the cold alarm | the cold alarm is fed no held value |
| mode Off keeps the alarm | mode Off hands the cold alarm nothing |
| the house minimum for the floor in force | the cold alarm is fed the floor in force |
| the production code of 6b587fdf | the holiday and the Economy check of the warning, and the non-administrator cases of `get_messages` |

## Architecture score

Architecture score: dS +0.0000 NULL, `python3 tools/audit/archscore/score.py --diff 6b587fdfbd2d2e3cd067600029e980ad5929cdcf`.

No budget is raised; `python3 tests/structure.py` passes.

## Unpinned sites

None: `python3 tests/mutation_table.py --scope changed --max 0` passes. The sites are pinned by `tests/features.py` and `tests/features_surface.py`.

## What was weighed and left

- **24 h instead of 36 h** for the stalled room: see the table.
- **A wait for the urgent ones.** Only a pump that reads as cooling waits, 10 minutes, as one reading raises it. The others have a clock of their own.
- **A restart while no price covers now.** Home Assistant does not finish the set-up then, so nothing of the integration runs, the alarm too. R13-SEAM-FEEDS decides what a plan stands on without a price.
- **A cycle that fails before it has read the rooms** knows no temperature, and the alarm waits for the next that has.

## For the release note

- Import the notifications blueprint again. Do not keep a second automation made from it: each message would come twice.
- Three notices have left Repairs for the log.
- The switch for heat pump, hot water and prices is new in the blueprint and on by default. If you had turned every switch off, turn this one off too, or messages start, some at night.
- `get_messages` is for administrators.

## Red checks

Built without a pull request, and the box's body check cannot read the history of reds. This one would be red at this head:

- check scopes, prepr step 3f10: two reading seats of D6 pass their limit of 4500 text units, s6 with 4527 and s8 with 4543. Both hold a translation file, and s8 stood at 4500 before this change, so any change that adds a text in Swedish passes it. This one takes three long notices out and brings in the messages themselves. The rule's own remedy is to re-cut the seats in `dev/audit/config/scopes.json`, which this group was told not to edit. The cheaper detector is that same step, half a minute locally, before any push.

## Forward-carry

- Two disinfection notices can be told twice after a restart. Carry: R13-MESSAGE-FORM
- After a refused sign-in no update runs, so a pump stays as the last plan wrote it. Carry: R13-SAFE-STOP
- While no price covers now, a restart leaves the entry not set up, and with it the cold alarm and every message. A set-up that goes on without a plan would close that; the alarm needs only the rooms' reading. Carry: R13-SEAM-FEEDS
- The event `heatpump_optimizer_plan_stale` reads `plan_stale` of the last payload, which a failed update does not renew. Null control: on main it is the same. Carry: R13-HELP-PAGE
- A notice needs a row in `messages.MESSAGES`, or no switch of the blueprint sends it. R13-SETTINGS-TABLE raises three under `setting_`: `"setting_": _notice("look", "settings")`. Carry: R13-SETTINGS-TABLE
- The D6 seats s6 and s8 need a re-cut in `dev/audit/config/scopes.json` before this merges: `python3 tools/audit/check_scopes.py --repo .`. Null control: with the texts of this change left out, s8 reads 4500 and the check passes. Carry: R13-MESSAGE-FORM
- `measured_beside_floor` in `coordinator.py` asks `self._reading_ok`. A change that moves that method has to change this call, which merges without a conflict. Carry: R13-HELP-PAGE

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
