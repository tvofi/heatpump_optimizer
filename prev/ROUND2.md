# After round 1 of R13-TIMED-WISH: points 4, 5 and 6 tried together

**What this is.** Evidence on the fixes wanted in RESULT.md, points 4 to 6: whether they work together, and at what size. Tried on the note's prototype (`4cc350532583` on `c4e55564b1c1`). The change is `trial.patch`, which also holds the trials of points 1 and 2.

**What it is not.** A design. `design-review.md:37`: "You do not write the design, review code, or re-scope the group." The coordinator asked for the shape round 2 starts from; that half is `pending owner confirmation`. The shape is the designer's, and one that cures the same cases another way is as good. If this one is taken, another seat should review round 2.

## What was changed

1. **Who asks the record (point 4).** `wishes.py` gets one row per kind: its key in the store, whether it must have an end, and the mode in force while it lives. `plan_mode` asks the live wishes for a mode first and follows Away's rule after that. Every reader of Off and the fixed table ask `plan_mode`, at the places point 4 lists.
2. **One owner of what an end owes (point 5).** `lapse` is private to `BoostState.expire`. What that takes out is settled there, and two debts are noted: a new plan, for every kind not laid on the action, and a save. The timer always calls `async_apply_held`, which asks for a new plan when one is owed. The cycle clears that debt.
3. **One loading rule (point 6).** One loop over the rows. No readable `until`: dropped. `until: null`: no end, and only for a kind that may have none. Then everything goes through the same `expire`, so an end that passed while Home Assistant was down pays as one that passed while it ran. The away file carries a mark that an older release's write loses; without the mark the away row of the boost file is not read.

Lines added or taken away, the trials of points 1 and 2 included: `wishes.py` 22, `boost.py` 42, `away.py` 6, `coordinator.py` 36.

## What it showed

| case | prototype | trial |
|---|---|---|
| a pause against Off, with and without a boost pressed in it | the cycle raises, 2 holds stay, 5 kW | as Off: no hold, flow 35, 0 kW (11 writes on the way in, Off 10) |
| a pause stored; a start 1 hour later, and one past its end | not run | still paused; Auto |
| a boost and an Away with the same end | plan away 25 minutes longer | 0 |
| the same, the clock stepped 20 minutes ahead | 15 | 15 |
| a space block that ended while down | the learners do not rest | they rest as after a boost |
| an Away whose end nobody can read (text, number, empty) | on, without an end | dropped |
| an Away that is over, a start whose clock is behind its end | comes back | stays off |
| Away pressed, then v12.0.0 with Away on and off, then back | comes back | stays off |
| Away pressed, then pressed on v12.0.0 and left on, then back | not run | on |
| what v12.0.0 stored, 12 situations, 192 rows | as v12.0.0 reads it | not finished when this was sent |
| Away's end in an outage of prices | switch and plan away 170 minutes later | switch off, plan still away: point 7 stays |

## Where the drafts of the next groups meet it

Read from their drafts. Only the pause's mode and its loading were tried.

| group, draft read | its row | what it would no longer need | what stays its own |
|---|---|---|---|
| R13-PAUSE, `169c0d1ff64d` | `pause`: must have an end, mode Off; `pause_cut`: a notice, no mode | the kinds it hands to `lapse` at six places, its loader (`_TIMED_HOUSE`), its edits of the readers of Off in `coordinator.py` | the press and its refusal when it is too cold, the end by a cold room, entities and texts |
| R13-THERMOSTAT, `831e49ed933b` | `room`: may have no end (its loader reads `until: null` so already), zones as targets | its own reading of the end; the kind it hands on to R13-PAUSE (its design.md:129) | the value and its limits, what the plan aims at, the answer |
| R13-HOT-WATER-WISH, `f43e4d25e1d9` | hot water by a time: must have an end | its own `lapse` at the press | the value, the wake before the end, the tank's plan |

The trial lacks three things these groups need: a zone as target (its loop knows the two duties and the house), a value beside the end, and a wake earlier than the end (`next_end` gives ends only). A wish that ends before its time, as a pause in a cold house, needs the same door by name; `BoostState._end` does that and pays, but is private.

## Zone groups

`decision: orchestrator`, answered: they come with this group only where the list exists, which is point 8 (`floor_rails` and `read_zones` in the block's floor). The rest stays with R13-NZONE-ACTUATION.

## Not covered

- Points 3, 7 and 8 are not in the trial.
- Houses without a wish were not run again on it. One difference is known: the away file is written once at the first start, for its mark.
- No test of the repository was run on it.
- Two pieces in it are dead and would go: `_STORED`, and the last lines of `_restore_settle`.

`p17.py` is the pause. The other figures come from the scripts of RESULT.md, run on the trial. The case of another writer's `lapse` cannot be written any more: the name is gone.
