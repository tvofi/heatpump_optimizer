# D5-s2, audit round 13

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Findings: 71; non-findings: 22.

## Method

Each step took its universe from `text_ledger.py` with the seat's flags. Delegated readers read every file in full beside the code and returned candidates; the seat judged each against the code and wrote the confirmed ones into `claims.py`, which re-executes every one. For each unit without a named anchor a helper named the code line it rests on (`anchors.jsonl`); `anchors.py` checks each line stands in live code, and the seat read a random sample of 34 pairs. `comment_check.py` checks paths, symbols and sentence length on the full unit text.

A second session of the seat went on from the first: it kept its findings and ids, settled most of the units left disputed (rows after `# part 2` in `claims.py`), and re-ran the harnesses whose headers state a result (`expect_rerun.py`). Findings whose count grew say so by their statement list; ids from D5-s2-68 are new.

## Findings

### D5-s2-01 (low) README.md: 4 statements the code contradicts (C1)

README.md states '**The pump return and the floor loop return are the same sensor**' (states=True, live=False); 'Eight more exist only while their feature is configured' (states=8, live=9); 'is capped at a few writes a day' (states=True, live=False); 'one field the config flow will not proceed without' (states=0, live=1), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file README.md` gives 4 contradicted statements. Perturbed: 0.

### D5-s2-02 (medium) docs/configuration.md: 12 statements the code contradicts (C1)

docs/configuration.md states 'Leaving the review form unchanged or clearing proposed fields writes n' (states={}, live={'wind_sensitivity': 0.05}); '*Set-up check* and *All settings as text* are read-only' (states=True, live=False); 'or toward 35 °C when no return sensor is configured' (states=1, live=4); 'return sits at least 5 K below the ceiling' (states=5.0, live=10.0); 'a system-identification experiment and unloading the integration all g' (states=True, live=False); 'nothing is written to the pump, not even the fallback row' (states=True, live=False); 'and the plan uses the rooms only with the setting below' (states=22.0, live=18.0); 'Turning it on adds the *Second Heat Source* and *Manual Control* switc' (states='Manual Control', live='Second Heat Source Manual Control'); 'Applied to entity-sourced prices as value × VAT + surcharge' (states=0.0, live=1.0); 'and if nothing is found, nothing is written at all' (states=False, live=True); 'On an on/off compressor whose minimum power is above that ceiling the ' (states=True, live=False); 'On every layout the heat pump also feeds the hot water tank directly' (states=0, live=1), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file docs/configuration.md` gives 12 contradicted statements. Perturbed: 0.

### D5-s2-03 (low) docs/dashboard-card.md: 11 statements the code contradicts (C1)

