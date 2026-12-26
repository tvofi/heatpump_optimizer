# Part 2: R13-PER-ROOM-ACTUATION-CLIMATE

Contract: `design.md`, C2 to C7, C9 to C14. Base 4a44a6f34277cbe03b5208247b718418bf136c6e. After part 1.

## Owning seam

`room_actuation.py` (new) owns every write to a room's thermostat, the person's change, the evidence state and the release. Its decisions are a pure function; its writes go through `inputs.write_setpoint_c`. It also hands the pump's writers the shift of C14; they stay the only writers of the pump. `off_restore.py` keeps the right to restore and is not changed. `coordinator.py` calls it once per cycle, and once when a controlled thermostat's state changes.

## Shape

1. `decide(rooms, readings, ceilings, now) -> (states, commands)` (new), pure, over all rooms at once because C9 is about the house.

```
             evidence holds, plan has ceilings         reading is neither ours nor the one before
  watching ---------------------------------> planned ----------------------> person
     ^                                          |  ^                             |
     +--- evidence lost, off, cooling, stale ---+  +------- boundary (C6) -------+
          plan: found value restored
  any state: thermostat off, or not answering -> paused (reason); back when it is on and answers
```

2. **When a command is written** (C4). A rise at once. A drop at the next block's start, or in that block once the rises it depends on are reported (8). Nothing else: no hold time, no count a day, no resend timer.
3. **Read-back** (C5). The opening of a room, for C9, comes from the setpoint the thermostat reports, never from what we sent. A command not yet reported is still owed: a rise is sent again each cycle, a drop at the next block. So a lost or ignored write needs no state of its own.
4. **C9 live.** Each time it runs, `decide` calls part 1's `openings` with the measured room temperatures, the reported setpoints and the persons' values, and lifts the commands of the controlled rooms by the common amount. This is a rise, so it is written at once.
5. **When it runs.** Every cycle, and on a state change of a controlled thermostat through the coordinator's `_track_states`: a turn of the wheel, off, or lost contact takes flow away at that moment, and a cycle is 30 minutes by default. No solve is started; the stored plan is applied to the new readings.
6. State per group id: thermostat entity, value found, command, reported or not, value before the write, person's value and its end, evidence with its bindings. Kept through `off_restore.async_consumer_state` and saved before each write, so a crash between the two never loses the found value.
7. Release: `register_release("room_thermostats", ...)`, one consumer with its own map, because a consumer key holds one entity and the rooms are known only at run time. Armed by `off_restore.async_arm` before every write; a refused arm refuses the write. It passes `keeps`, so a reload within the unload's grace restores nothing. It writes back each found value that `delivers_to` allows and answers true only when none is owed. A person's value in force is left (C11). `off_restore.async_cycle` skips a release consumer on a stale plan and on cooling, so the module runs its own release then; on a stale plan not while `fault_hold.held` (C12).
8. Rises are written before drops, and drops wait until the rises C9 counts on are reported. A cycle cut short leaves more rooms open, not fewer.
9. `hvac_mode` is never written.
10. Scale: command = ceiling + the offset between thermostat and room sensor (E4), rounded up. A person's value is turned back by the same offset.

11. **The pump's command** (C14). `command_shift` of part 1, on the measured temperatures, the reported setpoints and the planned heat of the step, each time `decide` runs. It is added in two places, before the clip of each: `pump_arbiter.py` `_flow_target` for a flow or return setpoint, ahead of `_feedback`, which then corrects from there. There `_map_inputs` is given the inlet less the shift, live and anchored alike, so that the rise a closed room causes by itself is not counted again (C14); and where `coordinator.py` clips the displacement of the current step, ahead of `heat_curve.publish`. The displacement's own smoothing is not applied to the shift: a room that closed has closed now. `room_left` is read at the same two places and handed to the solver with the inputs of the next plan. A shift the write budget or the settle rule holds back counts as `room_left` 0. When a thermostat's state changes, the shift is made anew in the same call as the lift of C9. Control ended or a stale plan: shift 0, today's command.
12. **Notes of round 2 taken in.** "Ours" in C6 is compared after the device's own unit and step, so a thermostat in Fahrenheit does not read as a person. The state listener covers the separate room sensor of a controlled room too. `min_flow_share` is bounded 0 to 1 in the validator.

## The readers that change

`git grep -n "target_c\|\.calling\|group_calls" -- custom_components/heatpump_optimizer`:

