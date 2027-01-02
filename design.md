# R13-LOOK-BACK: one day back at a time, on the plan's own chart

Base: `handoff-wip/r13-card-helpers` at `4fca91e5d5`, with the day record as built on top (`handoff-wip/r13-day-record` at `3ee691acdd`; its design `0fb1b3e8d284` is approved).
R13-CARD-HOUSE has pushed nothing yet. Plan: `plan/r13` at `c789cdac7b`, decisions ADR-R13-011 and -012. No finding and no finder harness: the owner's accepted card `look-back`
("Arrows step back at least two weeks on the same chart: warmth, runs, price and the reason at the time. A button saves a day for a fault report."). The harness is this design's:
`spike/measure.py` (the answer, ten kinds of house), `spike/look.mjs` (the card over those answers). `spike/prototype.patch` proves the shape and never merges.

## 1. Who owns which fact

| fact | owner |
|---|---|
| what happened in a quarter hour | `custom_components/heatpump_optimizer/day_record.py`, R13-DAY-RECORD. Read only |
| what a local day is: its rows, its runs, its totals | new `custom_components/heatpump_optimizer/look_back.py`. Pure, keeps nothing |
| what a row looks like | `custom_components/heatpump_optimizer/plan_rows.py`, which makes the plan's rows from columns |
| who may ask, and for which house | one action, `get_day`, in `custom_components/heatpump_optimizer/services.py` |
| the days a card holds | `HistorySource` in the card, rewritten: one question a day |
| which day the Plan page shows | `DayBar`, new in the card. The window inside that day stays `ViewWindow`'s |

## 2. Shape

A past day is a plan whose values are known. The ring's cells fill the columns a plan fills, the same builders make the same rows, and the chart, the hover box and the reasons
draw a day without a line of their own.

```mermaid
sequenceDiagram
  DayBar->>HistorySource: ask(day), no day is today
  HistorySource->>services: get_day(entry_id, day)
  services->>look_back: day_of(ring, day, kind of house)
  look_back->>plan_rows: the ring's cells as a plan's columns
  plan_rows-->>HistorySource: rows, runs, totals, first, through
  HistorySource->>buildSeries: recorded rows, and the plan's from `through` on
```

**`get_day`**: `entry_id` and `day` (a date) both optional, answer only, open to every user as the other reading actions are.
`{"days": {entry: {day, start, end, first, through, space, dhw, sun, zones, runs, totals, version}}}`. A day without rows is an empty answer, not an error.

Rules the code keeps:
1. **One past.** The chart asks Home Assistant's recorder for nothing any more; panning back 48 h reads the same answers. The plan's rows begin where the record ends (`through`), so no quarter has two figures and none is missing.
2. **A day is a window.** Its edges go in as the chart's default window; zoom, pan and hover are the chart's own. The day is a date held as text, moved by dates, so neither midnight nor a clock change moves it. Forward from the day that holds the clock is the plan.
3. **Whole quarters.** The newest settled quarter is still open and is left out; the plan's own step covers it.
4. **A reading stands once, when it was taken.** The record writes an interval's one temperature on all its quarters. `readings` keeps one an interval, at its end, so a tank does not warm before its run.
5. **What ran, not what was asked**, where the house can tell (`on`); else what was asked. A quarter says how many of its minutes ran.
6. **Unknown is said.** An empty cell breaks the line. A day without rows is a sentence and no chart. The totals say how many hours they rest on, "asked for, not measured" where no meter answered, and never show a zero for nothing known.
7. **A total is worked out once**, in `look_back.py`, from the cells drawn. The card writes it in the reader's locale. Month figures stay the ledger's.
8. **Nothing of now on another day**: no tiles, no boost, no what-if, no "now" temperature, no lanes to edit.

**Page** (large view, Plan page): a bar with back, the day's name, forward, the totals and "Save this day"; the chart under it. Back: plan, today from midnight, yesterday, to the first recorded day, where the arrow rests.
**Save**: the press opens a note with the privacy sentence, the day's text in a box to copy, and "Download". The box is there because Home Assistant's app on iOS ignores such a download.

**Removed**: `fetchChunk`, `absorb`, `prune`, `overlays`, `HISTORY_FIELDS`, `pastOfPlan`, `stepValue`, `historyPath`, `isoOf`, `HISTORY_CHUNK_MS`, and the entity list but for the indoor reading.
