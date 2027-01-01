Design review: revise b40ec0032eae7818765b17479832178532a6bd3e class-open

Delta from 068cc75d49, the four points of the first review, and what the delta opens. Base 4989674191, predecessor 2c5945a0f7 plus spike/sketch.patch; 35f79af358 changes nothing the design reads. Own scripts and output: rv/. Real core: Home Assistant 2026.12.0.
Three of the four points are settled. One way to a cold house that is never told is left, and one kind of healthy house is told it is cold. Each needs one rule in the note; both rules were tried here.

## Revise
1. design.md "Data flow" and "When an occurrence has ended": a message sent before Home Assistant has started is lost for good. Home Assistant arms automations only when it starts, after the set-up of all integrations; the sync runs during set-up (registry listener, and the first solve, which set-up starts in the background), fires, and marks the id told. Nothing repeats it, and the morning answer leaves act-now out.
   rv/boot.txt, the note's blueprint in a real core: room 15, floor 20, cold 2 h, Home Assistant down 2.5 h (a power cut), first cycle before the start: `house_cold` fired, **nothing on the phone in the next 48 h**. Null, the same cycle after the start: told. A look notice raised in that cycle is lost the same way.
   Wanted: no sync, so nothing marked told, until Home Assistant has started; at once where it already runs (a reload). Tried: both messages arrive. And that failing test, with an automation in the real core, not a bus listener.
   Carry: R13-MESSAGE-PATH
2. design.md "The cold alarm", Inputs, and "Houses": the payload's `min_temperature` is lowered by away only. A holiday date's saved target lowers the floor the solve holds too (`OptimizationConfig.holiday_setback`), and the note has no row for it. rv/floors.txt, the note's own houses, floor 19, three holiday dates at 16: **80 of 100 healthy houses alarm**, as act now, at night too; 1 of 100 when the floor given is the one held.
   Wanted: the floor of this hour from its existing owner, `away.delivered_floor_c` (away and holiday dates, without economy's widening), a row in "Houses", and that arm in houses.py. The night offset (0 to 3 K) is in neither figure: at the default 0.5 K and at 2.5 K nothing changes, at 3 K 9 of 100 alarm; economy 1 of 100, as without it. Giving the night's floor to the memory instead costs a dead pump at 3 K 20 h instead of 9 (median). State the 3 K case as a cost, or give it a rule.
   Carry: R13-MESSAGE-PATH

## The first review's points
1. Restart: settled for a notice told twice (the note's own run read; mine: a standing alarm over a restart is told once, also with a sensor silent 1 and 2.5 h). Not settled for a cold house not told: point 1 above.
2. Groups: settled. `EXPLAINS` alone silences; an ignored upper notice frees the lower one.
3. Updating: settled. Read from the store and the registry before any sync.
4a. Off windows: settled. 300 random weeks, 8 cycle lengths, 600 cases: 446 called watched, none of them unfound (rv/windows_fuzz.txt). 56 called unwatched are found at some offsets: the safe side, but "no house it calls unwatched is ever found" is not true in general.
4b. Return from away: settled, with costs the note puts too low, see the first note below.

## Decisions
The four rulings: no run of mine speaks against one.

## Notes for the fixer
- The table's longest delay, 100 h, is for one hard winter. Dead pump at the return, 8 and 12 K milder: median 24 and 41 h, longest 124 h; a room that stays at 13.5 to 15 is told after 124 h. Away by day on weekdays renews the old floor each day, so "once the room has been back, found as in any other week" does not hold: away at 16, home at 21, longest 170 h against 75 without absences, median 24 against 11 (rv/absent.txt). State it, or do not renew the memory while the room has not been back.
  Carry: R13-MESSAGE-PATH
- After a restart with a silent sensor `house_cold` is not in Repairs although the stored state stands; silent over 3 h, it is told a second time (rv/boot.txt, 3.5 and 12 h). Raise it from the stored state at load.
  Carry: R13-MESSAGE-PATH
- The blueprint's morning question hangs on one time trigger: read, not run, Home Assistant down at that minute drops what the night held back. Ask at its start as well.
  Carry: R13-MESSAGE-PATH

Not run: the suite, the archscore, a phone, the full integration's start; that set-up can sync before the start is read in `__init__.py`, and run with the notifier alone.
