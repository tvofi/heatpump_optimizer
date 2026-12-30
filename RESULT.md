COMPLETE. Early reading, changes needed: big batch at the preview d3371c25c8fa3b5d2b5f8e61428bde376c58a1fc and its repair 67048316ded5217267bbd0e5e9eb5f60ef13f76f

No verdict on a pull request; that is given on the frozen head. Range 22fe976d3a..d3371c25c8 without ba0c4087f6. Product paths are under custom_components/heatpump_optimizer/. Harnesses in harness/, output in out/, logs in logs/. "Finder's" means unchanged from its own branch; the others are this review's.

## The repair 67048316de, by finding

| finding (da3c6ce5c1) | answer | measured |
|---|---|---|
| 1, a store whose only probe is the buffer probe is not read | **cured** | after a restart 49.29 C kept (45.29 assumed before); store at 50 C: no charge, at 30 C: charge, as at 22fe976d3a. Layered, unasked and separate rows unchanged |
| 2, lower part at 20 C after a restart | **cured, and it mattered less than I said** | first day's plan 12.22 (tank in tank) and 21.65 (uniform), was 15.13 and 23.98. But four lived days with one or two restarts a day cost the same with 20 C as without a restart (section 4) |
| 3, sub-steps | **something new: the red check is green because an earlier cure was taken back** | see A |

- One owner: yes, `tank_memory.store_probes`, used by `tank_levels`, `stand_in`, `async_fallback` and `pump_arbiter._effective`. It is keyed on `one_store` and `combi_read_lower_probe`; no kind of store is named.
- One thing to know: for a tank in tank the lower part now starts at the top's level, which the outer tank need not have. Lived with two restarts a day at -10 and 2 C: no hour under 20 C by day, cost 45.36 against 44.29 and 21.25 against 21.68, both inside the 5 % a price seed moves. I do not ask for a change.
- features_dhw 211, features_actuation 738, features_surface 1474: all pass on it.

## What the builder must still change, worst first

**A. 67048316de reverts d6f76350ab in `zone_physics._worst_substep_rate` and brings back the fault that commit cured.**
- The features judge (2439c454d3, product finding 3): a very light, strongly heated zone gets too few sub-steps, so a warmer room can end the step colder.
- His harness, 22fe976d3a / d3371c25c8 / 67048316de: smallest matrix entry -0.053 / 0 / -0.053 (emitter spread 0.5 K) and -0.153 / 0 / -0.153 (the same with COP 0.5).
- `tests/features.py:72649` and `:72650` fail on 67048316de and pass on d3371c25c8 (run as slices). The author could not see it: features.py was not run, and it stops before that line (B).
- Who: 0 of 400 ordinary houses, 3 of 400 extreme ones. Of my 300 stiff houses 18 get fewer sub-steps and are all less exact; the largest change is one house at 1.61 K from 1-minute steps instead of 0.48 K. No order reversal in a whole 15-minute step was seen on any tree.
- The other side: the check at `tests/features_surface.py:11163` asks for 1 sub-step in a room of 0.01 kWh/K tied to its neighbours by 155 kW/K; d6f76350ab gives 3877. One sub-step holds that room to 0.0004 K.
- Smallest repair: keep d6f76350ab, and change what `:11163` expects, with the reason. If 3877 sub-steps in such a room are not acceptable, bound only the coupling to neighbours; I did not try that.
- Harness: `harness/substep_revert.py`, `harness/surface_red.py`.
- Carry: R12-ONE-ENGINE

**B. Four test files stop part-way.** Not repaired by 67048316de.
- `tests/features_plan.py:441`, after 2 seconds, and `tests/features.py` near line 65771: 42fc1106bf made `pump_arbiter._effective` read `one_store` and `combi_read_lower_probe` directly, and stand-ins in both files lack them. At f24cf262ab features_plan ran to its end. The commit lists both files as not run.
- `tests/features_inputs.py:2249`: a stand-in without `combi_heat_stop_c` (9e555824dc), after 108 checks.
- `tests/guard_pins.py:14580`, `:14691`, `:14713`, `:16182`: old call forms, as in the last review. ba0c4087f6 changed the shape of the `_run_span` call once more.
- Smallest repair: the three fields on the stand-ins, and the call forms. Tried for two files: `out/features_plan_step_over4.diff`, `out/guard_pins_step_over4.diff`. features.py and features_inputs.py were not stepped over, so their later checks are unknown.
- Carry: R12-ONE-ENGINE

