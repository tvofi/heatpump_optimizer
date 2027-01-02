# Found in the design of R13-ALL-WELL (read at f42d3fac787c), newest list 01:12Z

## Read this first

13. **A healthy house without a tank thermometer reads "Something needs a look." for good.** Who: every house with hot water, disinfection on (the default) and no tank sensor, the probe that a comment in `sensor.py` says most installs never configure. There each disinfection cycle ends in `judge(probe=False)` and the notice `dhw_legionella_unverified`: persistent, and cleared only by a cycle observed at temperature, which needs the sensor, or by turning disinfection off. `SAYS` does not name it, so it reads `look`, above `room_not_measured`, `away`, `learning` and `well`. Run on production `running_cycle.judge` and the designed `line`. The 120 healthy cases cannot show it, because the only notice they are given is the one of the cold gap (`kinds.py` 61): "none asks anything of the owner" is put in there, not found. Change: no word for it, as for `cold_unwatched`, which is the same kind of message. And `kinds.py` gets, for each kind of house, the notices production leaves standing in a healthy one, with a kind "hot water, no tank sensor". 40 of 92 notices read `look` without being named in the table.


Each point: who meets it, where, what happens, the smallest change. "Proven" names how. Still reading: the sibling designs, solar at night, houses without a meter.

## 1. Ignore cannot end a red line (a kind of house gets worse). Proven on your `line` and the production code
`line`: `if not ignored or word in ("too_cold", "act_now", "no_plan")`. Two `act_now` notices can stand for months in a house where nothing is wrong:
- **A reversible pump that cools in summer on purpose.** `supply_hold.note_cooling` raises `pump_mode_cooling` the first time the plan asks the switch on (a hot-water run is enough) and clears it only when the mode leaves cooling. Its own text says "Cooling is left to you".
- **A replaced disinfection switch.** `dhw_disinfection_switch_lost` is persistent and ends only when the OLD entity reads a state again (`disinfection.recover`). An owner who did all its text asks for has only Ignore.
Both, ignored: `act_now`, "Something needs you now.", in red, for the whole summer or for good. Today Ignore ends them everywhere.
**Change:** Ignore silences every notice. Only `too_cold` stays over it: it is a measurement that holds now. `no_plan` needs no exception either, it is the fact `planned`, not the notice. Two tests: both ids ignored read `well`, not ignored `act_now`.

## 2. "All is well." at 12 degrees, for good. Proven: 672 of 672 cycles
Off windows of 2 h in 6 or 1 h in 4, pump dead, room 12.0 under a floor of 20.0, 14 days through the production `cold_watch.step`: the alarm never stands, and the line says "All is well." The owner of that fact already knows: `notifier.cold_gap` answers `cold_unwatched_windows`. Your table makes it "changes nothing", and `measured` asks for `cold_unwatched` only. `kinds.py` misses it because its "pump off most of the day" is 05:00-23:00, which leaves 6 h open: `cold_gap` is None there.
**Change:** the calm row holds whenever `cold_gap(config)` is not None, whatever the reason. Put the two window sets above in `kinds.py`.

## 3. "The room temperature is not measured", to an owner who listed the room sensors. Proven with `cold_gap`
Two floors, room sensors listed, no single indoor sensor: `cold_gap` is `cold_unwatched`, so the line says the room is not measured. It is; the alarm does not use the list there.
**Change, one with point 2:** one sentence true of all three causes, for example "No fault seen. A cold house would not be noticed.", with the notice `cold_unwatched` as the cause: its title and text carry the reason and the remedy. Then `measured: None` goes, and `cold_gap` is the one owner.

## 4. Raw words on the card: `update` and `room`. Proven by reading
`because` of a failed or hung update is `("update",)`, of silent listed rooms `("room",)`. The card falls back to the raw word (`healthInputLabel(b.input) || b.input`) and there is no `health.input_update` and no `health.input_room`: the owner reads "update" in all six languages. The sentence is wrong there too: after a failed update no reading is missing.
**Change:** no cause for an update (or its own words), and the silent rooms by name.

## 5. "A voice assistant says the same words, each in its reader's language": it does not. Proven in the sources of Home Assistant 2026.12 and its intents 2026.12.1
Assist answers `{{ slots.name }} is {{ state.state_with_unit }}` in English, Swedish and German, and `state_with_unit` is the raw state. It says "House Status is too_cold". A phone message made with a template has the server's language at best (`state_translated`). The claim carries two of your refusals ("none on a phone or by voice").
**Change:** claim the dashboard and the app only; or say what voice gets and try it in a real core.

