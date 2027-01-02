# R13-THERMOSTAT: a turn of the thermostat is what the plan aims at, until it ends

Finding #5168 (D17-s3-07); ADR-R13-003, -004, -007; ideas `thermostat` and `feel-buttons`. Size L. None of the predecessors is merged. Measured on main `4989674191b5` with their heads of 00:10Z joined: R13-TIMED-WISH `bccde33e9013`, R13-SEAM-SOLVE-RECORD `e6ede157b43f`, R13-SOLVE-INPUTS `390f304b2c45`, the write door `ef20ecc172e2`; rows marked o on their heads of an hour before. R13-HONEST-SAVING is read from its design `891bd3afc2ad`. The prototype's code stands on `design/r13-thermostat-wip`; `prototype.patch`, scripts, tables and pictures lie beside this note. It never merges.

## Owners

| fact | owner | who answered before |
|---|---|---|
| what was asked of a room, which, until when | `wishes.py`: kind `room`, and the field `value` | the option `target_temperature`, and a reload per turn |
| what it means for a step of a plan | `OptimizationConfig.asked_c(when)`, inside `get_comfort_temp` and `get_temp_bounds` | nobody: the plan never read the value |
| how a zone group reads the house's wish | `zone_solver.zone_configs` | |
| what the house is judged by | `OptimizationConfig.scheduled_bounds`, the schedule's own floor | the plan's floor |
| what a call changes, what is shown, the answer | new `thermostat.py` | `climate.py`, `coordinator.py` |

```
thermostat, card, button, voice, automation -> coordinator.async_turn -> thermostat.settle -> wishes.book_of
  -> OptimizationConfig.asked -> store -> refresh -> solve: target and floor per step, [n] or [zone, n]; its thermostat follows the same
  -> thermostat.note_plan (there at) -> one background solve without the wish (its cost) -> entity, action's answer, card
wishes.EndTimer -> lapse -> refresh
```

## Shape

**1. The plan.** While a warmer wish lasts the target is the wish and the floor lies 0.5 K under it (`BAND_GAP_C`, the gap the band's own rules keep). A cooler wish moves the target only: never under the lowest temperature, never raising a night. Warmest temperature, fuse, quiet hours, mold guard and margins stay above it; a wish the pump cannot meet is a priced shortfall. The comfort weight is not touched.
**2. Groups.** A heated group follows the house's wish at the distance its own day figure keeps, the tree's rule for weekend figures; a room's own wish comes first. A group without an emitter is never asked. A turn of the house takes the rooms' wishes away.
**3. What judges the house** reads the schedule's own floor: comfort learner, heat-curve learner, the "too cold" notice, the release of a person's own off-hours. A room on its way to a wish has missed nothing.
**4. Order.** Off, then away, then the wish, then the schedule. A boost or a block acts on the action and the wish waits behind it. `asked_waits_for` names it; R13-PAUSE adds its word there.
**5. The thermostat** shows what was asked while it lasts, else the schedule's temperature now, in Comfort mode the stored target; never a set-back (#1683 stays pinned). A call without an end: within 0.3 K of what is shown it changes nothing, so a repeat keeps a running end; at the schedule's own value it is the way back; else it stays until changed. For a minute after the thermostat moved by itself, a call within half a degree of its new value is a mirror's echo and is dropped.
**6. An end** is a time of day, never a length: `tonight` and `tomorrow_morning` are the schedule's next night and next day. New action `set_room_temperature` (everyone at home may call it): `temperature` or `active: false`, `until`, `zone`, `entry_id`; its answer is what the card shows. `apply_schedule` with a day temperature states the schedule and ends the wishes; its lone target is a turn.
**7. Too cold, too warm.** Two buttons, a pair per heated group: a degree past both target and room, until the end of the day or the night, two hours at least. Pressed twice, 21 is 23 until tonight (S12). On the card they are the thermostat; after a turn from anywhere the row asks how long, by the clock, and offers the way back. The third press the same way within an hour of the same time on three days of 14, none the other way: the row says so and that *Always* keeps it. Nothing lasting changes unasked.
**8. Money.** The reference holds the same targets. Stored heat counts up to the target in force at that end of the plan: a wish without an end is the target beyond it. The learner takes evidence from a turn only as far as the room stood from what the thermostat showed. A month's what-if figures leave wishes out.
**9. Store.** `_boost` gets `room: {house | zone: {until, value}}` and `presses` (20 at most), format unchanged; limits in `store_schema.py`. Ended while down: left out at load.

**Removed.** `async_set_target_temperature`, the option write and the reload per turn (and the accuracy save that only the reload needed); the learner's own reading of the same turn.

## Measured

| question | base | prototype |
|---|---|---|
| F7: planned day room, thermostat 19.5 against 22.5 (`--perturb`; control) | 0.003 K (@BP@; 1.58) | 1.605 K (@PP@; 1.58) |
@TABLE@
