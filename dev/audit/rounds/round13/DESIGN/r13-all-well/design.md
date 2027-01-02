# R13-ALL-WELL: one line that says how the house is

Base `b5d3054f28` of `handoff-wip/r13-message-path-wip` (approved design `da1a06c1d6`). Gates read at `9c4d8447c6` of `handoff-wip/r13-seam-entities-wip`, the card at `4fca91e5d5` of `handoff-wip/r13-card-helpers`. Design only: prototypes, tests and their output in `spike/`, pictures in `pictures/`. ADR-R13-011.

## The line

One enum sensor, "House Status". Its state is the first row that holds. Its sentence is that state's translation, so the card, a phone and a voice assistant say the same words, each in its reader's language.

| state | holds when | English (six languages in `spike/texts.json`) |
|---|---|---|
| `too_cold` | the cold alarm stands | The house is too cold. Check the heat pump. |
| `act_now` | another notice of urgency `act_now` stands | Something needs you now. |
| `off` | mode Off | The optimizer is off. The heat pump runs on its own. |
| `cannot_see` | the last update failed, or is older than a plan may be | Cannot see everything: a reading is missing or too old. |
| `starting` | no plan yet since the start | Making the plan. Until then the heat pump runs on its own. |
| `no_plan` | Automatic or Economy, no plan in force | No plan in force. The heat pump runs on its own. |
| `cannot_see` | an input or every listed room gives no usable reading, the forecast was not fetched, prices are old | as above |
| `look` | another notice stands | Something needs a look. |
| `room_not_measured` | no room reading is chosen | No fault seen. The room temperature is not measured. |
| `away`, `learning`, `well` | away; the heat loss is not measured yet; else | All is well. Kept cooler while you are away. / Still learning your house. / (no more) |

