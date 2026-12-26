# R12-OWNER-SETUP-TESTS: architect note (size L)

Longer than two pages, because the order asks for the matrix, the budget and the list of what is not covered here.

Base: main 959b258ff4. Order (tvofi, 26 December): "automated tests across all setups (to a reasonable/realistic degree)". No finder harness: owner report. Beside this note, never to merge: `spike/`, whose figures are quoted here. Batch D2 is not in main; section 7 says what to measure again.

**Answer.** Yes, in two layers. **Every accepted plant and every possible pair fits in 164 whole houses.** Three cycles of each through the coordinator cost 79 processor minutes: 20 minutes on one 4-core runner, every night. Following each house for a day in an independent plant costs 22 processor hours for one arm. That does not fit a night with the arms the no-worse rule needs, so a seventh of the houses is followed each night. A pull request gets five minutes.

## 1. What stands today, measured

| fact | figure |
|---|---|
| rows of `tests/generality_matrix.py` | 73, solved directly for one hour; no coordinator, no writes, no plant |
| of those, houses the options forms accept | **13**. 51 have a layout their plant cannot have, 32 lack the price entity, 25 aim the valve at a flow without two zones |
| pairs held by the 13 | 18,778 of 27,477 |
| rows with a combi store / without hot water | 0 / 0 |

The row test stays as it is: it proves that the refusals are the documented ones. It is not a test of houses.

## 2. Owner and shape

- **`tests/generality_matrix.py`** stays the one matrix. It gains `houses()`: the same axes from `enumerate.py`, the same goal, over houses the forms accept. The judge of "accepted" is `run_config_validators`, already there; no list of allowed combinations is written by hand.
- **`tests/setup_outcomes.py`** (new): builds a house, drives it, asserts, prints. It owns no axis and no expected number.
- **`tests/house_plant.py`** (new): the independent plant, taken from commit 853350e6f2 (`proto/loop.py`, class `Plant`) with the `House` repairs of the slow-device harness. Today it lives only on probe refs, and three groups quote it.
- No production file changes, so plans are byte-identical and the architecture score has no production diff to read.

```
enumerate.py axes + stores + days -> generality_matrix.houses() -> setup_outcomes.build -> coordinator, 3 cycles, let go -> checks -> read
                                      ^ the forms' validators              +-> house_plant, one day, arms -> one number per house
```

**The house set.** Three axes join the printed 94, because the population command does not have them: hot water (tank, none, combi), buffer (absent, small, store), day (ordinary, away, quiet hours, pump held off, power tariff, own solar). They live in `generality_matrix.py`, not in `enumerate.py`, so the yardstick's 236 levels do not move. Then:

1. Every combination of the nine axes the refusals read is put to the forms: 17,280 tried, 1,800 accepted, 23 s.
2. Those are 150 different plants as the product reads them (layout, valve, zones, wood, hot water, buffer). **Each gets a house.** This is the full crossing for features that share a store, a zone or the valve.
3. The other axes are filled greedily for pairs, and houses are added until none is open.

| | houses |
|---|---|
| pairs only | 81 |
| every accepted plant, and pairs | **164** |

30,354 pairs in all; 262 cannot exist: 220 hold `slab_shunt`, which the product never accepts, and 42 are refused by a form. They are printed with the reason.

**A pair counts only where both settings are alive.** In the spike's 164 houses "largest tank" and "own solar" meet only where there is no hot water, so the pair proves nothing. The builder therefore counts a level only if the read proof (section 3) saw it used, and adds houses for the rest. How many is **not measured**; the note's times are for 164. Settings that need a companion get it from the feature's own form page: a room source needs its kind, a hybrid source its fuel, a masonry heater its mass.

**Known installs.** R12-OWNER-INSTALL-REPLAY owns them. This group reads its rows and drives them through the same checks. The missing combinations named in the brief, in the spike's set:

| combination | houses |
|---|---|
| on/off with return unit, duty control, backup heater | 23, 16, 29 |
| combi coil with switch, mode entity, own solar | 7, 4, 1 |
| switch with own solar; radiators with own solar | 14; 17 |
| radiators with a hybrid source; combi with one | 37; 9 |
| largest tank with buffer probe; with own solar | 9; **0** (the alive rule adds it) |
| 750 L shared tank with boiler; room list; masonry heater with solar forecast | no level today: rows of the install register |

