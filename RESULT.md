Routing: 15 implemented, 26 moved, 2 dismissed, 14 groups may close

# route-r12-carries-heating

The line above counts the 43 marks in roster.txt, one a carry. The six carries of the inbox note are implemented as well and not counted.

## R12-OWNER-COMBI-LAYERED

Built at 3e0d92eee2 (pull request #5033), released in v12.0.0. `custom_components` at 3080188d92 equals the accepted head 6d1eb7ec38 but for the version in manifest.json and the card.

| carry | half | disposition | proof |
|---|---|---|---|
| 0 owner's words, 25 December | 1 acceptance: not worse than v11.2.0 on the matching house | implemented d04c3bef18 | Run again here on 3080188d92 and ab7f45c2ad with the harness of probe/pre-t-field-house-final (four of its lives). -10 C: cost 175.8 against 259.9 over four days, hot water missed 0.00 against 0.56 K.h, no room under its minimum in either. 7 C: 63.9 against 90.7, 0.035 against 0.038 K.h. All four equal the published figures to the last digit. |
| 0 | 2 matrix of store kinds, piping and pumps | moved R13-COMBI-QUICK-SETUP | Coil, uniform and tank-in-tank stores with one or two probes are measured; the rest of the list is not. |
| 0 | 3 existing installs move over without a new question | implemented 3e0d92eee2 | Lines read: `store_as_two_tanks`, thermal_model.py 1222-1241. An unasked store is planned as layered; a repair notice asks once. |
| 0 | 4 a known limit, no regression | dismissed: a statement of history that asks for nothing | - |
| 1 evidence of the live set-up | whole | implemented d04c3bef18 | A house with the combi option off comes back unchanged from `store_as_two_tanks` (its first return). That set-up, two ordinary tanks on a layered store, is the `split` arm below: 0.48 and 2.99 K.h under the minimum over four starts, 0.52 and 2.40 at e404079adf. |
| 3 first measurement | whole | implemented d04c3bef18 | Table below: the rooms went 141 and 145 K.h under with the option on, now 0.02 and 1.20. Planned heat the pump refused fell from 149 and 158 to 16 and 36 kWh. |
| 4 the pump's own start line | whole | implemented d04c3bef18 | Lines read: the plan drops a charge the pump would not start (dhw_start.py `place_startable`, called at dhw_planner.py 1128, from `dhw_start_below_c`), and the arbiter opens a run on the same line (`charge_open`). It needs the pump's hysteresis to be known; where it is not, every charge counts as startable. |
| 5 the judge's COMBI list | whole | implemented 3e0d92eee2 | 15 rows in decisions.tsv at b752a0e03207. Gone: the six of the flux exchange and the three marked REMOVE. The three MERGE rows run on the one zone engine (`simulate_step` returns `step_implicit_nzone`; `_valved_flows` has one body). The three left, `outlet_bounded_kw` twice and `tank_charge_rate`, hold the pump's outlet limit; the mutation ledger holds killed mutants for both (3 and 6). |

Of the group's 11 carries six were marked before this job.

### Issue #4932

The fault is gone in v12.0.0. The issue's own harness (ciproxy/job-layered-text-e404079a) was run again on 3080188d92, 40 lives of 40. It got three changes: the entry migration v12 makes, the new name of the store flag, and, with one probe, the lower level read from the previous plan as the coordinator does. K.h under the room minimum, summed over four starts:

| store | option on, e404079adf | option on, 3080188d92 | two tanks, 3080188d92 |
|---|---|---|---|
| layered 10 K | 141.18 | 0.02 | 0.48 |
| layered 21 K | 144.51 | 1.20 | 2.99 |
| about 6 K | 0.00 | 0.00 | 0.00 |
| fully mixed | 0.00 | 0.00 | 0.00 |

- Rooms: no row is colder than the same house set up as two tanks, which is the issue's second condition.
- Mixed tank: its rooms are as before, its hot water is not. The house here leaves the store question unanswered, so it is planned as layered. Its probe is 1056 K.h under 45 C against 456 before, equal to the two-tank set-up (1041). Heat missing at the tap is 0.91 against 0.70 kWh. The issue's third condition (a mixed tank keeps its result) is therefore met for the rooms only. With the question answered "uniform" it was not run here; the field-house record has it.
- Setup text, the first condition: met by lines read. The field asks whether the top is clearly warmer than the bottom (strings.json 1239, options at 2723), the repair notice asks the same of an existing house (3134), and docs/configuration.md 1357 says how each answer is planned.
- Limit: the two code states also differ in all else merged between them. Limits of the house harness apply; no installation's data.

## R12-SEAM-solver-objective

Built at 9021428bab (pull requests #4871 and #4952), first released in v11.3.4 (386216eff3).

| carry | half | disposition | proof |
|---|---|---|---|
| 0 items dr3-5 and dr1-5 of #4859 | whole | implemented 9021428bab | The items asked the later group to read `_deferred_energy_cost` again. Lines read, optimizer.py 5768-5777: it caps both ends with `_capped_value` and gives `_bought_back` the heat it buys. The settlement checks pass and three planted faults in it are caught (see the added carries). `_Descents` keeps one memo for the lifted batch and one for the law. |
| 1 no stamp carries #4871 without the hot-water repair | whole | implemented 386216eff3 | `git merge-base --is-ancestor`: 1d8f7cf7 (#4871) and e693d46722 (the repair) are both outside v11.3.3 and both in v11.3.4. |
| 2 five finding ids | D7-s2-06, D0-s1-02, D0-s1-03 | moved R13-HOT-WATER-STEP | All three seams still read as the findings say, D7-s2-06 on one of its two paths. The gaps were not measured again. |
| 2 | D0-s3-02, D2-s3-06 | moved R13-INTAKE-R12-RESIDUE | `_refill_price` has no floor at zero; D2-s3-06 is the subject of #4658. |
| 3 room heat chosen before the hot water settles | whole | moved R13-HOT-WATER-STEP | The exchange it names is gone; its acceptance was not run on the two-tank model. |
| 4 part 2, solver starts | whole | moved R13-HOT-WATER-STEP | `git cherry`: 10 of the branch's 11 commits have no equal on main. |
| 5 D2 is rebuilt to one record | whole | dismissed: a rule for the rebuild of batch D2, which is over | D2 is 9021428bab. |
| 6 carry for #4451 | whole | moved R13-INTAKE-R12-RESIDUE | Issue open. The carry file #4871 named is not in dev/programme/carries on main. |
| 7 carry for #4590 | whole | moved R13-INTAKE-R12-RESIDUE | As above; the issue is closed, the untried part is not done. |
| 8 carry for #4658 | whole | moved R13-INTAKE-R12-RESIDUE | Issue open; no carry file on main. |

## R12-SEAM-solver-tank-credit

| carry | half | disposition | proof |
|---|---|---|---|
| 2 release condition | whole | implemented d04c3bef18 | The same four lives as the combi group's acceptance: not worse than v11.2.0. |

## R12-SEAM-actuation-feedback-P2

Built at 0a62438dcd (#4972).

| carry | half | disposition | proof |
|---|---|---|---|
| 3 combination matrix, no row worse | whole | moved R13-INTAKE-R12-RESIDUE | No live group owns pump_arbiter.py. Owner to cut: R13-SEAM-actuation-feedback. |
| 7 the extra start | whole | moved R13-INTAKE-R12-RESIDUE | No trace found; not measured again. |
| 9 test over class and mode | class, mode, no probe | implemented 5b48fd6a6b | Lines read: `_al_rule`, tests/features_actuation.py. |
| 9 | no probe through a re-solve | moved R13-INTAKE-R12-RESIDUE | No such check found. |
| 9 | correct the row in the design note | dismissed: the note's stage is over | - |
| 10 three start-count checks | whole | implemented 0a62438dcd | Lines read, tests/features.py 95672, 95705 and 95716: each asks for exactly 1. The last check that allowed 2 went with #4972. |

## R12-SIMPLIFY-P05, -P08, -P09, -P11, -P17

| carry | half | disposition | proof |
|---|---|---|---|
| P05 0 stress red on two rows | whole | implemented d04c3bef18 | `GOLDEN_REF=HEAD^1 python3 tests/stress.py` at 3080188d92: all 139 checks pass, 55 of 55 scenarios judged. Without a different base it reports 8 reds; those read come from comparing main with itself. |
| P05, the brief's damaged files | - | implemented d04c3bef18 | The judge's logs/stored_data/c_store.py (arm `in`) at main: setup completes for all six damaged forms and the receipt stays for five. A line stored as a bare number still loses its receipt. |
| P08 0 | whole | moved R13-HOT-WATER-STEP | Both functions are still there with callers. |
| P09 0 | whole | moved R13-HOT-WATER-STEP | `_Descents` and `_cop_column` are still there with callers. |
| P11 0 review of the head | whole | implemented 0cb9e028e7 | 6dab17757c is in main. `_wood_share_vec` is left in two comments only and in no ledger key; `wood_share` has nine keys. The architecture score it asks for before landing was not measured. |
| P17 0 the FLOW condition | the drawing | implemented ba7b69f92e | Lines read: topology.py draws the stored zone groups. |
| P17 0 | the judge's test | moved R13-NZONE-FULL-MODEL | No test found that takes groups the flow saved to a plan and a written cycle. |
| P17 1 state of the row | whole | implemented ba7b69f92e | The row landed in #4951. |
| P17 2 pump pipe and missing other_inlet | whole | implemented b65df290b4 | `node tests/card.mjs` at main: all checks pass. Lines read in b65df290b4, which added them: the pipes meet the pump, and a plant without other_inlet keeps its saved pipes. |

## R12-ONE-ENGINE and R12-ONE-ENGINE-CPU

Built at 3e0d92eee2 (#5033); the CPU row at 9021428bab (#4952).

| carry | half | disposition | proof |
|---|---|---|---|
| ENGINE 2 unassigned rows | whole | moved R13-NZONE-FULL-MODEL | `SplitZone.air_c` and `house_slab_c` are still there with callers. |
| ENGINE 3 | hybrid solve costs twice | moved R13-NZONE-FULL-MODEL | Not measured again. |
| ENGINE 3 | false valve shift; two emitter kinds | moved R13-INTAKE-R12-RESIDUE | Owner to cut: R13-SEAM-learners. |
| ENGINE 4 | small stores, the recorded gap | moved R13-NZONE-FULL-MODEL | Not measured again. |
| ENGINE 4, 6 | the replay house's cost | moved R13-NZONE-FULL-MODEL | **Still over budget here:** 3.02, 3.12 and 3.09 against 2.708, three runs in turn on an idle four-core cloud box, with #5034 in. The record before read 2.12 on its own machine. Hosted runners were not read. |
| ENGINE 5 the zone walk's inputs untested | whole | moved R13-NZONE-FULL-MODEL | optimizer.py and features_plan.py are unchanged since the commit the fault was planted at. |
| ENGINE 7 where the cost sits | whole | moved R13-NZONE-FULL-MODEL | Lines read, zone_physics.py 820-827: all parameters compared at each call. |
| CPU 0 | the two limits | moved R13-NZONE-FULL-MODEL | No record found that either is met. |
| CPU 0 | order with part 2 | dismissed: that stage is over | - |
| CPU 1 two single callers | whole | implemented 3e0d92eee2 | Lines read: both call `simulate_step`, which runs the one engine. |
| CPU 2 one stride for every descent | whole | moved R13-HOT-WATER-STEP | The choice still depends on `store_short`. |
| CPU 3 #3794 measured again | whole | implemented 0fc6dd3e20 | h_diagnose_refresh.py at main: 0 solves a press in four houses, about 2 ms. The fifth, with the priced duty switch, fails in the harness's own stub and is no reading. The press publishes without a cycle (coordinator.py 7584-7603) and the button starts no refresh. |

## R12-OWNER-DISINFECTION-CYCLE

Built at 369dd17db7 (#4970), first released in v11.3.3.

| carry | half | disposition | proof |
|---|---|---|---|
| 0 slab fed straight from a combi store | whole | moved R13-HOT-WATER-STEP | No text on main names the piping. The same gap is there already from the combi group; this adds its measurements. |
| 1 same release as D2 | whole | dismissed: a rule for a stage that is over | It was not kept: v11.3.3 holds #4970 and not D2; v11.3.4 and later hold both. |
| 2 and 3 the 57 C pump | whole | moved R13-HOT-WATER-STEP | The two boxes ran on r6; the merged head was not run on this pump. |

## R12-OWNER-SETUP-TESTS

Built at 3aa34f9a3c (#4967).

| carry | half | disposition | proof |
|---|---|---|---|
| 1 design review | switches, grid fee day | implemented 3aa34f9a3c | Counted with the file's own houses: each of 29 shipped-off switches is on in at least 13 of 195; 43 have a grid fee day. |
| 1 | lost setting, writes, releases, feature-off arm | moved R13-INTAKE-R12-RESIDUE | Owner to cut: R13-SEAM-setup-tests. |
| 2 combi rows | option on, the sum, a full day, step size | implemented 7ac9786796 | Run at main: `check_combi_24h_lane` 55 rows, 0 over the maximum, 372 s; `check_combi_cap_4942` 3.0 of 3.0 kW; step size within 0.12 K, also with no outlet limit. The sum is compared (generality_matrix.py 505-507). |
| 2 | a level that changes nothing is printed | moved R13-INTAKE-R12-RESIDUE | Recorded, never printed. |
| brief | shards, time limit | moved R13-OWNER-CI-TIME | One nightly job, no shards. |

## R12-OWNER-BUG-CAUSE

Built at 8eb4a0f4f7 (#4961).

| carry | half | disposition | proof |
|---|---|---|---|
| 0 blocked review | whole | implemented 8eb4a0f4f7 | Lines read, loop_ledger.py 470-520: a shallow clone is refused, lines shared with another group of the merge propose nothing, and only a strict majority does. `loop_ledger.py --self-test`: 0 failed. |
| brief | the reviewer confirms the cause | moved R13-POLICY-standin | fix-review.md does not ask for it. |

## Carries added by the inbox note

They sit in wave-r12-groups.json on closed groups and carry a mark already. Main repaired all six, so roster.txt has no line for them.

| carry | disposition | proof |
|---|---|---|
| R12-SEAM-money-settlement 3, valved house at a flat price saves 1.6533 | implemented 9021428bab | tests/physics_metamorphic.py, the flat-price section: saving 0.0032. |
| money-settlement 4, two-zone house saves -2.3952 | implemented 9021428bab | Same section: -0.0098, equal to the heat loss avoided. The held state is steady where it starts. |
| money-settlement 5, bounded checks and three mutants | implemented 9021428bab | Both expected failures are now bounded checks. Planted again: sign flipped 3 red, start gap dropped 2 red, tank price at one COP 1 red. |
| R12-NZONE-SOLVER 0 and 1, the check depends on the host | implemented 9021428bab | 15 of 15 on five BLAS kernel settings, the valved saving 0.0032 on each. macOS was not run. |
| R12-NZONE-LEARNER 4, shared emitter code per group | implemented 16ef21628d | Lines read: emitter_learning.py 33-37 imports the laws of emitters.py and learns per zone. R13-INTAKE-R12-RESIDUE still holds a line that says this is not built. |

## May each group close

All 14 may: each has work on main and, once roster.txt is applied, no carry without a mark.

| group | open issues it holds | named in `after` by |
|---|---|---|
| R12-OWNER-COMBI-LAYERED | #4932: delivered by #5033 in v12.0.0, see above | ONE-ENGINE, the six below |
| R12-SEAM-solver-objective | #4451, #4658 and #4770: go with the texts to R13-INTAKE-R12-RESIDUE. The other eight are closed. | SIMPLIFY-P11, ONE-ENGINE-CPU, R12-CLASS-CLOSE-PRODUCT, R12-CLASS-CLOSE-GOV, R13-CLOSEOUT-CLEANUP |
| R12-SEAM-solver-tank-credit | #4932, as above. The other four are closed. | COMBI-LAYERED, SIMPLIFY-P08, SIMPLIFY-P11, ONE-ENGINE-CPU, R12-CLASS-CLOSE-PRODUCT, R12-CLASS-CLOSE-GOV, R13-CLOSEOUT-CLEANUP |
| R12-SEAM-actuation-feedback-P2 | none; all four are closed | the six below |
| R12-SIMPLIFY-P05, -P11, -P17 | none | the six below |
| R12-SIMPLIFY-P08 | none | COMBI-LAYERED, SIMPLIFY-P09, OWNER-SETUP-TESTS, the six below |
| R12-SIMPLIFY-P09 | none | the six below |
| R12-ONE-ENGINE | none | the six below |
| R12-ONE-ENGINE-CPU | none; #3794 is closed | the six below |
| R12-OWNER-DISINFECTION-CYCLE | none | the six below |
| R12-OWNER-SETUP-TESTS, R12-OWNER-BUG-CAUSE | none | R13-CLOSEOUT-CLEANUP |

"The six below": R12-TEXT-product-strings, R12-TEXT-comments-production, R12-CLASS-CLOSE-PRODUCT, R12-TEXT-comments-tests, R12-TEXT-card and R13-CLOSEOUT-CLEANUP.

Owners to cut, for the architect planner: R13-SEAM-solver-objective, R13-SEAM-actuation-feedback, R13-SEAM-learners, R13-SEAM-setup-tests. Their texts name the files.

## How it was read

- Main is 3080188d92, the roster 9b9b8e9ce6; the dry read of roster.txt (ev/dry-read.txt) was repeated on its newer tip bbce9dbc67, where these groups are unchanged: every match is unique, every receiver receivable. It does not run the brief lint, which the drain does.
- A carry with halves in two places has one mark, `moved`; the texts hold only the owed half, and this table the rest.
- "Lines read" means no test was run for that row. Subagents of this seat did the searches and part of the runs.
