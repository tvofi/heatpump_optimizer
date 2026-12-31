Routing: 55 implemented, 54 moved, 21 dismissed, 15 groups may close

Checked at main 3080188d92, against the round-13 roster 9b9b8e9ce6 and, for the dry read, its newest state ed21963b37. All 130 unmarked carries of the 15 groups have one mark each, and what is still owed goes to live groups in 81 texts.

**Before you run it**
- `roster.txt` holds the 81 `append-carry` lines first, then the 130 `mark-carry` lines. Run them in that order, from the folder that holds `texts/`.
- Dry read: all 211 lines went through the parser, `append-carry`, `mark-carry`, the privacy gate and the triage gate of the roster tools on a copy of that roster: 0 refused. Every match hit one carry, every receiver was receivable, every `implemented` commit is an ancestor of main, and no carry of the 15 groups is left without a mark.
- The 35 open issues of these groups go with a text, but the queue operations asked for here cannot move an issue. Each still needs a `move-finding` to the group named below.
- 59 of the 81 texts go to R13-INTAKE-R12-RESIDUE. Each ends with the owner I would cut: R13-TEXT-PRODUCT, R13-TEXT-COMMENTS, R13-GOV-INSTRUMENTS, R13-ARCHSCORE-COUNTERS, R13-TEST-PINS, R13-SETUP-MATRIX, R13-POLICY-TEXTS or R13-ERROR-RECORDS.

## What needs a decision or an early look

1. **A house with zone groups gets no group lines or group cards in v12.0.0.** The card reads the plan attributes `zones` and `zone_forecast` (heatpump-optimizer-card.js:6222 and :6250), and no Python file of the package writes either. The tests fill them by hand. By reading and grep, not seen on a running system. It goes to R13-NZONE-FULL-MODEL.
2. **v12.0.0 opened the zone form before three of its release conditions were met or recorded**: the test from the form to one written cycle, the shared continuation (P08), and the 30 s solve time of the slowest zone-group house. The first goes to R13-INTAKE-R12-RESIDUE, the other two to R13-NZONE-FULL-MODEL. R12-OWNER-SETUP-TESTS and R12-SIMPLIFY-P08 own the seams but close in the sibling job (route-r12-carries-heating), so neither receives anything.
3. **Three audit harnesses stop at main** (r10_heat_meter.py, r10_dead_rate_limit.py, r11_no_indoor_learners.py). The first was repaired on 27 December and a later code move broke it again.
4. **D3-s3-04 and D3-s3-05** are verified and medium in the register, and I found no text for either.

## Groups

| group | may close | built by | open issues, go with a text to | issues delivered | named in `after` by |
|---|---|---|---|---|---|
| R12-TEXT-product-strings | yes | #4965, #5019, #5033 | #4423, #4531, #4544, #4545 to R13-INTAKE-R12-RESIDUE | #4425, #4532, #4547: #4965, v11.3.3 | R12-CLASS-CLOSE-GOV, R12-TEXT-verify-strings, R12-TEXT-verify-comments, R12-TEXT-verify-docs, R12-TEXT-verify-card, R13-CLOSEOUT-CLEANUP |
| R12-TEXT-comments-production | yes | #4957, #4968, #5019 | #4387, #4388, #4389 to R13-INTAKE-R12-RESIDUE | #4381: #4957, v11.3.2 | R12-CLASS-CLOSE-GOV, R12-TEXT-verify-comments, R13-CLOSEOUT-CLEANUP |
| R12-TEXT-card | yes | #5019 | #4527 to R13-INTAKE-R12-RESIDUE | none held | R12-CLASS-CLOSE-GOV, R12-TEXT-verify-docs, R12-TEXT-verify-card, R13-CLOSEOUT-CLEANUP |
| R12-TEXT-dev-docs | yes | #4974, #4963 | #4538, #4539, #4541, #4543, #4607 to R12-TEXT-verify-dev | #4477, #4524, #4530, #4542: #4974, v11.3.3 | R12-CLASS-CLOSE-GOV, R12-TEXT-verify-docs, R12-TEXT-verify-dev, R13-CLOSEOUT-CLEANUP |
| R12-TEXT-verify-strings | yes | #5019 | none | none held | R13-CLOSEOUT-CLEANUP |
| R12-TEXT-verify-comments | yes | #4968 | none | none held | R13-CLOSEOUT-CLEANUP |
| R12-TEXT-verify-card | yes | #5019 (d4e38a0b2d) | none | none held | R13-CLOSEOUT-CLEANUP |
| R12-NZONE-CONFIG-FLOW | yes | #5023 | none | none held | R12-TEXT-product-strings, R12-TEXT-comments-production, R12-CLASS-CLOSE-PRODUCT, R12-OWNER-ASSISTANT-GUIDE, R13-CLOSEOUT-CLEANUP |
| R12-NZONE-CYCLE-SURFACE | yes | #4924, #5019 | none | none held | R12-TEXT-product-strings, R12-TEXT-comments-production, R12-CLASS-CLOSE-PRODUCT, R13-CLOSEOUT-CLEANUP |
| R12-NZONE-CARD-DOCS | yes | #4920, #5019 | none | none held | R12-CLASS-CLOSE-PRODUCT, R12-TEXT-verify-strings, R12-TEXT-verify-comments, R12-TEXT-comments-tests, R12-TEXT-card, R12-TEXT-tests-readme, R12-TEXT-verify-docs, R12-TEXT-verify-card, R12-TEXT-verify-dev, R13-CLOSEOUT-CLEANUP |
| R12-OWNER-ASSISTANT-GUIDE | yes | #5023 | none | none held | R12-TEXT-product-strings, R12-TEXT-comments-production, R12-CLASS-CLOSE-PRODUCT, R12-TEXT-comments-tests, R12-TEXT-card, R13-CLOSEOUT-CLEANUP |
| R12-OWNER-STATELESS-DOCS | yes | #4955 | none | none held | R13-CLOSEOUT-CLEANUP |
| R12-GOV-merge-classes | yes | #4924 | none | #4546: #4924, v11.3.0 | R12-TEXT-product-strings, R12-TEXT-comments-production, R12-TEXT-comments-tooling, R12-TEXT-dev-docs, R12-CLASS-CLOSE-PRODUCT, R12-CLASS-CLOSE-GOV, R13-CLOSEOUT-CLEANUP |
| R12-LEDGERED-SURVIVORS | yes | #4924, #4958, #5033 | #3800 to R13-INTAKE-R12-RESIDUE | #4700: #4924, v11.3.0 | R12-TEXT-comments-tests, R13-CLOSEOUT-CLEANUP |
| R12-CLASS-CLOSE-GOV | yes | #4963, #4954 | #3313, #3369, #3656, #3758, #3961, #4560, #4623, #4625, #4633, #4639, #4677, #4730, #4731, #4733, #4734, #4735, #4737, #4738, #4739, #4753, #4759 to R13-INTAKE-R12-RESIDUE | #3314, #3637, #3761, #3922, #4635, #4636: #4924, v11.3.0; #4616, #4621, #4622, #4624, #4626 to #4629, #4631: #4954, v11.3.2; #4632: #4963, v11.3.3; closed otherwise: #3706 (a record), #4611 (refused), #4645 (its rest is moved), #3746, #3747, #3755, #3756, #3777, #3778, #3787 (duplicates) | R13-CLOSEOUT-CLEANUP |

