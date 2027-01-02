# Found in the design of R13-ALL-WELL (read at f42d3fac787c), newest list 01:12Z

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
