# Part A2, plant model: special cases added from v11.0.0 to v11.1.0

Range 8178ae9f to 638ef80f, eleven files: thermal_model, valve_store, zone_physics, zone_groups, zone_learning, heat_energy, heat_curve, topology, process_plant, wood_fuel, away.
Census: `python3 tools/census.py <repo> 8178ae9f 638ef80f`, by syntax tree; a definition, constant or condition that was moved unchanged is not counted. **444 items, 444 examined.** Every row is in `table.tsv`.

## Result

| verdict | items | of these measured |
|---|---|---|
| KEEP | 149 | 50 |
| MERGE | 153 | 115 |
| REMOVE | 39 | 36 |
| UNPROVEN | 103 | 3 |

1. **The zone-group engine acts on no install.** 100 items, about 590 lines, answer for any number of zones what the older code answers for one and two. No product code writes `zone_groups` at v11.1.0, nor in the three waiting batches (2a8916ad, 86975fcd, 4a44a6f3). A setup flow that writes it is in flight (`handoff/r12-fix-nzone-config-flow-r3`). Landed as it stands, it is a second engine beside the first.
2. **It could be the only engine.** On the same six houses it plans within -0.09% to +0.72% of the old one's cost, comfort the same. It costs 1.05 to 2.12 times the CPU. That CPU is what stands between "beside" and "instead of".
3. **The special cases that look oddest mostly hold up**: the unvalved flow ceiling, the gate that skips it, the joined tanks and the part-load level of both legs all pass the bar.
4. **39 items can go, in three small groups** (G1, G2, G4). For the 36 that were measured, every one of 82 plans stays the same.
5. **The solver's own scatter is larger than most of these effects.** Scaling the pump's heat by one part in 10^9 to 10^10 changes 27 of 50 plans and moves cost by up to 4.01% (`capacity_tariff`) and 2.15% (`wood_two_tank_smart_write`). Below that, a gain on such a row says nothing.

## The ten heaviest, measured

Plans of the arm without the item are costed on one judge, the v11.1.0 model. Null A: v11.1.0 run twice, 0 on every row. Null B, the one used for cost: the same law with the heat scaled by 1 + 1e-10 and by 1 - 1e-9, larger move of the two.

| # | item | with it | without it | null | verdict |
|---|---|---|---|---|---|
| 1 | zone-group engine beside the one- and two-zone code (100 items) | old engine: cost 86.05, 68.38, 58.05 | group engine: 86.66, 68.86, 58.37; CPU x1.42, x1.63, x1.05 | up to 0.83% | MERGE |
| 2 | stored zone-group record and its parser (58 items, plus 7 for `actuation_slot`) | no writer in the product | nothing to measure yet | - | UNPROVEN; slot REMOVE |
| 3 | flow ceiling of a plant without a valve (12) | one zone 51.71, two zones 13.18, at 30 C flow | 56.22 (+8.73%, 0.98 K h colder), 14.58 (+10.63%) | 0.00%, 0.39% | KEEP |
| 4 | the gate that skips that ceiling where it cannot bind (4) | CPU 2.10 s, 0.104 s | 2.48 s (+18%), 0.179 s (+72%); same plans | 0.3%, 8% | KEEP |
| 5 | part-load level counts both legs of a step (21) | hot-water shortfall as planned | 3.9 to 17.7 K h more, coldest tap 2.3 to 6.6 K lower | 0.01 K h | KEEP |
| 6 | COP floor inside the per-COP conversions (10) | 117.96, 243.91 | 119.61 (+1.40%), 247.12 (+1.32%) | 0.03%, 0.00% | KEEP, narrowly |
| 7 | joined tanks' exchange (3) | 58.19, 63.61 | 59.48 (+2.22%), 64.37 (+1.19%); tank off by 6.5 to 22 K | 0.39%, 0.05% | KEEP |
| 8 | pump outlet limit: tank clamp and hot-water bound (3) | 68.16, 69.81 | 69.43 (+1.85%), 68.88 (-1.33%); binds on no shipped plan | 0.79%, 1.39% | UNPROVEN |
| 9 | combi draw floor, asked in three places (3) | four combi houses | same plans; never binds, also with triple draw and a drained store | 0 | MERGE |
| 10 | hot-water fast path `tank_law` (1) | CPU 0.151 s, 0.100 s | 0.150 s, 0.104 s; same plans; 10% more calls | 0.149 s, 0.108 s | REMOVE |

- Item 3 matters only at a heating flow of 30 to 35 C. At the default 55 C no solved plan changes.
- Item 6 acts only at the highest part-load derate the options accept (0.4545). At the bench's ordinary derate all four rows are the same. A lower cap on the derate would make it needless.
- Item 8: the taper `dhw_heat_cap_kw` already stops at the outlet, and `outlet_bounded_kw` never bound, not even inside the solve. This bench did not test an install whose charging offset is too small for the taper.

## Does the bar itself work

| control | expected | got |
|---|---|---|
| planted needless branch in `direct_excess_kw` | REMOVE | 82 of 82 plans the same: REMOVE |
| building loss 5% too high | moves | +1.37% cost, 23 of 50 rows |
| five items believed sound: rows 3, 4, 5, 7 and the two-zone valve curve | pass | all pass. The curve is older than this range: +1.06%, +4.10% and +7.78% without it (null 0.33%, 0.42%, 0.75%) |

## Proposed changes, one fixer each