**C. Saving the building page without a change now writes a tank type and reloads the integration.** f24cf262ab.
- `config_flow.py:2558` puts `CONF_DHW_COMBI_TANK_TYPE` in `_ABSENT_IS_NOT_DEFAULT`, so the form's default is stored: `dhw_combi_tank_type: internal_coil`.
- Who: every house without that key: no hot water, separate tanks, a combi store set up by the new question. An upgraded tank in tank gets `internal_coil` too, because the migration dropped its key.
- Red: two checks of `tests/config_flow_steps.py`, "no untouched page reloads" and its null control. Both pass at 22fe976d3a and at the parent 6f853f4c5d.
- The plan reads `combi_store`, so I expect no change in it (read, not run). The stored type is wrong and nobody asked for the reload.
- Smallest repair: take the key out of that list and settle the two checks f24cf262ab was written for another way. Not tried.
- Carry: R12-OWNER-COMBI-LAYERED

**D. The check on missed hot water was loosened to fit the fault.** 6f853f4c5d.
- `tests/features_plan.py:11107`, `:11127`, `:11132`: "no hot water missed" became "no more than a separate tank misses, and the tap at its minimum". The last review showed a cheaper plan without any miss for the six cells without a pump limit, so the new bounds pass with the fault present.
- When 905afe72cb lands, ask for no miss again in those six cells, and for the least that can be had in the two with 55 C.
- Behind the stop, 2 of 689 checks still fail, both on missed hot water: "that house's hot water stays served" (2653) and "a day whose every price is 0" (1236 to 1866). I read them as finding 1 of the last review, which is that patch's to cure; run them on it.
- Carry: R12-OWNER-COMBI-LAYERED