docs/dashboard-card.md states 'the first plan is still being calculated, for at most one optimization' (states=0.0, live=1800.0); 'Press Enter to add a slot"' (states='{lane} lane. Press Enter to add a slot', live='{lane} lane. Press Enter to add or edit a slot.'); 'offered under **More advice, once turned on** instead' (states='More advice, once turned on', live='More advice'); 'only the Simulate, Save and Apply buttons reach Home Assistant' (states=True, live=False); 'pressed pill reads *Starting…* until' (states=True, live=False); "zooming out stops at the plan's real extent rather than at the configu" (states=0, live=1); 'A hot water, quiet-hours or wood change sent together with a comfort c' (states=0, live=1); '**More advice, once turned on** offers the price' (states='More advice, once turned on', live='More advice'); 'the card computes no figure of its own' (states=0, live=1); 'Everything clickable is a real button:' (states=0, live=4); 'The id you configured, if that entity exists' (states=0, live=1), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file docs/dashboard-card.md` gives 11 contradicted statements. Perturbed: 0.

### D5-s2-04 (medium) docs/how-it-works.md: 24 statements the code contradicts (C1)

docs/how-it-works.md states 'the shipped tank simulation perturbed by one kWh' (states=1.0, live=0.05); 'The external clamp predicts the tank without draw relief' (states=True, live=False); 'whole occurrences, weekdays and weekends separately' (states=True, live=False); 'once a hot top sits over a cold bottom, because that charge is nearly ' (states=True, live=False); "with a Bayesian weight calibrated by the data's own noise" (states=True, live=False); 'ease the heating target by 1 °C while the window is open' (states='target', live='min_temp'); 'so the two tanks cost the same per kWh at the same water temperature' (states=0.0, live=1.066); 'the lower zone starts from the room sensor and is carried forward by t' (states=False, live=True); 'but only when a buffer tank temperature sensor is configured' (states=False, live=True); 'the fit degrades to the two-column form and reports no gains figure' (states='identify', live='identify_slab'); 'All three detectors' (states=3, live=2); 'once that is established' (states=0.0, live=0.375); 'counts realised starts from the power meter' (states='sensor.power', live='sensor.freq'); 'A COP is *measured* only where both sides are meters' (states=False, live=True); '**The fuse advisor** answers, monthly,' (states=30, live=7); '`ThermalModel._zone_loss`' (states=True, live=False); 'inside a window undoes nothing' (states=False, live=True); 'decides only whether a COP counts as measured, not what the learners t' (states='same basis', live='measured_heat / metered'); 'Cost accounting against a real meter rather than integrated power' (states=True, live=False); 'runs a small deliberate heating step and fits the first-order response' (states='identify', live='identify_slab'); 'Observed tank temperature drops per frame | Weekday/weekend split;' (states=True, live=False); 'Everything below is built on those codes' (states=True, live=False); 'an unavailable entity, an unrecognised mode and a reading past its age' (states=None, live='pump_cooling'); 'and no lower bound tighter than' (states=0, live=1), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file docs/how-it-works.md` gives 24 contradicted statements. Perturbed: 0.

### D5-s2-05 (low) docs/setup.md: 3 statements the code contradicts (C1)

docs/setup.md states '**System overview & setup → Quick setup** is the second page of the fi' (states=2, live=3); 'clear what does not, and the wizard continues to the menu' (states=False, live=True); 'Nothing is written, and the flow continues to the menu' (states=False, live=True), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file docs/setup.md` gives 3 contradicted statements. Perturbed: 0.

### D5-s2-06 (low) tests/features_actuation.py: 3 statements the code contradicts (C1)

tests/features_actuation.py states "every case's null control is the first row" (states=True, live=False); 'Minute 17 is 14:17' (states='14:17', live='06:17'); 'a warm heating pass 5 K colder than the top' (states=5.0, live=2.0), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file tests/features_actuation.py` gives 3 contradicted statements. Perturbed: 0.

### D5-s2-07 (low) tools/pr/app_comment.sh: 'the last arg defaults to the case's own verdict file' is contradicted by the code

