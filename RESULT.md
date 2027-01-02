INCOMPLETE

# R13-TIMED-WISH: one record of what a person asked for until when

Code: `handoff-wip/r13-timed-wish`, a clean series of seven commits on the joined base (see STATE.md); coordinator.py is in one commit, the last one that changes the integration. BODY.md and TITLE.txt are ready for a pull request.

Decision asked for: R13-TIMED-WISH may open as a pull request once #5822 (the release bundle) has merged, which this branch contains. R13-THERMOSTAT, R13-PAUSE, R13-HOT-WATER-WISH and R13-NZONE-ACTUATION can start from this branch.

## The review's notes

- n1, Away ends in Comfort or Boost while no price covers now: fixed. The pump heats again within 60 minutes in 18 of 18 (Auto, Comfort, Boost; by the clock, by hand, by presence; no price, and a failing solver).
  Carry: dismissed: fixed in this branch
- n2, the frost hold never given back: taken in from `r13-frost-release`, not built a second time. Its table of the mode a plan was made for (`base_mode`) is replaced by the record's own answer (`owes_plan`), with the same checks.
  Carry: dismissed: fixed in this branch
- n3, a reload after Away ended in an outage: fixed. The plan is handed over as let go, the entry is set up at once; the same under a failing solver.
  Carry: dismissed: fixed in this branch
- n4, v12.0.0 shortens an end further ahead than 8 hours: fixed. A later kind's end is stored as seconds since the epoch, which v12.0.0 does not read as a time.
  Carry: dismissed: fixed in this branch
- n5, a restored mode told at load: fixed.
  Carry: dismissed: fixed in this branch
- n6, the checks of `features.py` beyond the design's list: changed, each to read the record.
  Carry: dismissed: done in this branch
- n7, the hold's end in `frost_hold.py`: so it is, by `r13-frost-release`.
  Carry: dismissed: done on the base

## The group's carries

- Who ends a wish had three shapes, and a wish under Away two rules: one door ends a wish (`BoostState.finish` and `expire` over `wishes.Wishes`), and the row says what it waits for.
  Carry: dismissed: fixed in this branch
- Both boosts on, `power_normalized` said 1.0 while the rooms got a share: it says the share (#5277).
  Carry: dismissed: fixed in this branch
- Days of 23 and 25 hours, and two wishes with one end: kept as checks.
  Carry: dismissed: checks are in this branch
- A refused Tibber sign-in (added to the group's entry on 2 January): fixed, two cases. After a crash with the pump held off, the setup Home Assistant will not try again is tried once more when the plan is overdue, which runs the hand-back #5805 built. In a home that was running, where the last cycle failed on the sign-in, the minute tick hands the stale plan back; before, nothing did, crash or not. Control: with a sign-in that works no tick is armed and the calls are the same. The message is R13-MESSAGE-PATH's, as the entry says.
  Carry: R13-MESSAGE-PATH

## Where the branch differs from the design

- The switch of a boost or block shows what was asked, also while it waits; `boost_waits` and `block_waits` say for what.
  Carry: R13-CARD-HOUSE
- Coming home by presence owes a plan as an Away by hand does.
  Carry: dismissed: needed for n1
- Auto and Economy share a plan, and Comfort and Boost an action: a change inside a pair owes nothing.
  Carry: dismissed: measured, no write differs
