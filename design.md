# Design: R13-HOT-WATER-WISH, hot water by a chosen time and the water heater entity

Measured on `869c7fca3aa2` (timed-wish's working head, which holds the wish record) with hot-water-step's prototype (`760f1c82d32e`, arm `rowsw`) laid on for
every plan. On timed-wish's later head `bccde33e9013` (its record unchanged) the prototype joins with one line to settle by hand and `due.py` and `block.py` give the same. Neither is merged: section 7 says what to read again. `spike/` holds the prototype (`prototype.patch`), the harnesses and the outputs; it never merges.
Group entry: `plan/r13`, ADR-R13-003. Issue #4242; no finding, so no finder's harness: the fixture is synthetic, `spike/wish.py`.
Its reporter's case: 45 C by 10:40 on Friday, set-point 55, idle 40, a pump that needs the tank to fall before it starts, and no hold afterwards.

## 1. Who owns which fact

| fact | the one owner | readers |
|---|---|---|
| what a person asked for, until when | `Wishes` in `wishes.py`, kind `hot_water_by`, target `dhw`; stored in the document it already stores | everything below |
| what that means for the tank | `HotWaterBy` in `dhw_schedule.py`: due time, end, tap temperature, its plan steps, its hours on a day | `_dhw_window_floors`, `_dhw_next_window_hours`, `windows_in_force` |
| asking, taking back, ending | `hot_water_by.py` (new, about 50 lines) | the action, the water heater, the cycle |
| the tank's own limit | `dhw_tank_setpoint`, as today | the most a wish may ask |

Seam: `dhw`. Before: week windows -> requirement -> plan. After: week windows **and the wish** -> the same requirement -> the same plan. Nothing after the
requirement knows a wish exists: the program, `settle`, pins, the block's release and the objective read what they read today.

## 2. Shape

1. **The record** is `Wish("hot_water_by", "dhw", None, until, value)`: `value` is degrees at the tap, `until` is the due time plus one hour (`HELD`), so the due time is never stored
   twice. `value` is the field timed-wish left for the first kind with a figure; whichever of this group and R13-THERMOSTAT lands first adds it. One wish at a time; a new one replaces, and the answer names the old.
2. **The plan** reads it through `_dhw_plan_fields`, so the cycle and every what-if see the same one. `_dhw_window_floors` raises the floor of the step it is due in, and the ready temperature of
   the step before, to `min(wish, dhw_tank_setpoint)`. No draw is added: the learned day already holds the household's use.
3. **Its end.** Ahead of its time it asks for one step. At that time the one wish timer asks for a cycle. If the measured tank is there (within 0.5 K) the wish is taken out; if not, it holds
   for the rest of the hour and then ends. Without a tank sensor it holds the hour, and "reached" reads unknown.
4. **One action**, `set_hot_water_by`: `by` (date and time, or a bare time: the next one), `temperature` (left out: a full tank), `active: false` takes it back, `entry_id`. Refused with a text: no hot water, a time past
   or over 7 days ahead, warmer than the tank's own limit gives at the tap. So a pump that cannot reach it is never asked, and does not pay (ruled).
5. **`water_heater.py`** holds nothing. Temperature: the tank sensor's own published value, at the tap. Target: the wish's, else the limit. Setting it: a wish due now. `eco` is the plan, `performance` the hot-water boost,
   away the house's Away wish; `off` is shown in Off mode and cannot be chosen. No tank: no entity (`DHWEntityMixin`).
6. **Shown**: `hot_water_by` on the water heater and the hot-water plan sensor: due, temperature, expected temperature then, short by, and why it waits (Off, Comfort, Boost: `boost_waits`' rule).

```mermaid
sequenceDiagram
  action or dial->>hot_water_by: ask(by, temperature)
  hot_water_by->>wishes: put, then the one store write
  coordinator->>hot_water_by: met(measured tank), then window()
  coordinator->>dhw_planner: parameters with dhw_wish
  dhw_planner-->>coordinator: the plan, its tank curve
  wishes-->>coordinator: one timer: due, then end
```

Rules added, each with its reason. **One step ahead, an hour once late** (3): a deadline is a moment, and a tank not yet there still has somebody waiting. **Capped at the everyday limit**: disinfection alone goes above it.
**0.5 K**: a sensor's step; no pump starts for less. Invariants: no wish gives the same plan; the savings' reference (a tank always at its limit) already holds any wish; the set-point is never written.

## 3. What goes

The documented work-round (a week window for one evening, then taking it out again) in `docs/configuration.md` and `README.md`. No code: nothing did this before.

## 4. Measured (first price day, -8 C unless named, 45 C asked for 19:00)

| kind of house (`wish.py plans`) | tap at 19:00 | the day's cost, SEK | K h of rooms under 20.5 C |
|---|---|---|---|
| own tank, one and two zones | 37.6 -> 45.2; 37.7 -> 45.3 | 21.87 -> 22.46; 25.79 -> 26.55 | 39.1 -> 39.5; 38.3 -> 37.6 |
| layered and tank in tank, one and two zones | 38.0 -> 45.3 (all four) | 23.15 -> 23.98; 27.61 -> 29.38 | 39.4 -> 39.8; 36.7 -> 36.2 |
| mixed (uniform), one and two zones | 30.5 -> 45.0; 30.4 -> 45.0 | 23.07 -> 30.78; 25.74 -> 33.64 | 37.5 -> 37.5; 38.5 -> 33.1 |
| pump limited to 45 C: mixed, layered | 30.3 -> 38.6; 34.8 -> 39.7: their limit | 26.08 -> 30.35; 25.50 -> 26.78 | 34.0 -> 33.6; 38.4 -> 36.4 |
| +8 C; 150 l; 2 kW; part load; on/off; no valve | 45.1 to 46.2 | +0.63; +0.62; +1.75; +2.22; +0.60; +0.76 | within 0.3 |
| pump that waits for a 10 K fall | 37.6 -> 45.2 | +0.63 | +0.3 |
| windows 17-22; always; learned | 42.1, 43.1, 44.8 -> 45.1 to 45.4 | +0.03; +0.18; +0.23 | 0.0 |
| away (floors 20, no use), tank still warm | 46.8 both | 0 | 0 |

- **Null**: with no wish the plan is bit for bit the unpatched tree's in 21 of 21 houses (`wish.py null`) and the whole captured result in 43 of 43 scenarios (`matrix.py null`).
- **Three price days** (six houses, `out/days.txt`): met in all 18. A day costs 0.6 to 2.0 SEK more with a tank of its own, 0.8 to 1.7 layered, 7 to 9 mixed (the whole store must be warm). Rooms: 5 K h less cold to 1.9 more.
  A **full** tank is not reached where the pump waits for a 10 K fall: 48.4 to 48.8 of 50 C. Point 6 says so; no charge is invented.
- **The scenarios of `tests/golden.py` with hot water, and houses of 1, 3 and 5 zone groups** (`matrix.py`): the wish is met in 43 of 43, disinfection due, 48 h and 6 h horizons, wood coil, fuse guard, tariffs, negative prices, the away setback and external heat among them; the savings' reference never moves.
  The hot water itself is 0.1 to 0.5 kWh more. The day's bill moves by up to 6 SEK either way in two-zone houses, and that is not the wish: 45.0 C gives 75.31 SEK, 45.1 C gives 68.55, no wish 70.10 (`hop.py`). The rooms' descent ends elsewhere at any small change, which R13-SEAM-OBJECTIVE owns; `hop.py` goes to it as a test.
- **How long it holds.** Two showers, 1.3 kWh each, half an hour apart (`wish.py shower`; own tank): holding the hour costs 2.36 SEK over the next 1.75 h, and the second shower starts at 44.9 C; ending when reached costs
  0.00, at 40.4 C. About half of the difference stays in the tank as heat. Layered: 2.39 against 0.45, 44.6 against 41.1. Mixed: 4.16 against 1.76, 42.2 against 41.1. The reporter wants no hold; who wants the second shower warm asks for more.
- **Pressed late**, 15 minutes ahead with a tank at 32 C (`late`): with one step only the lowest tap water is 31.7 C, with the hour 36.3 (none: 27.5); layered 31.3 and 35.1; mixed 26.4 and 28.6; 2 kW 28.9 and 33.4. So: one step ahead, the hour once late.
- **Through the real cycle** (`cycle.py`, `due.py`): asked, planned (40.2 -> 49.6 at the due time), stored, kept over process death, planned while away, kept in Off, ended and gone; hot at its time it is taken out and 30 minutes later with the
  water used it does not come back; cold, it holds to the hour; no tank: refused and no entity; no sensor: planned. Five stored forms nobody can use (text, out of range, no end, a list, ended) are read as no wish. Not in the prototype: the texts, the bare time, the 7 days, naming the wish replaced, and point 6.

**Updating from v12.0.0**: the document has no such key, so no wish and the same plan; nothing to set. A release without the kind leaves the key unread and the next write drops it. A wish that ended while Home Assistant was down is left out.

## 5. Refused

- **A temperature in the week-window text**: a window has no date; it would stay for every week, and the grammar has five readers. **A dated window in the settings**: a second owner of a dated wish, and each ask would reload the entry.
- **Starting a boost early enough**: no price is seen, and the boost's end is its own length. **The water heater keeping its own target**: a second owner, and wrong after every restart.
- **Holding the hour always**, or **only one step always**: the two measurements above. **A start in the record**: `Wishes.lapse` reads a start as a pressed length and would pull a due time still ahead back to now.
- **Repeating weekly**: an automation calls the action.

## 6. Sites and setups

`grep -nE "windows_in_force\(|binding_windows\(|hours_until_next_window\("` over the package: 12 readers. With the wish: the planner's floors and countdown, `_dhw_effective_windows` (both published window values),
the circulation pump (`vvc_should_run_at`; it runs its lead time up to the wish and stops when the wish is met), the block's release (`_window_open`). Without, on purpose: `dhw_learning.py`, `dhw_draws.py` and `setup_history.py`, which describe the household's habit, not one evening.
`tests/entities.py` counts these readers (`_FW_DISPOSITIONS`): each new one gets its line.

Together with: **boost**, hotter, wins; **block**: released inside the wish as inside a window (`block.py`); **pins** win and the shortfall is shown; **disinfection due** and a **48 h horizon**: in `matrix.py`; **Away**: an explicit wish acts, and pressing Away later leaves it (one charge at most); **wood coil**: its heat counts
first, in `matrix.py`; **summer time**: instants, and a bare time in the skipped hour reads as the return time's parser does. A **mixed tank nobody has said is mixed** is planned as layered, so its expected temperature is too high until the standing notice is answered (ruled). Price area and currency do not enter.

## 7. Evidence, commits, order

Each test fails on the base; each commit is green alone.
1. `tests/features_dhw.py`: 45 C by 19:00 is met in the four store kinds, capped at the limit; null: no wish, same bits. Then `HotWaterBy` and the floors.
2. `tests/boost_duration.py`: the store round trip, the five unreadable forms, the timer at the due time and at the end, taken out when hot, held when cold or unmeasured, not back after use. Then the kind, `hot_water_by.py`, the store's two limits.
3. `tests/features_surface.py` and `tests/dst_checks.py`: every refusal, a bare time, the skipped hour; `tests/block_duty.py`: a block lets go for the wish. Then the action with its texts in six languages.
4. `tests/entities.py` with a water heater stub under `tests/hastub/`, and its probes in `tests/ha_contract.py`: each face reads and writes its owner; no tank, no entity. Then `water_heater.py`, icon, documentation.

Mutation targets: the cap, the ready step, both comparisons in `met`, the two wake times, the limits. `spike/wish.py` and `spike/matrix.py` become one harness in `dev/audit/harnesses/`. Goldens: none moves (the null); the attribute exists only while a wish stands.
**Structure**, measured on the prototype: seven rows breach. Two are the prototype's unregistered platform (`PLATFORM_LIST`); six Home Assistant hook names join `HA_CONVENTION_METHODS`; the away pair becomes one; the wish's block in `_dhw_window_floors` becomes its own function (that pays the complexity row). `module_excess_loc` +12 and `class_excess_loc` +6 are still to be paid in
the files touched (first try: `_dhw_next_window_hours` to `dhw_schedule.py`, where its callee is). No raise is asked for.

**Read again when they merge**: R13-TIMED-WISH (`_store_payload`, `_adopt_stored`, `next_end`, which gains `now` here); R13-HOT-WATER-STEP (`settle`'s servable needs: the late ask was measured on its prototype, repeat it); R13-SEAM-OBJECTIVE and R13-SEAM-PINS (`_dhw_window_floors`' signature: pass the horizon, not one more argument);
R13-THERMOSTAT (the `value` field); R13-SEAM-LIFECYCLE (`PLATFORM_LIST`). Order as in HOT-FILES.
**Carries out**: R13-FAMILY-VIEW, the card's button and the chart's mark; R13-QUICK-SOLVE, the price of a wish before it is pressed (0 to 9 SEK, so worth showing). None in.
**Not run**: `tests/run.sh`, `tests/stress.py`, the golden lane, a real Home Assistant, EUR and NOK areas, a store that loops its circulation, the speed on a Pi (one comparison a step, no further solve).

## 8. What a home sees, and what the owner decides

One new entity where there is hot water, one new action. Nothing else changes until somebody asks.
(a) **No temperature given**: a full tank, or 45 C? Recommended: a full tank; the day costs 0 to 2.5 SEK more than at 45 C, and nobody gets too little. (b) **Turning the water heater's dial**: one ask for now, or a new set-point for good? Recommended: one ask; turning it down then changes nothing by itself.
(c) **Weekly repeats as a setting**? Recommended: no; an automation does it.
