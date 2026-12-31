Batch R + Combi: a combi tank is now planned as hot water on top and heating water below, and every plan is computed by one zone engine. It comes after pull request 5031, which merges first and is the first part of this work; this text covers only the batch.

**What you must do**

- The month in which you install shows no savings figure. The reference that savings are counted against has changed, so that month keeps its two cost columns only.
- Combi tank owners: answer the repair notice *Tell us how your combi store behaves*. Until you answer, the tank is planned as hot water on top and heating water below. *Hot water tank size* and *Buffer tank size* together are the whole tank.
- Automations or templates that read the `dhw_split` attribute need changing. The attribute is gone.

**Four days of a driven house**, net money, this batch against v11.3.5, at -10, 2 and 7 °C outdoors (measured at 948da55b12; no room under 20 °C by day or 19.5 °C by night, none over 23 °C):

| house | -10 °C | 2 °C | 7 °C | K·h of tap water under 45 °C |
|---|---|---|---|---|
| the known installation, layered combi | 175.8 / 278.8 | 84.9 / 130.0 | 63.9 / 87.9 | 0.04 at most / 0.00 |
| uniform combi | 224.9 / 281.0 | 126.6 / 129.8 | 76.1 / 86.9 | 0.07 at most / 0.00 |
| tank in tank | 177.7 / 276.3 | 87.7 / 127.2 | 63.8 / 90.7 | 0.10 at most / 0.00 |
| separate tank | 162.9 / 165.0 | 73.7 / 76.6 | 47.5 / 48.3 | 6.87 / 7.83, 7.14 / 8.68, 6.58 / 6.58 |
| no tank | 149.2 / 149.4 | 67.9 / 68.1 | 43.2 / 43.3 | none |

## By area

**Combi tanks.** Two layers instead of one mixed store, with no separate exchange step between space heating and hot water; the learned time to reach hot water applies to them. A setting that cannot work is refused (a throttling mixing valve, at least 100 L in the two parts, hot water on, no wood coil). The space-heating set-point is capped at the store's maximum, and a maximum below the disinfection temperature raises its own notice.

**Zone engine.** All zone simulations run on one n-zone engine with an exact step; the older one-zone and two-zone paths are removed. The number of sub-steps follows the store and the heat source.

**Hot water.** Held to the hour in every solve: a charge is kept only if no later step ends more than 0.05 K further under its need and the misses together shrink.

**Comparison figure.** The thermostat reference settles the house with the radiators' bend.

**Texts and docs.** The combi texts in six languages, the hot-water demand-window figure redrawn, one unused text removed.