## 3. What each house asserts

| check | passes when | without it |
|---|---|---|
| accepted | the forms raise no error | 60 of 73 rows are no house |
| settings read | every stored key is one the product declares; the solved house equals the one the stored settings give, but for five live readings; every mapped entity was asked for, or is printed as "mapped, not read" | the 120 special-day rows solved on the default house |
| alive | the plan is neither empty nor the pump at its highest all day; the day changes the plan against the same house on an ordinary day; no two houses give identical results | see below |
| plan published | three cycles: status, length, finite, published attributes present | - |
| writes equal the plan | the state each written entity is left in is the plan's step, or the published reason why not | a plan that is not carried out |
| released | mode off, then unload: every entity written is handed back, and every hold names its end | a pump left standing |
| limits | the entered highest power, tank maximum, quiet hours and held-off hours, at every step | - |
| no worse (followed day) | the one number of section 4 | - |

**Alive is the check that decides what the rest are worth.** Of the 164 houses, 32 plan no heat at all, 66 no space heat, and 11 run the pump at its highest without a pause. All 11 are the largest house (1.0 kW/K) with the default pump. In three followed days the rooms fell to 5 to 7 °C whatever was planned. So: **the pump is sized to the house**, by the house's own loss at the coldest hour of its climate, unless the row is about pump size; and a house that is not alive in its own climate is given a colder one and counted there. 87 of 164 are alive for space heat today. The rule is physics, not a list.

**Controls, run in the spike** (`read.py`): a house stored one level too deep is refused (`config` is no setting); a tank volume lost on the way is found (`dhw_tank_volume` differs). Six ordinary houses pass. 5 to 10 of their mapped entities were never asked for (the weather entity apart, whose fetch the spike replaces); today's rows count them as covered.

**Known red.** A table of house, check and open issue number. An entry without an open issue fails, and so does an entry whose check passes. Nothing is skipped.

## 4. The followed day

- The plant is `tests/house_plant.py`: two-node stores, a real valve, parameters up to 15 % off the planner's. No line of `ThermalModel` is in it. The product sees only sensor states and leaves only service calls.
- **Settled start:** the plant runs one day on the pump's own thermostats first.
- **Interval:** 30 minutes, and 2 hours beside it.
- **The number:** bill, plus the comfort terms with the product's weights, less the stores' end heat at what it costs to make again. Missed hot water and a broken limit stand beside it and are never bought.
- **Arms:** as set up; the same with prices moved by a millionth (the null); one feature off. A house is worse when the number rises beyond its own null. The feature is the next in turn of those this house has on, from the options whose shipped state is off, so no list of features is kept.

The spike followed four houses through the coordinator at both intervals. In three the switch matched the plan in every cycle; they were the undersized ones. In the fourth (two zones, a store, no valve) the switch stood on in 24 of 48 cycles where the plan's step was idle. **It is not examined:** it can be the spike's own states or a hold with a reason. It is the first thing the fixer looks at, and it shows why the check must read the published reason.

## 5. Time budget

| run | houses | processor time | on 4 cores |
|---|---|---|---|
| nightly, all houses, three cycles and let go | 164 | 79 min | 20 min, one job (measured; the let-go is not in it) |
| one followed day, one arm, 30 min | 164 | 21.6 h | 5.4 h |
| the same at 2 h | 164 | 5.4 h | 1.4 h |
| all arms: as set up, null, one feature off, 2 h | 164 | 70 h | 17.6 h |
| **a seventh of that each night** | 23 or 24 | 10 h | 4 shards of 40 min |
| pull request | as many as fit | 20 min | 5 min |

One cycle costs 1.9 s in the median house, 44 s at the 95th percentile, 133 s at most. The dearest tenth takes more than half of the time, and the three dearest are houses with a valve and **no buffer tank**. Carry: R12-OWNER-SLOW-DEVICE-FALLBACK.

