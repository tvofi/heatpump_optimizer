INCOMPLETE

Base: origin/main 9fdad610b6. Issues #4742 with #3748 (an old value taken as current) and #4751 (a restore over newer state).
All eight member issues are closed and merged; what follows is what is still live beside them.
Patches: refs/heads/handoff-wip/prework-r13-stale-and-restore, one commit per NOW row, on origin/main: ab997709 (row 2), 576d005f (row 1).
Harnesses: `harnesses/`, run from a checkout root: `python3 <harness> [arm]`. The first half-hour's walk was at 5f85c2f1; every place named here was read again at the base.

## Rows

| # | sort | instance | what a user gets | set-ups, how often |
|---|---|---|---|---|
| 1 | NOW, high | `coordinator.py` `_weather_series`: a held forecast is planned on for ever after its last row | too little heat planned in a cold spell (or too much in a mild one) | every house; when the weather feed stays down longer than its forecast reaches (about two days), or its entity is renamed or removed |
| 2 | NOW, medium | `coordinator.py` `async_set_mode`: Off, resuming late, overwrites a newer choice, also in the store | the optimizer stays Off though Auto was chosen last, until someone notices | houses with something to restore (power switch, set-points, frequency, valve, heat curve); two choices within the device's answer time |
| 3 | PLAN, high for the houses it hits | `inputs.py` `source_polls` / `age_limit_for`: a meter whose every report differs has no age limit | house power frozen for ever; with a high last value the plan sees no solar surplus | house meter with PV measured; pump meter, COP, supply and return, flow and 14 more slots by the same table; when the source dies without turning unavailable |
| 4 | PLAN, medium | the weather feed: no notice, and no stand-in temperature without an outdoor thermometer | row 1's error remains in houses with no outdoor thermometer; nobody is told | as row 1, no outdoor thermometer |
| 5 | PLAN, low to medium | `coordinator.py` start-up: the first full cycle does not wait for the stored mode, manual plan, ledger, accuracy, energy totals | a first solve under Auto in a house stored Off | a restart where a store answers later than the light refresh takes |
| 6 | LOW | `arbiter_record.py` `load_record` marks the record loaded before it is read; a release in those milliseconds sees none of the user's own night settings | none seen | `record_race.py`: 1, null 0 |
| 7 | LOW | `coordinator.py` `_async_rewrite_entry`: settings read before the unload are written after it; an options save during a factory reset or its undo is lost | one save, inside a reset | by reading |
| 8 | LOW | `coordinator.py` `_dhw_temperature` is held in the payload when the tank sensor dies (54.0 after 30 h; the planner uses 43.7) | none seen: its sensor and climate attribute carry `reading_ok` false, and disinfection and learning do not read it | `dhw_shown.py` |
| 9 | LOW | `coordinator.py` `_current_humidity`: nearest row, however old | defrost estimate only | seen in `forecast_aged.py` (95 % after 60 h) |
| 10 | LOW | `coordinator.py` ECL110 readback: the last MQTT message has no age | a stale figure; the command itself is sent again with each solve | by reading |
| 11 | LOW | `emitters.py` fan flags have no row in either age table | a dead fan flag keeps its last word | by reading |

No instance, by a stated rule and left alone: the fault flag, room-source flags, hybrid availability and the disinfection switch are read without a limit on purpose
(`fault_hold.py`, `room_source.py` with its 12 h bound, `hybrid_source.py`, `disinfection.py`). A lost indoor sensor falls back to the plan's own room temperature
without a bound (`house_level`); it is reported as an input problem. Not measured here.
A solve that finishes after a boost, away or settings change is issue #3768's, not repeated here.

## Row 1: an expired forecast (NOW, #4742)

Reproducer, main: the feed fails after a 48 h forecast that ended at +4 C; it is now -12 C.

| | planned outdoor at 0 / 6 / 12 / 23 h | mean planned power |
|---|---|---|
| main, thermometer reads -12 | -12.0 / -1.9 / 1.8 / 3.7 | 0.95 kW |
| patched | -12.0 / -12.0 / -12.0 / -12.0 | 2.35 kW |
| null: the feed 1 h old | -12.0 throughout | 2.51 kW, same with and without the patch |
| main, no thermometer | 4.0 throughout | 0.48 kW |

`forecast_aged.py`, `forecast_plan.py`. One real solve each, not a house run in time: later cycles start again from the measured room, so the room falls
less than one plan suggests. How cold it gets was not measured.
Repair: the test a fetched reply already meets (`covering_forecast_row`; a reply that ends before now is refused) is put to the held list at the plan's
first step. Past it the plan stands on current conditions, the rule the product already has for no forecast. 3 lines replaced, no net growth.
A first version failed on a horizon of no steps (`features_cycle.py` found it); the pushed one falls back to the plan's start there.
Set-ups (`forecast_lived.py`): while the forecast covers the start nothing changes. With a thermometer the plan takes the measured temperature. Without one the
temperature is the same as today's; the expired row's wind and rain are dropped (4 m/s to 0), so there the plan asks for no more heat than today, possibly slightly less. Open-Meteo sun, humidity and snow are laid on afterwards as before.
Test: `tests/features_inputs.py`, two checks. Mutation proof: with the old condition 1 of 388 fails, the null stays green; patched 388 of 388.