**Tests.** Checks lost in two earlier merges are back, scripts that stopped part-way run to their last line, and the softplus evaluation verdict is retired: the saving does not hold over random houses (160 houses: 4.4 % more evaluations than a hard hinge; the check's ratio ran 0.59 to 1.25 over price and start variants). The counts are printed, not judged.

Ids of these groups without a published section stay open carries on the roster.

**Known weaknesses**

- Cold two-zone houses, hot water: K·h under 42 °C, mean, v11.3.5 against this batch: layered 0.75 against 3.11, tank in tank 0.36 against 3.02 (separate tank 6.07 against 6.77, within its spread). The rooms are far less cold (K·h under 20.5 °C: 45.4 against 12.4, and 45.6 against 13.1) for some 13 to 16 kWh more electricity. Carry: R12-OWNER-COMBI-LAYERED
- Small stores behind a low outlet solve longer: up to 3.0 times the simulated steps of an earlier form of this batch, and 84 to 108 CPU seconds against 28 to 32 on main for one two-day case that main leaves short of hot water. Carry: R12-ONE-ENGINE
- Mixed stores can take heat nobody asked for in mild weather. Carry: R12-OWNER-COMBI-LAYERED

The two review reports read 948da55b12; their required changes are answered by later commits. No review of this head is claimed here.

## Head
f9ac98bb047ad7ae150b83c4545e603603d5f7bf

## Mutation proof

- Hot water to the hour: on the old rule two pins of `tests/guard_pins.py` are red, and one is red on plain `SHORTFALL_K` without the best-so-far bound; all five mutants of the changed lines are killed. One whole solve went from 8.83 K missed to 0.35 K.
- Away values in the solve copy: with `**dhw_bands` dropped from `_solve_hubs`' parameters only that restored check is red.
- Settled bend: with the source unpatched the new pin fails, 1 of 1096.

## Null control

- 54 stress scenarios, before and after the hold rule: every plan, cost and evaluation count equals 948da55b12.
- Removing the doubled rule in `dhw_planner`: 18 scenarios equal bit for bit, same evaluations and simulated steps; a COP scale of 1.0001 does move the result.
- Sub-step rate: 191 whole solves with hot water are equal in every bit and every simulated step under both rates.

## Figures

- 56 claims in `tests/golden/claimed_drift.txt`, judged against dfbf802919, all moved by the exact-step engine or the combi choice. 48 carry money figures with a re-solved plan: baseline cost up in 47 and down in 1 (building_preset), predicted savings up in 19 and down in 28, deferred energy cost up in 14 and down in 34. Six coordinator fixtures: the sensor advisor ranks the system-water sensor first (in five) or moves slightly (two zones), and the split-method texts move. `config_flow`: the combi-store choice replaces the combi checkbox. `valve_storage_low_target`: shape only, no value.
- No value in any `*_budgets.json` goes up against dfbf802919. `tests/structure_budgets.json` goes down, and `light_new/shoulder` in `tests/stress_budgets.json` from 11.49 to 3.0 (the one new row there belongs to pull request 5031).

## Architecture score

`tools/audit/archscore/gate.py`, base dfbf802919: `Architecture score: dS +5.9158` (duplication_copies 5 to 3, params_over_10 12 to 7). Against 91c379088d, that is after pull request 5031: `Architecture score: dS +5.8924`. The score calls the change inadmissible while these rise:

- coord_footprint: 2058 to 2068 against main, 2067 to 2068 after pull request 5031; the batch's one added statement in the coordinator is the call that raises or clears the combi-store notice, the rest is pull request 5031's.
- reflective_writes: 11 to 13; two `setattr` calls in `thermal_model.py`, one caching the COP values on the model with its own copy of the parameters, one marking the direct-heat function with what is known before the walk.
- literal_clone_copies: 95 to 97 against 91c379088d only (no rise against main); one index expression written on two adjacent lines of `zone_physics.py`.

## Unpinned sites

The last list from the mutation check held 66 sites at 4fed66ae6f. After the ledger rows added since, 34 of them have no row (line numbers as at 4fed66ae6f; this is a match of list against ledger, not a new run, and it does not cover code changed after that commit):

<details><summary>34 sites</summary>

```
valve_store.py:771 _stores_backing CLAMP_DROP
valve_store.py:771 _stores_backing CLAMP_DROP
valve_store.py:832 _curve_circuits CMP_BOUND
zone_physics.py:148 _worst_substep_rate GUARD_OFF
zone_physics.py:150 _worst_substep_rate CLAMP_DROP
zone_physics.py:151 _worst_substep_rate GUARD_OFF
zone_physics.py:158 _worst_substep_rate CMP_BOUND
zone_physics.py:159 _worst_substep_rate GUARD_OFF
zone_physics.py:162 _worst_substep_rate CMP_BOUND
zone_physics.py:440 _direct_span GUARD_OFF
zone_physics.py:447 _direct_span CMP_BOUND
zone_physics.py:485 _run_span GUARD_OFF
zone_physics.py:774 _PreparedPlant.horizon_ops CMP_BOUND
zone_physics.py:774 _PreparedPlant.horizon_ops GUARD_OFF
zone_physics.py:785 _PreparedPlant.n_substeps GUARD_OFF
zone_physics.py:789 _PreparedPlant.n_substeps CLAMP_DROP
zone_physics.py:801 _PreparedPlant.step_mats CLAMP_DROP
zone_physics.py:802 _PreparedPlant.step_mats CLAMP_DROP
zone_physics.py:803 _PreparedPlant.step_mats CLAMP_DROP
zone_physics.py:805 _PreparedPlant.step_mats GUARD_OFF
zone_physics.py:812 _PreparedPlant.direct_limits GUARD_OFF
zone_physics.py:814 _PreparedPlant.direct_limits GUARD_OFF
zone_physics.py:817 _PreparedPlant.direct_limits RETURN_DEL
zone_physics.py:823 _prepared_plant GUARD_OFF
zone_physics.py:840 _state_tuples BOOLOP
zone_physics.py:841 _state_tuples BOOLOP
zone_physics.py:849 _held_list GUARD_OFF
zone_physics.py:852 _held_list RETURN_DEL
zone_physics.py:858 _direct_q_list GUARD_OFF
zone_physics.py:862 _direct_q_list GUARD_OFF
zone_physics.py:873 _step_unvalved_prep BOOLOP
zone_physics.py:889 _step_unvalved_1z GUARD_OFF
zone_physics.py:933 _step_valved_prep BOOLOP
zone_physics.py:942 _step_valved_prep GUARD_OFF
```

</details>

## Red checks

To be filled at the final head. Known now:

- `tests/setup_outcomes.py`: 4 of 30 driven houses fail, all combi: internal coil 1.1 h of missed hot water, tank in tank 1.1 h, hybrid 0.9 h, external station 1.08 h; 2 of 87 self-test arms were red at b4297b96ab. The test's house model sizes a combi store from the buffer volume alone and leaves out the hot-water volume; with it added the hybrid goes from 0.87 to 0.27 h. The rest is unexplained: test model or planner. Not repaired.
- `tests/card.mjs`: "dragging a shared target moves the member under the press, not its first" is red. It was red on the batch's base too.
- `tests/stress.py`, the coverage floor. The owner allows it for this merge (30 December) if speed is judged against main and 2ac50c3b08 together and every scenario neither judges is listed. Every one of the 54 changes its plan, so neither reference judges any of them; they are still held to three times their recorded budget and to the sum of processor time. The list, with the edge and economics solves that have no baseline, is below (measured at 948da55b12; seconds are CPU seconds of one solve on a loaded box, so indicative).

<details><summary>89 solves judged against neither</summary>

| scenario | evaluations | seconds | evaluations main | evaluations 2ac50c3b08 |
|---|---|---|---|---|
| winter/1z/space | 60 | 0.08 | 58 | 58 |
| winter/1z/dhw | 78 | 0.16 | 78 | 78 |
| winter/2z/space | 1512 | 1.43 | 1314 | 1326 |
| winter/2z/dhw | 1504 | 1.57 | 1454 | 1668 |
| winter_extreme/1z/space | 76 | 0.10 | 76 | 76 |
| winter_extreme/1z/dhw | 80 | 0.19 | 80 | 80 |
| winter_extreme/2z/space | 1170 | 1.61 | 1322 | 1760 |
| winter_extreme/2z/dhw | 1754 | 2.10 | 1722 | 1624 |
| winter_mild/1z/space | 900 | 0.75 | 858 | 858 |
| winter_mild/1z/dhw | 838 | 0.89 | 1012 | 1012 |
| winter_mild/2z/space | 1226 | 1.49 | 1360 | 1430 |
| winter_mild/2z/dhw | 1574 | 1.89 | 1796 | 1510 |
| shoulder/1z/space | 910 | 0.79 | 536 | 536 |
| shoulder/1z/dhw | 1102 | 1.06 | 876 | 876 |
| shoulder/2z/space | 932 | 0.98 | 1100 | 914 |
| shoulder/2z/dhw | 1366 | 1.33 | 1156 | 1166 |
| summer/1z/space | 30 | 0.04 | 34 | 34 |
| summer/1z/dhw | 48 | 0.11 | 58 | 58 |
| summer/2z/space | 24 | 0.08 | 24 | 24 |
| summer/2z/dhw | 30 | 0.12 | 30 | 30 |
| summer_negative/1z/space | 30 | 0.05 | 34 | 34 |
| summer_negative/1z/dhw | 48 | 0.11 | 58 | 58 |
| summer_negative/2z/space | 24 | 0.05 | 24 | 24 |
| summer_negative/2z/dhw | 30 | 0.09 | 30 | 30 |
| flat/1z/space | 642 | 0.60 | 700 | 700 |
| flat/1z/dhw | 874 | 0.89 | 850 | 850 |
| flat/2z/space | 1288 | 1.32 | 1130 | 1088 |
| flat/2z/dhw | 1528 | 1.62 | 1602 | 1498 |
| winter/cycle | 1936 | 2.45 | 2052 | 2120 |
| winter/pv | 1504 | 1.50 | 1454 | 1668 |
| winter/pv+cycle | 1936 | 2.33 | 2052 | 2120 |
| winter/tariff | 1784 | 2.13 | 2302 | 2128 |
| winter/tariff+cycle | 2334 | 2.97 | 2004 | 2044 |
| winter/tariff+pv | 1784 | 1.84 | 2302 | 2128 |
| winter/tariff+pv+cycle | 2334 | 2.91 | 2004 | 2044 |
| shoulder/cycle | 1626 | 1.46 | 1526 | 1398 |
| shoulder/pv | 2464 | 2.33 | 2732 | 2632 |
| shoulder/pv+cycle | 2114 | 2.99 | 3036 | 2814 |
| shoulder/tariff | 1738 | 2.27 | 1992 | 1990 |
| shoulder/tariff+cycle | 2280 | 2.93 | 2534 | 2524 |
| shoulder/tariff+pv | 2232 | 2.98 | 2068 | 2156 |
| shoulder/tariff+pv+cycle | 3450 | 4.73 | 3436 | 3380 |
| light_new/winter | 1208 | 1.37 | 1596 | 1596 |
| light_new/shoulder | 26 | 0.07 | 364 | 364 |
| heavy_old/winter | 978 | 1.15 | 776 | 776 |
| heavy_old/shoulder | 1122 | 0.85 | 1162 | 1162 |
| typical_slab/winter | 72 | 0.15 | 76 | 76 |
| typical_slab/shoulder | 1412 | 1.67 | 1588 | 1588 |
| summer/1z/dhw/fuse-cap | 48 | 0.17 | 58 | 58 |
| summer/2z/dhw/pin-off | 30 | 0.15 | 30 | 30 |
| winter/1z/space/pin-off | 60 | 0.10 | 58 | 58 |
| summer/1z/space/valve | 30 | 0.19 | 30 | 30 |
| summer/2z/space/valve-direct-slab | 52 | 0.23 | 38 | 38 |
| summer/2z/space/wood-two-tank | 22 | 0.24 | 22 | 22 |
| edge: very cold start | 214 | 0.35 | - | - |
| edge: overheated start | 36 | 0.10 | - | - |
| edge: empty tank | 760 | 0.68 | - | - |
| edge: boiling tank | 70 | 0.10 | - | - |
| edge: legionella overdue | 84 | 0.12 | - | - |
| edge: collapsed comfort band | 2384 | 2.08 | - | - |
| edge: enormous band | 38 | 0.15 | - | - |
| edge: tiny pump | 62 | 0.14 | - | - |
| edge: huge pump | 1022 | 0.82 | - | - |
| edge: tiny tank | 68 | 0.14 | - | - |
| edge: enormous tank | 996 | 1.00 | - | - |
| edge: no demand windows | 80 | 0.18 | - | - |
| edge: all-day window | 86 | 0.21 | - | - |
| edge: six hour horizon | 72 | 0.05 | - | - |
| edge: 48 hour horizon | 954 | 1.89 | - | - |
| edge: negative prices | 48 | 0.08 | - | - |
| edge: external heat | 70 | 0.09 | - | - |
| econ: winter 1z space | 60 | 0.05 | - | - |
| econ: winter_extreme 1z space | 76 | 0.07 | - | - |
| econ: shoulder 1z space | 910 | 0.63 | - | - |
| econ: flat 1z space | 642 | 0.57 | - | - |
| econ: winter cycling 3 | 86 | 0.40 | - | - |
| econ: shoulder pv | 2072 | 1.98 | - | - |
| econ: cop 1.4 | 72 | 0.08 | - | - |
| econ: light_new space | 1036 | 0.93 | - | - |
| econ: heavy_old space | 864 | 0.78 | - | - |
| edge2: tiny pump space-only | 20 | 0.04 | - | - |
| edge2: fire on, tank 52 | 68 | 0.17 | - | - |
| edge2: fire off, tank 52 | 78 | 0.17 | - | - |
| econ: comfort weight 5 | 60 | 0.06 | - | - |
| econ: comfort weight 10 | 258 | 0.24 | - | - |
| econ: comfort weight 20 | 282 | 0.30 | - | - |
| econ: comfort weight 40 | 304 | 0.29 | - | - |
| econ: price wobble 0 | 60 | 0.07 | - | - |
| econ: price wobble 1 | 62 | 0.07 | - | - |

</details>

## Forward-carry

The destinations are groups of `dev/programme/rosters/wave-r12-groups.json`. Carry: dismissed: names the file only

- The three known weaknesses above, each with its own line there. Carry: dismissed: already routed above
- The combi stop of pull request 5031 is in force and this batch must keep it. Carry: R12-OWNER-COMBI-LAYERED
- One house with a wood tank and a tank-in-tank store stays 6.05 K short over 36 h. Carry: dismissed: tipping between solves

## Friction
`none`

## Contribution licence
- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
