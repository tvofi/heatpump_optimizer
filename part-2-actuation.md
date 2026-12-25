# Part 2: R13-PER-ROOM-ACTUATION-CLIMATE

Contract: `design.md`, C2 to C7, C10 to C12. Base 4a44a6f34277cbe03b5208247b718418bf136c6e. After part 1.

## Owning seam

`room_actuation.py` (new) owns every write to a room's thermostat, the manual change, the evidence state and the release. Its decisions are a pure function; its writes go through `inputs.write_setpoint_c`. `off_restore.py` keeps the right to restore and is not changed. `coordinator.py` calls it once per cycle.

## Shape

1. `decide(room, reading, ceiling, now) -> (state, action)` (new), pure. Action: nothing, write a value, let go with a reason.

```
            evidence holds, plan has ceilings            reading is not ours
  watching ----------------------------------> planned ----------------------> person
     ^                                          |  ^                              |
     |  evidence lost, off, cooling, stale plan |  +---- boundary, 2 h at least --+
     +------------- restore found value --------+
  any state: no answer for 60 min, ignored, other_controller, thermostat off -> let go (reason)
  let go -> watching: answered for 60 min; 24 h after ignored; 7 days quiet or selected anew after other_controller; turned on
```

2. State per group id: thermostat entity, value found, command, time sent, landed or not, resends today, writes today, person's value and its end, foreign changes in 24 h, evidence with its bindings. Kept through `off_restore.async_consumer_state` and saved before each write, so a crash between the two never loses the found value.
3. Release: `register_release("room_thermostats", ...)`, one consumer with its own map, because a consumer key holds one entity and the rooms are known only at run time. It is armed by `off_restore.async_arm` before every write, or nothing would ever be released; a refused arm refuses the write. It passes `keeps`, so a reload within the unload's grace restores nothing. It writes back each found value that `delivers_to` allows and answers true only when none is owed. A person's value in force is left (C11). `off_restore.async_cycle` skips a release consumer on a stale plan and on cooling, so the module runs its own release then; on a stale plan not while `fault_hold.held`, when commands stand (C12).
4. One step per cycle: read all, decide all, then write rises before drops. So flow is opened before it is closed, and a cycle cut short leaves more rooms open, not fewer. Drops wait until every rise that C9 counts on has landed.
5. `hvac_mode` is never written. A thermostat in "off" is let go; one in "auto" follows its own schedule and is caught by C6.
6. Scale: command = ceiling + the offset of E4, rounded up. A person's value is turned back by the same offset.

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

One writer per thermostat. No write without a stored found value. No command under the room's minimum. No write to an entity that does not answer. No room is let go silently: each reason reaches the payload. Every let-go ends by itself, except a thermostat a person turned off.

## New refusals at setup, in the validator

One climate in two rooms; the integration's own climate; an entity that is the pump's, the tank's or the mixing valve's target; more than one climate with "climate" mode. Two thermostats in one room are a group in a helper, or "monitor".

## Alternatives that lost

- **Reuse `pump_arbiter`'s adopt and hold.** Both read `ArbiterState`, the pump's slots and its settle rule. Its rules are taken over (grace, a reading that is neither value is a person's), its code is not. A shared helper is a move for its owner once two callers exist.
- **One consumer key per room.** Keys are registered at import, rooms at run time.
- **Judge a person by the state's context.** Many thermostats report a turn of the wheel and our own write through the same integration user.
- **A manual change as the new found value.** It would restore a temporary wish weeks later.

## Evidence

- Failing first, `tests/features_actuation.py`: a house with one selected room and a ceiling sends one `climate.set_temperature`; today none. The present check that slots send nothing keeps its house, in "monitor".
- One check per arrow in the diagram and per reason in C5 to C7, C10 and C11, on `decide` and again through a cycle, an unload, its grace, and a restart with stored state, a turn of the wheel while a write waits, cooling, a stale plan with and without a fault hold, and a reload within the grace, including a store left by a version that crashed after saving and before sending.
- The trap: a controlled room with a low command does not move `floor_limits`; mutation: put the setpoint back.
- Order: with two rooms and shares of 0.5 no moment has less than 1 open by landed commands, also when one of them is off, ignores us or stops answering; mutations: drops first, and a let-go room counted as open.
- `tests/ha_contract.py`: the call's fields against the real service.
- Null control: no "climate" slot, no store key, no call, no payload field; the golden fixtures unchanged.
- The plant, closed loop, with slow, lost and refusing thermostats, a person and a thermostat with its own schedule: rows for C7, away, off, cooling, stale plan, restart.

## Order and hot files

Hot: `coordinator.py` (one slot), `rooms.py`, `room_history.py`. The coordinator gains one call and loses the lines that read the rooms' shortfall for the floor lift, which move behind it; `coord_footprint` and the class size must not rise. Bug classes to run on the seam: write recorded without delivery (`p11_write_record.py`), and `n_silent_zero.py` on the reasons.
