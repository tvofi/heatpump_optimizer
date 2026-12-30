Fix review: changes needed 22fe976d3a84ef1de4d20fa3fb600c302f7b2acc

Round 3, engine part of Batch R + Combi. Difference 820242c65b..22fe976d3a. The physics of the join is right. What blocks is one planner fault left from round 2, two test files that stop part-way, one untrue notice and one check that a second patch undid. The lives are clearly better than on every older version.

Harnesses are in `harness/`, output in `out/`, logs in `logs/`. "Finder's" means unchanged from its own branch. `rh.py`, `balance3.py`, `hold3.py`, `join3.py`, `cures.py`, `mutants3.py`, `plan_reds*.py`, `surface_two.py` and `light_new.py` are this review's own. Paths are under `custom_components/heatpump_optimizer/` unless they begin with `tests/`.

## Findings, worst first

**1. A combi store's plan misses hot water although a cheaper plan without the miss exists. Blocks.** (F5 of 16660ed448, not cured; no commit of this range touches the solver.)
- House: 200 l + 300 l store from 50 C, 0 C outdoors, 12 h, prices .1/6 or .5/1.5.
- No pump outlet limit: the store must stand at 55.88 C at step 23 and stands at 55.03. All six cells miss 0.85 K. The solve says `optimal`.

| ceiling, prices | breach price | objective without it, shipped | an earlier charge, miss 0 |
|---|---|---|---|
| 21.2, .1/6 | 5965 | 18.05 | 16.44 |
| 21.3, .1/6 | 5965 | 18.09 | 16.47 |
| 23.0, .1/6 | 5965 | 18.09 | 16.47 |
| 21.2, .5/1.5 | 2130 | 23.30 | 22.94 |
| 21.3, .5/1.5 | 2130 | 23.21 | 22.89 |
| 23.0, .5/1.5 | 2130 | 23.31 | 22.98 |

- The better plan adds 0.2 kW at step 0 and gives 3.6 instead of 3.4 kW at step 15. It was found by hand, so the best may be better still.
- With an outlet limit of 55 C no schedule I tried does better than 0.10 K short; the shipped plan is 1.24 K short at worst. There the check's demand of no breach at all cannot be met, and the check should ask for the least that can be had.
- main has no breach in any of the eight cells.
- Harness: `plan_reds_cells.py`, `out/cells_head.out`, `out/cells_main.out`. In the tree: `tests/features_plan.py:11092`, `:11112`, `:11117`, `:11181`, `:11238`.
- Smallest repair: not proven here. The solve must try the charge that lifts the store to the readiness step before it accepts a priced miss.
- Carry: R12-OWNER-COMBI-LAYERED

**2. `tests/guard_pins.py` and `tests/features_surface.py` stop part-way, so the pins of this range's own cures never run. Blocks.**
- `pump_arbiter.py:813` (9e555824dc) reads `inp.params.combi_heat_stop_c`; the stand-ins in the tests have no such field. guard_pins stops after 9 checks, features_surface after 290.
- Behind that, guard_pins stops three more times, on calls to old signatures: `:14580` and `:14691` (`uncoupled_dhw_tracks`), `:14713` (`_run_span`), all from 17b1e66cce, and `:16182` (`_straight_flows`, e2c1c049c0).
- Stepped over (`out/guard_pins_step_over.diff`, call forms only), 2 of 1094 fail. Both expect the old behaviour: `:9059` wants a tank without a valve to stay at exactly 40.0 C (it now cools, as it should), and `:9022` replaces a function the curve no longer reads.
- Why it matters: of my mutants, eleven are seen by guard_pins and not by physics_metamorphic, the other script I ran in that pass (section 7). As the files stand, guard_pins sees none of them.
- `tests/features_model.py:15746`, 1 of 1186: wants the store type forgotten at migration, which 713afce55f rightly stopped.
- Smallest repair: the field on the stand-ins, five call sites, three expectations.
- Carry: R12-ONE-ENGINE

**3. A store maximum below 60 C is now reported as the heat pump's outlet setting. Blocks (a false statement to the owner).** (N2 of 29615903d9, half cured.)
- House: combi store, maximum 55 C, no outlet limit entered. Base said "the heat pump stopped". Head says "the heat pump's maximum outlet temperature setting is 55 °C ... Raise the maximum outlet temperature setting" (`strings.json:2877`). That setting is empty in this house; the one to change is the buffer tank's maximum.
- `legionella.py:284` and `:794` hand the store's maximum over as the outlet limit.
- Harness: `cures.py`, rows N2; the finder's `notice.py` drives the judge alone and is flat by design.
- Smallest repair: a text of its own for the store's maximum, chosen when that is the lower of the two.
- Carry: R12-OWNER-COMBI-LAYERED