- Module and seam: `coordinator.py`, forecast assembly (`_weather_series`).
- What could rewrite it: a move of the forecast assembly out of the coordinator. No R13 group names it; R12-ONE-ENGINE and R12-NZONE-CYCLE-SURFACE list `coordinator.py`, but their briefs do not name this function. Objective function work reads the arrays, not this test.
- Rework: 0 to 3 lines, which move with the function. The test calls `_weather_series` and would need its new name; the reproducer's figures stay valid.
- Recommendation: merge now.

## Row 2: the last mode chosen is lost (NOW, #4751)

Reproducer, main: `mode_overlap.py` reads last_choice_lost=1, by method and by the `set_mode` action (`--service`); null (the switch answers at once) 0; nothing armed (`--reverse`) 0. Patched: 0 in all four.
The climate card alone, or the switch alone, cannot do it: Home Assistant runs one call at a time there. The `set_mode` action, or two of the three together, can.
Repair: the mode is set before the wait and the restore is told the mode it leaves. 2 lines changed, none added.
A restore under mode Off already happens today: `async_cycle` retries failed ones that way.
Test: `tests/features_actuation.py`, two checks. Mutation proof: with the old order 1 of 742 fails, the null stays green.

- Module and seam: `coordinator.py`, `async_set_mode`, calling `off_restore.async_mode_change`.
- What could rewrite it: a move of the mode's state out of the coordinator; R12-NZONE-CYCLE-SURFACE lists `coordinator.py` and `off_restore.py`, without naming this. No objective function work touches it.
- Rework: 0 to 2 lines. The test goes through `async_set_mode` and stays.
- Recommendation: merge now.

Attack on both rows: neither adds a rule, a constant, a state or a budget; each applies a rule the product already has. A shared "restored" or "covers now" rule from
the planner would absorb them, not undo them. `tests/structure.py` passes; architecture score against main: dS +0.0000 NULL (read on row 2's commit alone and on both together).

## Row 3: a dead meter that was never seen repeating (PLAN)

`noisy_meter.py`: 1000 different readings a minute apart, then 24 h of silence. House power, pump power, COP and supply temperature are accepted as current with no limit; indoor, outdoor and PV production are refused.
Null, one repeated value first: all refused. `meter_effect.py`: a house meter dead at 6.4 kW is planned as 6.4 kW, solar surplus 0.00 kW and no input problem reported; null 2.96 kW and reported.
Cause: Home Assistant shows a repeat only when a value recurs; a noisy meter never recurs, so it is taken for one that reports on change, which has no limit. What was learned is in memory only and is lost at a restart.

Seams: `inputs.py` `source_polls`, `age_limit_for`, `_POLLING_SOURCES`; `const.py` `INPUT_ON_CHANGE_MAX_AGE_MINUTES` (20 slots without a limit); counter `tools/audit/classes/n_staleness.py`, whose table calls these quiet for ever.

| option | cost | risk |
|---|---|---|
| a. learn each source's longest normal silence, refuse past a multiple, and store it | a stored record and its field declaration, one rule for all slots; est. 60 to 100 lines | a meter at 0 W for a week after a busy month |
| b. a limit only while the last value is not a resting one (0 W may rest, 6.399 kW may not) | est. 10 to 20 lines, no store | a steady load on a meter that reports on change, the fault #2683 repaired |
| c. a setting per slot | six languages, forms, and the user must know | few would set it |

Advice: a. It needs a design, so nothing is patched. Order: before R12-CLASS-CLOSE-PRODUCT closes #4742 and #3748; R12-ONE-ENGINE lists `inputs.py`, so not beside it.

## Row 4: a dead weather feed is silent (PLAN)

One log line, a figure in diagnostics and `weather_forecast_stale_hours`; nothing under Repairs, and no reader in the plan. Without an outdoor thermometer the last known temperature stands for good (`forecast_plan.py --blind`: 0.48 kW against 2.51).
Options: a repair notice once the held forecast ends (six languages, est. 40 lines); Open-Meteo's temperature as a stand-in where that source is chosen (a new input to the solver); both. Advice: the notice first. Seams: `_weather_fetch_failed`, `issues.py`. After row 1.

## Row 5: the first cycle does not wait for the stores (PLAN)

`boot_mode.py`: with the store 1 s late the first full cycle starts a solve under Auto though Off is stored; null 0. No write to the pump was seen; by reading, a solve that ends after Off has landed is dropped (`solve_gate.mode_superseded`).
Only the boost, away and hybrid restore is awaited (`_async_first_refresh_light`). The ledger, accuracy and energy loads replace what a cycle booked before them (by reading).
Options: wait for every store once in the light refresh (est. 5 lines; a slow disk then delays set-up), or one shared gate for all restores, with the counter `n_restore_race.py` (17 seams today) reading it. Advice: the gate, with row 6 inside it. Order: with whichever group takes the store rules; R12-SIMPLIFY-P05 has `store.py`.

## Checks on 576d005f

Every script the scoped gate selects for this diff (34 run, 11 scoped out by its own rule), run one by one, three at a time, not as one `run.sh` call: all green but `entities.py`, which is still running.
`harness_headers.py`, which measures the machine, was not run. The mutation proofs are the two old conditions, not a mutation table run. No pull request, no review.
