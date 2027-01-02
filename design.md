# Design: R13-HOT-WATER-WISH, hot water by a chosen time and the water heater entity

Round 2. The planner was measured again on `f7668c0a8009` (R13-HOT-WATER-STEP's code, unmerged), the whole entry on `bccde33e9013` (R13-TIMED-WISH's, unmerged); figures marked (r1) are round 1's on `869c7fca3aa2`.
Section 7 says what to read again when they merge. `spike/` holds the prototype (`round2_planner.patch` on `f7668c0a8009`; `prototype.patch`, then `round2_entry.patch`, on `bccde33e9013`), the harnesses and the outputs; it never merges. `rev.py` and `cyc.py` there are the design reviewer's own.
Group entry: `plan/r13`, ADR-R13-003. Issue #4242; no finding, so no finder's harness: the fixtures are synthetic.
Its reporter's case: 45 C by 10:40 on Friday, set-point 55, idle 40, a pump that needs the tank to fall before it starts, and no hold afterwards.

## 1. Who owns which fact

| fact | the one owner | readers |
|---|---|---|
| what a person asked for, until when | `Wishes` in `wishes.py`, kind `hot_water_by`, target `dhw`, in the document it already stores | everything below |
| what that means for the tank | `HotWaterBy` in `dhw_schedule.py`: due time, end, tap temperature, its plan steps, its hours on a day | the five places below, `windows_in_force`, `_dhw_next_window_hours` |
| asking, taking back, ending, what is told | `hot_water_by.py` (new) | the action, the water heater, the cycle |
| the warmest the pump can make the tank | `dhw_reach_c` (new property beside `dhw_tank_setpoint`): the lower of the set-point and `pump_max_outlet_c` | the refusal, the heater's maximum, the wish's floor |

Seam: `dhw`. Week windows **and the wish** -> the requirement -> the plan. Round 1 said that nothing after the requirement knows a wish; that was wrong. Two readers must:
1. **The suppression** under a burning second source or the peak guard (`_build_dhw_requirements`, after `ship_charges`) judged each step by its own requirement, so it deleted the run-up to a wish. New: if the tank left alone is under the
   wish when it falls due, no step before that counts as covered.
2. **The release of a person's Off** (`_safety_release_steps`) lifted the Off for the wish. New: `Requirement.own`, the requirement without the wish, is what it reads.

## 2. Shape

1. **The record** is `Wish("hot_water_by", "dhw", None, until, value)`: `value` is degrees at the tap, `until` the due time plus one hour (`HELD`); the due time is `until - HELD`, never stored twice. R13-THERMOSTAT or this group, whichever lands first, adds `value`.
   **One wish.** A new ask replaces the old one and says so: the action's answer names the one replaced, and after the dial, which has no answer, a notice does. An ask the measured tank already meets (the dial turned down) stores nothing and replaces nothing.
2. **The plan** reads it through `_dhw_plan_fields`, so the cycle and every what-if see the same. The floor of the step it is due in, and the ready temperature of the step before, become `min(wish, dhw_reach_c)`, in a function of its own. No draw is added: the learned day holds it.
3. **Who wins.** A person's Off always: a manual Off, a hot-water block, Off mode, a pause (R13-PAUSE). The wish lifts none of them, and the page says it is not being served, by what and until when. The wish goes before a second source and the
   peak guard, as the need of a window already does: both hold back what can wait, and somebody is waiting. Boost, hotter, wins. Away: an explicit wish acts.
4. **What cannot be reached costs nothing.** Warmer than `dhw_reach_c` gives at the tap: refused, and the text names the most. Reachable but too late: taken, and the answer gives the temperature expected at the time and what is missing. The answer waits for the plan that holds the
   wish; the prototype did not, and answered 40.2 from the old plan where the new one gave 52.4 (`cyc.py two`). Expected is the plan's tank curve with the steps an Off or a block holds at zero: today's curve promised 50.2 while the block kept the tank at 37.2.
