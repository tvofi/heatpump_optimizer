equal

The production part of 4e4ed9286a changed no plan on the 47 rows run: `now` (dfbf802919) and `without` are equal bit for bit on all 47 (every field of the harness's plan line but `cpu`, four price variants each; equal-without.json).

Scope: the harness hands a settings mapping to the coordinator's own settings build and solves. It does not run the setup or options flows, the assistant, services, entry migration or the weather client, so a change in those cannot show in these rows. Part 5 is the answer for them.

## Trees
- now = dfbf802919299ce411797f86236c64797bddbb83
- without = now with `git diff 4e4ed9286a~1 4e4ed9286a -- custom_components` applied in reverse (--3way); 18 files differ from now. Local commit, not pushed.
- old = v11.3.5

Hunks left in (later work changed the same lines):
- assistant.py, `_validate_parsed_entry`, the "already stored" skip. Reaches a plan only through which suggestion is offered to be stored.
- config_flow.py, `_omit_unstored_defaults`, the DHW presence pair comparison. Reaches a plan only through what a setup form stores.
- To keep those two working, `const.same_setting` and its two imports were put back in `without`. Every module imports and no function reads a missing global.
- open_meteo.py is identical in now and without: later work had already restored the NaN guard.

## Part 1: rows
47 rows of extra.json (number | name | mark in the earlier compare.txt | coil = combi store with internal coil, the default combi type). Full list: rows.txt.

```
21 | extra minimal + pump outlet 55 C, combi, pins | tally WORSE | coil
22 | extra minimal + pump outlet 55 C, combi, away | coil
23 | extra minimal + pump outlet 55 C, combi, quiet hours | coil
24 | extra minimal + pump outlet 55 C, combi, grid fee | coil
25 | extra minimal + pump outlet 55 C, combi, learned leaky, pump worse | tally WORSE | coil
26 | extra minimal + pump outlet 55 C, combi, learned tight, pump better | coil
27 | extra minimal + pump outlet 55 C, combi, start price | coil
28 | extra minimal + pump outlet 55 C, combi, power tariff | coil
29 | extra minimal + pump outlet 55 C, combi, own solar | coil
30 | extra minimal + pump outlet 55 C, combi, two days | coil
37 | extra minimal + emitters radiators/floor, start price | compare WORSE
51 | extra two tank, pins | compare WORSE
55 | extra two tank, learned leaky, pump worse | compare WORSE
56 | extra two tank, learned tight, pump better | compare WORSE
57 | extra two tank, start price | compare WORSE
59 | extra two tank, own solar | compare WORSE
61 | extra two tank + wood coil, pins | compare WORSE
63 | extra two tank + wood coil, quiet hours | tally WORSE
64 | extra two tank + wood coil, grid fee | compare WORSE
65 | extra two tank + wood coil, learned leaky, pump worse | tally WORSE
66 | extra two tank + wood coil, learned tight, pump better | compare WORSE
67 | extra two tank + wood coil, start price | tally WORSE
68 | extra two tank + wood coil, power tariff | compare WORSE
69 | extra two tank + wood coil, own solar | compare WORSE
72 | extra two tank + tanks 3000/3000/1500 L, away | compare WORSE
73 | extra two tank + tanks 3000/3000/1500 L, quiet hours | compare WORSE
74 | extra two tank + tanks 3000/3000/1500 L, grid fee | compare WORSE
75 | extra two tank + tanks 3000/3000/1500 L, learned leaky, pump worse | compare WORSE
76 | extra two tank + tanks 3000/3000/1500 L, learned tight, pump better | compare WORSE
77 | extra two tank + tanks 3000/3000/1500 L, start price | compare WORSE
78 | extra two tank + tanks 3000/3000/1500 L, power tariff | compare WORSE
82 | extra two tank + valve smart_write, away | compare WORSE
83 | extra two tank + valve smart_write, quiet hours | tally WORSE
84 | extra two tank + valve smart_write, grid fee | compare WORSE
86 | extra two tank + valve smart_write, learned tight, pump better | compare WORSE
87 | extra two tank + valve smart_write, start price | compare WORSE
88 | extra two tank + valve smart_write, power tariff | compare WORSE
111 | extra valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True, pins | compare WORSE | coil
112 | extra valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True, away | compare WORSE | coil
113 | extra valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True, quiet hours | compare WORSE | coil
114 | extra valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True, grid fee | compare WORSE | coil
115 | extra valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True, learned leaky, pump worse | compare WORSE | coil
116 | extra valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True, learned tight, pump better | compare WORSE | coil
117 | extra valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True, start price | compare WORSE | coil
118 | extra valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True, power tariff | compare WORSE | coil
119 | extra valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True, own solar | compare WORSE | coil
120 | extra valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buffer=large/valve=True, two days | compare WORSE | coil
```

## Part 3: now against without
47 of 47 equal bit for bit, 0 differ, 0 incomplete, 0 errors. Cost, hot water missed and rooms under minimum therefore differ by 0 on every row. compare.py (compare-without.txt): 47 equal on the first day, 0 worse, 0 leaning.
The equality is not blind to price: in `now`, 45 of 47 rows give another space or hot-water plan under a one-in-a-million price move (variant 1 against 0).

## Part 4: now against v11.3.5 (information; many changes lie between them)
28 rows equal bit for bit, 19 differ. compare.py on the first day, v11.3.5 as main: 39 rows equal; 5 lean worse within the noise; 1 has a hard point in one price alone (row 111); 2 are HARD POINT WORSE, both combi internal coil:
- row 114 (grid fee): hot water missed 204.16 -> 208.37 K*h (null 2.40), while the number is better by 2.215 (null 0.645) and the bill 133.19 -> 129.56.
- row 120 (two days): hot water missed 227.38 -> 237.89 K*h (null 0.03), number worse by about 2.02.
Those coil rows miss about 170 to 240 K*h of hot water on both trees. Which commit moved rows 114 and 120 was not looked for. The clean-up is not it (part 3).

Values are medians over four price variants; (null) is the spread of v11.3.5 over its variants.

| # | row | plans | number v11.3.5 -> now (null) | money (null) | hot water missed K*h (null) | rooms under min K*h (null) | class |
|---|---|---|---|---|---|---|---|
| 21 | minimal + pump outlet 55 C, combi, pins | equal bit for bit | | | | | |
| 22 | minimal + pump outlet 55 C, combi, away | equal bit for bit | | | | | |
| 23 | minimal + pump outlet 55 C, combi, quiet hours | equal bit for bit | | | | | |
| 24 | minimal + pump outlet 55 C, combi, grid fee | equal bit for bit | | | | | |
| 25 | minimal + pump outlet 55 C, combi, learned leaky, pump worse | equal bit for bit | | | | | |
| 26 | minimal + pump outlet 55 C, combi, learned tight, pump better | equal bit for bit | | | | | |
| 27 | minimal + pump outlet 55 C, combi, start price | equal bit for bit | | | | | |
| 28 | minimal + pump outlet 55 C, combi, power tariff | equal bit for bit | | | | | |
| 29 | minimal + pump outlet 55 C, combi, own solar | equal bit for bit | | | | | |
| 30 | minimal + pump outlet 55 C, combi, two days | equal bit for bit | | | | | |
| 37 | minimal + emitters radiators/floor, start price | equal bit for bit | | | | | |
| 51 | two tank, pins | equal bit for bit | | | | | |
| 55 | two tank, learned leaky, pump worse | equal bit for bit | | | | | |
| 56 | two tank, learned tight, pump better | differ | 59.80 -> 59.80 (0.10) | 36.21 -> 36.28 (0.53) | 0.20 -> 0.20 (0.01) | 0.00 -> 0.00 (0.00) | equal |
| 57 | two tank, start price | equal bit for bit | | | | | |
| 59 | two tank, own solar | equal bit for bit | | | | | |
| 61 | two tank + wood coil, pins | equal bit for bit | | | | | |
| 63 | two tank + wood coil, quiet hours | equal bit for bit | | | | | |
| 64 | two tank + wood coil, grid fee | differ | 34.34 -> 34.34 (0.02) | 20.88 -> 21.01 (0.50) | 0.13 -> 0.13 (0.00) | 0.00 -> 0.00 (0.00) | equal |
| 65 | two tank + wood coil, learned leaky, pump worse | differ | 157.69 -> 157.84 (1.36) | 97.02 -> 94.77 (8.70) | 0.12 -> 0.12 (0.01) | 0.05 -> 0.05 (0.05) | LEANS WORSE, WITHIN THE NOISE |
| 66 | two tank + wood coil, learned tight, pump better | equal bit for bit | | | | | |
| 67 | two tank + wood coil, start price | differ | 64.55 -> 64.28 (0.65) | 28.82 -> 29.86 (2.33) | 0.12 -> 0.12 (0.01) | 0.05 -> 0.05 (0.05) | equal |
| 68 | two tank + wood coil, power tariff | equal bit for bit | | | | | |
| 69 | two tank + wood coil, own solar | differ | 78.49 -> 78.49 (0.16) | 64.83 -> 64.78 (0.36) | 0.09 -> 0.09 (0.11) | 0.04 -> 0.04 (0.00) | equal |
| 72 | two tank + tanks 3000/3000/1500 L, away | differ | 135.29 -> 135.29 (0.08) | 11.30 -> 11.30 (0.10) | 0.01 -> 0.01 (0.01) | 0.00 -> 0.00 (0.00) | equal |
| 73 | two tank + tanks 3000/3000/1500 L, quiet hours | equal bit for bit | | | | | |
| 74 | two tank + tanks 3000/3000/1500 L, grid fee | equal bit for bit | | | | | |
| 75 | two tank + tanks 3000/3000/1500 L, learned leaky, pump worse | equal bit for bit | | | | | |
| 76 | two tank + tanks 3000/3000/1500 L, learned tight, pump better | equal bit for bit | | | | | |
| 77 | two tank + tanks 3000/3000/1500 L, start price | equal bit for bit | | | | | |
| 78 | two tank + tanks 3000/3000/1500 L, power tariff | equal bit for bit | | | | | |
| 82 | two tank + valve smart_write, away | differ | 27.26 -> 27.26 (0.08) | 6.57 -> 6.57 (0.07) | 0.25 -> 0.25 (0.01) | 0.00 -> 0.00 (0.00) | equal |
| 83 | two tank + valve smart_write, quiet hours | equal bit for bit | | | | | |
| 84 | two tank + valve smart_write, grid fee | equal bit for bit | | | | | |
| 86 | two tank + valve smart_write, learned tight, pump better | equal bit for bit | | | | | |
| 87 | two tank + valve smart_write, start price | differ | 100.57 -> 99.81 (1.63) | 63.00 -> 62.53 (6.68) | 0.11 -> 0.11 (0.01) | 0.00 -> 0.00 (0.00) | equal |
| 88 | two tank + valve smart_write, power tariff | differ | 7.30 -> 7.30 (0.08) | 4.80 -> 4.80 (1.20) | 0.21 -> 0.21 (0.26) | 0.00 -> 0.00 (0.00) | equal |
| 111 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buff | differ | 3058.01 -> 2996.49 (45.51) | 17.86 -> 17.78 (1.03) | 186.72 -> 186.82 (1.79) | 0.00 -> 0.00 (0.00) | A HARD POINT IN ONE PRICE ALONE |
| 112 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buff | differ | 103.81 -> 103.32 (1.61) | 58.97 -> 58.53 (1.61) | 226.01 -> 225.88 (0.71) | 0.00 -> 0.00 (0.00) | equal |
| 113 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buff | differ | 53.64 -> 53.68 (0.30) | 44.02 -> 44.06 (0.39) | 202.49 -> 201.89 (1.90) | 0.00 -> 0.00 (0.00) | equal |
| 114 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buff | differ | 150.87 -> 148.66 (0.64) | 133.19 -> 129.56 (0.97) | 204.16 -> 208.37 (2.40) | 0.00 -> 0.00 (0.00) | HARD POINT WORSE |
| 115 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buff | differ | 1580.27 -> 1681.80 (635.80) | 29.25 -> 31.43 (6.58) | 176.62 -> 169.80 (18.53) | 0.00 -> 0.00 (0.00) | LEANS WORSE, WITHIN THE NOISE |
| 116 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buff | differ | 194.49 -> 197.29 (15.65) | 65.70 -> 65.11 (1.29) | 184.71 -> 185.46 (1.36) | 0.00 -> 0.00 (0.00) | LEANS WORSE, WITHIN THE NOISE |
| 117 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buff | differ | 346.52 -> 253.77 (166.03) | 52.63 -> 52.31 (2.92) | 177.62 -> 183.30 (8.99) | 0.00 -> 0.00 (0.00) | equal |
| 118 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buff | differ | 131.61 -> 134.22 (2.30) | 116.35 -> 119.12 (2.66) | 195.32 -> 193.53 (3.25) | 0.00 -> 0.00 (0.00) | LEANS WORSE, WITHIN THE NOISE |
| 119 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buff | differ | 2948.97 -> 3009.72 (68.35) | 18.35 -> 18.42 (0.43) | 189.57 -> 188.73 (0.98) | 0.00 -> 0.00 (0.00) | LEANS WORSE, WITHIN THE NOISE |
| 120 | valve_upper_direct_slab/zones=True/wood=False/dhw=combi internal_coil/buff | differ | 134.85 -> 136.88 (0.00) | 301.44 -> 304.11 (0.00) | 227.38 -> 237.89 (0.03) | 0.00 -> 0.00 (0.00) | HARD POINT WORSE |

## Part 5: changes in the clean-up that could reach a plan at all
The diff was read hunk by hunk by a helper agent; the const, assistant, config_flow and open_meteo items were checked here.
1. `const.same_setting` replaces `config_flow._same_setting` and `assistant._same_value`: text such as "5.0" now equals 5, and numbers within 1e-9 are equal. Affects only whether a posted or suggested value replaces the stored one (flows, assistant). Any effect on a number a plan reads is within 1e-9 or a difference of type.
2. `drift._finite_floats` and `draw_range._stored_floor` (learned values, stored floor): an integer too large for a float now reads as None instead of raising. No other input changes.
3. `scenario_offer`: which price-scenario entity is re-validated, and `_scale_stat_value` raises KeyError for a unit outside the table where it returned the value or None. Read as validation and savings statistics, not plan input; the set of units its callers pass was not verified.
4. `open_meteo.overlay_humidity_snow`: as committed in 4e4ed9286a a NaN humidity became 0.0. Current main has the guard again (same file in both trees), so it is not in now.
The rest is renames, moves, log and refusal texts, labels, one button's registry default and a removed alias.

## Not run
- The day after (`solve.py next`, tally.py), for either comparison. The earlier compare.txt's words include it; these tables are the first day only.
- The other 73 rows of extra.json, and rows.json sets.
- No setup, options, assistant, migration or weather path (see Scope).
- No repair, changed test or pull request.

The earlier WORSE marks compared ab7f45c2 with 9ecadb1852, which differ in 60 files under custom_components, so they did not isolate the clean-up.

## How
drive.sh: `solve.py run` per tree, 3 processes (4 cores), threads pinned by the harness; `solve.py play` and `compare.py` per pair, harness unchanged at 8733f482. Total 100 min (drive.log). `rows.json` is the 47 rows of extra.json named in rows.txt. Red history not read here; no pull request was opened.