**What a pull request runs.** By file the choice is empty: of 107 files that ten houses ran, 95 were run by all ten. By function it is not: 1,304 of 1,973 functions were run by all ten, and 485 by five or fewer. So the nightly job writes, as a run artifact and not a tracked file, which functions each house ran. A pull request takes the houses that run a changed function, those with the rarest first, then the cheapest, until five minutes are full. Without a readable artifact it takes the cheapest houses that hold every plant axis level. It always prints `reached N, run M, left to the night N-M`. `tests/closure.py` still decides whether the script runs at all.

**decision: orchestrator.** A seventh each night (recommended: 10 processor hours), or the whole set each night (8 shards of 2.2 h). The order says nightly; the cost says weekly for the followed day only. A stamp may ask for the whole set by hand.

## 6. Printed as not covered

Three settings at once, outside the plant axes; `slab_shunt`; pairs no accepted house can have; mapped entities nobody read; more than two zones and the room list, until the install rows are in; cooling as a duty (not examined for this note); a real recorder, real Home Assistant timing and slow computers (`tests/nightly_ha.py` has its own lane); weather unlike its forecast (#4934, R12-CLASS-CLOSE-PRODUCT); houses reached and not run; houses not yet followed this week.

The axis `operation_mode` is no stored setting: the house sets it by the product's own service. Units, languages and Home Assistant versions stay axes, because the pairs ask for them; they cost nothing.

## 7. After D2

Measure again: every second, every plan, the alive counts, the four followed days. The 164 and the 150 come from the forms and move only when the forms do: R12-MOVE-M4-OPTIONS-SCHEMA, R12-NZONE-CONFIG-FLOW and R12-OWNER-COMBI-LAYERED-P0 (a combi store then has kinds, a new axis level). The set is built at each run, so nothing is re-recorded.

## 8. Alternatives

- **Use today's 73 rows.** Lost: 60 are no house.
- **One axis for all accepted combinations in the present generator.** Lost: 1,800 levels times the eight price shapes.
- **Follow every house every night.** Lost on cost, section 5; open as the decision above.
- **A hand-made table from file to houses.** Lost: nobody keeps it, and by file it chooses nothing.
- **Tests that solve directly.** Lost: they see no write, no release and no setting lost on the way.

## 9. Evidence plan, order, files

1. **Failing first:** `houses()` on today's rows must refuse 60; the wrapped house and the lost volume must be refused.
2. **Mutations, each red in at least one house:** a write dropped; the wrong step written; a release removed; quiet hours ignored; the highest power passed by 0.1 kW; a feature made worse on purpose; the pump standing all day; an unread setting; two equal houses; a stale known-red entry.
3. **Null control:** the same house twice gives the same bytes; the moved-price arm gives each house's noise.
4. **Goldens and claims:** none move. `tests/setup_outcomes.py` and `tests/house_plant.py` are classified in a measured closure. The nightly job's red goes the way of the other nightly lanes.
5. **Two parts:** p1 the house set, the three cycles, the nightly job and the pull-request choice; p2 the plant and the followed day.

After: R12-SIMPLIFY-P08 and the landing of D2. Shares rows with R12-OWNER-INSTALL-REPLAY; shares the plant with R12-OWNER-SLOW-DEVICE-FALLBACK and R12-OWNER-CIRCULATION-PLANNING, who use it instead of their copies. Hot files: `tests/generality_matrix.py`, `.github/workflows/nightly.yml`, `tests/closures.json`.

**Rules and constants this adds:** three cycles (a start, a warm one, one more to see a release); five minutes for a pull request (the order's "in minutes"); a seventh (a week); the five live readings, each named with its reader. Without the first there is no second write to compare; without the others there is no bound on time.

**Not proven here:** the let-go check, the alive rule's extra houses, the settled start and the feature arm were designed and not run. Eight houses of a cold winter climate planned no heat at all; the cause was not looked for, and the spike's stand-in sensor values may be it. The spike fed one set of sensor values to every house. "Pump held off" was not driven in it, and nobody checked that away and own solar changed their plans.

To run the spike: from the root of a tree at the base, `python3 <spike>/gen.py rows.json`, then `house.py rows.json houses.jsonl 1`, `look.py houses.jsonl rows.json`, `read.py rows.json`, `day.py rows.json 23,33,68,72` (needs commit 853350e6f2 fetched), `last.py rows.json houses.jsonl`. Seat tokens: not reported by the harness for this seat.
