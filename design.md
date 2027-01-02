# R13-LOOK-BACK: one day back at a time, on the plan's own chart

Base: `handoff-wip/r13-card-helpers` at `4fca91e5d5` joined with the day record as built, `handoff-wip/r13-day-record` at `3ee691acdd` (its design `0fb1b3e8d284` is approved). They join without a conflict. The day record has since moved to `d7448ece2b`; what that changes here, by reading, is in rules 3 and 6.
Plan: `plan/r13` at `c789cdac7b`, decisions ADR-R13-011 and -012. No finding and no finder harness: the owner's accepted card `look-back` ("Arrows step back at least two weeks on the same chart: warmth, runs, price and the reason at the time. A button saves a day for a fault report.").
The harness is this design's: `spike/measure.py` (the answer, ten kinds of house) and `spike/look.mjs` (the card over those answers, 27 checks). `spike/prototype.patch` proves the shape and never merges.

## 1. Who owns which fact

| fact | owner |
|---|---|
| what happened in a quarter hour | `custom_components/heatpump_optimizer/day_record.py`, R13-DAY-RECORD. Read only |
| what a local day is: its rows, its runs, its totals | new `custom_components/heatpump_optimizer/look_back.py`. Pure, keeps nothing |
| what a row looks like | `custom_components/heatpump_optimizer/plan_rows.py`, which makes the plan's rows from columns. Unchanged |
| who may ask, and for which house | one action, `get_day`, in `custom_components/heatpump_optimizer/services.py` |
| the days a card holds | `HistorySource` in the card, rewritten: one question a day |
| which day the Plan page shows | `DayBar`, new in the card. The window inside that day stays `ViewWindow`'s |

## 2. Shape

A past day is a plan whose values are known. The ring's cells fill the columns a plan fills, the same builders make the same rows, and the chart, the hover box and the reasons draw them with the code that draws the plan.
Before: recorded states of the optimizer's own sensors, asked in 12-hour pieces and cut to the plan's fields in the card. After:

```mermaid
sequenceDiagram
  DayBar->>HistorySource: ask(day), no day is today
  HistorySource->>services: get_day(entry_id, day)
  services->>look_back: day_of(ring, day, kind of house)
  look_back->>plan_rows: the ring's cells as a plan's columns
  plan_rows-->>HistorySource: rows, runs, totals, first, through
  HistorySource->>buildSeries: recorded rows, empty ones up to the clock, then the plan's
```

**`get_day`**: `entry_id` and `day` (a date) both optional, answer only, open to every user as the other reading actions are.
`{"days": {entry: {version, read, day, start, end, first, through, space, dhw, sun, zones, runs, totals}}}`. A day without rows is an empty answer, not an error.

Rules the code keeps:
1. **One past.** The chart asks Home Assistant's recorder for nothing any more; panning back 48 h reads the same answers. No quarter has two figures. Today is asked again, once, when a new plan has come: judged by age alone, two quarters were missing.
2. **A day is a window.** Its edges go in as the chart's default window; zoom, pan and hover are the chart's own. The day is a date, moved by dates, so neither midnight nor a clock change moves it. Forward from the day that holds the clock is the plan.
3. **What was only planned never passes for what happened.** The newest settled quarter is still open and is left out. From its start (`through`) to the clock's own quarter nothing is known yet, for up to one interval and for longer after a stop: those quarters stand empty, the hover says "not known yet", and the plan begins at the clock's own quarter. So no power is drawn across an outage either. An earlier quarter still in `Ring.open`, where a start or stop under its debounce may add seconds, is shown with its energy and without its running time.
4. **A reading stands once, when it was taken.** The record writes an interval's one temperature on all its quarters. `readings` keeps one an interval, at its end, so a tank does not warm before its run.
5. **What ran, not what was asked**, where the house can tell (`on`); else what was asked. The hover box says "ran 7 of 15 min" where a quarter ran in part.
6. **Unknown is said.** An empty cell breaks the line. A day without rows is a sentence and no chart, and a record that could not be read says that instead (`read`). The totals say how many hours they rest on, today counted up to `through`, and how many had a price; "asked for, not measured" where no meter answered; and never a zero for nothing known.
7. **A total is worked out once**, in `look_back.py`, from the cells drawn. The card writes it in the reader's locale. Month figures stay the ledger's.
8. **Nothing of now on another day**: no tiles, no boost, no what-if, no "now" temperature, no lanes to edit. An unsaved what-if waits as it was.