5. **Its end.** Ahead of its time it asks for one step. At that time the wish timer asks for a cycle; a measured tank within 0.5 K, or one so warm that the pump would not start (`dhw_start_temps`), takes it out. Else it holds for the rest of the hour. Without a tank sensor it holds the hour, and "reached" reads unknown.
6. **A missed wish is told.** Ending unmet by 2 K or more at the tap, it raises one persistent notice through `issues.set_issue`: asked, reached, and what held it. The next ask clears it. So that a press or a restart cannot swallow it, `Wishes.lapse` leaves this kind alone and only `hot_water_by.met`, run first in every cycle
   and in Off, takes it out; one that ended while Home Assistant was down is told at the first cycle as "was not running".
7. **One action**, `set_hot_water_by`: `by` (date and time, or a bare time: the next one), `temperature` (left out: a full tank, `dhw_reach_c`), `active: false`, `entry_id`. Refused with a text: no hot water, a time past or over 7 days ahead, too warm. An automation that repeats asks for the next time after the last has passed; the documentation says so.
8. **`water_heater.py`** holds nothing. Temperature: the tank sensor's published value at the tap. Target: the wish's, else the maximum. Setting it, alone or with an operation mode: a wish due now. `eco` is the plan, `performance` the hot-water boost, away the house's; `off` is shown in Off and cannot be chosen. No tank, no entity.
9. **Shown** on the water heater and the plan sensor: due, asked, expected, short by, and why it waits (point 3).

```mermaid
sequenceDiagram
  action or dial->>hot_water_by: ask(by, temperature)
  hot_water_by-->>action or dial: refused, or expected, short by, replaced
  hot_water_by->>wishes: put, then the one store write
  coordinator->>hot_water_by: met(measured tank): out, held or told
  coordinator->>dhw_planner: parameters with dhw_wish
  dhw_planner-->>coordinator: the plan, its tank curve
```

Invariants: no wish gives the same plan; the set-point is never written; `dhw_tank_setpoint` is untouched, because changing it moves plans without a wish.

## 3. What goes

The documented work-round (a week window for one evening) in `docs/configuration.md` and `README.md`. From round 1's prototype: the block's release for a wish (`boost._window_open`, a field of `ArbiterInputs`).

## 4. Measured in round 2

First price day, -8 C, asked at 14:00 for 19:00 unless named. "Before" is round 1's prototype on the same head.

| question | before | now |
|---|---|---|
| second source on, 45 C, 200 l: tap when due, asked 5 h; 1.5 h ahead | 40.7; 41.6 | 45.1; 45.1 |
| the same, 300 l at 38 C | 37.0; 37.7 | 45.6; 45.0 |
| peak guard on: all four | the same four misses | the same four met |
| each of them against the house without source or guard | - | the same plan, bit for bit |
| second source on, tank already at 51 C | nothing bought | nothing bought, same bits |
| own tank, set-point 50, outlet 45: 47, 48, 49 C asked | 44.9 C for 38.73, 39.91, 39.01 SEK | entry: refused; plan: 44.9 C for 37.09 |
| set-point 55, outlet 48, through the entry: most shown; 54 C asked | 55; taken | 48.0; refused, "48.0 C at the tap at most" |
| layered, outlet 48, the same | - | 42.3; refused |
| a manual Off over the run-up, own tank | all its steps lifted | none lifted, tap 39.8 |
| block for 6 h, tank at 38, 42, 47 C, 50 C asked | released late or never (the review) | never released, in any |
| second ask; the answer | nothing said | "replaced: 52 C, 19:00" |

