# PREP, job b-text-tests-1: R12-TEXT-comments-tests, first third

Unfinished; the last section says what is missing. Read at main 33fe6194ce6a, branches as of 2027-01-02 01:03Z.

## 0. How to use this

- Two lists of findings are open for this group. The live roster (branch handoff/audit-r13-roster, wave-r13-groups.json) names 84 findings of round 12. The plan (branch plan/r13, PLAN.json) names 80 of round 13. This file covers the first third of each: 28 and 27.
- Id strings repeat between the rounds (D5-s7-01, D5-s8-01 to -09, D5-s9-01 to -03 are in both lists). Always write r12 or r13 before the id.
- A unit is path#(10 hex), from units_of(path, text, "D5") in tools/audit/text_ledger.py. The hash changes with the text, so find a unit by its old words, never by a line number.
- [M] I compared the sentence with the code at main. [F] the unit stands at main, the reason is the finder's from its baseline 9b111749abb: re-check it before you write. [U] a round-12 reason, not re-checked at main.
- New text: no sentence over 40 words, no line numbers, no counts the tree can answer, no history that explains nothing. tests/doc_claims.py (check_comment_length) refuses the long ones.
- Text commits change no code: the syntax tree without docstrings must be equal before and after. Keep the code faults of section 3 in commits of their own.
- Names keep the backticks they have in the file; they are left out below.

## 1. Order of work

Build now, no branch in flight touches them: tests/env_drift.py, tests/gate_lock.py, tests/card_rig.mjs, tests/delivery_status.py, tests/coverage_ratchet.py, tests/edge.py, and under tests/hastub/homeassistant: data_entry_flow.py, components/sensor.py.

These wait. Re-read the code after the named branches (handoff-wip/r13-...) are in:

| file | branches in flight |
|---|---|
| tests/golden.py | seam-feeds |
| tests/closure.py | checks-say-red, ci-time-3, trial-baseline |
| tests/cycle_lane.py | checks-say-red, measures-honest, seam-feeds |
| tests/arch_score.py | checks-say-red, measures-honest |
| tests/structure.py | checks-say-red, measures-honest, calendar-and-small |
| tests/arch_score_head.py | hot-water-step, owner-setup-tests, seam-pins, solve-record |
| tests/generality_matrix.py | owner-setup-tests, stress-guard |
| hastub exceptions.py | settings-table, trial-baseline |
| hastub config_entries.py | ha-rules, seam-entities |
| tools/plan/replan.py | plan-one-date |
| tests/assistant.py | 6, assistant-removal and help-page among them |
| card_browser.mjs 7, card_drift.mjs 8, doc_claims.py 10, features_inputs.py 12, features_dhw.py 14, config_flow_steps.py 14, finite_boundary.py 18, features_actuation.py 23, features_plan.py 24, guard_pins.py 30, features_model.py 32, features.py 36, features_surface.py 41, entities.py 47 | the number of branches; do these last |

The group's after-list names 30 groups. I have not compared it with these branches.

## 2. Text that can be corrected now

Already in comments-free-files.patch, against main 33fe6194ce6a, with the code unchanged: edge.py, the two stub files, env_drift 1, env_drift 2, first line, env_drift 3, env_drift 4, env_drift 6, env_drift 7, env_drift 8, env_drift 9, env_drift 10, env_drift 11, env_drift 12, env_drift 15, env_drift 17, gate_lock wait_bound_for, gate_lock needs_lease, first line, gate_lock needs_lease, delivery_status 1, delivery_status 2, delivery_status 3, coverage_ratchet, env_drift 16, card_rig, names, card_rig, count, env_drift 2, standing statement. The numbers are those of the list below. Added last: env_drift 5, env_drift 14, env_drift 13, the gate_lock reclaim comment. Whatever is not named here is still to be written.

### tests/env_drift.py, r13 D5-s1-34, 17 units

