Fix review: changes needed 948da55b12ecec673ed78b4488912f4f82f06f70
COMPLETE

Batch R + Combi, everything but the engine, `a5b4956115...948da55b12`. Third round for this part. The branch had not moved when this was written. What was settled at 820242c65b and d3371c25c8 was not repeated.

**In short.** No fault that hurts a user was found: upgrade, downgrade, the 3 kW limit, the building page, the card and the texts all hold. The verdict is "changes needed" because of the tests: checks were lost in two merges, two test files stop part-way, and three checks no longer guard what they name. All of it can be repaired without changing what the program does.

"Own" harnesses are this review's; the others are the finder's or an earlier review's. Paths are relative to this ref unless they name the tree.

## Blocking: a check no longer guards what it names

**1. 32 checks were lost in two merges while the code of most still stands.** No commit message gives a reason. List: out/lost_in_merge.md.
- fe5bc6d3ee dropped seven named checks, six in tests/features_dhw.py and one in tests/features_plan.py. Four were in both parents: the away values in the solve copy (#4437) and its null control, a refused raise walked back, an unbanded solve copy.
- fad140932b dropped 25 pins of tests/guard_pins.py.
- On this head all seven still hold (out/lost_checks_on_head.txt; the resumed walk was adapted to the new calls). 19 of the 25 pins hold word for word; six have parts whose code is gone (out/lost_pins_on_head.txt). So protection was lost, and no fault was found behind it.
- Not measured: whether another check would notice each fault. The mutants were stopped at the orchestrator's word.
- Carry: R12-ONE-ENGINE

**2. tests/features_plan.py and tests/features_inputs.py stop part-way at this head**, on stand-ins without the new fields. tests/features.py has the same gap.
- With the fields added, features_plan passes 689 of 689 and features_inputs 391 of 391.
- Repaired in 6b919c7866 (see the last section). features.py has not been seen to its end by me.
- Carry: R12-ONE-ENGINE

**3. Finding F is open at this head: no check holds the published hot-water target.** With the user's number published instead of the tank's, guard_pins, generality_matrix and features_surface stay green.
- Repaired in fc242ed945: the same fault turns its new check red.
- Carry: R12-ONE-ENGINE

**4. tests/setup_outcomes.py is red, 4 of 87 arms of its self-test.** Its combi fixtures still answer with the old checkbox, so `stv_store_combi_hybrid` is refused instead of driven, `refused_combi_small_buffer` expects no refusal, and three combi tags are empty.
- The two "over_max=0.5" lines are planted by the self-test. No plan does that.
- My run of the base had not finished, so I cannot say whether the base has these four.
- Smallest repair: give the fixtures the new `combi_store` answer.
- Carry: R12-OWNER-COMBI-LAYERED

**5. The card's check on a fresh-water station now takes any hot-water tank** (tests/card.mjs:18219, :18521). The head still publishes and draws a station (out/station_head.txt, out/shots/), so the change had no true reason. Put the station back.
- Carry: R12-OWNER-COMBI-LAYERED

## Red at this head, no user hurt

**6. tests/optimality.py**, `dhw|one|winter_narrow|shoulder`: 0.147 % against 0.1 %, on Haswell and SkylakeX; 0 % at d3371c25c8. The head's plan is 0.6 % cheaper there (18.931 against 19.050), but a slightly better one exists. Give the cell a stated limit. out/cert_cell.txt
- Carry: R12-ONE-ENGINE

**7. tests/structure.py**, `module_excess_loc` 16696 against 16693. It is over the figure this branch lowered itself; main stands at 17903.
- Carry: R12-ONE-ENGINE

**8. tests/entities.py**: two setting reads in `pump_arbiter._effective` (the tank probes) are not on its list. Other red lines there are `hb:positive_control`, a timing check, on a box I had overloaded; not judged.
- Carry: R12-ONE-ENGINE

**9. tests/doc_claims.py**: the figure dhw-demand-windows.svg is no longer what the program draws. The base passes the same file. Regenerate it.
- Carry: R12-ONE-ENGINE

## Notes

**10. No scenario of tests/stress.py is judged by itself against main or 2ac50c3b08.** All 54 change their plan, and a changed plan is not compared in evaluations or time. They are still held to three times their recorded budget and to the sum of processor time. The 36 further solves are checked for sense only. 2ac50c3b08 is named nowhere in the tree. Table with evaluations and seconds: out/unjudged.md. In those single solves the 54 took 63.7 s together, against 108.7 s on main and 97.2 s on 2ac50c3b08, on a busy box.
- Carry: R12-ONE-ENGINE

**11. The first untouched save of the building page of a house that answered the combi question in a form, or was upgraded as tank in tank, stores `combi_charge_below`** (0.0, or 0.7 for "no clear difference"). For 0.0 the missing key means the same, so no plan moves. It costs one reload, once (read, not run).
- Carry: dismissed: same value stored once

**12. The text `combi_store_direct_slab` is still in all six languages, and no code uses it** (a helper's search, not checked again).
- Carry: R12-OWNER-COMBI-LAYERED

**13. tests/guard_pins.py:13619 kept 4 of 10 conditions.** `rating_max_temp` and `dhw_step_target_c` lost theirs although both still exist (a helper's reading). Worth putting back with item 1.
- Carry: R12-ONE-ENGINE

## The six questions

**1. Findings of ec9226ade3**

| finding | at 948da55b12 | how |
|---|---|---|
| C, tank type stored by an untouched save | cured | 10 houses, 3 pages: nothing stored (d3371c25c8 stored internal_coil). config_flow_steps green. The finder kept no harness of its own for C; mine is harness/untouched_type.py |
| D, loosened check on missed hot water | cured, strict again | in the six cells without a pump limit full power misses nothing, so the bound is 0; with the old fault put back 3 of 5 checks turn red |
| E, reds that want the old behaviour | cured | guard_pins 1094 and features_model whole, both green |
| F, published target | open here, repaired in fc242ed945 | item 3 |
| G, claims (asked by note) | closed by 3d54748ca9 | all 56 claims, not ten, against my own capture of main and head: every stated figure right. The one moved fixture without a claim, direct_flow_carnot, is a may-drift entry. `valve_storage_low_target` states no figure |

**2. Upgrade and downgrade: holds.**
- Settings: 2592 stored configurations each from v11.2.0 and v11.3.5, four entry versions. 112 combi stores before and after. The only key lost is the type of a tank in tank, which is now the answer itself.
- Learned state: five houses from v11.3.5, ten from v11.2.0 (new; every kind of old combi store, one and two zones, and three zones with and without one). House loss, COP, solar and buffer cooling are kept. A combi store's hot-water cooling rate starts again in the v11.3.5 houses, as found before.
- Downgrade: loads, no crash. v11.2.0 drops only fields it does not know. A combi house is planned as two separate tanks until the next upgrade, as found before.

**3. Checks gone or weaker** since a5b4956115, by name with reason: out/gone_weaker.md, 275 rows. 108 went with a deleted function, 98 with a removed feature, 38 are looser, 31 rows are checks lost while their code stands. The table was made by a helper from the source; I checked the lost ones by name (32 with two it had missed and without one that is still there), and items 3 and 5. The other "reason true" entries are its reading.
- The economics check of tests/stress.py looks looser but is not: in winter the stored heat now counts against the plan. In the shoulder season it passes only because the reference now starts from the same state as the plan, which is fair. out/economics.txt
- guard_pins whole: 1094 of 1094.

**4. #4942 holds for each kind of store.** The issue's house with a 3.0 kW limit on a 5 kW pump: 96 solves over the four kinds of combi store, 8 on separate tanks, no step above 3.000 kW. Without the limit the same houses go to about 5 kW. Layered, uniform and tank in tank with one, two and three zones; "unasked" with three. The tree's own `check_combi_cap_4942` passes, but it drives one house: unasked, two zones. Checkpoint 4 said 37 cases; that was a miscount.

**5. Limits and budgets:** none raised. Seven structure figures and one stress ratio went down. Scenarios: item 10.

**6. Card, process flow, texts: hold.** Five kinds by one, two and three zones, setup and process view, English in light desktop and dark phone width, the other five languages on a phone: no text outside the drawing, no raw key, no page error. I looked at the light English sheet; the rest was checked by program. All combi texts exist in six languages with the same placeholders, numbers and meaning (read by a helper). None speaks of floors, so they fit one zone and three.

## The last commits under tests/, up to 6b919c7866

Read as a difference. No objection.
- The stand-ins take the three fields from the real parameters, so the next new field is added in one place.
- The hot-water check demands exactly 0 in the six cells again.
- Both old faults, planted on that commit, turn the new checks red.
- guard_pins 1095, features_inputs 391, block_duty 286 pass. features_plan had not finished there.
- dst_checks fails 8 of 162, the same eight on main: inherited.
- Still to come when I wrote this: items 1, 4 to 9.

## Not covered

- features.py whole; the final result of entities.py; the coverage, closure, mutation and arch-score boxes; prepr.sh; the red history of the branch; carry_audit.py.
- Item 11's reload and a live installation.
- Commits after 6b919c7866.
- seat_comms.sh worked throughout.

Fix review: changes needed 948da55b12ecec673ed78b4488912f4f82f06f70
