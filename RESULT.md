Fix review: changes needed 6714408ab1130e389cd39c3db30268efe2f6d3bf
STATUS: complete

L1 part B at 6714408ab1130e389cd39c3db30268efe2f6d3bf against base a5b4956115a9a399e00bf0a157b2f22779569653.
Answer to the decision: not as it stands. By itself the branch is green. What stops it is one untrue text, which the late repairs already hold in its true form at the same lines, and a join that turns the structure ratchet red. Both repairs are small.
Paths are relative to custom_components/heatpump_optimizer/ unless they start with tests/, docs/, dev/ or tools/. Harnesses are this reviewer's own, in harness/.

## Findings, worst first

### 1. BLOCK. The wood-heat line is untrue without a mixing valve, and conflicts with the late repairs
topology.py, the caption of a wood tank that is not modelled as its own store: "modelled as wood heat into the buffer (with a valve) or slab (without one)". The English line is the base's; this branch adds it in five languages (on base those five show the English text).
One model step, with 6 kW of wood heat minus without:

| house, no valve | what gains |
|---|---|
| one zone, floor heating | slab +0.30 K: true |
| one zone, radiators | room air +0.15 K, no slab: untrue |
| two zones, floor heating | both floors' slabs |
| two zones, radiators | room air on both floors, no slab: untrue |

With a valve the buffer gains 2.59 K in all four: true.
fe8fa4f60f says "or the heating circuits (without one)", which is right in every row. The two conflict in five places in topology.py. Keeping this branch's side would undo the late repair.
See: `PYTHONPATH=tests:tests/hastub python3 harness/wood_heat.py <checkout>`; wood_heat.txt.
Smallest repair: take fe8fa4f60f's side of all five, and its English key.
Carry: R12-OWNER-STATELESS-DOCS

### 2. BLOCK for the join, not for the branch alone. The joined tree fails tests/structure.py
Joined: this head + 897ad68493 + 65093fe1b9 + fe8fa4f60f. Result: `class_excess_loc 14719 > 14713 (+6)`, `module_excess_loc 17902 > 17900 (+2)`.
Nobody added lines. The base already measures 14725 and 17903 under caps of 14728 and 17904. Each of the four branches records that same slack as its own gain, and the ledger merge driver adds the gains up. Git reports no conflict on this file: it is a silent contradiction.
See: tests/structure.py on the base (it prints `gain ... -3; not yet recorded`) and on the joined tree.
Smallest repair: at the join, write the measured values, 14719 and 17902. That is no raise: both are below every branch's own number except 65093fe1b9's, which they equal.
Carry: R12-LEDGERED-SURVIVORS

### 3. IMPORTANT, not a block. closeout.py lets round documents through when they are named or placed a little differently
Three planted faults are refused with rc 2 and named: triage/r12-roundend.md, round12/state/FLOW-BOARD.md, rosters/wave-r11-groups.json. An open group is refused, the clean tree passes, and an unreadable main is refused (its own self-test).
These, all under dev/programme/, are not refused:

| planted file | answer |
|---|---|
| r12-plan.md | warning only |
| triage/round12/roundend.md | silent (only the file name is read, not the folder) |
| triage/round-12-roundend.md | silent (hyphen) |
| rosters/r12-notes.json, proposals/r12-proposals.md | silent (only four folders are searched) |
| round11/state/FLOW-BOARD.md, triage/r11-roundend.md | silent (an older round) |

The last kind is real today: dev/programme/triage/r11-fold-in.md and r11-roundend.md are in this tree and pass unnamed. For its own round the tool today names wave-r9, wave-r10 and wave-r11-groups.json, r12-friction-status.md and r12-roundend.md, and warns of plan-2026-09-open-issues.md.
See: `python3 harness/closeout_plants.py <checkout>`; closeout_plants.txt.
Smallest repair: search the tag in the whole path of every file that is not exempt, and allow `-` or `_` before the number. Tried: five of the seven are then refused, the four files that must pass still pass, self-test 69 of 69 (closeout_plants_repaired.txt). The older-round pair also needs the tag of every round up to n; not tried.
Carry: R12-CLOSEOUT-CLEANUP

### 4. NOTE. tests/guard_pins.py conflicts with 65093fe1b9 and fe8fa4f60f
Each branch appends one function at the same place. Nothing contradicts. Keeping both sides of every hunk works for 65093fe1b9, but breaks the syntax with fe8fa4f60f, because git splits the functions across hunks. Applying each branch's own patch to this head's file works: guard_pins.py is then green on the joined tree.
Carry: R12-LEDGERED-SURVIVORS

### 5. NOTE. The move to round 13 is recorded only in a commit subject
"strip Part A disinfection ... defer Finding 4 swap tests per Plan v49" is the only trace in this diff. It gives no reason, and no roster or brief is touched. Whether a record exists elsewhere was not checked.
Carry: R12-OWNER-DISINFECTION-CYCLE

### 6. NOTE. Two mutants left the list without a successor
See question 6. COORD_ARGUMENT and WHATIF_ARGUMENT removed the running-compressor argument from the coordinator's solve and from the what-if. That argument still exists, now returned by duty_switch.solve_fields and solved_fields. Repair: aim the two mutants there.
Carry: R12-LEDGERED-SURVIVORS

### 7. NOTE. One line in tests/guard_pins.py joins three patches with runs of spaces
In `_r12_carries_phys_act_ledger_pins`. Layout only.
Carry: dismissed: layout only, no effect on the check