1. Module docstring, 496c995876 [F]. Now: "So if this tree claims exactly what the baseline claims, same names, same reasons, the list was written ..., and the run fails." Write: "So if this branch edited the file and still claims exactly what the baseline claims, same names, same reasons, the list was written for the baseline's diff rather than this one, and the run fails. A file left byte-identical to the fork point's passes; its lines excuse nothing here." Further down "must leave both lists empty" becomes "must leave both files as it found them", and the condition also names "nor a capture source".
2. _may_drift, a766b3067f [M]. First line: "Fixtures this branch may or may not move, and why: the code-declared runner-conditional ones and every may-drift line of the claim file." Then "the SENSITIVE five plus the four RUNNER_CONDITIONAL_* sets", and "a standing statement about a fixture" instead of "about five fixtures".
3. may_drift_error, 9433bb9eb7 [M]: "it may only name fixtures in MAY_DRIFT_ALLOWED: the five in SENSITIVE, which do not reproduce, and the four RUNNER_CONDITIONAL_* sets, each with its ruling and removal condition at its constant."
4. 623847eb2a [M]: "so the rule holds in every GOLDEN_MODE. Where run.sh skips the capture because the comparison ref is unreachable, its --claims-only run still applies it."
5. _union_comments, fb0166011c [F]. Now: "Comment lines assert nothing ... always sound." Write: "It is for notes, which assert nothing, so keeping both sides is sound. The two comment lines that bear value, the claims-for: stamp and a may-drift entry, are decided one by one (_marker_key, merge_marker_decision)." Confirm first that the caller keeps the two apart.
6. c6ef12950c [M]: "If the three-dot touches neither integration Python nor the bundled card nor a capture source (CAPTURE_SOURCES), it cannot have moved a claimed fixture. So it must leave both files EXACTLY AS IT FOUND THEM -- in either direction."
7. 9f52c0cd83 [M]: delete ", and this repository's own handover records the shape as trap 11".
8. b4df48c465 [M]: "that is yesterday's staleness and it keeps the generic message. A list edited but still the baseline's never gets this far (inherited_claims_error refuses it), and excusing_claims drops lines the branch did not write."
9. b0f2018763 [M]. Now: "and may_drift_error refuses a claim naming it." Write: "MAY_DRIFT_JUDGED_KEYS still fail on it. A claim naming it suspends this entry for the release (_may_drift)."
10. 533d206c89 [M]: "Declares a SENSITIVE fixture" becomes "Declares a MAY_DRIFT_ALLOWED fixture".
11. Cache comment, 3112b88f24 [F]: it calls the may-drift category "those five fixtures"; it is every fixture _may_drift returns.
12. 6287023c58 [M]: "Environment variables that can change what a capture computes. The numpy, scipy, BLAS/OpenMP and LC_ ones are read by libraries, so they are matched by prefix and a knob added upstream is covered without an edit here. The timezone, the language and the interpreter's switches are matched by exact name below (CACHE_ENV_NAMES), so a new one needs an edit."
13. 45b6b162c5 [F]: "its only caller passes" becomes "both its callers (check_fixtures and main) pass".
14. 509c3bc052 [M], the end: "and excuses only when this branch wrote it. The merge driver keys it on the whole line before the hash sign, so two sides that rewrote it differently leave two shapes, both kept; only reasons that differ are refused."
15. bc2f9c7644 [F]: "The instance count at which the 2026-09-13 decision to decline the grammar extension reopens. It priced two: v5.1.7's search-path chaos and #992's valve_storage_small_tank, both seeded ..." (the rest stays).
16. 0ea45619f5 [M for --all, the variable not seen]: "What a human runs before and after golden.py --record. The nightly's level 3 report is --all with DRIFT_VALUE_REPORT=1 instead."
17. 067849ac0c [M]: "and stamp_claims_error below reads the baseline's VERSION from it. The baseline's claim files are read with git show (_claimed_at), not from here."

