# Findings on design/r13-look-back-wip at 01eb205172, for the designer (01:12Z). More follows here by 01:35Z

Probes: `seam.mjs` and `mk.py` beside this file, on the prototype (card helpers 4fca91e5d5 + day record 3ee691acdd + `spike/prototype.patch`), run with the design's own rig.
`spike/look.mjs` sets the clock to `through` + 7 min only, so none of 1 to 3 is met there.

1. **revise. Between `through` and the clock the page shows the plan as if it had happened** (note, rule 1: "no quarter has two figures and none is missing"; `joined` in the prototype).
   Every house, up to its whole interval: 30 min as a rule, two hours at the longest. Probe A: last settled 14:07, clock 15:55, the pump has stood still all day, the plan asked for 3 kW.
   "Today" draws 3 kW for 14:00 to 15:45, and the hover at 15:00 reads "Space heating: 3 kW, House temperature: 20 °C, cheap_hours". Nothing on the page says planned. Today's card draws the sensors' readings up to the clock there, so this is worse than now.
   Wanted: one rule for that stretch, in the note and with a test at `through` + 110 min. Smallest: the chart is told `through` beside `now`; from `through` to `now` no run and no temperature is drawn as past, or it is drawn and named as planned, in the hover too.
2. **revise. Each new plan opens a hole for up to 15 minutes** (`fresh`: 15 min by the clock; `joined`). The new plan starts at the new cycle, the answer the card holds still ends at the old one.
   Probe B, two-hour interval, asked 15:58, new plan at 16:07: from 16:08 to 16:13 none of the 8 quarters 14:00 to 16:00 is there and the temperature line runs straight across them; asked again first at 16:14. With 30 min it is two quarters, at every cycle, with Today open or the chart panned back.
   Wanted: an answer is also old when the plan's first row is later than its `through`; once per plan, or the time after a restart asks at every render (see 3).
3. **revise. After an outage the last quarter's power is drawn over the whole outage** until the first interval is settled (30 min to 2 h after the start). Rows exist only to the last recorded quarter and the chart holds a step until its next point.
   Probe C: stopped 11:07, back 14:00, clock 14:20: 2 kW drawn from 10:45 to 14:00, and all six curves run straight across. The note's "three hours missing: no run drawn across" was measured with the hole inside the record only.
   Wanted: rows up to `through`'s end and an empty row at each quarter from there to the plan's first one (in `joined`), or a break wherever two points are more than one step apart. Test: the hole at the record's end.
4. **The `sun` column has the wrong commit.** Section 1 says the record is R13-DAY-RECORD's and "read only"; commit 2 changes its columns, `store_schema.py`, `note_settled` and the coordinator. Added with this group (v12.3.0) every home opens the page with two weeks of record and no sun in it, and the store changes shape twice.
   R13-DAY-RECORD is still being built (49bf37f574, 00:57Z): ask for the column there now, and this group stays a reader. decision: orchestrator.
5. **The base moved.** `handoff-wip/r13-day-record` is at 49bf37f574, not 3ee691acdd: at a stop `ring.last` is now the quarter of the stop, with runs and no energy, and the quarter of a pending start stays open beside `last`. Re-read `through` and rule 3 against it.