**E. Red checks that want the old behaviour.** Expectations to move; no product fault found.
- `tests/guard_pins.py`, stepped over, 3 of 1094: the tank that stays at exactly 40.0 C; the replaced `zone_conductances` the curve no longer reads; and, new, "legionella judge knows combi store maximum", which wants the old notice `max_outlet` and calls the renamed `_cycle_limit_c`.
- `tests/features_model.py`, 4 of 1186: the store type at migration (713afce55f is right); `comfort_band.combi_store_needs` missing on the list of set-point readers (27927f7558); two on `zone_physics.simulate_nzone` reading `buffer_room_temp` (ba0c4087f6, the other seat's).
- Carry: R12-ONE-ENGINE

**F. The published hot-water target is still held by no check of a value.** Finding 7 of the last review. With `published_plan.py:204` put back to the user's number guard_pins stays green, and no new check reads the published target on a combi store.
- Carry: R12-ONE-ENGINE

**G. The drift claims are untouched.** Finding 4 of 34dcc0f86c: 23 claims state what does not happen. `tests/golden/claimed_drift.txt` has no changed line in this range.
- Carry: R12-ONE-ENGINE

## 1. Earlier findings

| finding | harness | 22fe976d3a | d3371c25c8 |
|---|---|---|---|
| 1beb83b3f7 2, files that stop | the files whole | guard_pins, features_surface stop | features_surface runs on; guard_pins stops, three more stop: **B** |
| 1beb83b3f7 3, 29615903d9 N2: which limit is named | `notice4.py`, 160 cases (the finder's `notice.py` is flat by design) | 19 wrong | 0 wrong, text in all six languages: cured |
| 1beb83b3f7 4, lone step without a valve | finder's `join3.py`; features_surface | 1.07e-14 K, red | 3.6e-15 K, green: cured |
| 1beb83b3f7 5, other red checks | the files whole | red | generality_matrix green; the features_plan rows settled with reasons, two left: **D** |
| 1beb83b3f7 6, exempt cells | tests/optimality.py | not checked | held to a bar: cured. One bar is 2.6 %, because the gap stated for x86 is 2.55 % |
| 1beb83b3f7 7, published target | mutant | source scan only | not cured: **F** |
| 29615903d9 F1, F2; 16660ed448 F1 to F4 | finders' `bal_nv.py`, `direct_rooms.py`; `hold3.py`, `balance3.py`, `cures.py` | cured | same output, still cured |
| 29615903d9 N1, uniform store's cycle | finder's `uniform.py` | 7 of 7 reach 60 C | the same |
| 34dcc0f86c 2, answers that cannot work | finder's `combi_refusals.py` | saved, 4 rows | refused: cured |
| 34dcc0f86c 3, page locked, untrue text | same | refused / missed | the unrelated save goes through, the raised minimum is refused, the text names the temperature needed: cured |
| 34dcc0f86c 4, claims | git diff | | not cured: **G** |
| 34dcc0f86c 5, 9, documents and texts | read | wrong | `dhw_split`, the old limit text and "(share 0)" are gone: cured |
| 34dcc0f86c 6, type forgotten | `cures.py` | cured | cured at migration, a wrong type stored in one case by the options page: **C** |
| 34dcc0f86c 7, wide bounds | read | 0.05 kW, 0.01 | 1e-3, 2e-4, 2e-3, 5e-6, each with its measured error: cured |
| 34dcc0f86c 8, features.py against the code | | | not judged, the file stops |
| 202aa470a2 1, combi stop in the power loop | finder's `r33.py`, fields renamed | 45 in all | the same: cured |
| 202aa470a2 2 to 6 | | | not judged: they concern that branch, not this range |

## 2. Tests since 820242c65b

Full list: out/checks/gone_changed.md.
- **Gone for a stated reason that fits the deleted code:** the flux exchange, the shortfall re-centring and the three on pricing a store's shortfall (fd3847b083).
- **Gone or thinner without a stated reason:** `guard_pins.py` "shared_heat excess_kw", and cases of the checks now at `:11989` and `:12592`. None of them ran at 820242c65b, so no protection was lost, but the message should say so. `config_flow_steps.py:10235` and `:12025` leave three text fields out of the comparison.
- **Weaker with a reason I accept:** the work bounds (one build, 14 104 steps against 16 000), the hold after a combi cycle, the near-equal plans in features.py (read, not run).
- **Weaker with a reason I do not accept:** D.
- `guard_pins.py:16845`: `anc_ok` is worked out, is False, and is never returned. Either check it or drop it.
- No pin function of guard_pins is left uncalled.
- Carry: R12-ONE-ENGINE

**Mutants,** 17 in this range's product lines (out/mutants4.md): 12 killed. Three survived guard_pins, the only file tried whole on them: the two on the sub-step rate and the old lone step. For those I rely on `features.py:72649`, `features_surface.py:11163` and `:11084`, which tell the old code from the new. The published target survived (F). The volume in `topology.describe_setup` was not decided.

**Whole files at d3371c25c8** (Python 3.14.7, one BLAS thread, GOLDEN_REF main):

| file | result |
|---|---|
| features_dhw, features_actuation, physics_metamorphic, optimality, boost_duration, generality_matrix, block_duty | pass |
| features_surface | 1 of 1474 (A) |
| features_model | 4 of 1186 (E) |
| config_flow_steps | 2 of 1445 (C) |
| guard_pins | stops; stepped over, 3 of 1094 (E) |
| features_plan | stops; stepped over, 2 of 689 (D) |
| features, features_inputs | stop (B) |
| dst_checks | 8 of 162, the same eight at 22fe976d3a; not traced |

## 3. The lower probe, 42fc1106bf

Through the real coordinator (`probes4.py`): five kinds of store, three probe set-ups, four situations. Hot water / lower part in C, at d3371c25c8.

| store, probes | first cycle after a restart | restart, probes silent for 2 h |
|---|---|---|
| layered or unasked, both | 50 read / 40 read | 49.3 kept / 39.7 kept |
| layered or unasked, hot-water probe only | 50 read / 20 assumed | 49.3 kept / 20 assumed |
| uniform or tank in tank, both | 50 read / 20 assumed (22fe976d3a: 40 kept) | 49.3 kept / 20 assumed (39.7 kept) |
| uniform or tank in tank, buffer probe only | 50 read / 20 assumed (50 kept) | **45.3 assumed** / 20 assumed (49.3 / 49.5 kept) |

- With a previous plan nothing changes against 22fe976d3a: hot water from the probe or the plan; the lower part from its probe where that is read, else from the plan.
- The commit does what it says for two probes: the lower one no longer leaks into the hot water.
- Its new check at `tests/features_actuation.py:8643` pinned the one-probe fault: the house in it has a buffer probe and no hot-water probe. 67048316de rewrote it rightly.

## 4. Lives

The finder's `life.py`: half a day lived in, four days counted, end heat counted, the plant taking nothing from the tree. Field house, price seed 1. main at -10 and 7 C is the last review's run; main's product code has not changed since. **At -10 and 7 C the head lives exactly as 22fe976d3a did,** so this range moved no plan in these houses.

| house | out C | tree | net a day | kWh a day | K.h tap under 45 | K.h under 20 day / 19.5 night | rooms C | warmest store | starts | cut kWh | diverted kWh | over 23 C K.h |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| field-tank | -10 | head | 44.29 | 43.3 | 0.02 | 0.0 / 0.0 | 20.49-21.05, mean 20.77 | 50.8 | 31 | 0.0 | 11.2 | 0.00 |
| field-tank | -10 | head, restart 04:00 and 18:00, lower seeded from the top | 45.36 | 43.0 | 0.00 | 0.0 / 0.0 | 20.47-21.02, mean 20.76 | 50.9 | 37 | 0.0 | 17.4 | 0.00 |
| field-tank | -10 | main | 69.08 | 46.6 | 0.00 | 0.0 / 0.0 | 21.02-21.16, mean 21.09 | 50.4 | 96 | 0.0 | 2.8 | 0.00 |
| field-tank | 2 | head | 21.68 | 19.0 | 0.04 | 0.0 / 0.0 | 20.39-20.81, mean 20.63 | 49.7 | 44 | 0.0 | 11.4 | 0.00 |
| field-tank | 2 | head, restart 04:00 and 18:00 daily | 21.26 | 19.1 | 0.10 | 0.0 / 0.0 | 20.41-20.83, mean 20.66 | 49.8 | 37 | 0.0 | 10.8 | 0.00 |
| field-tank | 2 | head, restart 04:00 and 18:00, lower seeded from the top | 21.25 | 19.0 | 0.16 | 0.0 / 0.0 | 20.37-20.8, mean 20.62 | 50.7 | 41 | 0.0 | 10.5 | 0.00 |
| field-tank | 2 | head, restart 12:00 daily | 21.14 | 19.0 | 0.05 | 0.0 / 0.0 | 20.3-20.8, mean 20.6 | 50.7 | 33 | 0.0 | 7.3 | 0.00 |
| field-tank | 2 | main | 31.81 | 21.7 | 0.00 | 0.0 / 0.0 | 20.91-21.45, mean 21.21 | 50.8 | 69 | 0.0 | 0.9 | 0.00 |
| field-tank | 7 | head | 15.69 | 12.3 | 0.10 | 0.0 / 0.0 | 20.4-20.99, mean 20.67 | 50.2 | 44 | 0.0 | 8.7 | 0.00 |
| field-tank | 7 | main | 22.67 | 13.9 | 0.00 | 0.0 / 0.0 | 20.93-21.55, mean 21.25 | 50.4 | 71 | 0.0 | 1.9 | 0.00 |
| field-uniform | -10 | head | 56.93 | 46.5 | 0.10 | 0.0 / 0.0 | 20.87-21.18, mean 21.06 | 55.0 | 33 | 0.0 | 37.1 | 0.00 |
| field-uniform | -10 | head, lower part read from the top probe every cycle | 58.52 | 46.0 | 0.13 | 0.0 / 0.0 | 20.84-21.2, mean 21.05 | 51.1 | 32 | 0.0 | 2.2 | 0.00 |
| field-uniform | -10 | main | 70.24 | 47.9 | 0.00 | 0.0 / 0.0 | 21.02-21.19, mean 21.1 | 51.0 | 86 | 0.0 | 0.0 | 0.00 |
| field-uniform | 2 | head | 31.10 | 24.3 | 0.06 | 0.0 / 0.0 | 21.06-21.41, mean 21.26 | 52.6 | 44 | 0.0 | 10.1 | 0.00 |
| field-uniform | 2 | head, lower part read from the top probe every cycle | 31.10 | 24.3 | 0.06 | 0.0 / 0.0 | 21.06-21.41, mean 21.26 | 52.6 | 44 | 0.0 | 10.1 | 0.00 |
| field-uniform | 2 | head, restart 04:00 and 18:00 daily | 31.10 | 24.3 | 0.06 | 0.0 / 0.0 | 21.06-21.41, mean 21.26 | 52.6 | 44 | 0.0 | 10.1 | 0.00 |
| field-uniform | 2 | head, restart 12:00 daily | 31.10 | 24.3 | 0.06 | 0.0 / 0.0 | 21.06-21.41, mean 21.26 | 52.6 | 44 | 0.0 | 10.1 | 0.00 |
| field-uniform | 2 | main | 32.45 | 23.3 | 0.00 | 0.0 / 0.0 | 21.12-21.39, mean 21.28 | 50.2 | 63 | 0.0 | 0.5 | 0.00 |
| field-uniform | 7 | head | 19.11 | 17.0 | 0.00 | 0.0 / 0.0 | 21.16-21.47, mean 21.34 | 54.1 | 34 | 0.0 | 18.1 | 0.00 |
| field-uniform | 7 | head, lower part read from the top probe every cycle | 19.11 | 17.0 | 0.00 | 0.0 / 0.0 | 21.16-21.47, mean 21.34 | 54.1 | 34 | 0.0 | 18.1 | 0.00 |
| field-uniform | 7 | main | 21.72 | 16.0 | 0.00 | 0.0 / 0.0 | 21.19-21.45, mean 21.35 | 50.4 | 60 | 0.0 | 1.1 | 0.00 |

- **Money against main:** tank in tank 36, 32 and 31 % less at -10, 2 and 7 C. Uniform 19, 4 and 12 % less. The 4 % at 2 C also holds with a second seed (31.10 against 32.44), with about 1 kWh a day more bought.
- **Hot water:** at most 0.10 K.h under 45 C at the tap in four days without restarts; main at most 0.01.
- **Rooms:** no hour under 20 C by day or 19.5 C by night, none over 23 C. Tank in tank runs 0.3 to 0.6 K cooler than main.
- **Store:** warmest 55.0 C, limit 70. **Starts:** 31 to 44 against 60 to 96.
- **Restarts on the uniform store change nothing at 2 C,** to the last digit. I checked why: in the 32 hours I looked at, every run of the pump is a hot-water run, and that schedule did not move with the lower part (out/uniform_exec_plan.txt, out/uniform_exec_probe.txt).
- **Between restarts** the plan holds a uniform store's lower part at 24 to 31 C while the whole store stands at 34 to 52 C. Reading it from the top probe each cycle gave the same life at 2 and 7 C and 58.52 against 56.93 at -10 C, so I ask for nothing.
- Carry: dismissed: no gain measured from reading it

## Not covered

- features.py and features_inputs.py behind their stops; features_plan.py on 67048316de.
- 905afe72cb and ba0c4087f6; the frozen head; the merge with main.
- structure.py, typing_ruler.py, entities.py, doc_claims.py, goldens and drift. The author of 67048316de reports structure.py red at the preview already (functions_cc_over_15 24 against 23, module_excess_loc 16731 against 16700); not re-run here.
- carry_audit.py and the archscore pair; the red history of the branch.
- Lives on layered stores, and with a real restart of the coordinator: the restarts here set the starting level only.
- The finder's `plan_reds_cells.py` no longer finds its checks at d3371c25c8 (they were renamed); missed hot water was left out as asked.
- Work was shared with helpers that ran scripts and listed changes; the judgements are this review's.
