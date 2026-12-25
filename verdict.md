Fix review: merge 9a4a86d05fd8d24143f2c5deebc6247d544ab89b
pending-ci: gate

Round 1. Group R12-OWNER-COMBI-LAYERED, part 0, text only: one help string in `strings.json` and six catalogues, one row of `docs/configuration.md`. Diff read against 659aa761a9; no code, option, default, version, claim, budget or golden file is in it. It merges cleanly with `origin/main`. `strings.json` and `en.json` are byte-equal.

## Is the text true

- **Rooms.** `ciproxy/job-d12-layered-e404079a`: with the combi option, rooms are 156 and 257 K·h under the minimum on the two separated stores (mean probe), against 0.5 and 2.9 as two tanks. "Can get too cold" is right: where the pump turns a refused hot-water step into room heating, the option leaves 0.0.
- **Less separated stores.** `ciproxy/job-d12-layered2-e404079a` (its FAIL is a wrapper verdict; its table says 30 of 30 COMPLETE): gaps of 3.5 and 7.0 K keep 0.00 K·h cold with the option; two tanks miss 0.56 and 0.37 kWh of hot water against 0.18 and 0.00. The docs' "a little less hot water" is what was measured.
- **The edge.** The finder's runs hold nothing between 7 and about 16 K. "Clearly warmer (usually by more than 10 degrees)" states no exact edge. I ran the finder's harness in that range (below): two tanks were better at both added stores. The wording is supported.
- **Design verdict.** It approves the shape (hot water above, buffer below), and the design leaves a hand-made two-tank house as it is. Its `revise` points concern the build, not this advice.

## Runs of this review

Finder's `live.py`, `plant.py`, `layered.sh` unchanged, tree e404079a (v11.2.0), 36 h, starts 0 and 12, sums over both starts, plus one null life with moved prices per arm. House rows are the harness's own; "valve", "240 L" and the two stir values are my settings. 42 lives of 42, 0 failed. `option` is the mean-probe arm.

| Store | Plan | cold rooms, K·h | hot water missed, kWh | money, end heat priced | null | gap, K |
|---|---|---|---|---|---|---|
| coil 21 K, throttling valve, lower 125 L | two tanks | 0.00 | 0.00 | 72.9 | 1.8 | 17.2 |
| coil 21 K, throttling valve, lower 240 L | two tanks | 0.12 | 0.00 | 73.0 | 0.6 | 17.2 |
| coil, stir 0.006 | option / two tanks | 28.27 / 0.00 | 0.00 / 0.00 | 142.1 / 98.4 | 2.8 / 1.2 | 20.4 / 13.8 |
| coil, stir 0.015 | option / two tanks | 0.00 / 0.00 | 0.00 / 0.00 | 154.8 / 109.0 | 0.6 / 0.8 | 16.2 / 9.0 |
| radiators | option / two tanks | 264.05 / 7.50 | 0.00 / 0.00 | 108.7 / 92.2 | 1.0 / 1.2 | 22.6 / 12.7 |
| tank in tank | option / two tanks | 137.68 / 1.10 | 0.90 / 0.66 | 113.8 / 75.4 | 1.4 / 0.1 | 23.7 / 17.3 |
| tank in tank, valve, 240 L | two tanks | 0.18 | 0.66 | 73.6 | 0.1 | 16.8 |
| fresh-water station | option / two tanks | 142.64 / 1.36 | 0.19 / 0.21 | 115.9 / 74.2 | 1.0 / 0.1 | 24.0 / 17.1 |
| fresh-water station, valve, 240 L | two tanks | 0.26 | 0.20 | 71.9 | 0.3 | 17.3 |

The gap depends on which plan runs, so the same store shows two. The station's 0.02 kWh more missed water is the one figure not in favour of two tanks; the null control records its spread in money only, so I cannot say whether it is noise. Rooms and money decide that row by a wide margin.

## Combination matrix

No behaviour changes, so every D12 row is byte-identical before and after by construction; the solver matrix was not re-run. The question here is whom the advice reaches.

| Install | Advice | Evidence |
|---|---|---|
| coil, tank in tank, station; separated | two tanks | rows above and the finder's |
| throttling valve (the option requires one) or none | two tanks | rows above; the finder's have none |
| lower part of 100 L and more | two tanks | 125 and 240 L above; under 100 L not run (see 3) |
| floor heating, radiators | two tanks | rows above |
| mixed or slightly separated store | keeps the option | the finder's 0, 3 and 6 K stores |
| wood coil, or under 100 L | the option is refused already | `combi_tank_active` needs the store and no wood coil; text unchanged on it |
| one probe | see 2 | the sensors are optional in the form |
| 4-way two-tank layout, cooling, several circuits, solar | same words as today for a store in two sections | no row run; the text neither adds nor removes a setting there |
| no combi store | sees nothing new | null: help text of an option that is off |

## What was removed

The two-probe average and the 24.8 K example advised a separated store to use the option, which the finding contradicts. A mixed-store user loses nothing measured: at 3 and 6 K a top probe alone gave the same cold rooms (0.00) and the same missed water (0.19 and 0.00 kWh) as the mean of two probes. "Middle well" stays in both places. No other page carries the removed advice.

## Languages

All six say the same: for a mixed store; the separated one or the one with a buffer section below, as two tanks; option off; upper part hot water, lower part buffer; own volume and sensor. "More than 10 degrees" and "usually" are in each. The words for "clearly warmer" match the question the design proposes. I read them as a non-native reader.

## Checks

- Mutation: none applicable; no code line, and no test reads these sentences.
- `structure.py` passed. In `doc_claims.py` the checks of this docs row passed, but the script, `entities.py` and `golden.py` hit my 220 s limit and did not finish, so no result of theirs is claimed. The body reports one `golden.py` failure inside its gate run that was not diagnosed; text cannot move a plan, and CI's gate decides it.
- Red history was not read here (boxlint).
- Body head equals the reviewed head.

## Findings, all notes

1. Note: wording: German "getrennter Kombispeicher" shares its adjective with "getrennter Warmwasserspeicher" (a tank standing apart) earlier in the same help. The clause after it ("oben deutlich wärmer als unten") gives the meaning, so the instruction is still right. "Geschichtet" would be clearer when the setting gets its words.
   Carry: R12-OWNER-COMBI-LAYERED
2. Note: wording: "each with its own volume and temperature sensor" does not say what a house with one probe does. The form accepts one; the design says a lone top probe is the hot-water one. Say so with the setting.
   Carry: R12-OWNER-COMBI-LAYERED
3. Note: missing-hint: as two tanks, "Hot water temperature you need" is a tank temperature, not a tap temperature, and the weekly disinfection cycle, which the option skips for up to 3 L of drinking water, runs when enabled. Neither text says it. All rows above used a 45 °C minimum and a 0.96 exchanger; a weaker one, and a lower part under 100 L, are not measured.
   Carry: R12-OWNER-COMBI-LAYERED

RESULT head=9a4a86d05fd8d24143f2c5deebc6247d544ab89b verdict=merge lives=42 failed=0 notes=3