### tests/gate_lock.py, r13 D5-s10-21, 3 units

- 24cf70a916 [M]: "the script(s) in run.sh's SCOPE_RUN file" becomes "the script(s) a scope file names (run.sh's leased writes one per step, holding that step's script)".
- e6dc26bb9d [M]: the first line ends "for the script(s) a scope file names." Then: "scope_run is the path of that file: run.sh's leased writes one per step, holding that step's one script, and never asks for a step without a script. An empty path or an unreadable file is the exclusive lease."
- cfb4509a94 [F]: "Its reclaim (_free_slot) reads flock_available, through _orphaned, on the directory it reclaims in".

### The others

- tests/card_rig.mjs, r12 D5-k2-5 [M]: the header names three importers. Name tests/card.mjs, tests/card_browser.mjs, tests/setup_qa_render.mjs and tests/card_drift.mjs, and say "One copy for every importer".
- tests/delivery_status.py, r12 D5-k2-9 (its part here) [M]: tests/record_status.py is not in the tree. At the first mention add "deleted in #896"; later say "that script".
- tests/coverage_ratchet.py, r12 D5-k2-12 [M]: "Three numbers" are five: package_percent_floor, package_percent_ceiling, pragmas, config_flow_percent_floor, module_percent_floor (tests/coverage_budgets.json). Check that "one direction only" holds for the ceiling.
- tests/edge.py, r12 D5-k3-128 [M], in the patch: "The note's cold day" and "invariant iii" are defined nowhere; the comment now states the rule itself.
- hastub data_entry_flow.py and components/sensor.py, r12 D5-k3-139 and -140 [M], in the patch: both call 2025.2.0 the declared floor; hacs.json declares 2025.6.0. The new text gives no second copy of the floor, so it cannot rot again.

## 3. Faults in code, not in text

Each is on this group's list, so this group owns it, in a commit of its own. I have not checked whether another group changes the same lines.

1. r13 D5-s8-01, tests/delivery_status.py [M: run at main with --head no-such-ref, exit status 0, though its own text says that a run that could not read never reports EMPTY]. Its --check --require-rows is a gate for tools/release/stamp.py. With a --head or --since git cannot resolve, or outside a repository, it prints EMPTY and exits 0, because gather() ignores git's exit status. Fix: gather() checks the status of git log and git describe; the UNREADABLE branch then exits 2. Failing test: run the script with --check --require-rows --head no-such-ref in a subprocess and demand return code 2; at main it is 0.
2. r13 D5-s8-03, tests/coverage_ratchet.py [M for the pattern]. PRAGMA is "#\s*pragma:\s*no\s?cover" and its comment calls it coverage's own default. Coverage accepts more, for example "# pragma no cover", so a line can leave the measure uncounted. Fix: take the pragma entry from coverage.config.DEFAULT_EXCLUDE. Failing test: for the lines "# pragma: no cover", "# pragma no cover", "# pragma: no  cover", "#pragma:nocover" and "# PRAGMA: NO COVER", PRAGMA and coverage's pattern must give the same answer. Measured with coverage 7.18.0: of these five the ratchet misses the second and the third. The package holds 8 pragmas by both patterns, so the budget does not move. Write: PRAGMA = re.compile(r"#\s*(pragma|PRAGMA)[:\s]?\s*(no|NO)\s*(cover|COVER)"). The comment above it is then true.
3. r13 D5-s10-02, tests/guard_pins.py [F]. Seven pins cannot fail, because a getattr or hasattr guard skips them when the name is gone: valve_store.wood_valve_position, dhw_learning._draw_table, topology.kind_word, away.margin_to_floor, external_heat.wood_tank_margin, comfort_floor.comfort_floor_series; zone_solver._comfort_band is a bare True. Fix: drop the guards, point each at the live function, or delete it. Failing test: without the guard the pin raises AttributeError at main.
4. r13 D5-s10-01, tests/features_model.py [F]. A check stands after the return of _ct_uncertified and never runs. Move that function above the loop and re-indent the tail. The finder expects 6 of 6 to pass. Failing test: the script's output must hold the check's name; at main it does not.
5. r13 D5-s8-02, tests/cycle_lane.py [F]. It counts 0 of 34 descent starts, because it looks for a caller named _multi_start_minimize. Either count at _Descents.run and settle the floor again, or drop the start term. Failing test: the counted starts must be above zero for the lane's own case.
6. r13 D5-s7-02, tests/features.py [F]. Two refill-coil checks compare one call with itself. Give each side its own input, with and without the coil.
7. r13 D5-s10-04, tests/features_model.py [F]. Check names promise space_flow and the layout, and neither is passed. Pass them, or take them out of the names.
8. r13 D5-s1-37, tests/finite_boundary.py unit d14f889354 [F]. Only weekdays are observed. Better than a new sentence: days that include Saturday 10 and Sunday 11 January.