## 6. Commit 3 is a new alarm, not the line
`zone_cold` and `hot_water_cold` are named by no finding, by neither the brief nor ADR-R13-011. They reverse a ruling of the approved message path: "the lower floor and single rooms are not watched: a room closed by choice is no fault", "the other zones one by one are not watched". As notices of urgency `look` they also go to the phone. And they break this note's own null control: "nothing stored", "the sensor only reads", "store ... byte for byte".
**Change:** take the commit out, keep its figures, and hand it on as a proposal of its own; name the three unseen faults under Limits.

## 7. Small
- `stat_kind: all_well`: the card never reads `stat_kind`, it finds a sensor by the end of its id; `tests/entities.py` pins that family at four sensors with one category. Leave it out.
- `because` must carry the text's key, not the id: `price_feed_stale` stands with the text `price_feed_stale_http_status`, a lost switch with its entity in the id. `issues.up_now` gives id -> (key, placeholders) today and drops ignored ones; `standing` with id -> ignored does not exist there, so say which commit of yours adds it.
## Second part, read against `27e9a17063cd`

Points 1 to 6 and the first half of 7 still hold there. 1 and 2 were run again on the new `facts` and `line`: ignored `pump_mode_cooling` reads "Something needs you now."; Off windows 2 h in 6 with the room at 12 C read "All is well.". `issues.standing` is now in commit 1, which answers that part of 7.

8. **Combi tank: "Hot water ready: now" while the tap gives 40.6 C.** New in this head. `figures` compares the tank with `data["dhw_min_temperature"]`, which is degrees at the TAP. A store with a coil or a station must be hotter: `store_temp_for_tap`, `store_short_of_tap` (`thermal_model.py` 2171, 2189) own that. Run on production `ThermalParameters`, minimum 45 C, coil preset 0.85 (needs 51.2 C): tank 46 C, figure `now`, truly ready 3 h later; tank 50 C, tap 44.0 C, truly 2 h 15 min later. A tank of its own is right. Change: the caller passes the store temperature the tap needs, asked of the owner. The same trap waits in commit 3 ("the tank against the floor"). Add the figure for a combi tank to `kinds.py`.
9. **A solar house reads amber every night.** An inverter that goes `unavailable` after dark is a row of `input_problems` in every cycle (`quiet` is for stale values only), so the line says "Cannot see everything: a reading is missing or too old." from dusk to dawn in a healthy house. The same for a COP sensor that is `unknown` while the compressor rests (`read_cop`, each cycle). Run on production `InputReader` and `record_secondary`; a meter that rests at 0 W reads well. The pill says "1 input problem" there today; the line makes it the first sentence and the state on the phone. Change: the owner decides, not the line: `InputHealth` holds the production slot quiet while the sun is down and the COP slot while the pump rests. Name it under Needs (`inputs.py`) and add both houses to `kinds.py`.
10. **The payment moves code a sibling then deletes.** The sketch moves `_GapTerms`, `_gap_probe_terms`, `_gap_energy_rate`, `_numeric_samples` into `topology.py`, renamed, beside `rank_sensor_gaps`. R13-INPUT-RANKING (`7cec675c63`, line 44) deletes these and `rank_sensor_gaps`. `HOT-FILES.md` puts this group first in `sensor.py`, so the payment holds here (a first version of this point said the plan gives no order: that was wrong). But the sibling names and counts them where they stand today. Change: an item to R13-INPUT-RANKING with the new place and names, or a payment that stays.
11. **What the line says in a pause.** R13-PAUSE answers `mode` Off for its whole length, so it reads "The optimizer is off." with no time. True, and no reason to wait. But "a group that adds a state adds its row" is owed by nobody: the notes of R13-PAUSE, R13-SAFE-STOP and R13-THERMOSTAT do not name it. Change: say "a pause reads as Off", and give the time to R13-PAUSE as an item.
12. Small. "Without a meter nothing is being learned" is not so: PLAN.md and the documentation say such a house keeps learning from the power of the plan. Leaving out `learning` there is right, because the scale cannot be observed; say that. R13-FIRST-HOUR counts on this line for missing prices, but a setup that waits for prices has no sensor. `issues.described` is in the sketch and in no commit.