**Page** (large view, Plan page): a bar with back, the day's name, forward, the totals and "Save this day"; the chart under it. Back: plan, today from midnight, yesterday, to the first recorded day, where the arrow rests.
**Save**: the press opens a note with the privacy sentence, the day's text in a box to copy, and "Download". The box is there because Home Assistant's app on iOS ignores such a download.

**Removed**: `fetchChunk`, `absorb`, `prune`, `overlays`, `HISTORY_FIELDS`, `pastOfPlan`, `stepValue`, `historyPath`, `isoOf`, `HISTORY_CHUNK_MS`, and the entity list but for the indoor reading. All are in the prototype.

## 3. Measured on the prototype

| what | measured |
|---|---|
| two days' totals against the ledger's running ones: ten kinds of house, intervals of 10, 30 and 120 min | largest difference 0.0001 kWh, 0.0000 in cost |
| clock changes | 100 rows for 25 hours, 92 for 23, each instant once and in order |
| three hours missing | twelve rows without energy, price or run, "20.75 of 24 hours", no run drawn across |
| a day before the record, a day to come | no row, every total empty, no zero |
| fourteen days stepped back in the card | each drawn as it was answered, asked once; the arrow rests at the first recorded day; forward ends at the plan |
| where a temperature is drawn, against a curve that moves | 30 min intervals: 36 minutes off as the record holds it, 7 with one reading an interval; 120 min: 84 and 20 |
| yesterday's replay on the Savings tab against the day, same 24 hours | 29.057 and 29.0574: one figure. On a real page the two spans differ, and each says its own |
| one answer | 43.5 KB as rows, 2.5 KB packed as Home Assistant sends it; 1.8 to 2.8 ms of processor time on a test server |
| size | card 245 lines shorter with one language, about 160 with six; `look_back.py` 177 lines, no function over 15 branches; copies in the card 16 before, 16 after; architecture score dS +0.0000; `tests/structure.py` over by one line, the action's name in `const.py` |

## 4. Kinds of house

| house | what the page shows |
|---|---|
| power meter / none | measured energy / the energy asked for, and the totals say so |
| running state known / not | the minutes run / what was asked, and no running time |
| no switch | the plan is advice there: what the pump did where a meter or a frequency tells, else what was asked for, named so |
| no room sensor | no temperature curve, and none made up |
| no hot water; no tank sensor | no hot-water row or total; power without a tank curve |
| two floors; one lower sensor missing | both curves; that curve is absent |
| zone groups, room list | a curve a zone from `custom_components/heatpump_optimizer/room_history.py`; the house curve is the list's mean |
| buffer tank | no curve, as on the plan; its temperature is in the saved text |
| wood stove, second heat source | the pump's own energy only, as the record has it; the warmth shows in the temperatures |
| mixing valve read, written or none | no difference: the record holds no valve fact |
| Off, Away | the mode says so; a run is drawn only if the compressor ran |
| no source of irradiance | no sun curve, as today: the answer has one only where the plan has. A source that does not answer leaves a gap, since the record takes the coordinator's reading and not the settled sample's 0 |
| intervals from 10 to 120 min | one reading an interval |
| two pumps | the card asks with its own entry; when it cannot tell which, it shows no day |
| recorder off | a past where there was none |

**Null control, measured** (`tests/card_drift.mjs`, 51 states): 30 are the same byte for byte, the folded card and every page but the large plan among them, because the bar's style travels with the bar as the boost row's does; 16 are states of the large plan, which gain the bar; 5 are the pan's. Nothing pressed, nothing asked. No solver input moves, so no golden does.

## 5. Privacy, and what a home sees on updating

The answer goes to signed-in users, who can read the same sensors' history in Home Assistant today. It goes into no attribute, diagnostics, debug bundle, assistant brief or log line, so the record's rule holds.
The saved text is made only on a press and after the sentence: "The file tells when the heat pump ran and when hot water was used, so it can show when someone was at home. Read it before you share it."
The record ships in an earlier release, so a home that follows the releases opens the page on the days recorded since. One that skips them reads "Nothing has been recorded yet" and sees the past grow; until two days have passed, panning back shows less than today.

## 6. Refused, and why