## 4. Text that waits for branches

tests/golden.py, r13 D5-s10-19 [F], r12 D5-k1-37 [U]
- d35b0501a5: in strict mode check_all compares value by value, not byte for byte.
- 3e5518d07a: the series is tiled here; the coordinator holds the last value (_pad_horizon).
- cc20e0844d: the claim file has no legionella_off entry. Give the two v5.1.10 reasons without pointing at the file.
- 0fb8f04283: _entity and _entity_default do not exist, and the when= gates now key on selects. Round 12's k1-37 says the invariant holds for 21 fields. The two disagree: count again first.

tests/generality_matrix.py, r13 D5-s10-22 [F]
- Cells left None are filled with the axis's first level. Later axes take their first level; no coverage is counted. Drop "236-level" and the i= rows. Four keys, not three (add CONF_DHW_COMBI_TANK_ENABLED).

tests/arch_score.py, r13 D5-s1-31 [F]
- 16655fbe6d: only GAME attempts must not read IMPROVES; KNOWN-OPEN ones must. main() runs every spelling and corpus check, also with --stored.
- fd6375e3a9: the plants go where their "where" says, not all into the cycle.

tests/arch_score_head.py, r13 D5-s1-32 [F]
- 66f8b06a58: seven parameters, not one. 34bbea8e29: the roots are the cycle, the solves, the what-if and every event callback.

tests/structure.py, r13 D5-s1-38 [F]
- fb65120004: drop "(plus one fraction)". f9ea03b6ac: the only caller is self_check; dead methods come from live_census; drop the line number.
- 2c699efba8: imports, loop targets and augmented assignments are not yielded. 990c9e7a0b: a local only ever bound to literals is spelled out per literal.
- c06ed46745, d079117696: not every ratchet calls cap_problem (ci_ratchet has its own, cycle_lane none).
- d417412754: the tuple is ("call", unit, False). b4b5340e53: also param, unpack and import. 1920042351: the page is dev/audit/README.md, and thread_factor is a timing.
- d49bdd39fd: is_ha_method_root limits the names to entity classes. 8dfc685f04: normalized_window folds valued AnnAssign only; function_windows drops bare ones.

tests/finite_boundary.py, r13 D5-s1-37 [F], r12 D5-k2-15 and -16 [U]
- 81431ccf79: more than two arms; two sections are headed Arm 5; Arms 3 and 6 have no heading. 2405c4b450: naive or aware.
- c648c89744: keys come as ((key,) + path + (k,), None). 50b758ffc6, cf846e94a2: _ctx is not walked.
- da5548b2d1: s2-71 covers only fault_log and accuracy, s2-74 synthetic race_* keys. ca7727d531: three month means; the draw reservoir is set directly.
- 2186d80f4b: a no-op only while there is no anchor. 91881abca0: two of the stores, and the default 2 h press. ce893404b0: store_schema.DOMAINS.
- 84318973f1: map_rows, approach and sweep are not driven. 7a82ce6574: the duty-switch record and the room-source store are written too. 0640c5d1cc: the bound is in inputs.py over DHW_INLET_RANGE_C.
- e4d264e0ca, 31979efa0b, 809852ea7c, 226d4cb0bb: drop the line numbers; price_model is max(0.0, v).