| reader | change |
|---|---|
| `rooms.py` `largest_shortfall` | takes the wanted figure for a controlled room, never the setpoint. Without this the comfort floor follows our own command |
| `rooms.py` `_room` and `published` | target shows the wanted figure, plus the command as its own field for a controlled room |
| `room_history.py` recorder | a mark on rows with a command of ours in force; its store gets a minor version, old rows read as unmarked |
| `room_history.py` `separability` | leaves marked rows out: the plan's own switching is no evidence |
| `zone_learning.py` `group_calls`, `replay_params` | unchanged: they need the measured calling, whoever caused it |
| `early_cutoff.py` | unchanged: it reads group temperatures and the group's target, not the thermostat |
| `climate.py` own entity | unchanged. Nothing refuses it as a room's thermostat today; the validator below will |

## Invariants

One writer per thermostat. No write without a stored found value. No command under C3's lower bound, at any hour. No write to an entity that does not answer. One drop at most per room and block. Every pause ends by itself, except a thermostat a person turned off; each reason reaches the payload.

## New refusals at setup, in the validator

One climate in two rooms; the integration's own climate; an entity that is the pump's, the tank's or the mixing valve's target; more than one climate with "climate" mode. Two thermostats in one room are a group in a helper, or "monitor".

## Alternatives that lost

- **Hold times, a daily count, resend timers and let-go states** (round 1). Eleven figures without a source. The block already bounds the drops, a rise must never wait, and reading the opening back makes a write that did not land harmless.
- **A special state for a thermostat with its own schedule** (round 1). Each change it makes is a person's change and is left alone until the boundary, so there is no write war to detect.
- **Only the cycle, with one room's flow kept in reserve.** It gives up gain all day for an event that has a signal.
- **Reuse `pump_arbiter`'s adopt and hold.** Both read `ArbiterState`, the pump's slots and its settle rule, and it writes a foreign value over; in a room the person wins.
- **One consumer key per room.** Keys are registered at import, rooms at run time.
- **Judge a person by the state's context.** Many thermostats report a turn of the wheel and our own write through the same integration user.
- **A person's change as the new found value.** It would restore a temporary wish weeks later.

## Evidence

- Failing first, `tests/features_actuation.py`: a house with one selected room and a ceiling sends one `climate.set_temperature`; today none.
- The present null check (line 7013: slots in "climate" mode, three groups without rooms, nothing sent) keeps its house: C1 leaves those groups uncontrolled. The "monitor" house is added beside it.
- **C9 passes the block.** Two rooms, shares of 0.5, both needed. One of them is (a) turned off, (b) made silent, (c) set down by a person, (d) warmer than planned, in the middle of a block just after a write: the other rises in the same call, not at the next cycle or block. Mutations: let a rise wait for the block; use planned instead of measured temperatures; use the command instead of the reported setpoint; drop the state listener.
- **C3.** Over a night, an away day and a holiday no command is under the bound; Home Assistant is then stopped at each hour of the week in the plant, and no controlled room falls under its wanted temperature by more than in the same house with every thermostat open. Mutation: bound by the hour's own lower limit.
- One check per arrow in the diagram and per reason, on `decide` and again through a cycle, an unload, its grace, a restart with stored state, a turn of the wheel while a write is owed, cooling, a stale plan with and without a fault hold, a reload within the grace, and a store left by a crash after saving and before sending.
- **C14 at the writers.** Without a tank, one of two rooms closes at the thermostat: the flow setpoint, and in a second house the displacement, rises in the same call by the figure of part 1; all open: byte-identical calls. At the end of its scale the command stays there and the next plan refuses the heat. In a loop where the inlet has risen by the shift, the flow setpoint is over the all-open house's by the shift and no more. Mutations: read the measured inlet unreduced; add the shift before the smoothing; skip it in `_flow_target`; keep it after control ends.
- A Fahrenheit thermostat that rounds our command is not a person; a room sensor that warms alone raises the other room in the same call.
- The trap: a controlled room with a low command does not move `floor_limits`; mutation: put the setpoint back.
- Order: no moment has less than 1 open by reported setpoints when all can be reached; mutation: drops first.
- `tests/ha_contract.py`: the call's fields against the real service.
- Null control: no "climate" slot on a one-room group, no store key, no listener, no call, no payload field; the golden fixtures unchanged.
- The plant, closed loop, with slow, lost and refusing thermostats, a person and a thermostat with its own schedule: rows for C5 to C7, away, off, cooling, stale plan, restart, and the writes per room and day counted.

## Order and hot files

Hot: `coordinator.py` (one slot), `pump_arbiter.py` (one term in `_flow_target`), `rooms.py`, `room_history.py`. The coordinator gains one call and one listener and loses the lines that read the rooms' shortfall for the floor lift, which move behind the module; `coord_footprint` and the class size must not rise. Bug classes to run on the seam: write recorded without delivery (`p11_write_record.py`), and `n_silent_zero.py` on the reasons.