- **Keep the recorder beside the record.** One quarter would have two figures: the recorder's commanded draw, whole on one circuit and without a reason, and the record's settled energy, split, priced and explained. It also keeps the 540 lines this removes.
- **Record and plan joined in today's answer** (the reviewer's 12). The page draws the live plan from the sensors, with the edits tried on it; a copy in the answer would be a second plan, one question old, and panning back from the live one would still need the join. With rule 3 the join has two fixed edges, `through` and the clock.
- **Columns in the answer** (8 KB): the card would need the row builder a second time. **A sensor attribute**: stored and sent every cycle for a page opened now and then. **An address to download from**: a second door to the same facts.
- **The reader on the coordinator**: `coord_footprint` has no room, and nothing there needs it.
- **Saying that a run was not asked for.** A quarter keeps the action that held it longest, so a run that starts five minutes before a quarter ends would be accused.
- **Guessing why of the past.** "Likely because" weighs the hours the plan saw; the record has only what was decided. An exact code is shown, else nothing.
- **Counting starts from `on`.** The start counter owns that number, and seconds a quarter cannot give it.

## 7. Evidence plan, by file

Failing first. `tests/features_surface.py` (the record's own tests are there): the day against the ledger in each kind of house, and against the replay over one span; 92, 96 and 100 quarters; a hole; the open quarters, newest and debounced; a stop with runs and no energy; a record not read; `readings` at 10 to 120 min; no zero for nothing known; both floors, zone curves; the plan's row memo untouched.
`tests/entities.py`: `get_day` open to every user, two entries, an unknown entry refused as elsewhere, the service counts; the stub needs `cv.date`. `tests/card_rig.mjs`: one `dayApi` in place of `historyApi`, `historyFixture`, `realisticHistory`. `tests/card.mjs`: every section that uses `historyApi` on the new source, and its census of `navigateTo` learns the day's download; at `through` + 110 min nothing planned is drawn as past; a hole at the record's end; the bar, its arrows and focus; empty, refused and two-pump answers; a new plan asks today again; the saved text equal to the answer; no plan today; six languages.
`tests/card_browser.mjs`: the bar at 320 px, buttons of 44 px. `tests/card_drift.mjs`: its history states on `dayApi`; claim the large Plan page in `tests/golden/card_claimed_drift.txt`.
Mutants to kill: `ring.last` in or out, `Ring.open` ignored, `q - 1` in `readings`, the edges at `through` and at the clock, the plan's start in `fresh`, `known_h` from rows instead of energy, `first` against the day's start.

**Commits.** (1) failing tests; (2) `look_back.py`; (3) `get_day`; (4) `HistorySource` on the record, the recorder path out; (5) bar, totals, saving, six languages; (6) zone curves; (7) `docs/dashboard-card.md`, `docs/configuration.md`, `docs/architecture.md`, `README.md`, release note, figures.
**Hot files**, after R13-WHAT-IF-PAGE and before R13-FIRST-HOUR. The plan names the card and `services.py`. Also needed, please order this group there: `strings.json` with its translations, `services.yaml`, `icons.json`, `const.py` (over its length limit: the action's name costs a line, so one goes out), `tests/features_surface.py`.
**Needs, now, from R13-DAY-RECORD while it is open:** the column `sun`, as in the prototype: one row in `day_record.py`, one name in `custom_components/heatpump_optimizer/store_schema.py`, one argument of `note_settled` and one in the coordinator's call; old files load. The chart's past draws the sun today, and a column added with this group would open on two weeks without it. If that group has merged first, it is commit (2) here.
**Carries.** R13-WHAT-IF-PAGE lands before this: where it sets the Plan page's window, `DayBar.window()` takes over in commit (5). R13-FIRST-HOUR and R13-FAMILY-VIEW: the bar is one string, left out of a simple view by not drawing it. R13-NZONE-*: a zone's curve follows its `group_id`.
**Open.** The accepted card's test, a stranger finding the reason for the Friday in issue 4242 in under a minute, needs that day as a fixture: no record holds it. Not in the prototype: the empty quarters of rule 3 (the reviewer ran them, five lines: one quarter drawn in place of eight, no curve across an outage), its debounced quarter, `read`, and the hours of rule 6. It has not run on the day record's `d7448ece2b`. Curves of two floors and of zones ran on made-up readings only, the bar in no real browser. A cycle that ends within a second of a quarter's start leaves that quarter out until the next one.

## 8. The reviewer's objections, 1 to 12

Taken: 1 and 3 (rule 3), 2 (rule 1, in the prototype since), 4 (needs), 5 (rule 3; quarters up to a stop have runs and no energy, which rule 6 shows as not known), 6, 7 and 8 (rule 6), 10 (section 4), 11 (carries). Taken and still owed: 9, the rendered previews of the bar, the empty day, the day with a hole and the note for saving; none exists yet. Refused: 12 (section 6).