**4. One patch undid another: a one-zone house without a valve no longer steps to the bits of its batch. Blocks only as a red check of the branch.**
- `zone_physics.py:842` (`_step_unvalved_1z`) adds with Python's `sum`, from the first judge's diff (c04937a6c2). The surface judge's diff put every lone step on `step_nodes`; this one was missed. The gap is 1.07e-14 K, so no house feels it.
- Seen by `tests/features_surface.py:11084`, which that judge had green.
- Smallest repair, tried: `new_x = step_nodes(law, np.array(driven)[:, None], gain_air[:, :1] * h0)[:, 0].tolist()`. That check then passes and the 192 setups stay equal. Only those were re-run.
- Carry: R12-ONE-ENGINE

**5. Other red checks. The next commits must settle each one; I found no product fault behind them, but the first two are not fully explained.**
- `features_plan.py:11178`, `:11184`: a combi plan takes 14 104 tank steps against 10 000 allowed; main took 6 478 on its one-node store. Work, not money.
- `features_plan.py:11082`: the head asks for no hold after a combi cycle, as for a separate tank; main asked for 2 steps. The cycle and the hot water are served.
- `features_plan.py:7195`: one arm runs where two are asked for; the plans agree.
- `features_plan.py:2845`, new since round 2: base passed it on a margin of a few millionths in the score, and at the head no such case is left. The example has gone, not shown to be a fault.
- `features_surface.py:14397`, new since round 2: a plan has tipped between near-equal ones. Objective 87.029 against 87.049 at base. The heat the check asks about is now 0.12 kW in one step and avoids 0.004 K. At four other start temperatures nearby the reason is given as before. The example needs moving. The cause is the tank's cooling in the lone step.
- `generality_matrix.py`, 4 rows (F7): store maximum 52 C under a set-point of 55 C is refused, which is what `config_flow.py:3761` says. The question to the builder is unanswered; the rows and the rule cannot both stand.
- Carry: R12-OWNER-COMBI-LAYERED

**6. Two exemptions in `tests/optimality.py:768-780` state figures that are not the head's. Note.**
- Two two-zone cells are now exempt from the optimality bar. The texts say 0.37 % and 1.00 %; the judge who added them measured 0.94 % and 0.66 % at 820242c65b, and 0.37 % and 1.00 % on its base. An exempt cell is not checked at all.
- Smallest repair: state the head's figure and hold the cell to it.
- Carry: R12-ONE-ENGINE

**7. One repair is held only by a scan of the source. Note.** With `published_plan.py:204` put back to the user's number, no check of a shown value fails; only the list of allowed readers in features_model.py does. Smallest repair: one check of the published target on a combi store with a coil.
- Carry: R12-ONE-ENGINE

## 1. The round 2 findings, before and after

| finding | harness | base | head |
|---|---|---|---|
| 29615903d9 F1, 16660 F4: tank without a valve | finder's `bal_nv.py`, day residual; `cures.py`, 500 l from 45 C after 48 h | 1.78 kWh; 45.00 C | 0.001 to 0.046 kWh; 38.27 C (main's rule gives 38.27) |
| 29615903d9 F2, 16660 F2: bent curve with a direct slab | finder's `direct_rooms.py`, flow for 21 C, six cases | 39.20 33.85 28.50 41.84 35.71 29.58 | 39.73 34.51 29.13 42.59 36.77 30.67, a5b4956115's figures |
| 16660 F1: two circuits in a zone | finder's `steady.py`, room at -15/-5/5 | 25.31 24.04 22.77 (one zone), 23.24 22.58 21.92 (two) | 21.00 in all six |
| 16660 F3: shift with floor heating | `cures.py` from the finder's words, tank drop without and with +4 K | 2.87, 2.87; two zones 1.84, 1.84 | 2.87, 4.88; 1.84, 3.85 (radiators 2.61, 4.63 on both) |
| 29615903d9 F3: features_model | the file whole | 16 FAIL, stops | runs to its end, 1 FAIL (finding 2); the start state's checks pass |
| 29615903d9 N1: uniform store's cycle | finder's `uniform.py`, seven cases with a cycle due | 0 of 7 reach 60 C | 7 of 7 |
| 29615903d9 N2: reason of a short cycle | `cures.py` | "stopped" | "max_outlet": **finding 3** |
| 16660 F5: missed hot water | `plan_reds_cells.py` | 8 of 8 cells | 8 of 8, same numbers: **finding 1** |
| 16660 F6: disconnected pins | the file whole | not called | called, but never reached: **finding 2** |
| 16660 F7: matrix rows | `generality_matrix.py` | 4 failed | 4 failed: finding 5 |
| 34dcc0f86c 1: tests run to their end | the files whole | three stop | features_model, features_dhw and features_plan run on; guard_pins and features_surface now stop |
| 34dcc0f86c 2, 3: options page | finder's `combi_refusals.py` | five wrong rows | same output to the letter: **not cured** |
| 34dcc0f86c 4, 5, 9: claims, documents, texts | `git diff` | | no line touched: **not cured** |
| 34dcc0f86c 6: type forgotten | `cures.py` | lost | kept, dropped for tank in tank only |
| 34dcc0f86c 7: widened bounds | `git diff` | 0.05 kW, 0.01 | not touched: **not cured** |
| 34dcc0f86c 8: tests against code | | | exchanger settled in features_surface; features.py not judged |
| 202aa470a2, combi stop (c33) | finder's `r33.py`, fields renamed | loop writes 46 48 50 53 55 | 45 in all five |