tools/pr/app_comment.sh states "the last arg defaults to the case's own verdict file" (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file tools/pr/app_comment.sh` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-08 (low) tools/pr/app_push.sh: 'The stub gh: only the open-pull-request query' is contradicted by the code

tools/pr/app_push.sh states 'The stub gh: only the open-pull-request query' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file tools/pr/app_push.sh` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-09 (low) tools/pr/ci_predict.py: 2 statements the code contradicts (C1)

tools/pr/ci_predict.py states 'the 2.3 s the four drivers take' (states=4, live=6); "but the `agreement` arm's and `GRADER_EXEMPT`'s" (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file tools/pr/ci_predict.py` gives 2 contradicted statements. Perturbed: 0.

### D5-s2-10 (low) tools/pr/codeql_scope.py: 2 statements the code contradicts (C1)

tools/pr/codeql_scope.py states "a leg skips only when EVERY changed file has a suffix on that leg's IN" (states='analyze', live='skip'); "`.github/workflows/codeql.yml`'s `scope` job runs it" (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file tools/pr/codeql_scope.py` gives 2 contradicted statements. Perturbed: 0.

### D5-s2-11 (low) tools/pr/lang_subsets.py: 'Exit 0 always (advisory)' is contradicted by the code

tools/pr/lang_subsets.py states 'Exit 0 always (advisory)' (states=0, live=2), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file tools/pr/lang_subsets.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-12 (low) tools/pr/outside.py: 'each body produced by the writer itself, never copied here' is contradicted by the code

tools/pr/outside.py states 'each body produced by the writer itself, never copied here' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file tools/pr/outside.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-13 (low) tools/pr/preflight.sh: 'its `Before step 1:` line' is contradicted by the code

tools/pr/preflight.sh states 'its `Before step 1:` line' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file tools/pr/preflight.sh` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-14 (low) tools/pr/prepr.sh: 3 statements the code contradicts (C1)

tools/pr/prepr.sh states '`preflight.sh ... || true`, so the check binds nowhere' (states=True, live=False); 'It runs after 7b because it reads the remote head ref 7b derives' (states=True, live=False); 'no step from 3 to 3h runs a program in the foreground' (states=0, live=3), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file tools/pr/prepr.sh` gives 3 contradicted statements. Perturbed: 0.

### D5-s2-15 (low) h8_single_scenario.py: 'is run three times over its own' is contradicted by the code

dev/audit/harnesses/h8_single_scenario.py states 'is run three times over its own' (states=3, live=4), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/h8_single_scenario.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-16 (low) host_zone_features.py: 'when a zone other than UTC reads it red' is contradicted by the code

dev/audit/harnesses/host_zone_features.py states 'when a zone other than UTC reads it red' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/host_zone_features.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-17 (low) hotfile_conflicts.py: 'refuses (exit 2)' is contradicted by the code

dev/audit/harnesses/hotfile_conflicts.py states 'refuses (exit 2)' (states=2, live=1), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/hotfile_conflicts.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-18 (low) lane_reads_delivery.py: 'under one `strace -f -y`' is contradicted by the code

dev/audit/harnesses/lane_reads_delivery.py states 'under one `strace -f -y`' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/lane_reads_delivery.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-19 (low) merge_collision_names.py: 'Exit 0 always' is contradicted by the code

dev/audit/harnesses/merge_collision_names.py states 'Exit 0 always' (states=0, live=2), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/merge_collision_names.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-20 (low) mode_legs.py: 'redraws the hot water of the step being served and the next ' is contradicted by the code

dev/audit/harnesses/mode_legs.py states 'redraws the hot water of the step being served and the next one' (states=1, live=2), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/mode_legs.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-21 (low) prepr_slot_nested.py: 'no slot, no label (:4192)' is contradicted by the code

dev/audit/harnesses/prepr_slot_nested.py states 'no slot, no label (:4192)' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/prepr_slot_nested.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-22 (low) r10_advisor_steady_bracket.py: 'The last line times ``reference_day``' is contradicted by the code

dev/audit/harnesses/r10_advisor_steady_bracket.py states 'The last line times ``reference_day``' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_advisor_steady_bracket.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-23 (low) r10_carry_sink_barrier.py: 'count under that live owner's stage' is contradicted by the code

dev/audit/harnesses/r10_carry_sink_barrier.py states "count under that live owner's stage" (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_carry_sink_barrier.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-24 (low) r10_channel_running_rule.py: 'on a payload carrying only ``dhw_schedule``' is contradicted by the code

dev/audit/harnesses/r10_channel_running_rule.py states 'on a payload carrying only ``dhw_schedule``' (states=1, live=2), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_channel_running_rule.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-25 (low) r10_ci_layout_u4/unitcheck.sh: 'the caller passes no `with:`' is contradicted by the code

dev/audit/harnesses/r10_ci_layout_u4/unitcheck.sh states 'the caller passes no `with:`' (states=False, live=True), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_ci_layout_u4/unitcheck.sh` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-26 (low) r10_ci_layout_u5/unitcheck.py: 'Then three plants' is contradicted by the code

dev/audit/harnesses/r10_ci_layout_u5/unitcheck.py states 'Then three plants' (states=3, live=4), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_ci_layout_u5/unitcheck.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-27 (low) r10_cop_gate_vent.py: 'Four arms, all through' is contradicted by the code

dev/audit/harnesses/r10_cop_gate_vent.py states 'Four arms, all through' (states=4, live=7), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_cop_gate_vent.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-28 (low) r10_cop_partload.py: 'Four parts:' is contradicted by the code

dev/audit/harnesses/r10_cop_partload.py states 'Four parts:' (states=4, live=3), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_cop_partload.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-29 (low) r10_cop_partload_equiv.py: 'every RESULT count above must read 0' is contradicted by the code

dev/audit/harnesses/r10_cop_partload_equiv.py states 'every RESULT count above must read 0' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_cop_partload_equiv.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-30 (low) r10_dhw_charge_settle_p90.py: 'Draw 5 min after the last heated sample.' is contradicted by the code

dev/audit/harnesses/r10_dhw_charge_settle_p90.py states 'Draw 5 min after the last heated sample.' (states=5, live=10), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_dhw_charge_settle_p90.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-31 (low) r10_dhw_start_hysteresis.py: 'and judges raw set-point' is contradicted by the code

dev/audit/harnesses/r10_dhw_start_hysteresis.py states 'and judges raw set-point' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_dhw_start_hysteresis.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-32 (low) r10_gate_stale_jobs/recover.py: 'For each attempt whose every stale job was really success' is contradicted by the code

dev/audit/harnesses/r10_gate_stale_jobs/recover.py states 'For each attempt whose every stale job was really success' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_gate_stale_jobs/recover.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-33 (low) r10_gh_read_retry_mutants.py: 2 statements the code contradicts (C1)

dev/audit/harnesses/r10_gh_read_retry_mutants.py states '-> n-1 (when >= 0)' (states=True, live=False); 'Each mutant runs `bash tools/pr/app_approve.sh --self-test`' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_gh_read_retry_mutants.py` gives 2 contradicted statements. Perturbed: 0.

### D5-s2-34 (low) r10_i1_sweep_guards.py: 'get_current_action's twelve sites' is contradicted by the code

dev/audit/harnesses/r10_i1_sweep_guards.py states "get_current_action's twelve sites" (states=12, live=7), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_i1_sweep_guards.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-35 (low) r10_mandate_guard_instances.py: '`gh_comment.py post --dry-run` for #201' is contradicted by the code

dev/audit/harnesses/r10_mandate_guard_instances.py states '`gh_comment.py post --dry-run` for #201' (states=201, live=3394), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_mandate_guard_instances.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-36 (low) r10_plan_page_mutants.py: 'and every one for M0' is contradicted by the code

dev/audit/harnesses/r10_plan_page_mutants.py states 'and every one for M0' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_plan_page_mutants.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-37 (low) r10_pusher_reap_launch_mutants.sh: 'exact-once, or exit 3' is contradicted by the code

dev/audit/harnesses/r10_pusher_reap_launch_mutants.sh states 'exact-once, or exit 3' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_pusher_reap_launch_mutants.sh` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-38 (low) r10_roster_sync_base.py: 'The fixture is built twice' is contradicted by the code

dev/audit/harnesses/r10_roster_sync_base.py states 'The fixture is built twice' (states=2, live=3), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_roster_sync_base.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-39 (low) r10_sav_baseline_mutants.py: 'Three mutants are retired' is contradicted by the code

dev/audit/harnesses/r10_sav_baseline_mutants.py states 'Three mutants are retired' (states=3, live=2), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_sav_baseline_mutants.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-40 (low) r10_seat_selftests_mutants.py: 2 statements the code contradicts (C1)

dev/audit/harnesses/r10_seat_selftests_mutants.py states 'the #201 line carries the whole sha' (states=201, live=3394); "-1 skips the read-back's second half, -2 its first" (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_seat_selftests_mutants.py` gives 2 contradicted statements. Perturbed: 0.

### D5-s2-41 (low) r10_tick_owed_level.py: 'followed by four event lines' is contradicted by the code

dev/audit/harnesses/r10_tick_owed_level.py states 'followed by four event lines' (states=4, live=5), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_tick_owed_level.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-42 (low) r10_train_raise_hold_mutants.sh: 'runs both self-tests' is contradicted by the code

dev/audit/harnesses/r10_train_raise_hold_mutants.sh states 'runs both self-tests' (states=0, live=2), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_train_raise_hold_mutants.sh` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-43 (low) r10_two_zone_hhl_inert.py: 'only when every two_zone_* line is 0' is contradicted by the code

dev/audit/harnesses/r10_two_zone_hhl_inert.py states 'only when every two_zone_* line is 0' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_two_zone_hhl_inert.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-44 (low) r10_vent_probe_companion.py: 'side=-1)`` -- the primitive's default' is contradicted by the code

dev/audit/harnesses/r10_vent_probe_companion.py states "side=-1)`` -- the primitive's default" (states=-1, live=1), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_vent_probe_companion.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-45 (low) r10_weekday_range_twins.py: 'range with its own wrap' is contradicted by the code

dev/audit/harnesses/r10_weekday_range_twins.py states 'range with its own wrap' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_weekday_range_twins.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-46 (low) r11_advisor_measures.py: 'beside the estimate's two ends at the loop's first solve' is contradicted by the code

dev/audit/harnesses/r11_advisor_measures.py states "beside the estimate's two ends at the loop's first solve" (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r11_advisor_measures.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-47 (low) r11_dhw_unflagged_charge_heat.py: '(time, reading, heating, true_offset_k)' is contradicted by the code

dev/audit/harnesses/r11_dhw_unflagged_charge_heat.py states '(time, reading, heating, true_offset_k)' (states=4, live=3), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r11_dhw_unflagged_charge_heat.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-48 (low) r11_nightly_gate_replay.py: 'against five lanes a night' is contradicted by the code

dev/audit/harnesses/r11_nightly_gate_replay.py states 'against five lanes a night' (states=5, live=6), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r11_nightly_gate_replay.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-49 (low) r11_owner_criteria.py: 'one met and one unmet plant per criteria file' is contradicted by the code

dev/audit/harnesses/r11_owner_criteria.py states 'one met and one unmet plant per criteria file' (states=1, live=2), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r11_owner_criteria.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-50 (low) r11_owner_flow_meter_house.py: 'and PC +30.00 (as scale 1.30)' is contradicted by the code

dev/audit/harnesses/r11_owner_flow_meter_house.py states 'and PC +30.00 (as scale 1.30)' (states=30.0, live=0.0), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r11_owner_flow_meter_house.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-51 (low) r11_owner_scenario_savings.py: 'Analytical `flat` and `scaled`' is contradicted by the code

dev/audit/harnesses/r11_owner_scenario_savings.py states 'Analytical `flat` and `scaled`' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r11_owner_scenario_savings.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-52 (low) r11_owner_wood_cost_saving.py: 'Three arms, each printing' is contradicted by the code

dev/audit/harnesses/r11_owner_wood_cost_saving.py states 'Three arms, each printing' (states=3, live=4), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r11_owner_wood_cost_saving.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-53 (low) r12_capacity_envelope_solve.py: 'dev/audit/rounds/round12/D2/m2_capacity_solve.py' is contradicted by the code

dev/audit/harnesses/r12_capacity_envelope_solve.py states 'dev/audit/rounds/round12/D2/m2_capacity_solve.py' (states=False, live=True), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r12_capacity_envelope_solve.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-54 (low) r12_circulation_tank_stop.py: '``off`` (stands all day)' is contradicted by the code

dev/audit/harnesses/r12_circulation_tank_stop.py states '``off`` (stands all day)' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r12_circulation_tank_stop.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-55 (low) r12_direct_slab_curve.py: 'refuses the row, but for an entity' is contradicted by the code

dev/audit/harnesses/r12_direct_slab_curve.py states 'refuses the row, but for an entity' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r12_direct_slab_curve.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-56 (low) r12_emitter_rows.py: 'its own ``emitter_evidence.EmitterEvidence``' is contradicted by the code

dev/audit/harnesses/r12_emitter_rows.py states 'its own ``emitter_evidence.EmitterEvidence``' (states='emitter_evidence', live='emitter_evidence_p1'), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r12_emitter_rows.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-57 (low) r12_inherited_selftest_steps.py: 'The (conclusion, red step names) of the self-test job' is contradicted by the code

dev/audit/harnesses/r12_inherited_selftest_steps.py states 'The (conclusion, red step names) of the self-test job' (states=False, live=True), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r12_inherited_selftest_steps.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-58 (low) r12_simplify_p09.py: '(30..120, multiple of 15)' is contradicted by the code

dev/audit/harnesses/r12_simplify_p09.py states '(30..120, multiple of 15)' (states=30, live=10), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r12_simplify_p09.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-59 (low) r12_slow_device_cycles.py: 'Not one line of ThermalModel is in the plant.' is contradicted by the code

dev/audit/harnesses/r12_slow_device_cycles.py states 'Not one line of ThermalModel is in the plant.' (states=0, live=1), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r12_slow_device_cycles.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-60 (low) r9_rc_blas_kernel_red_f21_p3.py: 'every two-zone figure re-solved with the BLAS' is contradicted by the code

dev/audit/harnesses/r9_rc_blas_kernel_red_f21_p3.py states 'every two-zone figure re-solved with the BLAS' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r9_rc_blas_kernel_red_f21_p3.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-61 (low) room_lift_solve.py: 'B and C at theirs' is contradicted by the code

dev/audit/harnesses/room_lift_solve.py states 'B and C at theirs' (states=0.0, live=4.399999999999999), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/room_lift_solve.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-62 (low) sav_reasons_booking.py: 'it always exits 0' is contradicted by the code

dev/audit/harnesses/sav_reasons_booking.py states 'it always exits 0' (states=0, live=1), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/sav_reasons_booking.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-63 (low) ux10_flow_into_model.py: 2 statements the code contradicts (C1)

dev/audit/harnesses/ux10_flow_into_model.py states 'Function ``_single_zone_rates`` puts' (states=True, live=False); 'prints one SCALE line per variant' (states=1, live=12), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/ux10_flow_into_model.py` gives 2 contradicted statements. Perturbed: 0.

### D5-s2-64 (low) vendor_text_census.py: 'prints `thermia 1`' is contradicted by the code

dev/audit/harnesses/vendor_text_census.py states 'prints `thermia 1`' (states='thermia', live='Thermia'), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/vendor_text_census.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-65 (low) docs/img/card/make_card_figures.mjs: 'so the generator needs no closure entry' is contradicted by the code

docs/img/card/make_card_figures.mjs states 'so the generator needs no closure entry' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file docs/img/card/make_card_figures.mjs` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-66 (low) The card gives no idle reason for a 0.05-0.1 kW step dashboard-card.md calls idle

docs/dashboard-card.md says a channel counts as heating only above 0.1 kW combined and 0.05 kW of its own; the card's hover tests the channel's own 0.05 kW alone, so a 0.06 or 0.09 kW step is idle to the plan and unexplained by the card.

Evidence: `PY=<venv python> node dev/audit/rounds/round13/D5/s2/card_idle_rule.mjs` gives 2 of 6 planned draws. Perturbed: 0.

### D5-s2-67 (low) tests/features_actuation.py: 16 comment units hold a sentence over 40 words (C5)

16 comment units of tests/features_actuation.py hold a sentence over 40 words, which fails C5; it resembles D5-s7-01, which names tests/features.py only.

Evidence: `REPO=<git repo> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/comment_check.py --out F; awk -F'\t' '$6!="-"' F | grep -c ^tests/features_actuation.py` gives 16 units. Perturbed: +1 on RESULT long.

### D5-s2-68 (low) docs/architecture.md: 'Each is reached through a Home Assistant entity or service, ' is contradicted by the code

docs/architecture.md states 'Each is reached through a Home Assistant entity or service, never impo' (states=0, live=2), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file docs/architecture.md` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-69 (low) tools/pr/cancel_superseded.py: 'sweep, pinned arm by arm (each names the mutant it kills)' is contradicted by the code

tools/pr/cancel_superseded.py states 'sweep, pinned arm by arm (each names the mutant it kills)' (states=True, live=False), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file tools/pr/cancel_superseded.py` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-70 (low) r10_product_page.mjs: 'What layout gives every element but the progress line' is contradicted by the code

dev/audit/harnesses/r10_product_page.mjs states 'What layout gives every element but the progress line' (states=0, live=1), which fails criterion C1 or C2 of D5-criteria.md.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/claims.py --file dev/audit/harnesses/r10_product_page.mjs` gives 1 contradicted statements. Perturbed: 0.

### D5-s2-71 (low) 7 of 29 harnesses re-run by their documented command fail at the baseline; 11 of 46 stated RESULT values not printed

The headers of mode_legs.py, r10_archscore_any_spellings.py, r10_night_folds_learners.py, r10_open_driver_mutants.py, r11_toolchain_mutants.py, start_counter_edges.py and ux10_flow_into_model.py give a command that exits nonzero on the baseline tree: a renamed production symbol, a property with no setter, or an edit pattern that no longer occurs. 11 of the 46 RESULT values stated without a date are not printed. A reader following the header gets a traceback, which fails criterion C1.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s2/expect_rerun.py --repo <git repo> --out F` gives 7 harnesses. Perturbed: 6.

## Non-findings

- Eleven documented numbers of how-it-works.md and configuration.md hold, the starting-point counts among them: `held.py`, differs=0 of 11; --perturb gives 2.
- configuration.md's cooling hand-back, idle-step and pump-off paragraphs (lines 1014, 1022, 1173, 1179) agree with the code: `pump_arbiter._mode_for, off_restore._COOLING_RESTORES, pump_arbiter._pump_off`, read beside the code: circulation_space, mixing_valve_target and heat_curve True.
- how-it-works.md's comfort-weight table and its shape sentence hold: `comfort_table.py`, drift=0, shape_breaks=0; --null gives 5 and 3.
- Below the shipped comfort pull the saving plateaus, as how-it-works.md says: `pull_plateau.py`, halving_gain_pct=0.0 against chosen_gain_pct=17.8.
- Four history statements hold at the commits they name: `history_checks.py`, held=4 of 4.
- No comment unit fails C4 by the history-marker count: `history_share.py`, candidates=2 of 4212 units, both labels when read; --plant gives 3.
- 22 of 29 harnesses re-run by their documented command finish at the baseline: `expect_rerun.py`, broken=7.
- Internal links and anchors of README.md and docs/*.md resolve: `structure_check.py`, broken_internal=1, the export-stripped dev/archive/backlog.md, present at the baseline.
- No heading skips a level: `structure_check.py`, depth_skips=0.
- No document is orphaned: `structure_check.py`, orphan_documents=0.
- No body paragraph stands twice across README.md and docs/*.md: `structure_check.py`, duplicate_paragraphs=1, a heading line of configuration.md and setup.md.
- The three reader paths reach their goal: `reader_paths.py`, 0, 0 and 0 dead ends.
- Reachable external links answer below 400: `structure_check.py --external`, 9 of 14 distinct answer 200; the other 5 are the proxy's 403.
- assign_entity takes 48 keys as configuration.md says: `len(setup_slots.ASSIGNABLE_KEYS)`, 48.
- Thirteen optional entity slots on Heat pump telemetry: `strings.json options.step.entities_pump.data`, 13 entity slots.
- setup.md's two-tank gate needs a throttling valve, two zones and a wood probe: `ThermalParameters.topology_layout`, agrees.
- Defrost derate is 1 - duty x 1.5: `defrost.DEFROST_LOSS_MULTIPLIER`, 1.5.
- known open D5-s5-01 still reproduces: `comment_check.py`, tools/pr/prepr.sh units at lines 29 and 1144 name absent paths.
- known open D5-s5-03 still reproduces: `comment_check.py`, tools/pr/preflight.sh line 141 names tools/audit/briefs/fix-review.md, absent.
- known open D5-k1-51 still reproduces: `comment_check.py`, 244 tools/pr units over 40 words.
- known open D5-s10-07 still reproduces: `comment_check.py`, 303 harness units over 40 words.
- known open D5-s2-06 still reproduces: `comment_check.py`, 1 unit(s) of make_card_weekly_figure.mjs over 40 words.

## Coverage

- D5.M1: 10 of 10 examined. reader_paths.py: 0 dead ends on the three paths, 0 of 10 documents unreachable; each document also read in full. The scope gives this seat M1 only on code files, which hold no document rows; the enumerator prints the 10 documents, so all were walked. Known open D5-s1-01, D5-s1-03, D5-s1-05.
- D5.M2: 486 of 495 examined. structure_check.py --external: 0 broken internal links but dev/archive/backlog.md, which the export strips and the baseline holds; 0 depth skips; one repeated heading, no repeated paragraph; 0 orphans. The blocked hosts' links answer 200 by the orchestrator's note of 19:35Z in the task. Known open D5-s2-02 no longer reproduces: docs/CONTRIBUTING.md is linked.
- D5.M3: 13991 of 14081 examined. ledger_m3.tsv: {'-': 10161, 'true': 3755, 'unverifiable': 109, 'false': 56}. All ten documents were read in full beside the code by delegated readers; every contradiction kept is re-executed by claims.py, and anchors.py checks the code line under each unit that names none. Units of kind string are code literals, not document paragraphs, and are rowed no-claim after a path check. Known open met: D5-s1-02..06, D5-s2-08, D5-s2-10, D5-s2-11.
- D5.M4: 4219 of 4222 examined. ledger_m4.tsv: {'-': 551, 'true': 3595, 'false': 68, 'unverifiable': 8}; text_ledger.py check passes (check.out). Every file was read in full beside its code; a true row means its named anchors, or the code line recorded in anchors.jsonl, stand in live code and the reading found no contradiction, not that each sentence was executed. Known open met: D5-s5-01, D5-s5-02, D5-s5-03, D5-k1-51, D5-s10-07, D5-s2-04, D5-s2-06, D5-k2-1.

## Could not finish

- D5.M2: host blocked (github.com, repositories other than this one: the box's proxy answers 403 for them): the HEAD check of 8 external link rows
- D5.M2: host blocked (buymeacoffee.com): 403 to scripts by the orchestrator's note, so unread
- D5.M3: 90 document units are rowed unverifiable, each with its obstacle in ledger_m3.tsv: the sentence states a third party's product, physics, a licence or service of another project, a field measurement or this project's own history. Tried: the tree, this repository's git history (4 units settled) two re-solves (2 settled) and the picture generators (2 settled). Pages of other GitHub repositories are outside the seat's repository scope and answer 403; their read was refused and not repeated.
- D5.M3: 24 units of M3 and M4 together stay unverifiable because the wording decides; the other units the first part left so were settled by an executed check and are in the findings.
- D5.M3: The documents' other measured figures (savings in prose, rollouts, SVG contents) were not re-run: the documents name no command that prints them.
- D5.M4: 3 comment units are rowed unverifiable, each with its obstacle in ledger_m4.tsv: the sentence states a third party's product, physics, a licence or service of another project, a field measurement or this project's own history. Tried: the tree, this repository's git history (4 units settled) two re-solves (2 settled) and the picture generators (2 settled). Pages of other GitHub repositories are outside the seat's repository scope and answer 403; their read was refused and not repeated.
- D5.M4: C1 was not executed sentence by sentence. expect_rerun.py re-ran 29 harnesses; values a header dates to another commit, or that need a past commit, CI logs, macOS or a private bundle, were not compared. A helper's keyword pass over the first 60 lines of each file chose the 29, so a value stated lower down may be missed. C3 was judged by reading only (about 120 candidates, not returned as findings). Issue numbers were not resolved, since the seat reads no GitHub.
- D5.M4: Redispatched items naming files outside this seat's cells, or remainders spread over many files, are not_reached here.

## Harnesses

- `dev/audit/rounds/round13/D5/s2/claims.py`
- `dev/audit/rounds/round13/D5/s2/comment_check.py`
- `dev/audit/rounds/round13/D5/s2/anchors.py`
- `dev/audit/rounds/round13/D5/s2/structure_check.py`
- `dev/audit/rounds/round13/D5/s2/reader_paths.py`
- `dev/audit/rounds/round13/D5/s2/card_idle_rule.mjs`
- `dev/audit/rounds/round13/D5/s2/expect_rerun.py`
- `dev/audit/rounds/round13/D5/s2/held.py`
- `dev/audit/rounds/round13/D5/s2/history_share.py`
- `dev/audit/rounds/round13/D5/s2/history_checks.py`
- `dev/audit/rounds/round13/D5/s2/comfort_table.py`
- `dev/audit/rounds/round13/D5/s2/pull_plateau.py`
- `dev/audit/rounds/round13/D5/s2/build_report.py`

## Leads

- tools/audit/text_ledger.py:main: units prints each unit cut to 200 characters (1108 of this seat's 4222), so a seat judging the printed text misses long sentences and late citations

## Exposure

The task's list of known open D5 findings and redispatched items; docs/ and README.md; finding ids cited in comments. The seat ran no gh.