tests/features_plan.py, r13 D5-s1-35 and -54 [F], r12 D5-k2-17 to -19 [U]
- cc2c48b3ac: drop the span list; fixtures come from harness, plants and profiles. 5ae5ff4a5d: "has no excess". 6b39fc12e9: it records the breach price and the result.
- a5bb09a409: solve count and answer only. f28abf30db: whether a defrost flag or a cold tank exempts the pump. b7a01ce548: under becomes short_of.
- ab42cedac3: tests/features_model.py sets the same bands on its own array. d504d12190: seven variants. fb37489b5e: only called without a source price.
- 46ff7664ac: item 3 does move (the house share is priced again under the cap). 7ed871a3e8: also read for which floor has a slab. 7602a46131: one caller, DhwPlanner._dhw_shortfall.
- 447eed6897: _hot_water_better. bbc31f3f55: the spies come from tests/plants.py. 5c0598b866: the arm stands at the lower bounds. b3cd8eb71d: the ninth round's build.
- 58c05d3d6d: objective(*plan[:2], avail). 1c89a72aff: tomorrow's 5 kW peak. f4261dbdbd: two disjoint volumes, each counted once. 5952266abd: most numbers, not every. 4f62b792f2: it calls plan_step.hold_current_hour directly.
- k2-17: drop "(no :492 build)". k2-18: a store loses to its configured room; 20 C only when unset.
- D5-s1-54 was weakened by the judge. Delete only features_plan.py#9d8b4eca4a and tools/plan/replan.py#791d0ace8d. Leave arch_score_head.py#fd246efbc5 and replan.py#3519b45419.

tests/guard_pins.py, r12 D5-k1-35 [U], r13 D5-s10-06 (116 units, 34 below) [F]
- Rule for all: name the function the check pins and what it proves; no line, no "kill" or "cover" label.
- k1-35: 1.307 and 0.667 are 1.269 and 0.647; the 20th is the 21st; correct the docstring's scope.
- bdca9b120c: check_ceiling hands over to legionella_notices.ceiling; the guard is there. bcaea0ac64: the compare-and-return is in legionella_notices.write_failed.
- 8e4b3c378d: the factor-1 leg uses a 3.0 kW peak. 817e5f3d74: the sum of the schedule's powers, not kWh. 4ce5d68d3a: nothing here calls take_rerun.
- 2fe4641976: zone_physics.step_single_direct does not exist. 495a7d9859: the function is nzone_valve_delivery. ff47eaa8c6: of the four names only _bent_curve exists.
- 7c556c8619: the solve has four columns (-delta, power, 1, since). 51488e37e5: three starts end at 3.0, which is no bound of [0, 4].
- Line numbers out, name in: 0a259e93ca async_wait_for_dhw_keys; 6ade2c1c28 async_wait_for_keys; 1114aac308 the aperture-scale clamp; f1c06c397b _cop_load_key; 2ab3c419fb _step_series_lift; 23f76dcb97 the clamp on the wood draw; 9539b88b96 and 72601a535d direct_limits; c61a2ce2bb _valve_draw_circuits, _circuit_draw, valve_hold_temperature; ab16129c20 valve_sample_owner, observe_valve_shift; e46efa7fd6 quantile_window_targets; a7f6bc6221 _emitter_fields, _preset_save; 1a0129488c _zone_places; f3826a74ea _load_event_memory, _model_corrections; 4d2173665b _held_equilibrium, slab_mode_one_state_identifiability; 6de748cc82 nzone_substeps; 4461a3ca7a held_zones; 5fc6e578cb output_at; 0a2406ddfd and 89016736a7 _deduct_room_heat, _settlement_tracks; a10b9f53af, 8a8f7be002, 4140ba3579 update_slab_from_return_temp, flow_target_for_indoor, simulate_trajectory; 9e7a88d923, 327cb46406, f7a2e326e8, ec82738c8e look the names up.

