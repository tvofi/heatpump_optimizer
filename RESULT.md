INCOMPLETE

# A cycle that never ends leaves the pump as it was last told

Tree: c30f79a4c502 (release tree of v12.0.1). The same four faults give the same result at the tag v12.0.0.
Repair: `handoff-wip/r13-hung-cycle`, four commits on 4c865d50d183, which adds only closure recordings to c30f79a4c502.

## Answer

- The claim is real. Behind a call that never returns, a pump the plan had switched off stays off: measured to 8 hours.
- It is wider than claimed: a house under duty Control does the same. Its minute pass serves mode and set-points; the
  power switch is handed back by the cycle alone.
- A small repair closes every measured path but two: the power switch's own call that never returns, and a full block
  in a fixed mode (Comfort). Product code: 24 lines added and 26 removed in three files; no setting, no raise.
- It matters to a house with a power switch configured where some call in the cycle can hang. No report of it was
  found among issue titles; how often a call hangs in real houses is not measured.

## Why

- Home Assistant (read in its source at 2025.6.0, the oldest supported, and 2026.12.0) puts no time limit on a blocking service call, holds one lock per
  coordinator refresh, and schedules the next refresh only when the last one ended. "Optimize now" waits on that lock.
- The plan goes stale on time (`_plan_is_stale`, 90 minutes here). `_async_hand_back`, which returns the pump, runs
  from `_apply_action` and from the cycle's `finally`; neither is reached.
- The step tick goes on each minute. On a stale plan it writes nothing, and a tail that hangs holds `tail_lock`, so the
  tick returns at once.
- A refresh request is absorbed while a cycle is in flight, so a duty toggle, a mode change and a button start none.
- The published data stands too: `plan_stale` still reads false, so no event, notice or sensor says it.

## What one cycle awaits, and its limit

| call | limit |
|---|---|
| Tibber prices | 15 s in total |
| Open-Meteo | its own total limit |
| `weather.get_forecasts` | none |
| solve, and other model work in the worker process | reply limit 1800 s, then the worker is killed |
| the same work on an executor thread, after the worker proved unusable | none |
| service calls: power switch, mode and set-points, silent and night registers, frequency, valve, curve, circulation, disinfection | none in the cycle |
| MQTT publish | none here |
| store saves and the startup read | none |
| locks: arbiter pass, step tail | none; held by whichever call above hangs |

## Measured

`hung_cycle.py` (on this ref) drives the real cycle, arbiter, ticks and restores on the shared fixture house with a
frozen clock. Plan: heat to 06:30, off to 09:00, then on and off by the hour. The last good solve is at 06:31; the
fault starts at 07:01 (the switch's own call: 06:31). Columns are the power switch after the fault; "Off" is the press
at 8 hours; "stop" is Home Assistant stopping.

| never returns | 30 min | 2 h | 8 h | Off | stop |
|---|---|---|---|---|---|
| price request (limit removed), weather, solve (limit removed) | off | off | off | pump on | pump on |
| store save, all stores | off | off | off | never answers; on with a switch alone, else off | pump on, 10 s where Off had failed |
| accuracy save alone | off | off | off | pump on, the call never answers | pump on |
| MQTT displace | off | off | off | never answers, pump off | pump on |
| mode or set-point call (Control) | off | off | off | pump on, the call never answers | pump on |
| power switch, whether the off landed or not | off | off | off | never answers, pump off | pump off |
| worker, with its 1800 s limit | off | on | on | pump on | pump on |

Null control, the same call failing at once: the house follows its plan (on at 09:00), or, where the solve fails,
is handed back at 08:31. The one exception is a power switch that refuses every call, which stays off because nothing
can reach it.

A restart: the stop hands the pump back in every case but the switch's own call. The next start solves anew.

## With the repair

| never returns | pump on again |
|---|---|
| price, weather, solve | 08:02, the first minute after the plan is stale |
| store saves | 08:32 or 08:33 (one more solve had landed) |
| MQTT displace | 08:33; the first minute's tick waits on the hung topic, the next passes it |
| mode or set-point call | 10:32 (a minute pass hung first; the cycle of 09:01 then waited on its lock after one more solve) |
| worker with its limit | 08:02 instead of 08:31 |
| power switch's own call | never; unchanged |

Every null arm is equal to the unrepaired tree's, switch by switch.

What it does: the step tick first runs the cycle's own hand-back, only while a cycle is in flight. With no cycle in
flight nothing changes. The probe's "valve" fault was never hit in these houses, so a hung valve call is not measured here.

## What the hand-back asks, and how fresh the answer is

Found by the independent review: the fault latch was asked as the last cycle left it. With pump duty off nothing else
moves it, so a hung cycle left it wrong in both directions. The hand-back now reads the alarm.

| asked before the pump is started | answer |
|---|---|
| the mode is a plan mode, or Off | read then |
| the plan's age and its limit | the last solve's stamp against the clock, read then |
| the fault alarm holds | was the last cycle's; now read then |
| a restore is owed, none is in flight, the entry is not closing | read then |
| the switch is available | read then |

The same latch was asked by the second write in the hand-back, the frequency owed on a compressor declared on/off. That
one is not limited to a stale plan: with a fresh plan it wrote into a pump whose alarm had come on. Both now use the one
read. The hand-back does not ask the cooling reading, a block, the peak guard or a disinfection, in the tick or in the
cycle, so nothing of theirs can be old.

The tick's frequency command and the disinfection follower ask the latch as last moved. Neither starts the pump. Since
the hand-back runs ahead of them in the tick and reads on every run, the latch they ask is a minute old at most.

The reviewer's harness, at 4c865d50d183 and at 0729969f69a3, duty off, with a switch alone and with every output:

| house | before | with the repair |
|---|---|---|
| alarm on from 07:20, weather hangs from 07:01 | off | off |
| alarm 06:32 to 08:50, weather hangs from 07:31 | off | on at 08:50 |
| the same alarm, every solve failing from 07:31, no hang | off | on at 09:01 |
| alarm 06:32 to 07:40, weather hangs from 07:31 | off | on at 08:32 |
| alarm from 06:32, never cleared, weather hangs from 07:31 | off | off |
| alarm on from 07:20, every solve failing, no hang | on at 08:01, into the alarm | off |

Its null arms are the same at both ends, command by command: no fault, and ten calls failing at once, duty off and
Control, 22 arms.

Checks: seven new ones in `tests/features_cycle.py`. Six fail without their part of the repair, each tried; the
seventh is a null control and fails when the in-flight test is removed. The released-entry test in the tick is taken out:
an unload clears the refresh handle before anything else, and a restore writes nothing once the entry closes.
Scoped gate at 0729969f69a3: running.

## Left open

1. The power switch's own call never returns. A restore waits for a write in flight (ADR-R12-008), since a cancelled
   call may still land after it. A limit there is a change of that decision, not a small repair.
2. Comfort mode with a full block on both channels: nothing is stale in a fixed mode, and the block's end is seen by the cycle.
   Measured: off to 8 hours with the weather request hung; Off returns the pump.
3. Nothing tells the user that a cycle hangs: the published `plan_stale` stays false.
4. Under Control a hung mode call leaves one waiting pass per minute (363 after 6 hours).
5. After a crash with the pump off, a first cycle that hangs, or solves that all fail: off for the 8 hours the review measured.
6. A pause before a hand-back can be 2 minutes where the supply gate keeps 10.

All but the fourth are written out in `carries.md`.

## Decided in the owner's place

- Nothing that needed the owner. The structure budgets that improved are not re-recorded, to keep the join with the
  release branch free of conflicts.
