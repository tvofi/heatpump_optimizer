# R13-ALL-WELL: one line that says how the house is

Base `b5d3054f28` of `handoff-wip/r13-message-path-wip`; gates read at `9c4d8447c6` of `handoff-wip/r13-seam-entities-wip`, the card at `4fca91e5d5` of `handoff-wip/r13-card-helpers`. Prototypes, checks and output are in `spike/`, pictures in `pictures/`; nothing here is production code. ADR-R13-011.

## The line

One enum sensor, "House Status". Its state is the first row that holds; its sentence is that state's translation, so a dashboard, the app and the card say the same words, each in its reader's language.

| state | holds when | English (six languages: `spike/texts.json`) |
|---|---|---|
| `too_cold` | the cold alarm stands | The house is too cold. Check the heat pump. |
| `act_now` | another notice of urgency `act_now` stands | Something needs you now. |
| `off` | mode Off | The optimizer is off. The heat pump runs on its own. |
| `cannot_see` | the last update failed, or is older than a plan may be | Cannot see everything: something is missing or too old. |
| `starting` | no plan yet since the start | Making the plan. Until then the heat pump runs on its own. |
| `no_plan` | Automatic or Economy, no plan in force | No plan in force. The heat pump runs on its own. |
| `cannot_see` | an input or every usable room is silent, no forecast, old prices | as above |
| `look` | another notice stands | Something needs a look. |
| `room_not_measured` | no room, floor or zone sensor is chosen | No fault seen. The room temperature is not measured. |
| `unwatched` | the cold alarm can never judge this house | No fault seen. A cold house would not be noticed. |
| `away`, `learning`, `well` | away; heat loss not measured yet; else | All is well. Kept cooler while you are away. / Still learning your house. / (no more) |

Red: the first two. Amber: `no_plan`, `cannot_see`, `look`. Ignoring a notice silences it, all but the cold house. A question about the settings changes nothing.