tests/closure.py, r12 D5-k2-6 to -8 [U]
- Derive the reach figures or drop them; six parts, not five; add the dev/audit/ and dev/governance/config/ prefixes. The paths are tools/coverage/coverage_tree.sh (twice) and tools/audit/round4/D11/governance_cost.py. Delete the README note and the long note at the end of INERT; keep one line of reason beside GATE_FILES. The throwaway-helper note leaves out arch_score.py.

tests/cycle_lane.py, r12 D5-k2-13 [U]: "2x" becomes "about 2x" (16384 against 8406).

tests/config_flow_steps.py, r12 D5-k2-9 and -10 [U]: the harness path is dead and so are commits 757e164 and bb5336e8; _entity is _field_marker; drop "fifteen"; name is_valid_spec instead of its line; drop the grid_fee import sentence; the floor is 2025.6.0.

tests/doc_claims.py, r12 D5-k2-9 and -11 [U]: dead paths; nine claim shapes, better no number; "a tests/ or production comment".

tests/features_actuation.py, r12 D5-k2-9 [U], r13 D5-s2-06 [F]: the design commits 9aa450f5 and f10dd418 cannot be found; the first row is not the null control; minute 17 is 06:17; 2.0 K, not 5.

tests/card_drift.mjs k2-3 and tests/card_browser.mjs k2-4, r12 [U]: nine cells per state; add Health to the list of cards.

tests/entities.py, r12 D5-k3-123, 17 units [U]: say "every shipped translation", "every platform", "every signal", not counts. The paths are dev/programme/HANDOVER.md, dev/governance/roles/fixer.md and tools/coverage/coverage_tree.sh. Drop resource_r5.py and the line numbers.

tests/features_dhw.py, r13 D5-s4-55 and -59 [F]: the return has six fields; the walk starts again from the last bought step; only the case with a draw is asserted.

tests/features_model.py, r13 D5-s10-08 (40 units) [F], r12 D5-k2-20 [U]: of k2-20 keep only "The slab estimate's replay opens at the learners' opening lower zone".

tests/features_surface.py, r12 D5-k2-17 [U]: the "table above" is in tests/features.py.

hastub exceptions.py, r12 D5-k3-137 [U]: async_on_load is async_on_unload.

## 5. Already right at main, nothing to build

- r12 D5-k1-36, tests/gate_lock.py [M]: the comment names no seconds any more.
- r12 D5-k3-138, hastub config_entries.py [M]: the docstring gives the floor as 2025.6.0, as hacs.json does.

## 6. Left out on purpose

- tests/assistant.py, r13 D5-s1-33: the branch assistant-removal is in flight. Confirm that it deletes the file; if it does not, the finding comes back.
- tests/features_surface.py, r12 D5-k2-14: the gated set is ten (eight writes and two assistant actions). The same branch changes the number; write it after that.

## 7. Missing

- The patch touches all eight free files. Not in it: the second phrase of env_drift 2 (the SENSITIVE five plus the RUNNER_CONDITIONAL_* sets).
- No suite, ratchet or gate has been run on the patch. Two small probes were: the script of fault 1, the patterns of fault 2.
- No sentences yet for: r12 D5-k1-34, r13 D5-s7-01 (63 units), D5-s7-02 (16), D5-s3-10 (9), D5-s3-59 (21), D5-s10-08 (40), 82 units of D5-s10-06, and card_drift.mjs k2-3.
- One carry of the group has no seat: late-review-carries.md, line 33, a comment about the requirements CI that is out of date.
- Nobody is confirmed on the second and last third of the plan's 80 findings. The second seat's list holds roster ids only.
