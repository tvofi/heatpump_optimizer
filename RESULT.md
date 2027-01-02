Fix done: 398e8a0072990a190b066073cb9b76f2d8335a6f

# R13-TIMED-WISH: one record of what a person asked for until when

Code: `handoff-wip/r13-timed-wish`, a clean series of six commits on the head of #5822, which main holds since 8cc5845e0b15; coordinator.py is in one commit, the last one that changes the integration. BODY.md and TITLE.txt are ready for a pull request.

Decision asked for: R13-TIMED-WISH may open as a pull request. #5822 (the release bundle), which it stands on, has merged. R13-THERMOSTAT, R13-PAUSE, R13-HOT-WATER-WISH and R13-NZONE-ACTUATION can start from this branch.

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

## Checks at the head

- Scoped gate (`GATE_SCOPE=auto`, MODE: SCOPED, 40 scripts run, 4 scoped out): every script passes but `tests/golden.py`. It ran on 4482e56d45a1, whose tree differs from the head by the claim and the six fixtures below only; `entities.py` passed again at the head itself. `tests/golden.py` in strict mode is red on the box, 56 of 57 scenarios, and as red on the base: the fixtures' floats belong to another maths library. The one difference from the base is the new key `mode_in_force`.
- `tests/env_drift.py --all origin/main`, the form the required check runs: 57 scenarios, nothing unclaimed, nothing stale. Six coordinator fixtures gained that one key and are claimed; no value moves. The scoped gate's short form does not show this.
- Mutants: `mutation_table.py --scope changed --max 0` passes; every added site is pinned. Six proofs are in BODY.md.
- Structure passes with three rows recorded lower and no raise; `no-copies`, `doc_claims`, typing, `features_freeze.py --check`, closures recorded.
- Architecture score: dS +0.5630, WORSENS for `coord_footprint` 2085 -> 2117 alone; what was tried is in BODY.md.
- `prepr.sh` with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` (its log says the code steps were skipped): the one refusal, a file named in the body, is repaired and the body check passes.
- Joined with origin/main 307d9a2dff98, which came after the freeze: merges clean; structure, `features_cycle.py`, `boost_duration.py`, `cycle_lane.py` and `guard_pins.py` pass. It is not merged in, so the head stays the one measured.

## For whoever opens the pull request

- `coord_footprint` rises, so the score's own check will ask for the reason; it is in the body.
  Carry: dismissed: stated in the body

Not run: a real Home Assistant. The retry of a refused setup is checked against the harness's entry manager, which models the failed state and the unload callbacks.
  Carry: dismissed: no Home Assistant on the box