| group | what | lines | branches | archscore | plans | tests |
|---|---|---|---|---|---|---|
| **G1 repeated tests and unused defaults** | the 28 rows marked G1, the wood-fuel question asked once instead of three times, `learner_unmetered` calling `duty_cycle_realizable`. Also delete `fully_metered`, which nothing calls afterwards | -15 | -30 | 0 | 82 of 82 the same | hot-water suite passes. Five suites stop at a removed default (`resolve`, `slab_space_split`, `single_valve_rates`) and the surface suite has 3 red checks, all on removed defaults or the impossible one-zone wood layout. No user loss seen, but the rest of those suites did not run |
| **G2 `actuation_slot`** | the record nothing reads, its parser and checks. No reader on 14 in-flight refs, but `ADRS.md` reserves it for a later stage: ask that stage's owner first. A stored list that holds a slot is then refused whole | -38 | -9 | 0 | 82 of 82 the same | model (637) and surface (1206) suites pass. The inputs suite stops: its fixture group holds a slot, now refused; 4 red checks for that reason, the rest of it did not run |
| **G3 one store law** | the scalar two-zone valve law calls `_stores_backing` as the batch does. Also delete the scalar `wood_share`. Leave the conductance spelling in `_valve_draw_circuits`: a change in its last bit moves 12 plans | about -25 | about -2 | 0 | 82 of 82 the same | surface (1206), guard pins (656) and physics (29) pass; model 636 of 637. The red one is a source census that lists who reads the tank room's temperature: its entry for `valve_two_zone_delivery` goes |
| **G4 fast path and combi floor** | drop `tank_law`; ask the sign once, inside `combi_net_floored_kw` | not counted | about -6 | not scored | the same in each removal arm; the merged form is not built | not run |
| **G5 one engine** (large) | after the setup flow lands and the CPU is paid: run every house as groups through `legacy_zone_groups` and drop `step_legacy_two_zone`, the two-zone batch branch, `valve_two_zone_*`, `two_zone_lift` and the one-zone twins | not built | not built | not scored | within 0.72% | goldens move |

- Not proposed: removing the gate of item 4. It saves 16 lines and 7 branches and costs 18% to 72% CPU. Its three copies could still become one, inside `direct_excess_kw`.
- `level_kw` and `beside_kw` state the same fact two ways, and with `cop` they pass through about ten functions. One small record would replace them. This is a shape, not a removal.
- The four `_add_two_tank_*` functions and `_diverter_leg` (19 items in process_plant) draw one layout by hand. A pipe table per layout would replace them.
- The patches of G1, G2 and G3 are in `patches/`. Tests that pin a removed default or signature must change with them.

## Limits

- **99 of the 149 KEEP rows are argued from the code, not measured** (`basis` = code). Each names the crash, wrong value or wrong write it prevents. No arm was run for them.
- **103 UNPROVEN:** 58 wait for the zone-group setup flow; 21 only change a drawing or a label; the rest are one unexplained constant and small speed measures with no number of their own. Command for one of these: take it out in a copy, then `python3 tools/bench.py run --tree <copy> --out x.json --jobs 1 --repeat 3` and `python3 tools/bench.py compare --a base.json --b x.json --null base2.json`.
- The facts in `table.tsv` (what a row serves, its reason, what happens without it) were read by helper seats. I read the zone, valve and step code myself and checked the measured rows; the others I checked by their summary only.
- The CPU factors of item 1 were taken with another job on the box. The CPU of items 4 and 10 is the median of four or more interleaved runs, two of the four houses shown.
- No removal group ran the full gate, `entities` or `golden` to the end; the plans were compared on the bench instead.
- `tests/structure.py` refuses G1 and G3 as the patches stand. Each leaves one unused function (`fully_metered`, the scalar `wood_share`) to delete with it. G1 also raises `seam_cut_total` from 404 to 405: its fixer must win that one back. G2 passes. Types were checked with a newer mypy than the pinned one: G1 adds 4 errors and clears 2, G3 adds 4.
- The bench has no house with a real holiday calendar, so `away` is judged from its code and callers.
- The pull requests in this range state almost no measured gain: of 83 commit rows only structure counts and one call ratio carry a number.

## Also seen

| what | evidence |
|---|---|
| Combi houses plan up to 10.8 kW on a 6 kW compressor in all bench rows | run, cause not found: production or this bench's house |
| With zone groups and a lower-floor sensor, the learner fits a loss ratio the group engine never reads | run: ratios 0.3, 1.0 and 3.0 give the same step (`zone_learning.py:49`, `thermal_model.py:642`) |
| An unknown key with an empty value in a stored zone group is dropped, though the text says refused | run (`zone_groups.py:224`) |
| A wood slot that starts inside a quarter hour heats too long: one hour from :07 covers five quarters, 125% of its heat | arithmetic of the loop, run alone (`wood_fuel.py:395`) |
| `simulate_trajectory_with_dhw` copies every weather array on each call; the comment says it does not | run (`thermal_model.py:4294`) |
| A curve entity that is unavailable is recorded as written | read only (`heat_curve.py:432`, `:584`) |
| Changing any quick-setup answer may turn an inferred wood furnace off | read only (`quick_setup.py:151`, `:247`) |
| A combi store with only a buffer probe never detects an unplanned charge | read only (`coordinator.py:1195`) |
| Card, service and model disagree on which layouts a zone-group house may choose | read only (`topology.py:1143`, `services.py:1107`, `thermal_model.py:412`) |
