INCOMPLETE

# A crash with the pump off, then no plan after the start

Branch: `handoff-wip/r13-crash-off`, frozen at 7eb214fe8279, two commits on 0729969f69a3. Issue: #5805.

## Answer

- The claim is real: off for the 8 hours measured, with each of four faults after the start, in houses under pump duty
  off and Control.
- Repaired in the shape asked for: one hand-back, no setting, no new store field, no second way to write. One
  difference: the minute tick armed at the start is its own, in `off_restore.py`, and ends at the first cycle that
  commands the pump. Arming the step tick itself early changed the order of two minute ticks, which changed hot-water
  set-point writes in a house where the plan succeeds, and it put `module_excess_loc` and `class_excess_loc` over.
- Product code: 77 lines added and 31 removed in three files, comments and blank lines counted.

## Measured (`crash.py`, minutes from 06:00; off at 30, crash at 40, start at 45)

| fault after the start | before | after |
|---|---|---|
| every solve fails | off to the end (525) | on at 136 |
| the price read fails on every try of the setup, 240 tries | off to the end | on at 137 |
| the weather read hangs in the setup | off to the end | on at 136 |
| the first solve hangs | off to the end | on at 136 |

- The same for bare houses, full houses with duty off, and duty Control. Under Control a mode select left on hot water
  only is back on heating and hot water.
- Stays off: a person's or an automation's off before the crash, or an off after an on since the start; a fault alarm
  that is on. An alarm that ends at 200 gives on at 200. A switch unavailable to 180 gives on at 180 or 181.
- A clock moved three hours on or back: 136, unchanged. Off chosen at 100: on at 100, as before.
- `climate` and `input_boolean` as the power switch: the same. No switch configured: frequency and valve go back.
- Commands identical to the byte, before and after: a plan at once, a plan after 30 minutes of failed solves or failed
  setups, a clean stop, a reload, a first installation, each where a plan comes in time.
- Not identical, intended: a clean stop and then no plan. Frequency, valve and curve go back after the same limit.
- Minimum pause: the shortest limit is 90 minutes after the start, the minimum pause is 10.
- No fuse hold acts on the power switch in the modules that write it. By reading.
- Frost: a cold house is not measured here.

## Mutants

15 of 15 turn a check red: the age rule, the arbiter's pass (gone, and from the start), the start before the first
read, the tick, the hand-back at each try, the tick's end at a failed try and at a cycle, the count (restarted by a
try, kept by an unload, kept by a mode change), a tick with nothing owed, the wall clock. The product of the base: 7 of
the 8 checks red.

## Tests

- `tests/features_actuation.py` at 7eb214fe8279: 775 checks, 0 failures. `tests/structure.py`: no raise.
- The harness rows and the mutants ran on the same code but for one read: `_last_optimization` is now read with
  `getattr`, because a test double has no such attribute. The 8 crash checks ran again in the suite above.
- Scoped gate at 7eb214fe8279: running.

## Decided in the owner's place

- A plan mode entered from Comfort, Boost or Off starts the count again. Without this, hours in Comfort would count
  as failed plans and the pump would be handed back during the first solve.
- One sentence added to the power switch's row in `docs/configuration.md`.

## Joining with `handoff-wip/r13-frost-release`

Both change `_plan_let_go`. The overdue half stays behind the plan modes only:

```python
if coord._mode in SOLVING_MODES and getattr(coord, "_last_optimization", 0) is None and off_restore.plan_overdue(
        coord.entry, plan_stale_limit_minutes(_ctx_of(coord)._config)):
    return True
return <that branch's own return>
```

Its line in `_async_hand_back` meets nothing of this branch. The two are not measured together. After the join run the
8 checks at the end of `tests/features_actuation.py`, and `crash.py` with a cold house and the frost hold on.
