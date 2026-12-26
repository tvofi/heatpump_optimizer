# R12-ONE-ENGINE: every house runs on one list of zones

Longer than two pages, because the orders ask for the matrix and the evidence here.

Revision 2, after the verdict 1ff6a2ee02 on 65fbeed8. What changed: the emitters' conductance per zone (section 1), a legacy zone's loss as its own weight (section 1), the acceptance rule and the order (section 4), the matrix, and the lists of section 7.

No finder harness: the evidence is the judge's 127 rows (`audit/r12-special-cases-judge` b752a0e032, `decisions.tsv`, group R13) and the runs under `proto/`. Read at `origin/main` fa4cebecc8; for part 1 also at 672522c0f8, the newest commit of R12-SIMPLIFY-P08, which has not handed off yet; for the emitters at 1e047a5b3d, the open snapshot of R12-OWNER-EMITTER-P2. Every function this note removes is still in place at P08's commit. The rows part 4 waits for (R12-ONE-ENGINE-CPU, R12-SIMPLIFY-P11, R12-OWNER-EMITTER-P2, R12-OWNER-COMBI-LAYERED) have no handoff ref yet. Files without a folder are in `custom_components/heatpump_optimizer/`. The spike is a shape, never merged.

**In short**

- One list, `ThermalParameters.zones`: the stored groups, or what `legacy_zone_groups` makes of one or two zones. The zone engine reads only that list, and today's explicit one- and two-zone steps go: 21 functions, 1,161 lines net, architecture score +4.38, no metric up.
- **The released zone engine is not good enough for this as it stands.** Judged in a reference plant with 30 s steps, its plans are worse than today's in 7 of 70 houses. With the zone step solved exactly it is 2 of 70, both small. So the step is repaired first (part 2).
- **One plant has two laws today**: the valve curve of a floor slab fed around the valve. It is settled on its own (part 3).
- **Solve time is 1.6 to 1.8 times today's.** Part 4 lands only with or after R12-ONE-ENGINE-CPU, and only at the limits in section 4.
- **Every part is judged by the one-number rule** of 25 December. Parts whose plans must not move also show a null.

## 1. Owner and shape

The owner is the zone engine, `zone_physics.py`. `zone_groups.py` owns the list, `valve_store.py` the circuits' split. `thermal_model.py` and the learners only call them. `tests/seam_map.json` has no row for these four files.

| Where | Before | After |
|---|---|---|
| `thermal_model.py` | `nzone_active` and `two_zone_enabled` choose one of three plants, in the scalar step and again in the batch | `zones` and `zone_ratios`. `simulate_step` is `step_implicit_nzone`; `simulate_trajectory` is the batch's first row |
| `zone_physics.py` | backward Euler for groups; `step_legacy_two_zone` | one step, exact for heat held over it; the legacy step goes |
| `emitters.py` (from R12-OWNER-EMITTER-CONDUCTANCE) | a total, and the radiators' and the floor's figures | one conductance per zone, in the order of `zones` |
| `valve_store.py` | a single-zone, a two-zone and a group form of the draw, the curve and the source's lift | the group form |
| `zone_groups.py` | functions read `p.zone_groups` | they read `p.zones`. A one- or two-zone house opens from the state's own floor fields |
| learners | the lower floor is a case of its own | it is zone 1 of the list |

Invariants:

