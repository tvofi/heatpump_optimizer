# R12-OWNER-COMBI-LAYERED: a combi store is a hot-water tank on top of a buffer tank

Above the cap. No finder harness: owner report (#3225, #3398, #3529). Revision 4, the re-cut, on the verdict at `24d4e7d173` and the orchestrator's six rulings on it.
Read at `origin/main` `959b258ff4`: its production code differs from revision 3's base `ab7f45c2ad` in one comment. Paths without a folder are under `custom_components/heatpump_optimizer/`. The spike in this commit is the shape, not the build. New runs and checks: `proto/r4/`. Revision 3's text and tables are at `6181de5eab`; what this note does not repeat stands as written there, except its closed loops: they planned once an hour from an unsettled store, and count for nothing where this note has a row.

**In short**

- **The shape is revision 3's**: two ordinary tanks for one store, the whole coil above, one number for where a charge goes. The one-node store and its special code go.
- **The heat a charge leaves below has its own path.** It goes into the lower zone and nowhere else, on all 194 active installs of D12, 37 of them with a wood tank (0 right on those 37 before).
- **The 6 K store misses nothing at the program's own 30 minutes**, at any share. Planned more rarely, the answer "layered" does miss there, because a 6 K store is not layered. Share 0.7 cures it.
- **An existing store is planned with share 0.7 until its owner answers**, and a repair notice asks. New set-ups preselect "layered".
- **For tvofi: until its owner answers, a store that does layer can cost up to 36 % more than with the right answer at 30 minutes and 51 % at 2 hours, not the 6 % the ruling was given on.** Section 4.

## 1. Owner and shape

One owner, the physical model. `thermal_model.py` holds the law, `valve_store.py` the tank's own balance; the rest only calls them. `tests/seam_map.json` has no row for either.

| Where | New | Why there |
|---|---|---|
| stored config | `combi_store`: absent (two separate tanks), `layered`, `tank_in_tank`, `uniform`, or `unasked` (planned as `uniform`) | replaces `dhw_combi_tank_enabled`. `unasked` is the whole memory of the open question; no flag beside it |
| stored config | `combi_charge_below`, absent means 0 | the one number of a charge; the answer writes it |
| `const.py` | `COMBI_UPPER_SHARE` 0.5, `COMBI_TAP_MARGIN_K` 4.0, `COMBI_CHARGE_BELOW_UNIFORM` 0.7 | the first is used once, by the migration |
| `__init__.py` | the entry migration, once: `store_as_two_tanks` | every reader is then right without a combi branch |
| `thermal_model.py` | fields `dhw_effectiveness` (1.0), `dhw_charge_below` (0.0), `one_store` (off); `dhw_tank_setpoint`; `charge_below_kw` | an ordinary tank is the same law at the values in brackets |
| `thermal_model.py` | `WeatherSeries.store_below_kw`, absent means none | the space walks get the heat below as a quantity of its own |
| `valve_store.py` | `buffer_charged` | section 2 |
| `coordinator.py` | one-probe seeding in `tank_levels` | one probe is the top; the lower zone follows the last plan |
| `flow_lift.py` | a charge's outlet offset is the store's 5 K, not a coil's 10 K, when `one_store` is set | the pump heats the store's own water |
| `repairs.py`, `issues.py` | one notice and its form, on the pattern of `ScenarioExternalOfferRepairFlow` | section 4 |

- **A charge** of heat Q puts (1-s)·Q in the upper zone and s·Q in the lower one.
- **Coil.** The upper zone has the stored effectiveness, the lower one none. **Nothing may plan preheating in a layered store as a default.** That is settled (`ciproxy/job-d12-preheat-own-settings` at `c79171463e`, 48 of 48 lives, the program's own settings): it costs 10 to 15 % more over two days in all six houses (+11.4 to +18.8, null at most 2.4), misses 0.06 to 0.5 kWh more hot water, and gains the rooms 0.10 to 0.29 K·h in five.
- **Store status.** `buffer_is_store` counts the whole physical tank when `one_store` is set.

**Invariants.** No combi store: byte-identical plans. The two volumes add up to the store plus its potable litres. The migration runs once; run again it changes nothing.

## 2. The path of the heat below

**Before**: revision 3 added s·Q to `external_heat_kw`. That is a wood fire's heat, and a house with a wood tank gives it to the wood tank.

**After**: `buffer_charged` (in `valve_store.py`) takes the buffer's temperature, the heat below and the step's length, and returns the warmed buffer and what its maximum refused. No wood tank, valve or emitter is among its arguments, so none can take the heat. Each walk calls it once a step, beside the space step, as the hot-water tank itself is already stepped.

```mermaid
sequenceDiagram
    participant P as hot-water plan
    participant M as thermal_model
    participant V as buffer_charged (valve_store)
    P->>M: charge power per step
    M->>M: heat Q, share s
    M->>M: upper zone gets (1-s)·Q
    M->>V: lower zone, s·Q
    V-->>M: warmed buffer, refused heat
    Note over M,V: the same call in the scalar walk (one or two zones), the batch walk,<br/>the zone-group walk and the joint walk
```

| Walk | Where the heat comes from |
|---|---|
| joint walk, `simulate_trajectory_with_dhw` | the step's own charge |
| scalar and batch space walks, `simulate_nzone` | `store_below_kw`, set by `_with_dhw_power` in `optimizer.py` |

- **Proof**, `proto/r4/path_check.py`: on 194 of 194 active installs the lower zone gains the heat, the wood tank nothing, and the scalar and batch walks agree. By layout: one tank with valve 145, 4-way with wood tank 37, upper floor with direct slab 12. On revision 3's tree the same check finds the heat in the wood tank on those 37. `proto/r4/zones_check.py`: the same with two and three zone groups, which no D12 row has.
- **A second fault the check found.** Revision 3 read the charge at the tank's set-point. On a pump whose limit is that set-point (row 936) this gives no heat, so the space plan saw none below. It is now read at the mean of tap minimum and set-point, as the planner's standing loss is.
- **Out of scope, looked at**: `_replay_end_state` replays only plans without hot water. The replays that learn from a measured interval (`_replay_step` in `coordinator.py`, `_valve_drive` in `sysid.py`) get no share: their heat is `space_heat_kw`, which leaves a hot-water charge out. The fixer shows with one test that an interval with a charge and share 0.7 teaches the house nothing.

## 3. One name for each set-point (N2, N3, N4)

- `dhw_setpoint` is **what the user asks for**, at the tap.
- `dhw_tank_setpoint` is **what the tank is held at**: the user's number, raised to what the tap minimum plus 4 K needs behind the coil, and never above `buffer_max_temp` or `pump_max_outlet_c`. It equals `dhw_setpoint` whenever `one_store` is off, so moving a reader from one to the other changes nothing for any other house. The cap now follows `one_store`, not the effectiveness, which closes N4.

Every attribute read in production, by syntax tree:

| Means the user's number | Means the tank |
|---|---|
| `thermal_model.py`: `dhw_draw_power` and `apply_dhw_coil`, because the litres are stated at it; `dhw_tank_setpoint` itself, twice | `thermal_model.py`: `dhw_max_temp`, `dhw_hard_max_temp`, `dhw_step_target_c`; **`dhw_cycle_temp`** (N3); **`marginal_cop`** where no tank temperature is given |
| `dhw_planner.py`: `_dhw_planner_draws`, the same draw | `dhw_planner.py`: **`_dhw_window_floors`**, ready cap and standing loss (N2) |
| `coordinator.py`: the payload, and the advisor's current value | `optimizer.py`: **the reference house's end, its hot-water economics and the published target**; **`_settle_horizon`'s end price** (N2) |
| `services.py`: the fallback of `set_thermal_parameters` | `pump_arbiter.py`: **`_report_write`**'s demand (N2) |
| `legionella.py`: `check_ceiling`, which judges the entered numbers | |

Bold: moved by this revision. The forms, `comfort_band.py`, `modbus_prefill.py` and `entry_config.py` read the stored key, so the user's number. On the verdict's cases (`proto/r4/setpoint_check.py`): coil at 45/40 holds 50.0 and its ready cap is 50.0; station 55.3 and 55.3; coil at 55/50 with a 60 °C cycle runs the cycle at 61.8, no longer below the everyday 61.8; effectiveness 1.0 with 65 asked and a 55 °C pump holds 55.0. The advisor's candidates are tank temperatures: on a combi store the fixer either turns the chosen one into the user's number or hides the advice, and says which.

## 4. The question, and the default until it is answered

**"Is the water at the top of the tank clearly warmer than at the bottom, usually by more than 10 degrees?"** The 10 degrees are those of the help text at `9a4a86d05f`; the 6 K store below shows why a smaller gap is not "clearly".

| Stored | Answer shown | Share | Lower probe | Given to |
|---|---|---|---|---|
| `layered` | Yes, hot water on top and heating water below | 0 | read | new set-ups, preselected |
| `uniform` | No clear difference | 0.7 | not read | who answers so |
| `tank_in_tank` | It is a tank in tank: a smaller hot-water tank inside the larger one | 0 until a real tank's readings are seen | not read | who answers so, and existing stores of that type: the stored type is the answer |
| `unasked` | none yet; the form preselects "No clear difference", which is what is planned | 0.7 | not read | every other existing store |

- **Migration**, on the D12 set (`proto/r4/migration_check.py`): of 194 active installs 146 become `unasked` and 48 `tank_in_tank`; 320 inactive ones only lose the flag and keep their plan.
- **The notice** stands while the store is `unasked`. Its form has the three answers. An answer writes `combi_store` and `combi_charge_below` and reloads the entry, and the notice cannot come back. A user who ignores it uses Home Assistant's own "ignore". The release line says the same: *"Combi tanks are now planned as hot water on top and heating water below. Tell the optimizer once whether your tank's top is clearly warmer than its bottom: a notice under Repairs asks. Until you answer, it plans for a tank without a clear difference, which keeps the hot water safe but can cost more."*
- **Help text for the two volumes** (N5): "Together they are the whole tank. Half each if you do not know. Do not enter the whole tank as the buffer."

**Both defaults over the same stores.** Each cell: hot water missed in kWh / bill / rooms in K·h under the minimum. The first nine rows are the acceptance houses (48 h counted; 4.4 kWh of hot water needed, 14.0 with family taps), the others the second plant (24 h; 10.4 kWh on the installs, 6.5 on the last two). Every life ran 24 h first under its own plans, uncounted, and every plan was made with the coordinator's own settings, checked in each row. Bold: stores that do not layer. Where rooms are cold, the bill is not comparable. **Null** (prices moved by a millionth, 30 minutes): a bill moves by at most 4.2.

| Store | today, 30 min | `layered` (0) | default (0.7) | today, 2 h | `layered` (0) | default (0.7) |
|---|---|---|---|---|---|---|
| layered, 21 K | 0.00 / 52.9 / 77.3 | 0.00 / 54.1 / 0.8 | 0.00 / 68.9 / 0.9 | 0.00 / 70.4 / 72.3 | 0.00 / 50.7 / 0.2 | 0.00 / 54.4 / 0.4 |
| layered, 10 K | 0.00 / 69.8 / 80.3 | 0.00 / 58.8 / 0.0 | 0.00 / 57.5 / 0.5 | 0.00 / 70.1 / 35.7 | 0.00 / 55.1 / 0.0 | 0.00 / 57.8 / 0.3 |
| one pipe pair | 0.00 / 106.6 / 16.2 | 0.00 / 68.6 / 0.4 | 0.00 / 93.3 / 0.0 | 0.00 / 54.8 / 18.0 | 0.00 / 61.6 / 0.0 | 0.00 / 67.8 / 0.2 |
| one pipe pair, family taps | 2.08 / 96.8 / 0.0 | 1.85 / 94.4 / 0.0 | 1.70 / 106.8 / 0.0 | 2.02 / 78.7 / 5.3 | 2.01 / 68.6 / 0.0 | 1.98 / 103.8 / 0.0 |
| fresh-water station | 0.13 / 53.0 / 74.3 | 0.11 / 60.3 / 0.2 | 0.11 / 69.3 / 10.1 | 0.13 / 59.1 / 53.6 | 0.11 / 53.6 / 0.0 | 0.11 / 59.1 / 1.0 |
| **about 6 K** | 0.00 / 88.0 / 0.0 | 0.00 / 95.7 / 0.0 | 0.00 / 91.9 / 0.0 | 0.00 / 86.5 / 0.0 | 0.19 / 73.4 / 0.0 | 0.00 / 91.3 / 0.0 |
| **fully mixed** | 0.00 / 87.6 / 0.0 | 0.00 / 97.0 / 0.0 | 0.00 / 89.5 / 0.0 | 0.00 / 88.0 / 0.0 | 0.21 / 77.8 / 0.0 | 0.00 / 79.2 / 0.0 |
| **fully mixed, family taps** | 1.73 / 94.8 / 0.0 | 1.37 / 103.4 / 0.0 | 1.41 / 92.0 / 0.0 | 1.55 / 92.7 / 0.0 | 1.90 / 84.7 / 0.0 | 1.38 / 91.3 / 0.0 |
| tank in tank, stirred | 0.00 / 87.6 / 0.0 | 0.00 / 97.1 / 0.0 | 0.00 / 89.0 / 0.0 | 0.00 / 86.5 / 0.0 | 0.12 / 78.5 / 0.0 | 0.00 / 79.4 / 0.0 |
| wood tank, layered, install 363 | 0.00 / 22.1 / 76.8 | 0.00 / 19.5 / 14.6 | 0.00 / 19.6 / 24.0 | 0.00 / 21.0 / 40.0 | 0.00 / 19.4 / 15.1 | 0.00 / 19.0 / 25.6 |
| wood tank, layered, install 97 | - | - | - | 0.00 / 13.1 / 0.0 | 0.00 / 12.7 / 0.0 | 0.00 / 13.0 / 0.0 |
| wood tank, layered, install 119 | - | - | - | 0.00 / 30.3 / 58.4 | 0.00 / 32.2 / 23.9 | 0.00 / 31.6 / 33.6 |
| **wood tank, mixed, install 363** | 0.00 / 37.3 / 0.0 | 0.67 / 32.2 / 0.0 | 0.02 / 38.0 / 0.0 | 0.00 / 36.9 / 0.0 | 4.59 / 23.1 / 0.0 | 0.08 / 36.1 / 0.0 |
| **wood tank, mixed, install 97** | 0.00 / 16.9 / 0.0 | 0.06 / 17.5 / 0.0 | 0.00 / 17.8 / 0.0 | 0.00 / 16.5 / 0.0 | 1.49 / 12.9 / 0.0 | 0.02 / 17.6 / 0.0 |
| **wood tank, mixed, install 119** | 0.01 / 59.7 / 0.0 | 0.64 / 53.8 / 0.0 | 0.01 / 63.7 / 0.0 | 0.01 / 60.1 / 0.0 | 5.10 / 39.0 / 0.0 | 0.00 / 62.2 / 0.0 |
| **one tank with valve, mixed** | 0.40 / 53.0 / 0.0 | 0.74 / 49.5 / 0.0 | 0.08 / 55.4 / 0.0 | 0.40 / 52.9 / 0.0 | 2.10 / 40.2 / 0.0 | 0.21 / 55.6 / 0.0 |
| **direct slab, cold week, mixed** | 2.74 / 91.5 / 0.0 | 2.65 / 87.8 / 0.0 | 2.88 / 87.4 / 0.0 | 2.71 / 91.2 / 0.0 | 2.99 / 85.9 / 0.0 | 2.87 / 86.7 / 0.0 |

- **Hot water.** On every mixed store at 2 hours `layered` misses more than today: up to 5.10 of 10.4 kWh, beside a wood tank. The default misses at most 0.08 more than today there, and 0.14 to 0.16 more on the direct slab, whose pump runs all day at its limit under every plan.
- **Money.** The default is dearer than `layered` on stores that do layer. At 30 minutes: 21 K 64.7 to 68.9 against 54.1 to 54.7 (18 to 27 %; 7 % at 2 hours); one pipe pair 93.3 against 68.6 (36 %); the same with family taps 106.8 against 94.4 (13 %, 103.8 against 68.6 at 2 hours); station 69.3 against 60.3 (15 %, and rooms 10.1 K·h cold, against 74.3 today); 10 K 57.5 against 58.8. Against today's plan with rooms equally warm it is dearer on the one-pair store with family taps: 106.8 against 96.8.
- **What it means.** The ruling's reason holds: the default is the only one of the two that does not lose hot water on a mixed store. Its price was put at 6 % on the 21 K house, from hourly plans and an unsettled start. That figure does not hold.

**decision: owner.** Does share 0.7 stay the default at this price? The design needs no change either way: it is one number in the migration. I recommend yes, because the notice ends the cost with one answer, while a missed shower gives no hint of its cause.

## 5. The cells the verdict asked about

**About 6 K.** Missed hot water by share, settled:

| Planned every | today | 0 | 0.2 | 0.45 | 0.7 |
|---|---|---|---|---|---|
| 30 minutes | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| 2 hours | 0.00 | 0.19 | 0.01 | 0.00 | 0.00 |

- **Not the start state alone.** At 30 minutes the store misses nothing from revision 3's unsettled start either (36 h, starts 6 and 18, shares 0 and 0.7: at most 0.003 kWh, `proto/r4/unsettled.jsonl`). Its 0.32 at share 0 came with hourly plans. Its 0.17 at share 0.7 needed both, hourly plans and that start: settled, it is gone even at 2 hours.
- At 2 hours the 0.19 is 0.10 at the 19:00 tap of each day, so it is no start effect. **Cause**: the answer, together with a plan that is left standing. "Layered" plans the top as a zone of its own, but this store is stirred, and its top sheds heat downwards that the plan does not see until it is made again. The fully mixed store misses the same 0.10 at the same tap. Share 0.7 removes both, and half an hour between plans hides both.
- So a 6 K store belongs under "No clear difference". There it misses nothing and costs 88.5 to 91.9 against 87.6 to 88.5 today over three runs each.

**The fully mixed cell** (0.78 against 0.70) was the start state: revision 3 found all of it in the first 12 hours, and settled it is 0.00 in both plans at both intervals. With family taps the default misses less than today, 1.41 against 1.73.

**Tank in tank with stirred water** (0.10): settled, share 0 misses 0.00 at 30 minutes and 0.12 at 2 hours, and costs 97.1 against 87.6 today at 30 minutes; 0.7 misses nothing and costs 89.0. Ruling 4 keeps 0 until a real tank's readings are seen; this is what it costs if that tank turns out to be stirred.

**Wood tank modelled, share 0.7** (each row states `two_tank_modelled`): 0.02, 0.00 and 0.01 of 10.4 kWh missed at 30 minutes on mixed stores, against 0.00, 0.00 and 0.01 today. No room falls under the minimum. On a layered store beside a wood tank nothing is missed, and rooms are warmer than today.

**Cells of the default that stay worse than today**: the direct slab in a cold week (0.14 and 0.16 kWh), install 363 at 2 hours (0.08), installs 97 and 119 dearer by 1 to 4 in `net`, the fully mixed and stirred stores at 30 minutes, dearer by 2 %, and the one-pair store with family taps (money). **Not run again here**, so without a figure at the product's interval: rooms piped to the top, tank in tank with calm water, and revision 3's other second-plant set-ups. They belong to the run before the merge.

## 6. Parts, tests and what goes

| Part | Content |
|---|---|
| **0** | sections 1 to 4: migration, question, notice, probe seeding, path of the heat below, set-point names; the refusal of a store maximum below the hot-water set-point replaces `combi_needs_store` |
| **1** | the deletion of the one-node store and what D2 adds for it (named in revision 3, section 11) |
| **2** | the picture, after part 0; each kind with and without wood, light and dark, desktop and mobile (N11) |

Counts, revision 3's plus this one's: 21 functions, 4 constants and 13 fields removed; 6 functions, 3 constants and 4 fields added; 359 lines fewer net in the spike, before the notice and its texts. `archscore` against main: dS +0.0006, IMPROVES, no metric rises; against revision 3: 0.0000.

**Hot files**: `thermal_model.py`, `optimizer.py`, `coordinator.py`. **Serial position**: after batch D2 (R12-SEAM-solver-tank-credit), not merged at this reading; its merged diff is read before dispatch, and D2 gets no further combi rules.

**Failing test first**, `tests/features_model.py`, red on main: from one active combi config the two volumes add up to the store, and a space charge leaves the hot-water temperature unchanged. Also in part 0:

- with share 0.7 and a wood tank modelled, a charge warms the buffer by s·Q and the wood tank by nothing, in all four walks (`proto/r4/path_check.py` is the harness; red on revision 3's path);
- on a pump limited to the set-point the space plan's heat below is above 0;
- a tank at its maximum refuses the heat below, and books it as refused;
- the reader list of section 3 as a syntax-tree test: a new read of `dhw_setpoint` outside the left column fails;
- the cycle is never below the everyday tank temperature; both caps hold at effectiveness 1;
- an active store migrates to `unasked` with share 0.7, a tank in tank to its own kind with 0, an inactive one to an equal `ThermalParameters`; the notice is raised for `unasked` only, and an answer clears it;
- a combi house with one entity in both probe slots: nothing is questioned, before and after the migration.

**Mutation lines**: revision 3's list, plus `buffer_charged`'s sum and its ceiling, its call in each walk, the temperature the charge is read at, `one_store` in the set-point's guard, the default share. **Null control**: `proto/r4/null.py`, every 14th install without a combi store, 35 of 35 plans byte-identical to main; the fixer runs all 677 rows of `other.json`, as revision 3 did. **Goldens**: combi scenarios move and are claimed.

**Before the merge** (ruling 5): all 194 active installs in closed loop, each type with its own effectiveness, each with the share its migration gives it, settled, the coordinator's own settings, planned every 30 minutes with 2 hours beside it. Solve time on a quiet machine (N10).

## 7. Matrix

Revision 3's section 7 stands, line by line, with these changes: the store answer gains `unasked`; "second heat, wood boiler with its own tank" is now covered at share 0.7 by section 5; zones gain two and three zone groups (section 2). Still owed as unit checks: no probe at all, a set-point entity on its own step, a combi store with cooling.

## 8. Carries

| To | What |
|---|---|
| R12-OWNER-EMITTER-CONDUCTANCE | its stay "Combi store" reads `one_store` once part 0 lands, in whichever of the two merges second (N12). A charge moves the lower zone by its share |
| the assistant-guide design (its review `5b9be885`, finding 3) | it reads one tank from `combi_tank_active` and asks about one entity in both slots. Whichever lands second reads the stored `combi_store`; the test is the last one in section 6 |
| this group's brief | the 863 rows' table stays on the owner's machine (N1). Derived from it: charge 0.4 K rms against 2.9 K for the one node, heating 0.3 against 0.7 K |

## 9. The verdict, point by point

| Point | Answer |
|---|---|
| 1 heat path | section 2; closed-loop rows on wood installs in section 5 |
| 2 the 6 K store | section 5: nothing missed at 30 minutes; at 2 hours the wrong answer, cured by 0.7 |
| 3 the default | section 4, both defaults in one table |
| N1, N5, N11, N12 | sections 8, 4, 6, 8 |
| N2, N3, N4 | section 3 |
| N6 | on the 245 rows planned as combi stores, starts rise on 160 (median 2.5, at most 5; main's own spread: median 1, at most 5) and fall from 361 to 317 on the 38 closed-loop installs; on the spike's own model "water" is worse on 169, median 0.16 K·h, inside the spread |
| N7 | seven closed-loop installs are dearer, not three: 339 by 1.18, 19 and 179 by 0.77, 87, 247 and 407 by 0.45, 99 by 0.06; the last four have no cold rooms in either plan |
| N8 | `proto/r4/layered.py` gives each type its own effectiveness |
| N9 | the figure is dropped |
| N10 | processor time per plan in the houses is 5.2 to 5.4 s against 3.7 s today, on a machine with four lives at once; to be measured on a quiet one |

**Lost.** *The heat below as an argument of every space step*: eight signatures change and four laws add it, for the same balance. *A flag for the open question*: `unasked` already says it. *Asking the two probes instead of the owner*: most stores have one probe.