Closing a group releases the edges that name it. Every one of the 15 is named by R13-CLOSEOUT-CLEANUP; the edges between two of the 15 fall away together.

## Carries

The position is 0-based in the group. "Run here" and "pass here" mean this box at main 3080188d92. Where one item stood in two carries, one text serves both and the proof says so.

| group | carry | disposition | proof |
|---|---|---|---|
| R12-TEXT-product-strings | 0: round12 register D4-s2-03 | implemented af4129b851 | strings.json:2384 "at most 0.16", all seven files; config_flow.py:955 refuses at the band limit (1/6); the text is absent in the parent commit |
| R12-TEXT-product-strings | 1: round12 register D4-s2-06 | implemented 8fa82d2dd2 | strings.json:3853 "price feed's currency" in all seven; services.yaml:441 unit `/m³`, no SEK |
| R12-TEXT-product-strings | 2: round12 register D10-s2-01 | moved R13-INTAKE-R12-RESIDUE | counted by ast at main: 34 calls in services.py and 10 in coordinator.py pass a message beside translation_key |
| R12-TEXT-product-strings | 3: round12 register D14-s1-04 | implemented 8fa82d2dd2 | de.json holds 0 straight single-quoted spans (3 when found) |
| R12-TEXT-product-strings | 4: round12 register D5-s2-04 | implemented f00b78feaf | docs/configuration.md: "both sensors" is left only at line 138, where two sensors are named; the sentence after three went with this commit |
| R12-TEXT-product-strings | 5: Duplicate D6-s2-81 of D6-s11-1 | implemented 438b07a4a8 | strings.json:2902 "labelled {feed} too", six translations alike; currency.py:81-87 |
| R12-TEXT-product-strings | 6: Duplicate D6-s2-82 of D6-s11-1 | implemented 8fa82d2dd2 | strings.json:2918 names "Sensors and entities", where the field is |
| R12-TEXT-product-strings | 7: Duplicate D6-s2-83 of D6-s10-0 | implemented 8fa82d2dd2 | strings.json factory_reset names room source kinds and zones, tank presence, type and buffer volume, pre-fill prefix, price and solar source, MQTT settings |
| R12-TEXT-product-strings | 8: Duplicate D6-s2-85 of D6-s6-13 | implemented 8fa82d2dd2 | both notices say "without necessarily violating the comfort band", all seven files |
| R12-TEXT-product-strings | 9: Duplicate D6-s2-86 of D6-s10-0 | implemented f00b78feaf | strings.json:1829 "30 °C, or ... if that is lower" against pump_arbiter.py:1699-1704; the set-point half came with 438b07a4a8 |
| R12-TEXT-product-strings | 10: Duplicate D6-s2-87 of #4531 ad | implemented f00b78feaf | services.yaml:441 carries no currency; strings.json:3853 names the feed's |
| R12-TEXT-product-strings | 11: Pump duty control | implemented 8fa82d2dd2 | strings.json:1829 and all six translations state the exception; pump_arbiter.py:1143-1148 `_row_mode` does it |
| R12-TEXT-product-strings | 12: Plan revision 4 placement (85e | moved R13-INTAKE-R12-RESIDUE | read at main, see the text; D6-s11-13 is repaired (f00b78feaf, topology.py:1220 and :1279) |
| R12-TEXT-product-strings | 13: #4450: the help for the highes | implemented 8fa82d2dd2 | strings.json:85 and :1028 "Priced less firmly than the minimum", all seven files; #4450 is closed |
| R12-TEXT-comments-production | 0: round12 register D14-s1-05 | moved R13-INTAKE-R12-RESIDUE | tests/comment_ratchet.py long_units over the package: 661 |
| R12-TEXT-comments-production | 1: round12 register D5-s2-02 | implemented f00b78feaf | docs/architecture.md:392 "for type checking only"; currency.py:19-22 |
| R12-TEXT-comments-production | 2: round12 register D5-s2-06 | dismissed false by the counter of the repository itself: comment_ratchet.long_units reads 0 sentences over 40 words in tests/features_plan.py at the round-12 baseline and at main, and 1 with a planted one | run here; control: tests/features.py reads 453 |
| R12-TEXT-comments-production | 3: round12 register D5-s2-07 | dismissed false by the counter of the repository itself: comment_ratchet.long_units reads 0 sentences over 40 words in tests/features_model.py at the round-12 baseline and at main, and 1 with a planted one | run here; control: tests/features.py reads 453 |
| R12-TEXT-comments-production | 4: round12 register D5-s2-08 | dismissed false by the counter of the repository itself: comment_ratchet.long_units reads 0 sentences over 40 words in tests/features_inputs.py at the round-12 baseline and at main, and 1 with a planted one | run here; control: tests/features.py reads 453 |
| R12-TEXT-comments-production | 5: round12 register D5-s2-10 | dismissed false by the counter of the repository itself: comment_ratchet.long_units reads 0 sentences over 40 words in tests/features_surface.py at the round-12 baseline and at main, and 1 with a planted one | run here; control: tests/features.py reads 453 |
| R12-TEXT-comments-production | 6: round12 register D5-s2-11 | implemented 20fc724ee4 | comment_ratchet.long_units: 1 at the baseline, 0 at main, 1 with a planted sentence |
| R12-TEXT-comments-production | 7: round12 register D5-s2-12 | dismissed false by the counter of the repository itself: comment_ratchet.long_units reads 0 sentences over 40 words in dev/audit/harnesses/gate_lease_spawn_window.py at the round-12 baseline and at main, and 1 with a planted one | run here; control: tests/features.py reads 453 |
| R12-TEXT-comments-production | 8: round12 register D5-s3-03 | implemented 3f9e9cb71b | config_flow.py:1877 "EntryConfig defaults all three empty"; no `_ecl110_topic` left; the page title of the claim was not found in the comments |
| R12-TEXT-comments-production | 9: round12 register D5-s3-05 | implemented e17c3910b5 | coordinator.py:1222 "the thirteen series" (13 fields); :4796 matched by time; :3148 names the intercept ridge the fit has (sysid.py:481) |
| R12-TEXT-comments-production | 10: round12 register D5-s3-07 | implemented e17c3910b5 | dhw_planner.py:193 "The 13 keys", DhwPlan has 13 |
| R12-TEXT-comments-production | 11: round12 register D5-s3-10 | implemented 9eb038d0b8 | heat_price.py:11-16 against :165-172 |
| R12-TEXT-comments-production | 12: round12 register D5-s3-04, com | implemented 5ea502bc87 | const.py:225-250 read sentence by sentence: table, WATER_KG_PER_L, 4.186 against 4.1844 and inputs.py:406-410 agree |
| R12-TEXT-comments-production | 13: From the void finding D5-s4-19 | implemented 3f9e9cb71b | store_schema.py:542 `LegionellaGuard.async_load`; 0 hits for DhwLegionella as a name in the package |
| R12-TEXT-comments-production | 14: Plan revision 4 placement (85e | moved R13-INTAKE-R12-RESIDUE | read at main: 01, 03, 06, 09, 10, 11, 12, 13 and 15 are repaired (e5d4bf2ac1, 3f9e9cb71b, 0d2b9e35d7, 9e0e1697e4, 2939ee7238) |
| R12-TEXT-comments-production | 15: From the design of R12-OWNER-C | moved R13-INTAKE-R12-RESIDUE | 45 cuts of the design matched to the `// ----` headings of the card: 28 have one, 17 none |
| R12-TEXT-card | 0: Audit (partial, Plan v47 Q1 20 | moved R13-INTAKE-R12-RESIDUE | heatpump-optimizer-card.js:1085 and :1107 name a heat meter only; thermal_model.py:1443-1446 also takes a COP sensor |
| R12-TEXT-dev-docs | 0: Moved from round-11 group R11-CLOSEOUT-CLEANUP (roster wave- | moved R12-TEXT-verify-dev | closeout.py:6 and :639 require --orch-root; the string is absent from HANDOVER.md |
| R12-TEXT-dev-docs | 1: Moved from round-11 group R11-CLOSEOUT-CLEANUP (roster wave- | implemented a3524eab85 | HANDOVER.md:10-13 "Volatile state is on #3394 and nowhere here"; the spent chronology is in dev/archive |
| R12-TEXT-dev-docs | 2: Moved from round-11 group R11-CLOSEOUT-CLEANUP (roster wave- | dismissed a rule for a stage that is over: it asks for the next revision of round 11 evaluation, and the evaluations of rounds 12 and 13 are on main | dev/audit/yardstick/round11 stops at revision_7, which does not touch either item; round12 and round13 EVALUATION.json follow it |
| R12-TEXT-dev-docs | 3: #4893 verdict note, policy-row | implemented da9e22602b | decisions/0018:351 "`bugclasses.json` records instance dates"; 201 dated entries there |
| R12-TEXT-dev-docs | 4: Plan revision 4 placement (85e | moved R12-TEXT-verify-dev | about 300 sub-claims read at main: most are repaired by a98364af36, 89f0540d1c, da9e22602b, or gone with the handover rewrite a3524eab85; what is left is in the text |
| R12-TEXT-verify-strings | 0: Standing text rule, two merged | moved R12-TEXT-verify-docs | git show --stat of the two merges 5d92b1e54c and 2b1b3b2912: neither changes strings.json or a translation, so the strings half is empty |
| R12-TEXT-verify-comments | 0: Audit (partial, Plan v47 Q1 20 | moved R13-INTAKE-R12-RESIDUE | issues #4387, #4388 and #4389 are still wrong at main; the same gap as R12-TEXT-comments-production, whose three issue texts carry it |
| R12-TEXT-verify-card | 0: Audit (partial, Plan v47 Q1 20 | moved R13-INTAKE-R12-RESIDUE | the same gap as R12-TEXT-card 0; the text for #4527 carries it |
| R12-NZONE-CONFIG-FLOW | 0: Text rule (owner, 2026-12-23; A | dismissed a rule for a stage that is over: it binds the diff of this group, which has merged; the findings stay with their own text groups | the merged pull request is #5023; the open issues of the list are carried by their holders |
| R12-NZONE-CONFIG-FLOW | 1: From the nzone-solver fix revi | implemented 1bf4693942 | zone_answers.py:97-98 returns zone_target_needed for a zone without an emitter and without a target; tests/features_surface.py:13651, 1474 of 1474 pass here (the 24.7 °C house was not run again) |
| R12-NZONE-CONFIG-FLOW | 2: Release rule (orchestrator): n | implemented 196fb71515 | the solver for zone groups is in v12.0.0, and v12.0.0 is the first release with the form (1bf4693942, git describe --contains) |
| R12-NZONE-CONFIG-FLOW | 3: Emitter design review, 24 Dece | dismissed a rule for a stage that is over: it orders two parts that have both merged | emitters.py:550 valve_ua, zone_learning.py:222 replay_params |
| R12-NZONE-CONFIG-FLOW | 4: Owner order, 25 December: ever | moved R13-INTAKE-R12-RESIDUE | no zone-group house in tests/generality_matrix.py, tests/setup_outcomes.py or enumerate.py (0 hits for zone_group, nzone, room_groups) |
| R12-NZONE-CONFIG-FLOW | 5: From R12-SEAM-config-validatio | implemented 1bf4693942 | assistant_flow.py:683 and :721 give assistant_all_refused; tests/assistant.py:1274, 217 of 217 pass here; the key is absent in the parent commit |
| R12-NZONE-CONFIG-FLOW | 6: Special-case judge (b752a0e032 | moved R13-INTAKE-R12-RESIDUE | only halves exist: tests/config_flow_steps.py:7573 walks the form, tests/features_surface.py:241 builds the parameters by hand |
| R12-NZONE-CONFIG-FLOW | 7: Release line (25 December): no | dismissed a rule for a stage that is over: v12.0.0 carries the form and the layered store together; the missed hot water itself is in carries 2 and 8 of R12-OWNER-COMBI-LAYERED, routed with that group | its carries 2 (small group fed straight from the store) and 8 (cold two-zone houses) hold it |
| R12-NZONE-CONFIG-FLOW | 8: Release condition, decided 202 | moved R13-NZONE-FULL-MODEL | optimizer.py:1575 `_with_continuation` and :1592 `_with_group_continuation` both stand, chosen at :5357 |
| R12-NZONE-CONFIG-FLOW | 9: Coordinator ruling 26 December | moved R13-ASSISTANT-REMOVAL | assistant.py:340 with_zones and assistant_flow.py:227 still offer the zones in the tuning brief |
| R12-NZONE-CONFIG-FLOW | 10: From r12-nzone-card-docs-r3, b | moved R13-SETUP-BOX-SPACE | heatpump-optimizer-card.js:8601 falls back to the group label; SETUP_CONFIGURE_PAGE (:7442) has no zone_groups; the page exists at config_flow.py:1532 |
| R12-NZONE-CYCLE-SURFACE | 0: Mutation survivors in this gro | implemented f4eb135aaa | killed_by rows of room_source.py 9abf7252 and 97963251 name tests/features_inputs.py, 386 of 386 pass here; da9e8e97 is in survivor_triage as equivalent |
| R12-NZONE-CYCLE-SURFACE | 1: Text rule (owner, 2026-12-23; A | dismissed a rule for a stage that is over: it binds the diff of this group, which has merged; the findings stay with their own text groups | as R12-NZONE-CONFIG-FLOW 0 |
| R12-NZONE-CYCLE-SURFACE | 2: Design review notes (approve 7 | dismissed a rule for a stage that is over: it guides the fixer of part 2 through a spike of the design branch | spike.patch is not in the tree; what part 3 still owes is moved with carry 6 |
| R12-NZONE-CYCLE-SURFACE | 3: No check reads the rows of DHW | implemented 528b11f3c8 | tests/entities.py:32449-32451 asserts the rows of dhw_schedule; the check is absent in the parent commit |
| R12-NZONE-CYCLE-SURFACE | 4: Tidy in the card | implemented 528b11f3c8 | heatpump-optimizer-card.js:21713 and :21747: exhaustive up to 72 orders, then at most 256 evaluations; the commit records 5, 8 and 32 groups at 11, 8 and 185 ms (not timed again here) |
| R12-NZONE-CYCLE-SURFACE | 5: Owner order 25 December for th | moved R13-INTAKE-R12-RESIDUE | as R12-NZONE-CONFIG-FLOW 4: no zone-group row in the matrix |
| R12-NZONE-CYCLE-SURFACE | 6: From r12-nzone-card-docs-r3, body item 1 | moved R13-NZONE-FULL-MODEL | grep over the package: no Python file writes `zones` or `zone_forecast`, which the card reads at :6222 and :6250 |
| R12-NZONE-CYCLE-SURFACE | 7: From r12-nzone-card-docs-r3, body item e | implemented 528b11f3c8 | topology.py:869 keeps only groups with emitter_share > 0; pinned in tests/features_surface.py (1474 pass here) |
| R12-NZONE-CARD-DOCS | 0: Residue of #4870 (round-11 cla | implemented 528b11f3c8 | python3 tests/class_ratchet.py N-step-grid: seams_total=0, its two perturbations read 1 |
| R12-NZONE-CARD-DOCS | 1: Text rule (owner, 2026-12-23; A | dismissed a rule for a stage that is over: it binds the diff of this group, which has merged; the findings stay with their own text groups | as R12-NZONE-CONFIG-FLOW 0 |
| R12-NZONE-CARD-DOCS | 2: Also yours, you have the file o | implemented a077656d12 | tests/card.mjs:1186-1192 strips until nothing changes (the CodeQL alert itself was not read) |
| R12-NZONE-CARD-DOCS | 3: From r12-nzone-card-docs-r3, b | implemented 528b11f3c8 | heatpump-optimizer-card.js:18138 step 0.1, :18149 step 0.1, :18425 step 0.01; 23 lines of claims in the same commit |
| R12-OWNER-ASSISTANT-GUIDE | 0: tvofi, 25 December, verbatim, o | moved R13-ASSISTANT-REMOVAL | assistant.py (998 lines), assistant_flow.py, the options page and services.yaml:649-654 are all on main; the check that replaces them is too (6d7f331eac) |
| R12-OWNER-ASSISTANT-GUIDE | 1: Coordinator ruling 26 December | moved R13-ASSISTANT-REMOVAL | the same carry as R12-NZONE-CONFIG-FLOW 9, one text for both |
| R12-OWNER-ASSISTANT-GUIDE | 2: Addition from tvofi, 26 Decemb | moved R13-ASSISTANT-REMOVAL | the checks are built (6d7f331eac: setup_check.py, quick_setup.py:125 `_ANSWERED_BY`; tests/setup_check.py 396 of 396 pass here); the handoff that names the 11 answers belongs to the removal |
| R12-OWNER-ASSISTANT-GUIDE | 3: Owner decision, tvofi in the c | moved R13-ASSISTANT-REMOVAL | config_flow.py:3044 still offers assistant_setup and assistant_setup_ai_task in the first set-up |
| R12-OWNER-ASSISTANT-GUIDE | 4: Design review: approve 697059b | moved R13-COMBI-QUICK-SETUP | findings 2, 3 and 4 are built (6d7f331eac: tests/setup_check.py:394-407 and :856-873, strings.json:3095 and :2704, all pass here); finding 1 has no test |
| R12-OWNER-ASSISTANT-GUIDE | 5: Coordinator, 26 December: part | moved R13-ASSISTANT-REMOVAL | 1a is on main (6d7f331eac) and so is part 2 (64ba8952, setup_check.py:537 suggested_figures); 1b and 1c are not; assistant.py:47 still cuts at 200 characters |
| R12-OWNER-ASSISTANT-GUIDE | 6: Part 1a, carried from class-cl | implemented 6d7f331eac | setup_check.py:208-221 compares loop return and pump return while the pump runs; tests/setup_check.py:199 "pump return in loop slot"; 396 pass here |
| R12-OWNER-ASSISTANT-GUIDE | 7: Coordinator 26 December, for p | implemented 6d7f331eac | setup_check.py:243-259 outlet_limit names it and offers the reached temperature; 396 pass here |
| R12-OWNER-STATELESS-DOCS | 0: Rulings on the survey audit/r1 | moved R13-INTAKE-R12-RESIDUE | the moves are done; the three rules and six rulings have no home in policy (grep over CLAUDE.md and dev/governance) |
| R12-OWNER-STATELESS-DOCS | 3: Cut of 26 December (coordinato | moved R12-TEXT-verify-dev | HANDOVER.md is rewritten (a3524eab85, 526 lines); policy pages still name rounds |
| R12-OWNER-STATELESS-DOCS | 4: From pull request 5031, forwar | dismissed false now: no tracked file but the rosters says "not reproducible" of an item, and the disinfection work stands in the tree as R12-OWNER-DISINFECTION-CYCLE of wave-r13-groups.json | grep over dev/ at main; the roster is on main since 47e660a4 |
| R12-GOV-merge-classes | 1: Audit (wrong, Plan v47 Q1 2026 | moved R13-POLICY-standin | no text in fix-review.md or elsewhere in dev/governance says it (grep for absorb, exempt, no verdict) |
| R12-LEDGERED-SURVIVORS | 3: From R12-SEAM-test-barriers (7 | moved R13-INTAKE-R12-RESIDUE | D3-s3-02: built, no survivor left (tests/mutation_survivors.json is empty, d04962ee89). D3-s3-03: both faults planted in const.py go red in tests/features_inputs.py (Wh, and °F), clean 386 pass; scenario_offer.py:370 uses that one table. D9-s3-03: still true |
| R12-LEDGERED-SURVIVORS | 4: s review at ac9c9d8b (pro | moved R13-INTAKE-R12-RESIDUE | planted here: 0591842e, 559948e7 and a19377ba each crash tests/config_flow_steps.py with no named FAIL, the clean tree passes 1445. The rest is built: 18acf7e6 names the unused import, 78bb1ce3 is under killed_by, _best_runs is pinned at tests/guard_pins.py:18257 (f00b78feaf) |
| R12-LEDGERED-SURVIVORS | 5: s pins (measured by a3ade | moved R13-INTAKE-R12-RESIDUE | the same three checks as carry 4; the two marks are corrected and 53 of 53 entries of the r11 mutant file match main (17ecf7a0c9) |
| R12-LEDGERED-SURVIVORS | 6: tests/replay.py install-away c | dismissed a rule for a stage that is over: it compares batch B with its own base before the merge | batch B merged; the row of tests/replay.py for install-away is recorded again since (0.2685, #4982) |
| R12-LEDGERED-SURVIVORS | 7: D9-s3-07: ruled yes, the cycle | moved R13-INTAKE-R12-RESIDUE | tests/cycle_budgets.json heavy_old/shoulder still solves 1, yields 442; tests/cycle_lane.py:256-264 passes neither building type nor cycling cost |
| R12-LEDGERED-SURVIVORS | 8: unsettled_caps(): four commit o | moved R13-INTAKE-R12-RESIDUE | probe/pre-t-audit-lost-work planted the four faults at 5f85c2f174: 97 checks pass; tests/structure.py has not changed since (git diff is empty) |
| R12-LEDGERED-SURVIVORS | 15: From R12-SEAM-test-barriers (m | moved R13-INTAKE-R12-RESIDUE | both ids are verified and medium in REGISTER-r12.json; no claim text in the finding texts, the judge records or the reverify ref |
| R12-LEDGERED-SURVIVORS | 16: From R12-SEAM-test-gates-F (me | moved R13-INTAKE-R12-RESIDUE | followed into the round-12 roster: #3800, D9-s3-05 and D9-s3-07 are not built, D9-s3-02 stays dismissed, the 17 leads are carried whole |
| R12-CLASS-CLOSE-GOV | 0: From R12-SEAM-structure-counte | moved R13-INTAKE-R12-RESIDUE | driven here: plain 1, the loop, getattr_static and three computed imports 0; hub writes 0; note 1 is pinned (da9e22602b, tests/structure.py), note 6 is a merge order that is over |
| R12-CLASS-CLOSE-GOV | 1: D7-k1-9, scorer half: public_u | moved R13-INTAKE-R12-RESIDUE | public_surface.measure on a constructed module: a helper used only by dead code reads internal_only, not unused |
| R12-CLASS-CLOSE-GOV | 2: #4672 stays open for the score | dismissed false now: #4672 is closed; its two open halves are carried by themselves (carries 1 and 3 of this group) | issue state read by REST |
| R12-CLASS-CLOSE-GOV | 3: D7-k1-11, open half: public_un | moved R13-INTAKE-R12-RESIDUE | common.py:538-542 takes plain names only; `A, B = 1, 2` is absent from tops |
| R12-CLASS-CLOSE-GOV | 4: D7-k1-17: hub_solve_writes and | moved R13-INTAKE-R12-RESIDUE | vars(hub).update reads 0 in both counters, driven here |
| R12-CLASS-CLOSE-GOV | 5: #4677 stays open for D7-k1-17. | dismissed a record of issue state, not work: #4677 is open and goes with carry 4 | issue #4677 is open |
| R12-CLASS-CLOSE-GOV | 6: D7-k1-27, scorer half: flatten | moved R13-INTAKE-R12-RESIDUE | counters.py:405-440 takes the classes of coordinator.py only |
| R12-CLASS-CLOSE-GOV | 7: #4683 stays open for the score | dismissed false now: #4683 is closed; the scorer half is carried by itself (carry 6) | issue state read by REST |
| R12-CLASS-CLOSE-GOV | 8: D7-k1-31, scorer half: counter | implemented a9e40007d1 | gapped_clones on two copies: plain 2, one local annotated 2, a bare declaration added 2, another body 0 |
| R12-CLASS-CLOSE-GOV | 9: #4685 stays open for the score | dismissed false now: #4685 is closed and its scorer half is built (a9e40007d1) | as carry 8 |
| R12-CLASS-CLOSE-GOV | 10: D14-k1-14, #4557: one shape st | moved R13-INTAKE-R12-RESIDUE | not built by the group or since (its own part 1 lists it as deferred); not re-driven here |
| R12-CLASS-CLOSE-GOV | 11: D9-s3-05: a lower retained-mem | moved R13-INTAKE-R12-RESIDUE | the same item as R12-LEDGERED-SURVIVORS 16, D9-s3-05; one text for both |
| R12-CLASS-CLOSE-GOV | 12: tools/audit/regret_oracle.py:4 | implemented da9e22602b | regret_oracle.py:444-456 raises Refuse; --self-test 92 arms pass here |
| R12-CLASS-CLOSE-GOV | 13: tools/audit/seat/review_packet | implemented da9e22602b | review_packet.py:376 strips; --self-test 168 checks pass here |
| R12-CLASS-CLOSE-GOV | 14: dev/governance/decisions/0018- | implemented da9e22602b | decisions/0018:351 |
| R12-CLASS-CLOSE-GOV | 15: debugger._trace_cuts: rows[gon | moved R13-INTAKE-R12-RESIDUE | planted here: rows[:-gone] and days[:-gone] in debugger.py:733 and :744 leave tests/debug_collect.py at 238 of 238 |
| R12-CLASS-CLOSE-GOV | 16: tools/audit/classes/p11_write_ | implemented 1fea468a31 | p11_write_record.py --controls: failed=0 here, with `os.write excluded` |
| R12-CLASS-CLOSE-GOV | 17: tests/harness_headers.py contr | implemented 1fea468a31 | tests/harness_headers.py:1344-1373 holds the late pin in a try and through importlib |
| R12-CLASS-CLOSE-GOV | 18: content_guard: a matching line | implemented 1fea468a31 | content_guard.py --self-test passes here, with the NUL and CRLF arms |
| R12-CLASS-CLOSE-GOV | 19: in quotes, Any \| None and Optional[Any]. | moved R13-INTAKE-R12-RESIDUE | in the text of carry 0 |
| R12-CLASS-CLOSE-GOV | 20: private_cross_module misses getattr o | moved R13-INTAKE-R12-RESIDUE | driven here, in the text of carry 0 |
| R12-CLASS-CLOSE-GOV | 21: Instrument proposal for the ro | moved R13-INTAKE-R12-RESIDUE | tests/nightly_ha.py:3828-3876 has no exclusion for the hb: lines |
| R12-CLASS-CLOSE-GOV | 22: From the review of the archsco | implemented 1fea468a31 | ABOUT.md:69 "by a relative import"; tests/arch_score.py drives an alias and a re-export through __init__.py, 431 pass here |
| R12-CLASS-CLOSE-GOV | 23: In read_bundle of tools/audit/regret_oracle.py. (M9-1 | implemented 1fea468a31 | regret_oracle.py:377 reads options over data; arm M9-1 passes here |
| R12-CLASS-CLOSE-GOV | 24: In read_bundle of tools/audit/regret_oracle.py. (M9-2 | implemented da9e22602b | arm M9-2 (window across midnight) reads 24.0, passes here |
| R12-CLASS-CLOSE-GOV | 25: In read_bundle of tools/audit/regret_oracle.py. (M9-3 | moved R13-INTAKE-R12-RESIDUE | regret_oracle.py:386 refuses such an install by name (NO-READ); the cost is still never read |
| R12-CLASS-CLOSE-GOV | 26: Policy text for dev/governance | implemented da9e22602b | designer.md:21-23, fix-review.md:18 and :131 |
| R12-CLASS-CLOSE-GOV | 27: Model routing as policy text i | implemented da9e22602b | standing-dispatch.md: three queues, checked by the tracked queue_pre_flight.py; dev/audit/README.md:77 and :93 point to the routing |
| R12-CLASS-CLOSE-GOV | 28: #4611: refused by the owner (t | dismissed not owed: the carry itself records that the owner refused #4611 and that it is closed | issue #4611 is closed |
| R12-CLASS-CLOSE-GOV | 29: dev/audit/harnesses/r10_heat_m | moved R13-INTAKE-R12-RESIDUE | run here: AttributeError, HeatPumpOptimizerCoordinator has no _learn_measured_cop |
| R12-CLASS-CLOSE-GOV | 30: Permanent rule to write into t | implemented da9e22602b | designer.md:24-25 holds the sentence, design-review.md:28-30 points to it |
| R12-CLASS-CLOSE-GOV | 31: Carries with no live group, ro | moved R13-INTAKE-R12-RESIDUE | two of the three harnesses still stop (text of carry 29); the Awaitable arm is pinned (da9e22602b); the spellings are in the text of carry 0 |
| R12-CLASS-CLOSE-GOV | 32: r12_refusal_reach.py cannot be | implemented da9e22602b | r12_refusal_reach.py:250 prints the tail of the failing output (by reading, not run as root) |
| R12-CLASS-CLOSE-GOV | 33: b1 (cut of 26 December): the s | moved R13-INTAKE-R12-RESIDUE | one text with R12-OWNER-STATELESS-DOCS 0: neither the rulings nor the three rules are in policy |
| R12-CLASS-CLOSE-GOV | 34: D7-s1-06 (a literal nested ins | implemented 7d02d97e93 | tests/arch_score.py --stored, 431 pass here; a literal nested in a copied literal counts 2, not 4; rt_58, rt_58b and rt_58c read NULL by the table of that commit, no longer WORSENS |
| R12-CLASS-CLOSE-GOV | 35: From R12-GOV-merge-classes (me | moved R13-GATE-no-admin | agy_cloud_admin_merge.py:27, :48 and :195 still toggle the ruleset |
| R12-CLASS-CLOSE-GOV | 36: From R12-GOV-metrics (merged i | moved R13-INTAKE-R12-RESIDUE | followed to its texts: #3314, #3637, #3706 and #3922 are closed; #3313, #3369, #3656 and #3961 go as their own texts; the round-11 benchmark is a stage that is over; D13-s1-01 (dd533ed7a6) and D13-s3-05 (eaece313fd) are repaired |
| R12-CLASS-CLOSE-GOV | 37: From R12-GOV-selftest-seat (me | moved R13-INTAKE-R12-RESIDUE | followed to its texts: D14-s2-05 is built (nightly.yml:752 self-tests every class, 0c6d057562), D6-s5-28 repaired; #4616, #4621, #4622, #4624, #4626 to #4629 and #4631 are closed; #4623 and #4625 go as their own texts |
| R12-CLASS-CLOSE-GOV | 38: From R12-GOV-scan-coverage (me | moved R13-INTAKE-R12-RESIDUE | followed to its texts: #3761 (c377cf9848), D14-s2-06 (8c8aafb004), the unreadable files (b4014844c8) and D14-s2-81 (8c8aafb004) are built, #4632, #4635 and #4636 closed; two items are left, and #4560, #4633, #4639, #3758 go as their own texts |
| R12-CLASS-CLOSE-GOV | 39: ), dimension wording, bui | implemented da9e22602b | D7.md step 9, D12.md step 4, designer.md:21-23, design-review.md:28, fix-review.md:18 |
| R12-CLASS-CLOSE-GOV | 40: to six clarifications), b | moved R13-INTAKE-R12-RESIDUE | built: D0.md:74, D2.md:45, D8.md:45, D9.md:52, COMMON.md:111 (da9e22602b), D15.md with enumerate.py d15-installs, the replay (13e5ba962a). Two clauses are not in the text |
| R12-CLASS-CLOSE-GOV | 41: Owner order, tvofi, 26 Decembe | implemented da9e22602b | proposal-triage.md:6, orchestrator.md:100 |
| R12-CLASS-CLOSE-GOV | 42: Built already, strike from thi | dismissed a record of issue states of 26 December, false now: 18 of the issues it names are closed; each open one is carried by itself | issue states read by REST |
| R12-CLASS-CLOSE-GOV | 43: From the known-installs catalo | implemented 1500eb78e9 | dev/audit/config/bundles.json holds the seven installs in configuration; tests/setup_outcomes.py:1357-1374 builds them as houses |
| R12-CLASS-CLOSE-GOV | 44: For the COMMON clarification o | implemented da9e22602b | COMMON.md:111-113; its clause "settings proven read" is in the text of carry 40 |
| R12-CLASS-CLOSE-GOV | 45: Coordinator, 26 December, free | implemented 839ab04177 | round_metrics.py --self-test: ok with mutants in 1 min 40 s here, against a cut at 150 min |
| R12-CLASS-CLOSE-GOV | 46: Routed from R12-SEAM-structure-counters-F (merged in #4935): | dismissed a rule for a stage that is over: it binds the diff of #4935, which has merged | D6-s7-21 goes with the text of R12-TEXT-dev-docs 4; #4394 stays with R12-TEXT-comments-tests |
| R12-CLASS-CLOSE-GOV | 47: Routed from R12-SEAM-structure-counters-F (merged in #4935): | implemented 46c7e720e5 | planted here: a function used only through `from . import m` inside a function is not called dead (rc 0), the same function without the use is (rc 1) |

## Texts

| text | from | to | owner to cut |
|---|---|---|---|
| 1 | R12-TEXT-product-strings | R13-INTAKE-R12-RESIDUE | R13-TEXT-PRODUCT |
| 2 | R12-TEXT-product-strings | R13-INTAKE-R12-RESIDUE | R13-TEXT-PRODUCT |
| 3 | R12-TEXT-product-strings (Issue #4423) | R13-INTAKE-R12-RESIDUE | R13-TEXT-PRODUCT |
| 4 | R12-TEXT-product-strings (Issue #4531) | R13-INTAKE-R12-RESIDUE | R13-TEXT-PRODUCT |
| 5 | R12-TEXT-product-strings (Issue #4544) | R13-INTAKE-R12-RESIDUE | R13-TEXT-PRODUCT |
| 6 | R12-TEXT-product-strings (Issue #4545) | R13-INTAKE-R12-RESIDUE | R13-TEXT-PRODUCT |
| 7 | R12-TEXT-comments-production | R13-INTAKE-R12-RESIDUE | R13-TEXT-COMMENTS |
| 8 | R12-TEXT-comments-production | R13-INTAKE-R12-RESIDUE | R13-TEXT-COMMENTS |
| 9 | R12-TEXT-comments-production | R13-INTAKE-R12-RESIDUE | R13-TEXT-COMMENTS |
| 10 | R12-TEXT-comments-production (Issue #4387) | R13-INTAKE-R12-RESIDUE | R13-TEXT-COMMENTS |
| 11 | R12-TEXT-comments-production (Issue #4388) | R13-INTAKE-R12-RESIDUE | R13-TEXT-COMMENTS |
| 12 | R12-TEXT-comments-production (Issue #4389) | R13-INTAKE-R12-RESIDUE | R13-TEXT-COMMENTS |
| 13 | R12-TEXT-card (Issue #4527) | R13-INTAKE-R12-RESIDUE | R13-TEXT-PRODUCT |
| 14 | R12-TEXT-dev-docs | R12-TEXT-verify-dev |  |
| 15 | R12-TEXT-dev-docs | R12-TEXT-verify-dev |  |
| 16 | R12-TEXT-dev-docs (Issue #4538) | R12-TEXT-verify-dev |  |
| 17 | R12-TEXT-dev-docs (Issue #4539) | R12-TEXT-verify-dev |  |
| 18 | R12-TEXT-dev-docs (Issue #4541) | R12-TEXT-verify-dev |  |
| 19 | R12-TEXT-dev-docs (Issue #4543) | R12-TEXT-verify-dev |  |
| 20 | R12-TEXT-dev-docs (Issue #4607) | R12-TEXT-verify-dev |  |
| 21 | R12-TEXT-verify-strings | R12-TEXT-verify-docs |  |
| 22 | R12-NZONE-CONFIG-FLOW | R13-INTAKE-R12-RESIDUE | R13-SETUP-MATRIX |
| 23 | R12-NZONE-CONFIG-FLOW | R13-INTAKE-R12-RESIDUE | R13-SETUP-MATRIX |
| 24 | R12-NZONE-CONFIG-FLOW | R13-NZONE-FULL-MODEL |  |
| 25 | R12-NZONE-CONFIG-FLOW | R13-ASSISTANT-REMOVAL |  |
| 26 | R12-NZONE-CONFIG-FLOW | R13-SETUP-BOX-SPACE |  |
| 27 | R12-NZONE-CYCLE-SURFACE | R13-INTAKE-R12-RESIDUE | R13-SETUP-MATRIX |
| 28 | R12-NZONE-CYCLE-SURFACE | R13-NZONE-FULL-MODEL |  |
| 29 | R12-OWNER-ASSISTANT-GUIDE | R13-ASSISTANT-REMOVAL |  |
| 30 | R12-OWNER-ASSISTANT-GUIDE | R13-ASSISTANT-REMOVAL |  |
| 31 | R12-OWNER-ASSISTANT-GUIDE | R13-ASSISTANT-REMOVAL |  |
| 32 | R12-OWNER-ASSISTANT-GUIDE | R13-COMBI-QUICK-SETUP |  |
| 33 | R12-OWNER-ASSISTANT-GUIDE | R13-ASSISTANT-REMOVAL |  |
| 34 | R12-OWNER-ASSISTANT-GUIDE | R13-HOT-WATER-STEP |  |
| 35 | R12-OWNER-STATELESS-DOCS | R13-INTAKE-R12-RESIDUE | R13-POLICY-TEXTS |
| 36 | R12-OWNER-STATELESS-DOCS | R12-TEXT-verify-dev |  |
| 37 | R12-GOV-merge-classes | R13-POLICY-standin |  |
| 38 | R12-LEDGERED-SURVIVORS | R13-INTAKE-R12-RESIDUE | R13-TEST-PINS |
| 39 | R12-LEDGERED-SURVIVORS | R13-INTAKE-R12-RESIDUE | R13-TEST-PINS |
| 40 | R12-LEDGERED-SURVIVORS | R13-INTAKE-R12-RESIDUE | R13-TEST-PINS |
| 41 | R12-LEDGERED-SURVIVORS | R13-INTAKE-R12-RESIDUE | R13-TEST-PINS |
| 42 | R12-LEDGERED-SURVIVORS | R13-INTAKE-R12-RESIDUE | R13-TEST-PINS |
| 43 | R12-LEDGERED-SURVIVORS | R13-INTAKE-R12-RESIDUE | R13-TEST-PINS |
| 44 | R12-LEDGERED-SURVIVORS | R13-INTAKE-R12-RESIDUE | R13-TEST-PINS |
| 45 | R12-LEDGERED-SURVIVORS (Issue #3800) | R13-INTAKE-R12-RESIDUE | R13-TEST-PINS |
| 46 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-ARCHSCORE-COUNTERS |
| 47 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-ARCHSCORE-COUNTERS |
| 48 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-ARCHSCORE-COUNTERS |
| 49 | R12-CLASS-CLOSE-GOV (Issue #4677) | R13-INTAKE-R12-RESIDUE | R13-ARCHSCORE-COUNTERS |
| 50 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-ARCHSCORE-COUNTERS |
| 51 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-ERROR-RECORDS |
| 52 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-TEST-PINS |
| 53 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 54 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 55 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 56 | R12-CLASS-CLOSE-GOV | R13-GATE-no-admin |  |
| 57 | R12-CLASS-CLOSE-GOV | R13-GATE-writer-reviewer |  |
| 58 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 59 | R12-CLASS-CLOSE-GOV (Issue #3313) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 60 | R12-CLASS-CLOSE-GOV (Issue #3369) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 61 | R12-CLASS-CLOSE-GOV (Issue #3656) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 62 | R12-CLASS-CLOSE-GOV (Issue #3961) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 63 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 64 | R12-CLASS-CLOSE-GOV (Issue #4623) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 65 | R12-CLASS-CLOSE-GOV (Issue #4625) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 66 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 67 | R12-CLASS-CLOSE-GOV (Issue #3758) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 68 | R12-CLASS-CLOSE-GOV (Issue #4560) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 69 | R12-CLASS-CLOSE-GOV (Issue #4633) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 70 | R12-CLASS-CLOSE-GOV (Issue #4639) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 71 | R12-CLASS-CLOSE-GOV | R13-INTAKE-R12-RESIDUE | R13-POLICY-TEXTS |
| 72 | R12-CLASS-CLOSE-GOV (Issue #4730) | R13-INTAKE-R12-RESIDUE | R13-TEXT-COMMENTS |
| 73 | R12-CLASS-CLOSE-GOV (Issue #4739) | R13-INTAKE-R12-RESIDUE | R13-TEXT-COMMENTS |
| 74 | R12-CLASS-CLOSE-GOV (Issue #4731) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 75 | R12-CLASS-CLOSE-GOV (Issue #4734) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 76 | R12-CLASS-CLOSE-GOV (Issue #4735) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 77 | R12-CLASS-CLOSE-GOV (Issue #4737) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 78 | R12-CLASS-CLOSE-GOV (Issue #4738) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 79 | R12-CLASS-CLOSE-GOV (Issue #4753) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 80 | R12-CLASS-CLOSE-GOV (Issue #4759) | R13-INTAKE-R12-RESIDUE | R13-GOV-INSTRUMENTS |
| 81 | R12-CLASS-CLOSE-GOV (Issue #4733) | R13-INTAKE-R12-RESIDUE | R13-ARCHSCORE-COUNTERS |

## The five partly built groups

From the issue triage of 31 December (probe/pre-t-triage-r13-issues-text e097671, read at 9fdad610b6; nothing it measured under custom_components has changed since). Prices: S one short sitting, M one pull request, L several.

| group | on main | left |
|---|---|---|
| R12-TEXT-comments-tests | comments in 18 test files (part 1, #5019); 3 of 10 findings of #4384, 8 of 27 long sentences of #4395 | #4384 7 findings (S), #4395 19 sentences (S), #4393 and #4394 together, at least 31 findings with a wrong place (M each) |
| R12-TEXT-comments-tooling | #4924 and #4954: 18 of 21 findings of #4390, 8 of 10 of #4385, 8 of 9 of #4382, 7 of 9 of #4383, 4 of 5 of #4386, 5 of 6 of #4396 | the last places of those six (S each, one edit), #4391 with #4392 (53 sentences, S), #4397 (12 in the named files, S; about 1,062 in 861 files, L: split it). Its carry 0 is a list of ids: still true by reading are D5-s5-02 (bus.sh:577, which refs a snapshot reads), D5-s5-09 (p1_nonfinite_input.py:310) and D5-s5-12 (n_finally_return.py:16); repaired are D5-s5-06, D5-s6-07 and half of D5-s6-08; the rest was not re-driven |
| R12-TEXT-tests-readme | 3 of 5 statements of #4540 | two lines of tests/README.md, :110 and :170 (S) |
| R12-TEXT-verify-docs | the split of the other pages (#5019) | #4379: docs/configuration.md and docs/how-it-works.md (M; better source 4a4feaf326), and text 21 (S) |
| R12-TEXT-verify-dev | nothing of its own | rulings on #4978, #4979 and #4980 (S), the playbook gaps and the wider brief_lint check (its two carries), and the eight texts from here, mostly single lines (M together) |

`after` of these five names closing groups; those edges are released with them.

## Pointers

Followed to their texts in wave-r12-groups.json and judged item by item: R12-CLASS-CLOSE-GOV 35 to 38 and R12-LEDGERED-SURVIVORS 15 and 16. No text sent to a live group says only "read them there".

R12-SEAM-card-visual-F 11 (round-12 roster) is marked moved to R12-TEXT-docs-mechanics, which is closed and does not hold it. Nothing is lost: it is the standing text rule for a diff that has merged, and the issues it names that are still open (#4387, #4388, #4393, #4527) each have a holder. The mark is wrong, and that roster is closed, so I give no line for it.

## Limits

- Finder ledgers of the five language files and of the optimizer comments were not run again at main. Their findings are moved, not called repaired.
- "By reading" rows rest on the lines named, not on a run. Issue states were read once, on 31 December.
- The red history was not read here: no pull request, so no body lint ran.
- Tests run here at main: setup_check 396, assistant 217, features_inputs 386, features_surface 1474, config_flow_steps 1445, debug_collect 238, block_duty 286, arch_score --stored 431, doc_claims 493, structure ratchet, all passing; and the self-tests named in the table. tests/card.mjs: all checks pass.