Red: the first two. Amber: `no_plan`, `cannot_see`, `look`. The rest is calm. Ignoring a notice silences a `look` or a `cannot_see`, never the first two or `no_plan`. Questions about the settings change nothing. Where no meter can measure the heat loss, nothing is being learned and the line does not say so (the Health page's rule, `probe_install`).

## Owners

| fact | owner; read here, never judged again |
|---|---|
| which notices stand, which are ignored | `issues.standing(hass, entry_id)`, R13-MESSAGE-PATH |
| what a notice makes of the line | `messages.py`: **one new column** beside urgency and group |
| is the measured house too cold | `cold_watch.py`, its state in `notifier.py` |
| which input gives no reading | `InputHealth` (`input_problems`), `measured_beside_floor`, `weather_forecast_stale_hours` |
| does a plan speak for now; how old may it be | `entity.has_plan`; `plan_stale_limit_minutes` |
| is the house learned, how long is left | `house_loss_converged`; `learner_progress["house"]` |
| **which of these is the line** | **new, pure** `all_well.py`: `line(Facts) -> Line(state, because)` |
| **the sentence** | `entity.sensor.all_well.state` in the translations, nowhere else |
| what the pump does now | the card's pill and the line under the house, as before |

The sensor collects `Facts`, calls `line`, and publishes the state with `stat_kind: all_well`; `because`, up to five of `{notice, placeholders}` or `{input}`; and from a plan in force only `next_day: [low, high]` °C, `hot_water_ready` (the end of the next hot-water run) and `heating_next` (a time, or `resting`). No payload key, nothing stored.

It has no gate and stays available after a failed update, which is when it must say `cannot_see`. It writes on each update, on `repairs_issue_registry_updated` (a notice ignored between cycles) and on a 10 min timer of its own: a cycle that hangs sends no update.

## A year, counted

`spike/replay.py`: 72 houses (6 buildings, 3 climates; one room sensor, listed rooms, two floors, none), the production cold watch and age limits, 30 min cycles, a restart every two weeks. Four faults a house-year of 2 to 8 days: 288 faults, 1,693 faulty days. A day is wrong when the line was wrong for an hour of it. "Notices only", the smallest thing that could be built, is a line made of the notices that are up.

| year | wrong days | notices only | first said after, h: half, nine in ten |
|---|---|---|---|
| healthy, 26,280 days | **0** | 0 | |
| healthy, each sensor drops out 26 times | **0**; `cannot_see`, rightly, on 2,644 | 0 | |
| pump reports a fault, also with a restart a day; left in cooling; disinfection switch lost; prices gone | 0 | 0 | 0.5, 0.5 |
| forecast gone; tank sensor gone; update fails | 0 | 1,682 each | 0, 0 |
| room sensor gone (1,289 days: houses that have one) | 0 | 1,280 | 0, 0 |
| room sensor silent, last value kept | 252 | 1,280 | 6.5, 6.5: its age limit |
| outdoor sensor silent; cycle hangs; solver fails | 311; 293; 288 | 1,682; 1,682; 288 | 3.5; 2; 1.5: their limits |
| pump stops, no signal says so | **1,018** | 1,018 | 18, 63; 112 of 288 never |
| the same, its notice ignored | 1,018 | 1,682 | 18, 63 |
| hot water never heated | **1,682** | 1,682 | never |
| second floor gets no heat (446 days) | **444** | 444 | never |
| room sensor stuck, still reports | 1,675 | 1,675 | nobody can see it |

**Three faults stay unseen because nobody measures them today.** The cold watch fed with the tank too (floor 40 °C) cuts 1,018 to 355 and 1,682 to 362; fed with the second floor too, 444 to 226. Commit 3 does that, in the watch's own modules.

The line says "too cold" with the alarm, not sooner: the best sooner rule (1.5 K under for 4 h) gains 1.6 h and calls 21 healthy days cold (`spike/sooner.out`).

## Every kind of house

`spike/kinds.out`: one zone, listed rooms, two floors measured or modelled, no room sensor, no switch, no meter, no hot water, buffer tank, wood furnace, valve manual, read or written, a pump kept off most of the day; each in the five modes, away, in the first weeks, just started. **None of the 120 healthy cases asks anything of the owner.** Comfort and Boost make no plan and never read `no_plan`. Without a room sensor every mode but Off reads `room_not_measured`.

Plan, payload, store and service calls stay byte for byte: the sensor only reads. The `data` of the six `coord_*.json` goldens must not change; their `sensors` gain one row, claimed.

## The card

The line stands first under the title, and in the dialog where the health pill was: `hass.formatEntityState`, a mark (ring, triangle, octagon: shape and word, never colour alone), and the cause in words that have a home: the notice's title by `hass.localize` (the `issues` texts load beside `exceptions`), the input's name from the Health page's table, the learner's phase and days left from `learnerPhase`. The figures' labels are the attributes' translated names. A press opens Repairs (administrators) or the Health page. Sensor missing or disabled: no line; the card never makes its own.

The score tile goes; the Health page shows the score with its breakdown always open. Five figures stay, the saving over two columns. The pill keeps what the pump does and loses its three words about the plan (planning, fallback, stale); with the health pill's, 60 rows of card text go. At 390 px a sentence takes two lines at most, at 320 px three, in every language.

## Refused

- **A sentence written by the server into the state**: the server's language, units and clock instead of the reader's; the plan narrative has that fault today.
- **A line worked out in the card**: none on a phone or by voice, and staleness judged a second time, as `planAge` does today.
- **Notices only**: wrong on nearly every day of seven kinds of fault above.
- **A wait before `cannot_see`**: a second clock beside the input's own, and "well" over a missing reading.
- **A score or a yes/no in front**: neither says what to do.

## Tests that fail first

`spike/test_line.py`: 22 rules; 23 mutants of `line` and its table, none alive. In the suite: every key of `issues` has a word, each `act_now` row reads `too_cold` or `act_now`; states equal the translations in six languages; the line after a failed update, in a hung cycle, after a restart with a fault standing, after Ignore between cycles; the goldens with and without the sensor, equal but for its row. Card: `tests/card.mjs` 3301, 7331-7420, 14150-14189, 17314 and `tests/card_browser.mjs` 588, 4395 name the score tile and the pills.

## Commits

1. `messages.py`: the column and its test.
2. `all_well.py`, its tests and closure.
3. The cold watch also for each other measured zone and the tank: notices `zone_cold` and `hot_water_cold`, urgency `look`. Entry condition: a healthy year with the production planner, the tank against the floor in force that hour, raises none; else the row is left out and the limit is documented.
4. The sensor, texts and icons, goldens claimed, the count in `docs/architecture.md`. `sensor.py` is over the module limit, so its 45 lines are paid by moving the sensor-gap helpers (103 lines) to `topology.py`, beside `rank_sensor_gaps`, which they feed. No budget is raised.
5. The card: the line, the score to Health, five figures; `docs/dashboard-card.md`, `README.md`.
6. The pill's three words and the health pill go.

## On updating

One new sensor, on by default; the line first on the card; the score on the Health page. No other entity, id, history or setting changes. After a restart the line reads `starting` until the first plan, unless something stood before it.

## Needs

- R13-MESSAGE-PATH: `standing` gives id -> ignored, with what stood before a restart until it is judged again (`Outbox.told`, `SETTLE_S`).
- Planner: a place for this group in the order of `messages.py`, `notifier.py`, `strings.json`, `icons.json` and `topology.py`.
- R13-HONEST-SAVING rounds the saving while the house is learned. R13-CARD-HOUSE merges first.
- A group that adds a state of the house (a pause, a safe stop) adds its row and sentence here.

## Limits

A stuck sensor that still reports reads as well. Too warm is judged by nobody. With neither a room nor a tank sensor a stopped pump is not seen. If the integration cannot start there is no sensor and no line.