The rows marked not cured are pages, texts and claims. If they belong to the next commits, those must carry them.
Carry: R12-OWNER-COMBI-LAYERED

## 2. The join

- **The two judges' checks hold at the head.** Lone step against batch: 0 of 9000 random houses differ by more than 1e-9 K (two seeds; base 128 of 1500), and 0 of 192 setups differ at all (base 64).
- **Wider, `join3.py`:** 1200 houses walked 12 steps, with what the judges left out: wood tank alone and joined, second source, learned emitters, curve shift, part load, outlet limit, changing wind and valve targets. Worst gap 9e-14 (base 2.9). A schedule alone equals itself as one of three rows, exactly.
- **One law?** The physics is one: same operators, same split, same standing loss for the lone step, the batch and the prepared plant. It is still written twice for houses without a valve (`_unvalved_flows`, `_direct_q_list`) and three times counting `_step_unvalved_1z`. Only the tests hold them together, and finding 4 is what that costs.
- **The speed patch beside the tank's own loss: still true.** In 236 houses without a valve the tank was opened at 12 C and at 62 C: rooms and refused heat move by exactly 0.

## 3. Energy balance

- 400 random houses over 48 h in 2 minute steps (`balance3.py`): one, two and one to four zones, two circuits in a zone, slab around the valve, wood tank alone and joined, second source, with and without a valve. Worst residual 0.006 kWh (`out/balance3.txt`).
- 240 random combi houses over 24 h (`balance_combi.py`, the finder's ledger): layered, unasked, uniform, tank in tank, in one zone, two zones and beside a direct slab. Worst 0.32 kWh a day at 30 minute steps, the size the finder gave for the step length.
- Null: 0.05 kW planted shows as 2.40 kWh in 48 h and 1.26 to 1.33 kWh in 24 h.
- The finder's ledger was corrected in one place: it booked a charge before the pump's outlet limit cut it. Uncorrected it shows up to 14 kWh, the same on both trees.

## 4. Steady state

200 random houses, -15, -5 and 5 C, with and without wind, straight and learned curves: none of the 193 walked is off the target by 0.05 K, worst 0.001 K (`hold3.py`). Seven needed more than the 78 C I allowed and were not walked; houses held by their gains alone would be named, none was. A bent curve was walked in 39 of them, 30 beside a direct slab.

## 5. The combi stop

No write above it was found. 3000 cases drawn from every duty, flow and return targets, stops 41.3 to 60, outlet limits, boosts, heating ceilings and entity maxima, five passes of the power loop each: 0 over the stop, 0 higher than without it. The finder's own 5760: 0 higher. So it cannot start an idle pump that would not have started without it. The off-restore, a frost hold and an indoor set-point do not read the stop, by design as I read it: they give back the owner's value or are no water temperature. Not driven here.

## 6. Lives

Four days counted after half a day lived in, end heat counted, the plant taking nothing from the tree (the finder's `life.py` and its `plant.py`). Changes of mine: a plan every hour, not every half hour, on all versions; a uniform store (stirred, one pair of pipes) and a tank in tank. "Seed" is a price noise of one in a million, which shows how far a plan tips by itself. v11.3.5 lived exactly as main in the three pairs run, so main stands for it in the others. v11.2.0 was not run on the uniform store, nor on tank in tank at -10 C; only the field house has two seeds.

| house | out C | seed | tree | net a day | kWh a day | K.h tap under 45 | K.h under 20 C day | night under 19.5 | rooms C | warmest store | starts | end heat kWh |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| field | -10 | 1 | v1120 | 64.98 | 42.9 | 0.56 | 0.0 | 0.0 | 20.17-21.38, mean 20.87 | 50.5 of 70 | 33 | 7.74 |
| field | -10 | 1 | v1135 | 69.69 | 46.6 | 0.00 | 0.0 | 0.0 | 21.03-21.16, mean 21.09 | 50.3 of 70 | 96 | -0.5 |
| field | -10 | 1 | main | 69.69 | 46.6 | 0.00 | 0.0 | 0.0 | 21.03-21.16, mean 21.09 | 50.3 of 70 | 96 | -0.5 |
| field | -10 | 1 | head | 44.86 | 43.7 | 0.00 | 0.0 | 0.0 | 20.53-21.07, mean 20.81 | 50.8 of 70 | 32 | 1.67 |
| field | -10 | 2 | v1120 | 67.71 | 42.8 | 0.79 | 0.0 | 0.0 | 20.39-21.45, mean 21.01 | 49.9 of 70 | 27 | 5.67 |
| field | -10 | 2 | v1135 | 69.68 | 46.6 | 0.00 | 0.0 | 0.0 | 21.03-21.15, mean 21.09 | 50.4 of 70 | 96 | -0.34 |
| field | -10 | 2 | main | 69.68 | 46.6 | 0.00 | 0.0 | 0.0 | 21.03-21.15, mean 21.09 | 50.4 of 70 | 96 | -0.34 |
| field | -10 | 2 | head | 42.97 | 43.0 | 0.00 | 0.0 | 0.0 | 20.49-21.05, mean 20.77 | 50.9 of 70 | 26 | -1.73 |
| field | 7 | 1 | v1120 | 22.66 | 14.5 | 0.04 | 0.0 | 0.0 | 20.79-21.57, mean 21.26 | 49.9 of 70 | 49 | -0.24 |
| field | 7 | 1 | main | 21.98 | 14.5 | 0.00 | 0.0 | 0.0 | 21.01-21.52, mean 21.29 | 50.1 of 70 | 65 | -1.03 |
| field | 7 | 1 | head | 14.91 | 12.3 | 0.03 | 0.0 | 0.0 | 20.42-20.92, mean 20.66 | 49.7 of 70 | 44 | 0.2 |
| field | 7 | 2 | v1120 | 23.12 | 14.3 | 0.13 | 0.0 | 0.0 | 20.86-21.54, mean 21.29 | 49.6 of 70 | 52 | -1.53 |
| field | 7 | 2 | main | 21.93 | 14.8 | 0.00 | 0.0 | 0.0 | 21.07-21.5, mean 21.31 | 50.0 of 70 | 59 | -1.59 |
| field | 7 | 2 | head | 15.69 | 12.4 | 0.05 | 0.0 | 0.0 | 20.47-20.94, mean 20.68 | 50.1 of 70 | 42 | 0.41 |
| field-tank | -10 | 1 | main | 69.08 | 46.6 | 0.00 | 0.0 | 0.0 | 21.02-21.16, mean 21.09 | 50.4 of 70 | 96 | 0.06 |
| field-tank | -10 | 1 | head | 44.29 | 43.3 | 0.02 | 0.0 | 0.0 | 20.49-21.05, mean 20.77 | 50.8 of 70 | 31 | 1.04 |
| field-tank | 7 | 1 | v1120 | 23.95 | 14.4 | 0.06 | 0.0 | 0.0 | 20.71-21.56, mean 21.24 | 50.0 of 70 | 51 | 0.6 |
| field-tank | 7 | 1 | v1135 | 22.67 | 13.9 | 0.00 | 0.0 | 0.0 | 20.93-21.55, mean 21.25 | 50.4 of 70 | 71 | -3.05 |
| field-tank | 7 | 1 | main | 22.67 | 13.9 | 0.00 | 0.0 | 0.0 | 20.93-21.55, mean 21.25 | 50.4 of 70 | 71 | -3.05 |
| field-tank | 7 | 1 | head | 15.69 | 12.3 | 0.10 | 0.0 | 0.0 | 20.4-20.99, mean 20.67 | 50.2 of 70 | 44 | -1.59 |
| field-uniform | -10 | 1 | main | 70.24 | 47.9 | 0.00 | 0.0 | 0.0 | 21.02-21.19, mean 21.1 | 51.0 of 70 | 86 | 0.04 |
| field-uniform | -10 | 1 | head | 56.93 | 46.5 | 0.10 | 0.0 | 0.0 | 20.87-21.18, mean 21.06 | 55.0 of 70 | 33 | -1.49 |
| field-uniform | 7 | 1 | main | 21.72 | 16.0 | 0.00 | 0.0 | 0.0 | 21.19-21.45, mean 21.35 | 50.4 of 70 | 60 | 1.27 |
| field-uniform | 7 | 1 | head | 19.11 | 17.0 | 0.00 | 0.0 | 0.0 | 21.16-21.47, mean 21.34 | 54.1 of 70 | 34 | -1.0 |

- **Money.** Field house: 36 to 38 % under main at -10 C and 28 to 32 % at 7 C; under v11.2.0 31 to 37 % and 32 to 34 %. Tank in tank: 36 % and 31 % under main. Uniform: 19 % and 12 %. The seeds move a cost by at most 5 %.
- **Hot water.** The head misses at most 0.10 K.h under 45 C at the tap in four days, main none, v11.2.0 up to 0.79.
- **Rooms.** No hour under 20 C by day or 19.5 C by night anywhere, none over 23 C. In the field and tank-in-tank houses the head keeps the mean 0.3 to 0.6 K under main's. By my estimate that is about 1 to 2 kWh of heat a day, a small part of the saving; most of it is that the head buys at other hours.
- **Store.** Warmest 55.0 C, limit 70.

## 7. Tests

- **Weaker without a stated reason:** the two exemptions of finding 6, and nothing else I would block on. 63 changed or removed checks were listed. Many in guard_pins became stricter (a bound became an exact figure). The removed ones ask about the one-node store or the flux exchange, which are gone. `features_model.py:15330` lowers 40 settings to 39; the judge's report gives the reason (the coil acts on combi stores only, checked there), the file does not.
- **Mutants,** 16 of my own in the changed lines:

| mutant | place | seen by |
|---|---|---|
| standing tank does not cool | zone_physics.py:268 | physics_metamorphic |
| shift reads the slab | zone_physics.py:304 | guard_pins |
| lone step feeds the first circuit only | zone_physics.py:841 | guard_pins |
| curve leaves out the slab's resistance | valve_store.py:834 | guard_pins |
| bent curve skipped for a direct slab | valve_store.py:955 | guard_pins |
| ramp ignores the lower part's share | thermal_model.py:3270 | guard_pins |
| stop missing in the loop, in the level map, in the hold (3) | pump_arbiter.py:949, :841, :804 | guard_pins |
| store maximum unknown to the cycle | legionella.py:286 | guard_pins |
| identification sends all heat through the slab | sysid.py:245 | guard_pins |
| store type forgotten | thermal_model.py:1231 | guard_pins |
| cycle named in a mode without hot water | dhw_planner.py:1194 | features_dhw |
| negative free heat let through | thermal_model.py:3368 | features_surface, stepped over |
| part-load factor dropped without a valve | thermal_model.py:2135 | features_model |
| the user's number shown as the tank's target | published_plan.py:204 | features_model, a source scan only (finding 7) |

  None survives, but only because guard_pins and features_surface were stepped past their stops. The eleven credited to guard_pins were not tried in the slower files.

- **The 16 dropped ledger entries:** true. For each the pinned line is no longer in its function at the head, and the ledger's own check finds 0 problems (base 21). "Stale" is the result of this range's edits: all 16 were valid at 820242c65b. 24 more places are unpinned than there (140 against 116, cap 779).
- **Whole runs at the head** (Python 3.14.7, one BLAS thread, GOLDEN_REF main):

| script | rc | result |
|---|---|---|
| physics_metamorphic.py | 0 | all 38 pass |
| features_dhw.py | 0 | passes |
| optimality.py | 0 | passes |
| backtest.py | 0 | passes |
| features_model.py | 1 | 1 of 1186 |
| features_plan.py | 1 | 10 fail |
| features_surface.py | 1 | stops after 290 checks; stepped over, 2 of 1474 |
| guard_pins.py | 1 | stops after 9 checks; stepped over, 2 of 1094 |

## 8. light_new/shoulder

Right. The recorded figure is processor time against a reference solve, not money. The solve now needs 26 evaluations where main needs 364; ratio 2.4 at the head and 12.8 on main, on a busy box. The plan is no dearer: 3.812 against 3.821, objective 1119.59 against 1131.66, no time under the floor in either. Played through both simulators, both plans end within 0.005 K in the room; the head's slab ends 0.17 to 0.19 K cooler. New range for the check: 0.86 to 9.0.

## Not covered

- features.py, entities.py, the goldens, mypy and the whole mutation scan.
- The merge with main; the archscore pair; `carry_audit.py`.
- The architecture beyond the join; policy files.
- Work was shared with helpers that ran scripts and listed changes; the judgements are this review's.