### 8. NOTE, for the other two branches. The joined tree is red on five checks of tests/entities.py, none from this branch
This branch touches none of the files the checks name; the source is read from those files, the other branches were not run alone.
- From fe8fa4f60f: tests/README.md says 54 stress combinations, the sweep has 55; thermal_learning.py:383 and 385 decide `channel_active_kw` outside its owner, and one disposition is stale; seven marks for `series_lift` and `_step_series_lift` in valve_store.py name mutants that no longer exist.
- From 65093fe1b9: wood_fuel.py:404 in `wood_slots_to_kw` counts elapsed seconds outside its owner.
- The fifth, the null control of the owner rules, is red because of those two owner findings.
Smallest repair: in those branches, before the join. As they stand, M2 is red with or without this branch.
Carry: R12-LEDGERED-SURVIVORS

## The seven questions

1. **Part A gone?** Yes. legionella.py, running_cycle.py, tests/features_dhw.py and tests/structure.py equal the base; no translation key is added or removed; no added line in code, texts, docs, tests or ledger describes it. The notice `combi_store_direct_slab` is the base's own and older.
2. **The earlier findings**

| earlier finding | now |
|---|---|
| 1 retry of a whole interval; 2 wrong notice; 3 untrue notices; 5 tests that hid them | gone with part A: the code and tests equal the base. The base's own shortfall, no word that 60 C is out of reach in this piping, goes to round 13 (finding 5 above) |
| 4 swap checks red and too weak | the four checks are gone and entities.py is green. The nine uncaught swaps remain uncaught: moved to round 13, not cured |
| 6 three red architecture checks | cured: the sentence and the check moved together; entities.py green |
| note: signature joined to save a line | gone |
| note: C35 and C36 recorded as false | cured: re-run at head, the committed files come out unchanged, both true |
| note: no mutant run on the feedback pin | still none; the pin passes and no production line changed for it |

3. **What a user sees**
- coordinator.py and sensor.py: nothing, comments only.
- services.yaml: the wood price field shows "/m³" instead of "SEK/m³". Right, as the price follows the feed's currency.
- topology.py: labels only. 288 cases (48 houses in six languages), base against head: `describe_setup` differs only in its catalogue texts; no pipe, slot, valid layout or choice moves. In the text overview a combi house reads "Combi store (hot water exchanger)" instead of "Hot water tank" (8 of 48 houses), and the five languages get the wood line of finding 1. The two-tank layout does accept a top or a bottom probe, as the new text says. All of it is label truth, the documentation carry.
- Cards: plan_view.py and card.mjs rc 0; card_drift.mjs identical in all 50 states.
4. **closeout.py**: self-test 69 checks, 0 failed; the three plants refused; gaps in finding 3.
5. **Texts**: three strings change, alike in the six languages, placeholders kept. True against the code: the hot-water set-point "or tank temperature plus start hysteresis if lower", the set-point read from a chosen device, the standing loss for two zones only, the currency and timestamp comments, the step-count sensor, the rooms sentence. The evening coast is true: on a flat price a plan with a night target of 19 is at 20.0 C when the day ends, against 20.46 C with 21 (coast.txt). Not shown: "especially with slow underfloor heating"; the two emitters came out equal in that harness. Untrue: finding 1. No opinion about people and no wording about who wrote it was found.
6. **The mutants file**: content and formatting. 53 entries become 51: 11 re-aimed, 2 dropped, the rest re-indented. On base 13 matched no code; at head all 51 match exactly once, and also on the joined tree. No script reads it: it is named in a comment in tests/features.py and in a list in tools/ci/selftest_closures.json.
7. **Joining**

| with | conflicts | silent |
|---|---|---|
| 897ad68493 | none | finding 2 |
| 65093fe1b9 (safety-s0) | tests/guard_pins.py | findings 2 and 8 |
| fe8fa4f60f (late-repairs) | topology.py (5), tests/guard_pins.py | findings 1, 2 and 8 |

## Runs, whole, with return codes

| script | head | base | joined |
|---|---|---|---|
| tests/entities.py | 0 | 0 | 1 (5 of 3497), note 8 |
| tests/doc_claims.py | 0 | 0 | 0 |
| tests/features_actuation.py | 0 (738) | not run | not run |
| tests/features_surface.py | 0 (1460) | 0 | not run |
| tests/guard_pins.py | 0 (1030) | not run | 0 |
| tests/structure.py | 0 | 2 (slack not recorded) | 1, finding 2 |
| tests/config_flow_steps.py | 0 (1389) | not run | not run |
| tools/policy/policy_lint.mjs | 0 | 0 | not run |

**The three reds of entities.py said to be the box's own do not appear here**, on head or on base: both runs end with rc 0. They come from the other box, not from this code. (FAIL lines inside the output are planted by its self-tests, alike on both trees.)
Mutants, each in its own tree: `_best_runs` reading one end, guard_pins red (the new check and an older one); boost `>` to `>=`, features_actuation red by "#4481 (control)", so the move to killed_by is right; the ISSUE_SPACE guard off, structure.py red on an unused import, as the ledger's new reason says.

## Not covered
- env_drift.py, the scoped gate and CI's checks were not run or read. No solver or plan line changes here.
- The joined tree is this reviewer's own resolution, on no ref. Its cards and feature suites were not run.
- Two read-only helpers located code for questions 5 and 6. The figures and the runs are this seat's; the translations were not read by a native speaker.