- `legacy_zone_groups` stays the only place that knows "one zone" or "two floors".
- A schedule alone equals its row in a batch, to the bit.
- Stored keys keep their names (`lower_floor_loss_ratio` is zone 1's ratio), so there is no migration.
- `several_zones` and the layout may not ask the list: the list asks `slab_fed_direct`, which asks the layout. The spike recursed there.

**A zone's loss.** A legacy zone's loss is its own `ua_share`, which `legacy_zone_groups` already states in kW/K. Only stored groups, whose shares are weights, divide the house's loss:

```python
own = tuple(g.ua_share for g in legacy_zone_groups(self))
if not self.zone_groups: return own
house, shares = sum(own), sum(g.ua_share for g in self.zone_groups)
return tuple(house * g.ua_share / shares for g in self.zone_groups)
```

The test for two zones goes from this function too. `proto/own_weight.py`, 20,000 random houses of each kind, zone losses and house loss compared to the bit:

| | one zone | two zones | stored groups |
|---|---|---|---|
| Own weight, houses that move | **0** | **0** | **0** of 40,000 |
| Revision 1's share, houses that move | 1,447 | 3,355 | |

**A zone's emitters.** Behind a valve each zone's conductance comes from the emitter owner, never from the total times `emitter_share`. A house that has learned its emitters has another split than its shares say, and part 4 would have lost it. The list is the nameplate total times each zone's `emitter_share` where nothing is learned, for any number of zones, and the owner's learned figures otherwise. It adds up to the total. One zone's entry is therefore the total: in the snapshot the `floor` field of a one-zone house at evidence 0 is 0.700 where its total is 1.167.

- **Five readers take it**: the draw, the curve and the equilibrium (`_valve_draw_circuits`, `nzone_flow_set`, `nzone_valve_delivery` in `valve_store.py`), `nzone_substeps` in `zone_physics.py`, and `_held_groups` in `sysid.py`, which the verdict does not name. `_nzone_top_equilibrium` gets it through its circuits.
- `emitter_share` keeps splitting the pump's heat where there is no valve.
- **R12-OWNER-EMITTER-P2 makes the change.** It owns `emitters.py`, and section 4 of its approved design (b6f41676) already has `emitter_circuits` return a list that the group step loops over. It is a null for every house at that point: stored groups stay at the nameplate, and no other house runs the group form. Part 4 starts by checking that no reader multiplies by `emitter_share` behind a valve. If P2 hands off without it, it is part 4's first commit.

`proto/circuits.py` on the snapshot, `circuits_edit.py` applied: today's step against the zone engine, both at 30 s, over one day. Radiators / floor in kW/K, the curve at -15 °C, and the largest difference in any zone's air:

| House, `emitter_evidence` | Today | Total times share | One list |
|---|---|---|---|
| Two floors, 0 | 0.467 / 0.700, 27.1 °C | the same, 0.001 K | the same, 0.001 K |
| Two floors, 0.5 | 0.159 / 0.477, 32.4 °C | 0.255 / 0.382, 30.9 °C, **0.55 K** | the same as today, 0.001 K |
| Two floors, 1 | 0.054 / 0.326, 39.8 °C | 0.152 / 0.228, 36.5 °C, **1.01 K** | the same as today, 0.001 K |
| One zone, floor or radiators, 0, 0.5 and 1 | 1.167 down to 0.163 | the same, 0.001 K | the same, 0.001 K |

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
- The table's two worse houses are `row 66` and install 33. The review ran both with five price variants: +0.038 on the mean for each, and the ranges overlap, so both are equal. **Two variants are too few: the houses still owed run with five.** An eighth flagged house (835) did not finish in time and is not counted; it is among those owed.
- Behind a valve the draw stays explicit, so the exact step gains nothing there for groups.
- It stays monotone. Over 3,000 random houses of 1 to 32 groups the smallest coefficient was -5e-11, which is rounding. The build clips it at 0. A house at the outdoor temperature drifts by less than 1e-10.
- **Limit**: the reference plant shares the product's equations. It judges the time step, not the physics.

## 3. The one law that differs

Both engines were run on one schedule with 30 s steps over 62 distinct plants. In 57 no zone differs by more than 0.004 K. The five others are all `valve_upper_direct_slab` with a valve, up to 0.22 K. The cause is `valve_flow_set`: for that layout it adds up the two losses and leaves out the slab's resistance. The curve comes out at 27.4 °C where the zone law, and today's law for every other two-zone house, gives 29.0 (at -15 °C). The zone law already covers this case, so today's branch goes, in a part of its own.

**Before and after.** The review ran all 16 houses with an active direct slab, each plan in its own plant: 13 equal, 1 better, 2 marked worse (821, 829). That compares two plants. With both plans in one plant, four houses (813, 821, 825, 829) under each curve were 8 of 8 equal. So part 3's claim plays both plans in one plant, for all 16; 12 are owed.

**What the docstring must say.** The curve is exact for a direct slab only while the tank stands at the curve. With a hotter tank both laws put the house's mean over its target, the zone law by more: 25.5 °C against 24.8 at a target of 23 (house 807, -15 °C outside, tank at 35). That follows from one rule for every circuit, and no case is added for it.

An unvalved one-zone house shows a second difference that moves no room: its idle tank cools in the zone engine and stands still today, up to 5.7 K. Part 4 checks who shows that figure.

## 4. Parts

Four parts, each its own handoff and pull request.

| Part | Size | Removes | Plans | Starts |
|---|---|---|---|---|
| **1. The list** | M | the zone forks in `zone_heat_losses`, `zone_loss_bases`, `house_heat_loss_base`, `envelope_thermal_mass`; the display rows first (D1-141, 147 to 149, 152, 154); `split_zones`, `stored_splits`, `reanchored` and `read_groups` over the list | must not move, any house: **null** | when this note is approved, on P08's head |
| **2. The exact step** | S | `s_inv`, `alpha`, `beta`, `k_slab_eff` | one and two zones must not move: **null**; stored groups move | on part 1's head |
| **3. The direct slab's curve** | S | that branch of `valve_flow_set` | only `valve_upper_direct_slab` moves, claimed; **null** elsewhere | on part 2's head |
| **4. The switch** | L | the 21 functions; the learners' rows that need the engine: D1-048, 050, 058 and `_held_equilibrium` (D1-286 to 291, 295) | every solver golden moves, claimed with its direction | below |

**Acceptance, every part**: the one-number rule of 25 December, per matrix row, in the independent plant. It replaces both older lines, "byte-identical" and "-0.09 to +0.72 %". A null means equal to the bit, with no tolerance.

**Part 4 lands only with or after R12-ONE-ENGINE-CPU**, when both hold, measured on the exact step:

- every house a user can set up solves in 30 s on the box; row 20's named exception falls with it;
- the median solve is at most 1.1 times main's. The 70 houses give 1.75 now, so the CPU row has to take about 37 % off the exact step's solve.

D1-150, 151 and 153 are named in the roster but are not in group R13 of `decisions.tsv`. The optimizer's own `two_zone_enabled` branches belong to R12-NZONE-SOLVER. Its `zone_table` should read `p.zones` when part 1 lands.

## 5. Combination matrix

From `population_axes` through the rows of `d12_no_worse` (91d79c7303). 90 of its 1,065 non-table houses were drawn at random, 70 compared.

| Setup | Compared | Exact step against today | Test |
|---|---|---|---|
| One zone, no valve | 19 | none worse | part 4 golden |
| One zone, valve (manual, smart read, smart write) | 17 | none worse with five variants (`row 66`, install 33) | the same, plus both houses by name |
| Two floors, valve, learned emitters at 0.5 and 1 | `circuits.py` | equal within 0.002 K at 30 s | part 4: old step against new, both evidences; null at 0 |
| One zone, valve, learned emitters, floor or radiators | `circuits.py` | equal within 0.001 K at 30 s | the same |
| Two zones, no valve | 13 | none worse | part 4 golden |
| Two zones, valve, wood tank or direct slab | 21 | none worse, install 974 better | the same; part 3's curve row |
| Combi store | 20 drawn, **not compared** | R12-OWNER-COMBI-LAYERED replaces that plan | its two tanks run as the rows above; **a condition of part 4's merge** |
| Zone groups | 4 groups, with and without valve | step error only | closed plans, **a condition of part 2's merge** |
| Room heat, external heat, learned lower-floor ratio | the review, with and without a valve | equal within 0.0007 K at 30 s | a row each in part 4 |
| Second source, metered heat, humidity, learned gains | 0 | the group forms exist | a row each in part 4: old step against new at 30 s, under 0.01 K |
| Radiators on both floors, a slab per floor, fan convectors | 0 | R12-OWNER-EMITTER-P2 is not built | its four combinations at constant heat, old step against new: `legacy_zone_groups` takes each floor's kind and slab from it |
| Actuators: heat curve, supply set-point, frequency, on/off switch, written valve | same, not read | the engine takes heat and a curve, never which actuator sets them | the null of parts 1 and 2 |
| Cooling | 0 | the plan heats only; `note_cooling` is untouched | the null: byte-identical |
| Probes (each present and absent) | 0 | opening states: floors from their fields | a lower floor with and without its sensor |

**Null control.** Part 1: `own_weight.py`'s comparison becomes a check over random one- and two-zone houses and stored groups, since the default house and the goldens are equal either way. Parts 1 and 2: all 50 golden scenarios to the bit, because none stores zone groups. Part 3: the same less the direct slab.

**Owed before part 4 merges**: the other 995 houses with five variants, on a box; the combi rows; and a closed-loop life of one house per row.

## 6. Cost, alternatives, questions

| Solve time | today | released zone engine | exact step |
|---|---|---|---|
| 25 golden scenarios, CPU s | 66.3 | 107.1 (1.61) | 118.0 (1.78) |
| 70 houses, ratio | 1 | 1.75 | 1.75 |
| One scalar step, one zone / two zones with a valve, µs | 7 / 191 | 299 / 1,376 | 405 / 1,450 |

The last row is the one R12-ONE-ENGINE-CPU's brief does not name: `simulate_step` is called in loops by `_advisor_replay` in `topology.py`, `away.py` and the optimizer's baseline. `sysid.py` and `coordinator.py` call it singly; the callers of those were not traced. Those loops know their schedule and should ask for a trajectory. This list goes to R12-ONE-ENGINE-CPU.

**Lost.**

- *The released step as it is*: 7 of 70 houses worse, which the owner's rule blocks.
- *More sub-steps of the released step*: its error falls only in proportion to the work, and time is already the problem.
- *Today's explicit step for any number of zones*: a null for one and two zones, but it needs more sub-steps the lighter a group is, and houses with groups would lose the guarantee they have.
- *Conductance in the list itself, as `emitter_share` weighed by what is learned*: the same field splits the pump's heat where there is no valve, so one number would mean two things.
- *A last-bit tolerance for part 1*: a null is then no longer a null, and the shape that needs none is shorter.
- *The list in front of both steps*: both plants stay, and nothing is removed.

**Rules added**: a zone's circuit behind a valve has the owner's conductance. Without it a house with learned emitters is up to 1 K wrong. **Constants added**: none. **Removed**: `EULER_MONOTONE_MAX_RATIO` stays for the valve only. **Architecture score**: +4.38 for the spike, which carries neither the exact step nor the emitter list; each part gives its own before and after.

**Open point.** R12-OWNER-COMBI-LAYERED revision 3 is not handed off (its ref is still 64246a40c7, verdict revise). This note needs one thing from it: that the store ends as two ordinary tanks. Then `buffer_exo_kw` and `combi_net_floored_kw` leave the engine too. If it keeps a share of a charge that goes below, that share is a third term in `_valved_flows`, not a second engine.

## 7. Evidence and order

- **Failing tests first**, `tests/features_model.py`. Part 1: `zone_heat_losses` of a two-zone house is its two configured losses, the second times its ratio (today it is empty), and `own_weight.py`'s random houses to the bit. Part 2: four groups, no valve, against 10 s steps, under 0.001 K (0.032 today). Part 3: the direct slab's curve equals the zone law's. Part 4: the scalar step is the batch's row for one, two and four zones; a two-floor house at evidence 0.5 and 1 keeps today's circuits and curve.
- **Mutation lines**: the slab term in `phi`, the clip at 0, zone 1's ratio in `zone_ratios`, the floor fields in `zone_temperatures`, `bypasses_valve` in the draw, each of the five readers of the conductance list, the legacy branch of `zone_loss_bases`.
- **Tests that name removed functions**: `tests/features.py` (46 places), `tests/features_model.py` (47), `tests/features_surface.py` (17), `tests/guard_pins.py` (9), `tests/physics_metamorphic.py` (7), `tests/arch_score_head.py` (3), `tests/features_plan.py` (1). A check of a law moves to the group form; a check that two copies agree goes with the copy.
- **Part 2 changes two checks in `tests/features_surface.py`** (at fa4cebecc8). The one at 10488 reads `s_inv`: it asks the same of `phi` and `gain`, nowhere negative. The energy balance of 32 rooms at 10505 charges the loss at the air at the end of the step, which is true of backward Euler only; with the exact step it reads 0.044 kWh that is not lost. It must take the loss over the step. The air inside a step is the same function at a shorter `dt`.
- **Other places that name removed functions**, all part 4: `tools/audit/classes/p2_fact_twice.py` reads `emitter_delivery` at 488 to 496, 641 and 718; `tests/mutation_survivors.json` and the mutation ledger; comments at `sysid.py` 840, `optimizer.py` 1132, `dhw_planner.py` 831, `flow_lift.py` 114 and `heat_price.py` 44.
- **Split of the class check.** `tests/class_ratchet.py` runs `p2_fact_twice.py` on the pull request. If that job takes it from main, part 4 goes as p1, the class check alone, reading the group form's draw where `emitter_delivery` is gone, and p2, the rest (`fixer.md`).
- **Class checks** (`dev/audit/config/bugclasses.json`): P2 and N-duplicated-rule. The curve in section 3 is a P2 instance.
- **Hot files**: `thermal_model.py`, `valve_store.py`, `zone_physics.py`, `coordinator.py` (part 4 only). Parts 1 to 3 touch no coordinator, and part 1 conflicts with P08 if it starts from main. Part 4 merges behind R12-ONE-ENGINE-CPU, R12-OWNER-EMITTER-P3, R12-SIMPLIFY-P11, R12-NZONE-CONFIG-FLOW, R12-OWNER-COMBI-LAYERED and R12-OWNER-CIRCULATION-PLANNING. From emitter part 2, `legacy_zone_groups` takes each zone's kind and slab, and the five readers its conductance.
- **Siblings**: `grep -nE "two_zone_enabled|nzone_active|zone_groups"` finds 134 lines in seven files. 25 are the optimizer's (R12-NZONE-SOLVER), and those that pick a published or measured track stay.

**Not run**: any product test; the 995 houses; 12 of part 3's 16 in one plant; closed plans of stored groups; combi rows; learned emitters in a closed plan (30 s runs on one schedule only).

To run again, from a tree's root with `PYTHONPATH=tests/hastub:tests:custom_components:<proto>`: `duel.py ROWS OUT 0/1 90` with `rows.json` of `d12_no_worse`, then `read_duel.py OUT`; `step_laws.py`; `same.py OUT today|one|exact`; `cut.py TREE` makes the spike in a clean tree. On five golden scenarios the spike's plans equal the `one` arm to the bit. It carries the released step, so its score does not count part 2. `own_weight.py` runs on the same tree. `circuits_edit.py TREE` then `circuits.py` run on a clean tree of 1e047a5b3d.