- **Cost at the limit**: 44, 44.5 and 45 C at an outlet of 45 cost 1.60, 1.98 and 2.61 SEK over the day without a wish. The last half degree is dear; a full tank stays the default, and its price belongs in R13-QUICK-SOLVE.
- **A late charge**: with an Off to 19:00 sharp the plan heats in the due step itself (1.77 SEK), 15 minutes late. Kept: the Off is over and somebody waits.
- **Layered and mixed tanks**: their Off is lifted there without a wish too, for the everyday minimum the tank is already under. That safety stays as it is; the wish adds nothing to it.
- **Null on `f7668c0a8009`**: no wish, every result field the same bits in 36 of 36 houses (the reviewer's 29 and 7 with source and guard).
- **The scenarios of `tests/golden.py` with hot water and houses of 1, 3 and 5 groups**, redone. Round 1's 43 of 43 said little: 9 rows were warm without a wish and all were asked at midnight. Now each row starts 8 K under what is asked and is asked at 07:00 and at 17:30 (`matrix2.py`): asked 1.5 h ahead, 38 of 43 rows are cold without the wish (36.7 C, no charge before it) and 37 of them are met (1 to 5 charge steps);
  the 38th, a large tank, heats in all six steps and reaches 42.9 of 45. Asked at 07:00, in the morning window, only 6 of 42 are cold by 19:00, all 6 met; the others say nothing. Warm in both, so **untested** by it: disinfection due, no schedule, everything on. One row (negative prices at 07:00) is refused by the harness's own savings check.

From round 1, not repeated (r1): 45 C met in 19 of 21 kinds of house and in 18 of 18 over three price days, for 0 to 2.0 SEK a day with an own tank, 0.8 to 1.7 layered, 7 to 9 mixed; rooms within 2 K h.
Holding the whole hour costs 2.36 SEK against 0.00 when it ends once reached, and the second shower starts at 44.9 against 40.4 C. Asked 15 minutes ahead with a tank at 32 C, the hour once late gives 36.3 C against 31.7.
A pump that waits for a 10 K fall gives 48.4 to 48.8 of a full 50. Day bills of two-zone houses jump by up to 7 SEK for 0.1 C (`hop.py`, `two.py`): R13-SEAM-OBJECTIVE's. Store, restart, process death, away, Off, no tank, no sensor, five unreadable forms: `cycle.py`, `due.py`.

**Updating from v12.0.0**: no such key, so no wish and the same plan; nothing to set. A release without the kind drops the key at its next write.

## 5. Refused

- **A temperature in the week-window text**: a window has no date and would stay. **A dated window in the settings**: a second owner. **A boost early enough**: no price is seen. **The water heater keeping its own target**: a second owner, wrong after a restart.
- **Two wishes side by side, or a slot for the dial**: the order is that a new ask replaces the old one and says so.
- **Ending the suppression altogether while a wish stands**: a tank the fire already keeps warm enough would be charged. **Putting the charge off under the guard until the last moment**: a second placement pass, and dear hours; the guard's own need rule is kept.
- **The outlet inside `dhw_tank_setpoint`**: right, but it moves plans without a wish; carried to R13-HOT-WATER-STEP below.
- **Holding the hour always**, or **one step always**: section 4. **Repeating weekly as a setting**: an automation does it.

## 6. Sites and setups

`grep -nE "windows_in_force\(|binding_windows\(|hours_until_next_window\("`: 12 readers. With the wish: the planner's floors and countdown, `_dhw_effective_windows`, the circulation pump (`vvc_should_run_at`: its lead time before, and to the end of the hour, **not** only until the wish is met, because the water is used then).
Without, on purpose: `dhw_learning.py`, `dhw_draws.py`, `setup_history.py` (the household's habit) and the block's release (`_window_open`). `grep -n "_dhw_requirement\|external_heat_active\|peak_guard_active"`: the release reads `own`; the breach price, the shortfall and its published cause read the whole, so a missed wish shows.
`tests/entities.py` counts the window readers (`_FW_DISPOSITIONS`): each new one gets its line.
**Wood coil**: its heat counts first. **6 h and 48 h horizons**, **away**, **fuse guard**, **tariffs**: in the matrix. **Disinfection due**: reaches higher by itself; round 1's row only. **Summer time**: instants. A **mixed tank nobody has said is mixed** is planned as layered, so its expected temperature is too high until the standing notice is answered (ruled). Price area and currency do not enter.

## 7. Evidence, commits, order

Each test fails on the base; each commit is green alone. Every "met" test first shows its house missing the temperature without the wish by several charge steps.
1. `tests/features_dhw.py`: 45 C by 19:00 in the four store kinds, asked half a day and 1.5 h ahead; **second source on**; **peak guard on**; **own tank with an outlet under its set-point**: the floor is the reach; **an Off over the run-up stays**; null. Then `dhw_reach_c`, `HotWaterBy`, the floors, the suppression, `own`.
2. `tests/boost_duration.py`: the store round trip, the unreadable forms, `until - HELD` is the due time, taken out when hot or not startable, held when cold or unmeasured; **missed**: told at the end, after a press in the last minute, and after a restart past the hour. Then the kind, `hot_water_by.py`, the store's limits.
3. `tests/features_surface.py`, `tests/dst_checks.py`: every refusal, a bare time, the skipped hour; **the answer comes from the plan with the wish**; **a second ask, and the dial, with a wish standing**: replaced and named; **the dial under the tank's temperature** keeps it. `tests/block_duty.py`: **a block with the tank over its minimum stays, and the expected temperature counts it**. Then the action, texts in six languages.
4. `tests/entities.py` with a water heater stub under `tests/hastub/`, probes in `tests/ha_contract.py`; `set_temperature` with an operation mode. Then `water_heater.py`, icon, documentation.

Mutation targets: `dhw_reach_c`'s two arms, the ready step, the covered test and its bound, `own` against the whole requirement, both comparisons in `met`, the 2 K, the wake times, the store's limits. `spike/matrix2.py` and the reviewer's `rev.py` become one harness in `dev/audit/harnesses/`. Goldens: none moves.
**Structure** (r1, before round 2's lines): seven rows breach. Registering the platform and its six hook names pays most; the wish's own function pays the complexity row; `module_excess_loc` +12 and `class_excess_loc` +6 are still to be paid in the files touched (first try: `_dhw_next_window_hours` to `dhw_schedule.py`). Measure again; no raise is asked for.

**Order**, as the review proposes: in `wishes.py`, `boost.py`, `services.py`, `store_schema.py`, `dhw_schedule.py`, `thermal_model.py`, `coordinator.py`, `pump_schedule.py`, `strings.json`, `optimizer.py`, `dhw_planner.py`, `dhw_charges.py` and `__init__.py`: after R13-TIMED-WISH and R13-HOT-WATER-STEP, before R13-HYBRID-SOURCE. `pump_arbiter.py` is no longer touched.
**Read again when they merge**: R13-TIMED-WISH (`lapse`, `_adopt_stored`, `next_end`, finished at `4cc350532583`); R13-HOT-WATER-STEP (the suppression, `Requirement`, the release; repeat `rev.py` and the late ask); R13-SEAM-OBJECTIVE and R13-SEAM-PINS (`_dhw_window_floors`' signature); R13-PAUSE (its kind in point 3); R13-SEAM-LIFECYCLE (`PLATFORM_LIST`).
**Carries out**: R13-HOT-WATER-STEP: an own tank with set-point 55 and outlet 48 chases 55 without any wish, 47 of the day's 67 SEK; and the same suppression deletes the run-up to a week window. R13-HYBRID-SOURCE: the covered test now looks ahead to a wish. R13-FAMILY-VIEW: the card's button and the chart's mark. R13-QUICK-SOLVE: the price before pressing. R13-SEAM-OBJECTIVE: `hop.py`, `two.py`.
**Designed, not on the prototype**: the notices, the expected temperature under a block, the answer that waits, the start line in `met`, the dial turned down, a bare time, the 7 days. **Not run**: `tests/run.sh`, `tests/stress.py`, the golden lane, a real Home Assistant, EUR and NOK areas, a Pi; no month's peak fee was priced against the wish going before the guard.

## 8. What a home sees

One new entity where there is hot water, one new action. Nothing else changes until somebody asks. Decided: a full tank when no temperature is given; the dial is one ask for now; no weekly setting; a person's Off wins. No question is left for the owner.