Attributes: `because`, at most five causes (a notice's text key, an input's slot, a room's entity id); and, only from a plan in force, `next_day` (low and high °C, where a room is read), `hot_water_ready` (when the plan has the tank warm enough for the tap, where the tank is read) and `heating_next`. The last two read `now` or a time, heating also `resting`.

## Owners

| fact | owner, asked and never judged again |
|---|---|
| which notices stand, with text key and Ignore | `issues.standing`, of which `up_now` becomes the part not ignored |
| what a notice makes of the line | `messages.py`: one new column beside urgency and group |
| is the measured house too cold; can that be judged | `cold_watch.py`; `notifier.cold_gap` |
| which input is silent; which may rest now | `input_problems`, `rooms.readings_of`, `weather_forecast_stale_hours`; `inputs.resting`, new, beside `QUIET_WHEN_PUSHED_KEYS` |
| how warm the tank must be for the tap | `DhwStore.store_temp_for_tap` |
| does a plan speak for now; how old may it be | `entity.has_plan`; `plan_stale_limit_minutes` |
| is the house learned; can it be | `house_heat_loss_learned`; `probe_install` |
| **which of these is the line** | **new, pure** `all_well.py`: `facts(...)`, `line(Facts)`, `figures(...)` |
| **the sentence** | `entity.sensor.all_well.state` in the translations, nowhere else |

The sensor only asks and publishes: no payload key, nothing stored, no gate, since after a failed update it has to say `cannot_see`. It writes on each update, when a notice changes, and every 10 min, because a hung cycle sends no update.

## A year, counted

`spike/replay.py`: 72 houses (6 buildings, 3 climates; one room sensor, listed rooms, two floors, none), the production cold watch and age limits, a restart every two weeks; 288 faults of 2 to 8 days, 1,693 faulty days. A day is wrong when the line was wrong for an hour of it. "Notices only" is a line made of the notices that are up, the least that could be built. A healthy house can raise one notice here, the cold alarm: that the others stay quiet for a year is not measured.

| year | wrong days | notices only | first said after, h (half; nine in ten) |
|---|---|---|---|
| healthy, 26,280 days | **0** | 0 | |
| healthy, each sensor drops out 26 times | **0**; `cannot_see`, rightly, on 2,644 | 0 | |
| pump reports a fault (also with a restart a day), left in cooling, disinfection switch lost, prices gone | 0 | 0 | 0.5; 0.5 |
| forecast gone; tank sensor gone; update fails | 0 | 1,682 each | 0; 0 |
| room sensor gone (1,289 days: houses that have one) | 0 | 1,280 | 0; 0 |
| room sensor silent, last value kept | 252 | 1,280 | 6.5: its age limit |
| outdoor sensor silent; cycle hangs; solver fails | 311; 293; 288 | 1,682; 1,682; 288 | 3.5; 2; 1.5: their limits |
| pump stops, no signal says so | **1,018** | 1,018 | 18; 63; 112 of 288 never |
| hot water never heated | **1,682** | 1,682 | never |
| second floor gets no heat (446 days) | **444** | 444 | never |
| room sensor stuck, still reports | 1,675 | 1,675 | nobody can see it |

The line says "too cold" with the alarm, not sooner: the best sooner rule gains 1.6 h and calls 21 healthy days cold (`spike/sooner.out`).

## Every kind of house

`spike/kinds.out`, 21 kinds: one zone, listed rooms, two floors (measured, modelled, listed without a group), three zone groups with and without an indoor sensor, no room sensor, no switch, no meter, no hot water, no tank sensor, hot water set below the disinfection, buffer tank, wood furnace, valve manual, read or written, Off windows long and short; each in the five modes, away, in the first weeks, just started. **None of the 168 healthy cases asks anything of the owner, and no house the alarm cannot judge reads "All is well".** Comfort and Boost make no plan and never read `no_plan`. An inverter that reads `unavailable` at night counts by day only. Without a meter the heat loss can never be confirmed, so the line does not wait for it. Plan, payload, store and service calls stay byte for byte. The six `coord_*.json` goldens keep their `data`; their `sensors` gain one row, claimed.

## The card

The line stands first under the title, and in the dialog where the health pill was: a mark (ring, triangle, octagon: shape and word, never colour alone), `hass.formatEntityState`, the cause in words that have a home (the notice's title by `hass.localize`, the room's own name, the input's name from the Health page, the learner's days left) and the figures. A press opens Repairs or the Health page. No sensor, no line: the card never makes its own.

The score tile goes; the Health page shows the score, its breakdown always open. Five figures stay, the saving over two columns. The pill says what the pump does and loses planning, fallback and stale, a second judge of the plan's age. At 390 px a sentence takes two lines at most, at 320 px three, in every language.

## Refused

- **A sentence the server writes into the state**: the server's language, units and clock instead of the reader's, as the plan narrative has today.
- **A line worked out in the card**: no automation, template or other dashboard could read it, and the plan's age would be judged twice.
- **Notices only**: wrong on nearly every day of seven kinds of fault above.
- **A wait before `cannot_see`**: a second clock beside the input's own, and "well" over a missing reading.

## Tests that fail first

`spike/test_line.py`: 54 rules, 61 mutants, none alive. In the suite: the column has no default, so a text without a word fails, and each `act_now` row reads `too_cold` or `act_now`; states equal the translations in six languages; the line after a failed update, in a hung cycle, after a restart with a fault standing, after Ignore between cycles; the goldens with and without the sensor, equal but for its row. Card: `tests/card.mjs` and `tests/card_browser.mjs` name the score tile and the pills (`git grep -n 'optimization_score\|pill_planning\|health.pill'`).

## Commits

1. `issues.standing` (id to text key, placeholders, ignored); `inputs.resting`; the column in `messages.py`; their tests.
2. `all_well.py`, its tests and closure.
3. The sensor: `sensor.py`, `icons.json`, `strings.json`, six translations, `tests/entities.py`, goldens claimed, the count in `docs/architecture.md`. Its 65 lines are paid by moving the sensor-gap helpers (116 lines) to `topology.py`, beside `rank_sensor_gaps`, which they feed: `sensor.py` 3,081 to 3,030, `topology.py` 1,842 of 2,000, `module_excess_loc` 16,573 to 16,522, no function of `all_well.py` over complexity 14. No budget is raised.
4. The card: the line, the score to Health, five figures; `docs/dashboard-card.md`, `README.md`.
5. The pill's three words and the health pill go: 60 rows of card text less.

## On updating

One new sensor, on by default; the line first on the card; the score on the Health page. No other entity, id, history or setting changes. After a restart the line reads `starting` until the first plan, unless a notice stands; what was told before stands until it is judged again (`notifier.SETTLE_S`).

## Needs

- R13-MESSAGE-PATH merges first (its base is over two budgets of its own: `functions_cc_over_15` 25 of 23, `name_kept_members` 36 of 33), then R13-SEAM-ENTITIES (`has_plan`) and R13-CARD-HOUSE. R13-HONEST-SAVING rounds the saving while the house is learned.
- Planner: a place in the order of `messages.py`, `issues.py`, `strings.json`, `icons.json`, `topology.py`; and a group of its own for the tank under the cold watch (floor 40 °C), by which hot water never heated falls from 1,682 to 362 and the stopped pump from 1,018 to 355.
- R13-INPUT-RANKING deletes the helpers commit 3 moves (`_GapTerms`, `_gap_probe_terms`, `_gap_energy_rate`, `_numeric_samples`): it finds them in `topology.py`.
- A pause answers mode Off and reads as `off`; when it ends is an item for R13-PAUSE. R13-SAFE-STOP adds its row and sentence here.

## Limits and open points

Three faults stay unseen because nobody measures them today: a stopped pump until the rooms are cold, a cold tank, a cold second floor (not watched, by ruling in R13-MESSAGE-PATH). Nobody judges a house that is too warm. If the integration cannot start, or waits for its first prices, there is no sensor and no line.

Open: which of the 38 texts still at `look` can stand for months in a healthy house (commit 1 decides each, against what production leaves standing in every kind); a COP sensor that is `unknown` while the pump rests (`inputs.resting` has to know it). Not measured: the sensor in a running Home Assistant (the sketch was compiled and counted, never run); the cost of its 10 min tick on a small computer; an inverter that wakes long after sunrise.

## Answers to the live review

Thirteen points by 01:42Z, all taken. (1) Ignore ends every red line but the cold house: a pump that cools on purpose, a replaced disinfection switch. (2, 3) Two calm states: `unwatched` where Off windows or listed rooms leave the alarm blind, whatever is ignored; `room_not_measured` only where no sensor is chosen. (4) A failed update names no cause, a room its entity. (5) No claim for voice: an assistant speaks the raw state. (6) The cold watch on zones and tank is out, it reversed a ruling and the null control; the tank goes to the planner. (7) `stat_kind` is out, `because` carries the text key, `standing` is in commit 1. (8) Hot water is ready at the store temperature the tap needs, asked of its owner. (9) What may rest is the word of `inputs.py`, not of the line. (10, 11) Under Needs. (12) The words about a house without a meter are corrected, and a Swedish sentence that read as an order. (13) Two notices that stand for good in a healthy house ask nothing: no tank sensor, a set-point below the disinfection; both are in `kinds.py`.
