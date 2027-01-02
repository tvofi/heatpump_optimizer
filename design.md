# R13-TIMED-WISH: what a person asked for until when

Base `4989674191b5` (main, with the three hotfixes) and `c4e55564b1c1` (R13-FIX-BLOCK-FLOOR, the predecessor, not yet merged: read its merged diff again before the fixer starts). Plan `e4dd4e526652`, ADR-R13-003. Size L, two pull requests. Prototype and scripts: `spike/` on this ref; it never merges.

## Owners, after the change

| fact | owner | who answered before |
|---|---|---|
| what was asked, for which target, until when; has it ended | new `wishes.py`: `Wish`, `Wishes`, `book_of(coord)` | four dicts in `boost.py`, two fields and `expire_override` in `away.py` |
| when the end is acted on | `wishes.EndTimer`, one per entry | the next cycle, up to 30 min later |
| what is laid on the action, and when nothing is | `boost.overlay` with `BoostOverlay` | overlay, fixed modes and the energy books, each by itself |
| which mode a cycle runs | `coordinator.plan_mode` (`away.mode_in_force`) | `_mode`, read at 12 places |
| the temperatures that end a heating block | `boost._zones_read_c`, every zone a thermometer reads | the house's one reading |

## Shape

**1. The record.** `Wish(kind, target, start, until)`, frozen, one per kind and target. `start` belongs to a *length* pressed (boost, block): if the clock steps back the wish keeps its length. An end given as a *time* (away's return) has no `start` and is never moved. No `until`: it stays until taken back. `Wishes.lapse(now)` is the only code that ends one, and every writer calls it first (#5100). R13-PAUSE, R13-THERMOSTAT and R13-HOT-WATER-WISH add their kind, and the field for its value, with their first reader.

**2. The end.** `boost.apply` sets the one timer for the first end. A boost or block is laid on the plan in hand, so its end takes `async_apply_held`, as a press does; any other kind asks for a refresh, because the plan must change.

**3. The overlay** (one place, so published, booked and written agree):
- Off: nothing is laid on the action (#5109). The wish stands and acts if a mode is chosen before its end; the learners rest under it, as today.
- A duty the pump's own mode cannot serve is zeroed with the solver's reason, in fixed modes too (#5124). `space_blocked` is already false where the optimizer owns the mode, so a mode it may switch is exempt. A duty already at zero keeps its words.
- One pump: under a boost, space heat gets the maximum less the hot water (#5277). This comes last: before the blocks it counted hot water they then stop, and a boost beside blocked hot water ran at 1 of 5 kW (`spike/cap.py`).
- `_map_inputs` passes the boost, not "is there a ceiling", so an entity that goes above 70 C gets the full-step target (#5102).
- A boost that waits says so: `boost_waits` on its switch ("the optimizer is off", "the pump's mode gives no heating"), as `block_release` does for a block. Not in the prototype.

**4. Floors.** The predecessor's release line stays: the first zone's comfort floor in force less economy's 1.5 K, never under 15 C. It now judges every zone a thermometer *reads*: the room, and the lower floor of a two-floor house (`ArbiterInputs.lower_measured`). An estimated temperature ends no block. Zone groups hold no temperature of their own yet, all stand at the house's one, so there the first zone alone decides, as today; R13-NZONE-ACTUATION adds each group's reading and its own floor to the same list. The tank test needs a tank reading (`tank_measured`, #5110).

**5. Away** (second pull request). Every cycle calls `_resolve_away` before the mode is chosen, in Off and without prices too. The solve keeps its own call: seven checks and the optimize button solve without a cycle, and the second call changes nothing. While nobody is home, Comfort and Boost run as Auto, so the away temperature has one law (#5167). `mode` stays what the person chose: selector, store and Off read it. The switch is `Wish("away", "house")`. The return time set *before* the switch is not a wish, since a presence entity's absence reads it too: it stays in away's own file.

```
press -> wishes.book_of -> persist -> async_apply_held | refresh
cycle -> read inputs -> _resolve_away (lapse) -> plan_mode -> solve | fixed action
      -> boost.apply: lapse, floors, overlay, timer -> write, publish, book
timer -> the press's own path
```

**Store.** One document, the `_boost` file, format version unchanged: `away_house: {until}` is a new key with its own limit in `store_schema.py` (ten years ahead). Once, at load: a switch that is on in the `_away` file, or in the old helpers, is put in the book, the `_boost` file is saved, and only if that landed is the `_away` file written with `active: false`. With that save failing the switch stays on and the next start moves it (`spike/move.py`). What ended while Home Assistant was down is left out at load.

**Removed.** The four dicts of `BoostState` and the eight methods that kept them in step; `away.expire_override`, `AwayState.override_active` and `override_return_iso`, `_expire_away_override`.

## Measured

| question | base | prototype |
|---|---|---|
| F3: kWh booked by a 2 h boost in Off, space / hot water | 10.0 / 8.0 | 0 / 0 (in Auto: 10.0 both) |
| F4: modes where Away does nothing | 2 | 0 |
| entities stating heat the pump's mode blocks, of 384 | 216 | 0 |
| unmetered draw over the pump's maximum | 1.800 | 1.000 |
| boost on a partial step, entity maximum 71 to 80 C | 45 C | 55 C, the full-step target |
| first boost kept after a late re-press / block booked | 0 s / 2700 s | 900 s / 900 s |
| minutes a boost / away outlives its end | 5 to 20 / 20 | 0 / 0 |
| zone temperature at which a block lets go, comfort floor 19 C: only the lower floor cools | never, down to 14 C | 17.5 C |
| the same: one zone; both floors cool; one zone under Away; no indoor sensor | 17.5; 17.5; 15.0; cold lease only | equal |

Away in Comfort goes from 21.0 C and 3.5 kW to 16.0 C and 0 kW, and back at once when switched off. An update while away, restarts, a clock 3 h back, a return that passed while down and a time set before the switch read as on the base (`spike/away.py`). The floor rows compare with the predecessor.

**Null control, no wish pressed** (`spike/null.py`): 6 topologies by 28 setups, which include buffer, valve, two tanks, wood, hybrid, DHW on and off, each mode, a presence entity, no probes: 168 cells, every entity, two cycles. Differences: the solve's own milliseconds, and `block_release` on the hot-water block of a house *without a tank sensor*, which is #5110. It caught two slips in the prototype (`off` renamed `idle` in a one-duty pump mode); both are pinned below.

**Architecture score** against the predecessor: dS +0.5857, IMPROVES (`coordinator_private_reach` 2 to 1, `coord_footprint` 2070 to 2069). No structure budget rises: `class_excess_loc` 13928 of 13936.

**Unmodified tests**, over an adapter for the old names (`spike/adapter.py`). On the final tree, all green: `features_surface`, `guard_pins`, `features_actuation` (767), `block_duty`, `manual_plan`; `boost_duration` moves 2 of 75, one only through the adapter. Before the predecessor's new head was joined: `features_plan`, `features_dhw`, `features_cycle` green, `features.py` moves 6 of 6452 and one double stops. On an earlier step: `features_model`, `features_inputs`, `plan_view`, `finite_boundary`, `boost_drift_replay`, `plants` green. Every move is listed under Tests.

## Houses

| setup | behaviour |
|---|---|
| no tank | a hot-water wish is dropped, as today |
| combined, one-duty or unread pump mode | gate acts only on a mode that is read and not owned |
| no meter / meter | cap matters / books the meter, unchanged |
| two floors | the lower one counts where it has a sensor; without one, as today |
| zone groups | as the predecessor: the first zone |
| room list | the list's mean is the room, as today |
| presence entity only | Comfort and Boost now set back too |

## Refused

- *A setback rule inside the fixed modes*: a second law for the same temperature, without recovery before the return.
- *Refusing `set_boost` in Off*: an automation that runs today would start to raise errors.
- *Capping where energy is booked* (#5277's other remedy): published power would still exceed the pump.
- *Dict views over the record*: two spellings of one fact; the adapter is for the spike only.
- *Fields for value and asker now*: nothing reads them yet.
- *Every row of the comfort rails, estimates included*: a group at the house's temperature would be held to another room's floor, so a bathroom at 23 C would end every block.
- *Listed rooms in the block's floor*, as the space pump's rail reads them: one room kept cold on purpose would end every block. It waits for a zone per room (ADR-R13-013).
- *Taking the settling out of the solve*: tried; it moved seven checks for one cheap call less.
- *Saving each lapse*: load leaves ended wishes out.

## Commits

First pull request (#5100, #5102, #5109, #5110, #5124, #5277): 1 the record under boost and block, no behaviour moved but #5100; 2 the timer; 3 the overlay's gates and cap; 4 `tank_measured` and the 70 C line; 5 the lower floor in the block's release; 6 `boost_waits`. Second (#5167): 7 away settled in every cycle, and `plan_mode`; 8 the away wish and its store move; 9 documentation.

## Tests

Failing first, in `tests/features_actuation.py` unless named: each finder's harness above, as a fixture; a boost's and away's end between two cycles; a stored boost ended while down; the store move with the first save failing (the switch must survive in the old file); Away in each of five modes; a cold lower floor under a block, with its sensor and without; a one-duty pump with nothing pressed keeps `off`; a boost beside blocked hot water at full power; `boost_waits`.
Mutate: `Wish.ended`'s bound, `lapse`'s length test, the kind test of the timer, each gate of `overlay`, the cap and its place after the blocks, `mode_in_force`'s two modes, both rows of `_zones_read_c` and the two `measured` flags, the "only if that landed" of the store move.
Checks that change, each with its reason in the commit:

| script | check | reason |
|---|---|---|
| `tests/features.py` | "space boost maxes space heat without rewriting DHW power" | 5.8 kW beside 0.2, was 6.0 (#5277) |
| | R10-HOTFIX-BOOST-FLOW-CEILING, rows "max 90" and "no max" | 55 C, was 42 (#5102); the docstring of `_boost_ceiling_c`, the comment at `FLOW_HEAT_C_MAX` and `docs/configuration.md` state the old value |
| | `_expire_away_override`, two checks; three on away's store (section W5-G8 c); the doubles `_G8Away` and, in R10-HOTFIX-AWAY-LIVE, the stubbed store | the switch is read from, and saved with, the record |
| | "a boost store that refuses either direction", first half | `persist` and `away.restore_override` answer what is still to be saved |
| `tests/boost_duration.py` | D12 E7 | a lapsed end is not kept (#5100) |

About 230 lines in 12 test files use the old names and are respelled; no other assertion changes.
Claims: none expected, no solver line moves. Not run: golden drift, `tests/generality_matrix.py`, mypy. Closures: `wishes.py` must be recorded.
Siblings: `grep -nE '\._mode\b|plan_mode|held\.wish|wish_of' custom_components/heatpump_optimizer/*.py`; raw `_mode` may remain only for Off, Economy's widening, the selector, the payload and the store.

## On updating

Running boosts, blocks and Away go on. Going back to an older release turns Away off and keeps boosts. Seen by a home: Away works in Comfort and Boost; a boost ends on its minute; a boost in Off shows that it waits and is not counted; a heating block ends earlier when the lower floor is cold and has a sensor. `docs/configuration.md` (Away) and `README.md` (Block, Away) say so.

## Neighbours

`coordinator.py` after R13-SEAM-WRITE-DOOR, before R13-SEAM-HOLD-LEDGER; `boost.py` after R13-NUMBER-DOOR. The roster's file list lacks `away.py`, `datetime.py`, `entity.py`, `legionella.py`, `pump_arbiter.py`, `solve_gate.py`, `store_schema.py`; `services.py` and `supply_hold.py` need no edit. For `pump_arbiter.py` and `store_schema.py` the same place, before the hold ledger; `solve_gate.py` after R13-SEAM-LIFECYCLE, before R13-SEAM-SPEED.
Small repairs: -block-floor is merged into the prototype, its figures and its checks stay as they are; -store-save changes `persist` and `_schedule_persist`, keep both and give the away wish the same path; the other three share no line.
Carries out: to R13-CARD-HOUSE, show `boost_waits` beside the block's line; to R13-SEAM-LIFECYCLE, a boost that starts or ends inside a cycle books whole intervals without a meter (45 min drew 3.75 kWh, booked 2.5 or 5.0).
