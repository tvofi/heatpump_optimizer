# R12-ONE-ENGINE: every house runs on one list of zones

No finder harness: the evidence is the judge's 127 rows (`audit/r12-special-cases-judge` b752a0e032, `decisions.tsv`, group R13) and the runs under `proto/`. Read at `origin/main` fa4cebecc8. The rows it waits for (R12-ONE-ENGINE-CPU, R12-SIMPLIFY-P11, R12-OWNER-EMITTER-P2, R12-OWNER-COMBI-LAYERED) have no handoff ref yet. Files without a folder are in `custom_components/heatpump_optimizer/`. The spike is a shape, never merged.

**In short**

- One list, `ThermalParameters.zones`: the stored groups, or what `legacy_zone_groups` makes of one or two zones. The zone engine reads only that list, and today's explicit one- and two-zone steps go: 21 functions, 1,162 lines net, architecture score +4.38, no metric up.
- **The released zone engine is not good enough for this as it stands.** Judged in a reference plant with 30 s steps, its plans are worse than today's in 7 of 70 houses. With the zone step solved exactly it is 2 of 70, both small. So the step is repaired first (part 2).
- **One plant has two laws today**: the valve curve of a floor slab fed around the valve. It is settled on its own (part 3).
- **Solve time is 1.6 to 1.8 times today's.** R12-ONE-ENGINE-CPU has to land first, or tvofi has to accept the cost. This note does not solve it.
- **"Byte-identical" cannot hold for the last part** (section 6, question 1). It holds for part 1, and for every one- and two-zone house except the direct slab until part 4.

## 1. Owner and shape

The owner is the zone engine, `zone_physics.py`. `zone_groups.py` owns the list, `valve_store.py` the circuits' split. `thermal_model.py` and the learners only call them. `tests/seam_map.json` has no row for these four files.

| Where | Before | After |
|---|---|---|
| `thermal_model.py` | `nzone_active` and `two_zone_enabled` choose one of three plants, in the scalar step and again in the batch | `zones` and `zone_ratios`. `simulate_step` is `step_implicit_nzone`; `simulate_trajectory` is the batch's first row |
| `zone_physics.py` | backward Euler for groups; `step_legacy_two_zone` | one step, exact for heat held over it; the legacy step goes |
| `valve_store.py` | a single-zone, a two-zone and a group form of the draw, the curve and the source's lift | the group form |
| `zone_groups.py` | functions read `p.zone_groups` | they read `p.zones`. A one- or two-zone house opens from the state's own floor fields |
| learners | the lower floor is a case of its own | it is zone 1 of the list |

Invariants:

- `legacy_zone_groups` stays the only place that knows "one zone" or "two floors".
- A schedule alone equals its row in a batch, to the bit.
- Stored keys keep their names (`lower_floor_loss_ratio` is zone 1's ratio), so there is no migration.
- `several_zones` and the layout may not ask the list: the list asks `slab_fed_direct`, which asks the layout. The spike recursed there.

## 2. The step

Between two valve decisions the air and slabs are a linear system with constant inputs, so the step has a closed form: `x' = phi x + gain q`. `phi` and `gain` are built once per horizon step, by one symmetric eigenvalue solve over all steps. They replace `s_inv`, `alpha`, `beta` and `k_slab_eff`. The shape and the call sites stay.

| | today | released zone engine | exact step |
|---|---|---|---|
| Own plant against 30 s steps, median of 70 houses, K | 0.0128 | 0.0133 | **0.0012** |
| Houses worse / equal / better than today | | 7 / 62 / 1 | **2 / 67 / 1** |
| Sum of the one number, on 1,181 of bill | | +2.18 | +0.65 |
| Cold, K·h over all houses | 0.04 | 0.08 | 0.04 |
| Seven flagged houses, five price variants: worse | | 2 | **0** |
| Four real groups without a valve, worst error, K | | 0.032 | 0.000 |
| The same with a valve | | 0.013 | 0.015 |

- The one number is today's own objective for a plan, played in the 30 s plant: bill, comfort, starts, end heat. The null is a second solve at prices moved by a millionth. Worse means past today's worst by more than 0.1 % of the bill.
- The two houses still worse are `row 66` (+0.065 on 15.2) and install 33 (+0.036 on 21.0). With five variants `row 66` is equal. An eighth flagged house (835) did not finish in time and is not counted. **Install 33 was not run again.**
- Behind a valve the draw stays explicit, so the exact step gains nothing there for groups.
- It stays monotone. Over 3,000 random houses of 1 to 32 groups the smallest coefficient was -5e-11, which is rounding. The build clips it at 0. A house at the outdoor temperature drifts by less than 1e-10.
- **Limit**: the reference plant shares the product's equations. It judges the time step, not the physics.

## 3. The one law that differs

Both engines were run on one schedule with 30 s steps over 62 distinct plants. In 57 no zone differs by more than 0.004 K. The five others are all `valve_upper_direct_slab` with a valve, up to 0.22 K. The cause is `valve_flow_set`: for that layout it adds up the two losses and leaves out the slab's resistance. The curve comes out at 27.4 °C where the zone law, and today's law for every other two-zone house, gives 29.0 (at -15 °C). The zone law already covers this case, so today's branch goes, in a part of its own.

An unvalved one-zone house shows a second difference that moves no room: its idle tank cools in the zone engine and stands still today, up to 5.7 K. Part 4 checks who shows that figure.

## 4. Parts

| Part | Size | Removes | Plans |
|---|---|---|---|
| **1. The list** | M | the zone forks in `zone_heat_losses`, `zone_loss_bases`, `house_heat_loss_base`, `envelope_thermal_mass`; the display rows first (D1-141, 147 to 149, 152, 154); `split_zones`, `stored_splits`, `reanchored` and `read_groups` over the list | **byte-identical**, every row |
| **2. The exact step** | S | `s_inv`, `alpha`, `beta`, `k_slab_eff` | one and two zones byte-identical; houses with zone groups move |
| **3. The direct slab's curve** | S | that branch of `valve_flow_set` | only `valve_upper_direct_slab` moves; claimed |
| **4. The switch** | L | the 21 functions; the learners' rows that need the engine: D1-048, 050, 058 and `_held_equilibrium` (D1-286 to 291, 295) | every solver golden moves, claimed with its direction |

- The roster asks for one pull request because the learners' rows are tied to the engine. That is true of part 4's rows only, so parts 1 to 3 can merge alone. This changes the roster's wording and is the orchestrator's to confirm.
- D1-150, 151 and 153 are named in the roster but are not in group R13 of `decisions.tsv`.
- The optimizer's own `two_zone_enabled` branches belong to R12-NZONE-SOLVER. Its `zone_table` should read `p.zones` when part 1 lands.

## 5. Combination matrix

From `population_axes` through the rows of `d12_no_worse` (91d79c7303). 90 of its 1,065 non-table houses were drawn at random, 70 compared.

| Setup | Compared | Exact step against today | Test |
|---|---|---|---|
| One zone, no valve | 19 | none worse | part 4 golden |
| One zone, valve (manual, smart read, smart write) | 17 | row 66, install 33 | the same, plus both houses by name |
| Two zones, no valve | 13 | none worse | part 4 golden |
| Two zones, valve, wood tank or direct slab | 21 | none worse, install 974 better | the same; part 3's curve row |
| Combi store | 20 drawn, **not compared** | R12-OWNER-COMBI-LAYERED replaces that plan | its two tanks run as the rows above |
| Zone groups | 4 groups, with and without valve | step error only | **closed plans owed**, part 2 |
| Second source, metered heat, room heat, humidity, learned gains | 0 | the group forms exist | a row each in part 4: old step against new at 30 s, under 0.01 K |
| Radiators on both floors, a slab per floor, fan convectors | 0 | R12-OWNER-EMITTER-P2 is not built | its four combinations, then through the list |
| Cooling | 0 | the plan heats only; `note_cooling` is untouched | the null: byte-identical |
| Probes (each present and absent) | 0 | opening states: floors from their fields | a lower floor with and without its sensor |

**Null control**: with parts 1 and 2 merged, all 50 golden scenarios are byte-identical, because none stores zone groups.

**Owed before part 4 merges**: the other 995 houses with four variants, on a box, and a closed-loop life of one house per row.

## 6. Cost, alternatives, questions

| Solve time | today | released zone engine | exact step |
|---|---|---|---|
| 25 golden scenarios, CPU s | 66.3 | 107.1 (1.61) | 118.0 (1.78) |
| 70 houses, ratio | 1 | 1.75 | 1.75 |
| One scalar step, one zone / two zones with a valve, µs | 7 / 191 | 299 / 1,376 | 405 / 1,450 |

The last row is the one R12-ONE-ENGINE-CPU's brief does not name: `simulate_step` is called in loops by `sysid.py`, `coordinator.py`, `away.py` and the optimizer's baseline. Those loops know their schedule and should ask for a trajectory. **Part 4 does not start before that row reports, and it must be measured on the exact step.**

**Lost.**

- *The released step as it is*: 7 of 70 houses worse, which the owner's rule blocks.
- *More sub-steps of the released step*: its error falls only in proportion to the work, and time is already the problem.
- *Today's explicit step for any number of zones*: byte-identical for one and two zones, but it needs more sub-steps the lighter a group is, and houses with groups would lose the guarantee they have.
- *The list in front of both steps*: both plants stay, and nothing is removed.

**Rules and constants added**: none. **Removed**: `EULER_MONOTONE_MAX_RATIO` stays for the valve only.

**Questions**

1. The brief asks for byte-identical rows and the roster for plans within -0.09 to +0.72 %. The first is impossible once the step changes: 0 of 25 golden scenarios stayed equal. I designed part 4 to the owner's one-number rule. Is that right?
2. If the CPU row cannot reach one percent, does tvofi accept the time, or do parts 1 to 3 stand alone? They are worth having by themselves.
3. R12-OWNER-COMBI-LAYERED revision 3 is not handed off (its ref is still 64246a40c7, verdict revise). This note needs one thing from it: that the store ends as two ordinary tanks. Then `buffer_exo_kw` and `combi_net_floored_kw` leave the engine too. If it keeps a share of a charge that goes below, that share is a third term in `_valved_flows`, not a second engine.

## 7. Evidence and order

- **Failing tests first**, `tests/features_model.py`. Part 1: a two-zone house and the same house stored as two groups give equal `zone_heat_losses`. Part 2: four groups, no valve, against 10 s steps, under 0.001 K (0.032 today). Part 3: the direct slab's curve equals the zone law's. Part 4: the scalar step is the batch's row for one, two and four zones.
- **Mutation lines**: the slab term in `phi`, the clip at 0, zone 1's ratio in `zone_ratios`, the floor fields in `zone_temperatures`, `bypasses_valve` in the draw.
- **Tests that name removed functions**: `tests/features.py` (46 places), `tests/features_model.py` (47), `tests/features_surface.py` (17), `tests/guard_pins.py` (9), `tests/physics_metamorphic.py` (7), `tests/arch_score_head.py` (3), `tests/features_plan.py` (1). A check of a law moves to the group form; a check that two copies agree goes with the copy.
- **Class checks** (`dev/audit/config/bugclasses.json`): P2 and N-duplicated-rule. The curve in section 3 is a P2 instance.
- **Hot files**: `thermal_model.py`, `valve_store.py`, `zone_physics.py`, `coordinator.py` (part 4 only). Parts 1 to 3 touch no coordinator. Part 4 merges behind R12-ONE-ENGINE-CPU, R12-OWNER-EMITTER-P3, R12-SIMPLIFY-P11, R12-NZONE-CONFIG-FLOW, R12-OWNER-COMBI-LAYERED and R12-OWNER-CIRCULATION-PLANNING. After emitter part 2 only `legacy_zone_groups` learns the new emitters.
- **Siblings**: `grep -nE "two_zone_enabled|nzone_active|zone_groups"` finds 134 lines in seven files. 25 are the optimizer's (R12-NZONE-SOLVER), and those that pick a published or measured track stay.

To run again, from a tree's root with `PYTHONPATH=tests/hastub:tests:custom_components:<proto>`: `duel.py ROWS OUT 0/1 90` with `rows.json` of `d12_no_worse`, then `read_duel.py OUT`; `step_laws.py`; `same.py OUT today|one|exact`; `cut.py TREE` makes the spike in a clean tree. On five golden scenarios the spike's plans equal the `one` arm to the bit. It carries the released step, so its score does not count part 2.
