# R13-ALL-WELL: one line that says how the house is

Base `b5d3054f28` of `handoff-wip/r13-message-path-wip`; gates read at `9c4d8447c6` of `handoff-wip/r13-seam-entities-wip`, the card at `4fca91e5d5` of `handoff-wip/r13-card-helpers`. Prototypes, checks and their output are in `spike/`, pictures in `pictures/`; nothing here is production code. ADR-R13-011.

## The line

One enum sensor, "House Status". Its state is the first row that holds; its sentence is that state's translation, so the card, a phone and a voice assistant say the same words, each in its reader's language.

| state | holds when | English (six languages in `spike/texts.json`) |
|---|---|---|
| `too_cold` | the cold alarm stands | The house is too cold. Check the heat pump. |
| `act_now` | another notice of urgency `act_now` stands | Something needs you now. |
| `off` | mode Off | The optimizer is off. The heat pump runs on its own. |
| `cannot_see` | the last update failed, or is older than a plan may be | Cannot see everything: a reading is missing or too old. |
| `starting` | no plan yet since the start | Making the plan. Until then the heat pump runs on its own. |
| `no_plan` | Automatic or Economy, no plan in force | No plan in force. The heat pump runs on its own. |
| `cannot_see` | an input or every listed room is silent, no forecast, old prices | as above |
| `look` | another notice stands | Something needs a look. |
| `room_not_measured` | no room reading is chosen | No fault seen. The room temperature is not measured. |
| `away`, `learning`, `well` | away; heat loss not measured yet; else | All is well. Kept cooler while you are away. / Still learning your house. / (no more) |

Red: the first two. Amber: `no_plan`, `cannot_see`, `look`. Ignoring a notice silences a `look` or a `cannot_see`, nothing else. A question about the settings changes nothing.

Attributes: `because`, at most five notices or inputs; and only from a plan in force `next_day` (low and high °C, where a room is read), `hot_water_ready` (when the plan has the tank at its minimum, where the tank is read) and `heating_next`. The last two read `now` or a time, heating also `resting`.

## Owners

| fact | owner, asked and never judged again |
|---|---|
| which notices stand, with text and Ignore | `issues.standing`, of which `up_now` becomes the part not ignored |
| what a notice makes of the line | `messages.py`: one new column beside urgency and group |
| is the measured house too cold; is any room measured | `cold_watch.py`; `notifier.cold_gap` |
| which input is silent | `input_problems`, `measured_beside_floor`, `weather_forecast_stale_hours` |
| does a plan speak for now; how old may it be | `entity.has_plan`; `plan_stale_limit_minutes` |
| is the house learned; can it be | `house_heat_loss_learned`; `probe_install` |
| **which of these is the line** | **new, pure** `all_well.py`: `facts(...)`, `line(Facts)`, `figures(...)` |
| **the sentence** | `entity.sensor.all_well.state` in the translations, nowhere else |

The sensor only asks and publishes: no payload key, nothing stored, no gate, since after a failed update it has to say `cannot_see`. It writes on each update, when a notice changes, and every 10 min: a cycle that hangs sends no update.

## A year, counted

`spike/replay.py`: 72 houses (6 buildings, 3 climates; one room sensor, listed rooms, two floors, none), the production cold watch and age limits, a restart every two weeks; 288 faults of 2 to 8 days, 1,693 faulty days. A day is wrong when the line was wrong for an hour of it. "Notices only" is the least that could be built: a line made of the notices that are up.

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

**Three faults stay unseen because nobody measures them today.** With the tank under the cold watch too (floor 40 °C) 1,018 falls to 355 and 1,682 to 362; with the second floor too, 444 to 226. Commit 3 does that in the watch's own modules. The line says "too cold" with the alarm, not sooner: the best sooner rule gains 1.6 h and calls 21 healthy days cold (`spike/sooner.out`).

## Every kind of house

`spike/kinds.out`: one zone, listed rooms, two floors measured or modelled, three zone groups, no room sensor, no switch, no meter, no hot water, buffer tank, wood furnace, valve manual, read or written, a pump kept off most of the day; each in the five modes, away, in the first weeks, just started. **None of the 120 healthy cases asks anything of the owner.** Comfort and Boost make no plan and never read `no_plan`. Without a meter nothing is being learned, and the line does not say so. Plan, payload, store and service calls stay byte for byte: the sensor only reads. The six `coord_*.json` goldens keep their `data`; their `sensors` gain one row, claimed.

## The card

The line stands first under the title, and in the dialog where the health pill was: a mark (ring, triangle, octagon: shape and word, never colour alone), `hass.formatEntityState`, the cause in words that have a home (the notice's title by `hass.localize`, the input's name from the Health page, the learner's days left) and the figures. A press opens Repairs or the Health page. No sensor, no line: the card never makes its own.

The score tile goes; the Health page shows the score, its breakdown always open. Five figures stay, the saving over two columns. The pill says what the pump does and loses its three words about the plan (planning, fallback, stale), a second judge of the plan's age; with the health pill's, 60 rows of card text go. At 390 px a sentence takes two lines at most, at 320 px three, in every language.

## Refused

- **A sentence the server writes into the state**: the server's language, units and clock instead of the reader's, as the plan narrative has today.
- **A line worked out in the card**: none on a phone or by voice.
- **Notices only**: wrong on nearly every day of seven kinds of fault above.
- **A wait before `cannot_see`**: a second clock beside the input's own, and "well" over a missing reading.
- **Hot water ready at the end of its next run**: a recorded plan has nine top-ups of 15 min; at 01:00 it read 01:45 over a tank of 54.6 °C.

## Tests that fail first

`spike/test_line.py`: 41 rules, 44 mutants, none alive. In the suite: every key of `issues` has a word and each `act_now` row reads `too_cold` or `act_now`; states equal the translations in six languages; the line after a failed update, in a hung cycle, after a restart with a fault standing, after Ignore between cycles; the goldens with and without the sensor, equal but for its row. Card: `tests/card.mjs` and `tests/card_browser.mjs` name the score tile and the pills (`git grep -n 'optimization_score\|pill_planning\|health.pill'`).

## Commits

1. `issues.standing`; the column in `messages.py`; their tests.
2. `all_well.py`, its tests and closure.
3. The cold watch on each other measured zone and the tank: notices `zone_cold` and `hot_water_cold`, urgency `look`. Only if a healthy year with the production planner raises none, the tank against the floor in force that hour; else the row is left out and the limit documented.
4. The sensor, texts, icons, goldens claimed, the count in `docs/architecture.md`. `sensor.py` is over the module limit, so its new lines are paid by moving the sensor-gap helpers to `topology.py`, beside `rank_sensor_gaps`, which they feed (being measured).
5. The card: the line, the score to Health, five figures; `docs/dashboard-card.md`, `README.md`.
6. The pill's three words and the health pill go.

## On updating

One new sensor, on by default; the line first on the card; the score on the Health page. No other entity, id, history or setting changes. After a restart the line reads `starting` until the first plan, unless a notice stands.

## Needs

- R13-MESSAGE-PATH merges first, then R13-SEAM-ENTITIES (`has_plan`) and R13-CARD-HOUSE. R13-HONEST-SAVING rounds the saving while the house is learned.
- Planner: a place for this group in the order of `messages.py`, `issues.py`, `notifier.py`, `strings.json`, `icons.json` and `topology.py`.
- A group that adds a state of the house (a pause, a safe stop) adds its row and sentence here.

## Limits

Nobody judges a house that is too warm. Without a room and a tank sensor a stopped pump is not seen. If the integration cannot start there is no sensor and no line.
