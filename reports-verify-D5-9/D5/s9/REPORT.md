# D5-s9, round 13: code comments of 80 test and integration files

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Findings 30, non-findings 5.

## Method

The 80 files of the seat hold no document, so steps M1, M2 and M3 have an empty universe. For M4, readers went through every comment beside its code and named the code that decides it; each proposed contradiction was then judged by this seat against the code. `ledger_m4.py` re-runs the whole evidence: a row is `true` when its code literals stand in the code with comments and docstrings blanked, and `false` when in addition the quoted words of the comment still stand. `semantic.py` runs 20 of the false rows as code. Three packets (342 units) were read a second time, blind; that found 4 more false units.

## Results

```
RESULT units=4377 units
RESULT true=3678 units
RESULT false=159 units
RESULT unverifiable=196 units
RESULT no_claim=344 units
RESULT unrowed=0 units
RESULT orphan=0 units
RESULT anchors=6240 literals
RESULT anchors_held=6240 literals
RESULT false[custom_components/heatpump_optimizer/learner_progress.py]=1 units
RESULT false[custom_components/heatpump_optimizer/learning_freeze.py]=1 units
RESULT false[custom_components/heatpump_optimizer/ledger.py]=3 units
RESULT false[custom_components/heatpump_optimizer/legionella.py]=1 units
RESULT false[tests/entities.py]=63 units
RESULT false[tests/ha_contract.py]=7 units
RESULT false[tests/ha_floor.py]=1 units
RESULT false[tests/harness.py]=1 units
RESULT false[tests/harness_headers.py]=1 units
RESULT false[tests/hastub/homeassistant/components/ai_task.py]=1 units
RESULT false[tests/hastub/homeassistant/components/sensor.py]=1 units
RESULT false[tests/hastub/homeassistant/helpers/entity.py]=1 units
RESULT false[tests/hastub/homeassistant/util/dt.py]=1 units
RESULT false[tests/lane_skip.py]=3 units
RESULT false[tests/layout.py]=1 units
RESULT false[tests/nightly_ha.py]=4 units
RESULT false[tests/nightly_status.py]=4 units
RESULT false[tests/open_meteo.py]=2 units
RESULT false[tests/optimality.py]=1 units
RESULT false[tests/physics_metamorphic.py]=1 units
RESULT false[tests/plants.py]=5 units
RESULT false[tests/profiles.py]=3 units
RESULT false[tests/setup_check.py]=13 units
RESULT false[tests/setup_outcomes.py]=10 units
RESULT false[tests/solar_alignment.py]=1 units
RESULT false[tests/stress.py]=18 units
RESULT false[tests/validate.py]=1 units
RESULT false[tests/wood_advisor.py]=2 units
RESULT false[tests/worker_deadlines.py]=1 units
RESULT false_new=153 units
RESULT false_files=29 files
RESULT false_known=6 units
RESULT long_units=529 units
RESULT long_files=25 files
RESULT thread_factor=1.00
RESULT load1=0.58
RESULT swapins=0 count
```

```
DIFF tests/lane_skip.py#986cfe509a | lane_skip:read_state on a JSON list | comment: None | executed: AttributeError
DIFF tests/entities.py#aa9f0dc3ae | const:INPUT_MAX_AGE_MINUTES above the 600 min stale stamp | comment: 0 | executed: 5
DIFF tests/entities.py#b72f72b80e | config_flow:_OPTION_PAGES | comment: 21 | executed: 31
DIFF tests/entities.py#d68c280e81 | nightly_gate:LANES | comment: 5 | executed: 6
DIFF tests/nightly_ha.py#e778ca42dd | golden config_flow.json _initial pages that are no menu | comment: 9 | executed: 14
DIFF tests/profiles.py#fd6bb08e8b | profiles price ratio winter_moderate (stated range top) | comment: 0.25 | executed: 0.51
DIFF tests/profiles.py#7b5766b9da | profiles price ratio winter_moderate | comment: 0.52 | executed: 0.51
DIFF tests/plants.py#e1db85a908 | profiles winter_cold outdoor range | comment: -17..-3 | executed: -16..-8
DIFF tests/entities.py#8044df7663 | harness:SHIPPED_LANGS plus strings.json | comment: 3 | executed: 7
DIFF tests/ha_contract.py#efff6633be | ha_contract:INVENTORY divergent entries | comment: 9 | executed: 7
DIFF tests/setup_outcomes.py#51b9deeaf5 | coordinator.py holds line 9514 | comment: True | executed: False
DIFF tests/setup_outcomes.py#0c0390f8ed | valve_store.single_valve_rates | comment: True | executed: False
DIFF tests/setup_check.py#a74a4cb924 | valve_store.wood_valve_position | comment: True | executed: False
DIFF tests/wood_advisor.py#7dc0bdc253 | wood_fuel._force_float | comment: True | executed: False
DIFF tests/open_meteo.py#2099801d9d | drift.py imports from the package | comment: 0 | executed: 1
DIFF tests/stress.py#538cf3b1fd | stress_budgets.json rows with a ratio | comment: 51 | executed: 55
DIFF tests/hastub/homeassistant/components/sensor.py#b12352a8b3 | hacs.json homeassistant floor | comment: 2025.2.0 | executed: 2025.6.0
DIFF tests/hastub/homeassistant/util/dt.py#4cc9930602 | hastub dt.now() and utcnow() naive | comment: True | executed: False
DIFF tests/stress.py#890ba04c40 | harness puts a relative tests path on sys.path | comment: True | executed: False
DIFF tests/ha_contract.py#77f8edda56 | const.AI_TASK_* names | comment: True | executed: False
RESULT cases=20 statements
RESULT mismatches=20 statements
RESULT thread_factor=1.00
RESULT load1=0.58
RESULT swapins=0 count
```

## Findings

### D5-s9-01 (low, hygiene) tests/entities.py: 63 of 2225 comment units contradict the code (C1/C2)



- line 520 (`f432706618`): says "off the optimizer's own configuration". comment says the projection attribute reads horizon off the optimizer's own configuration; sensor.py:1617-1618 reads it from self._data() (the published payload).
- line 548 (`e1a229401f`): says "two sensors". comment says the room list's two sensors exist only where a list is configured; the test covers three keys (562) and adds +3 (568).
- line 752 (`b72f72b80e`): says "offers 21 pages". Comment says the options dialog offers 21 pages; the registry holds 31 page entries (config_flow.py L1495-1541, 31 _P rows), README L885 says 31, and the check at tests/entities.py L796 compares against len(_OPTION_PAGES).
- line 2805 (`aa9f0dc3ae`): says "Older than every". says older than every INPUT_MAX_AGE_MINUTES limit; const.py:1905 sets the PV forecast limit to 1440 min, and _STALE_WHEN (entities.py:2806) is only 600 min old
- line 3037 (`742e672d05`): says "Every method that stores one of those names". comment says the dict holds every method storing these names with its seam; entities.py:3043-3044 skips every non-dhw writer, so only dhw-seam writers are recorded
- line 3381 (`332bc83d51`): says "V*(T_tank - T_inlet)/(40 - T_inlet)". comment gives V*(T_tank - T_inlet)/(40 - T_inlet); dhw_mixed_litres (thermal_model.py:2260) uses the tap temperature tap_temp_for_store(tank_c), clamped at 0, which differs from the tank temperature unless effectiveness is 1 (thermal_model.py:2178-2180)
- line 4454 (`c137a069bf`): says "the map's fold and the watchdog". says the map's fold consults defrost_interval; FrequencyMap.observe (freq_control.py:204-230) has no defrost reference, and the only coordinator call is the watchdog's watch_active (coordinator.py:7700)
- line 4607 (`512b0e51d1`): says "EvidenceNotes.note alone". says the evidence cap is written by EvidenceNotes.note alone; Cusum's load (drift.py:425, class at :234) also caps self.evidence with EVIDENCE_KEEP
- line 4875 (`dfdcafd500`): says "store.DOMAINS". comment names store.DOMAINS; store.py neither defines nor imports DOMAINS (only docstrings at store.py:177,261); the dict is store_schema.py:305, read by tests as _store_schema.DOMAINS
- line 5009 (`a2bd4536dd`): says "17 of 32". comment says only 17 of 32 registry facts are covered by _P2_PLANTS; the check at tests/entities.py:5159-5161 requires every registry fact to have a plant, and _P2_PLANTS (5013-5131) holds far more than 17 keys
- line 5913 (`4629d3b888`): says "Home Assistant or the stdlib defines". header says the set names what Home Assistant or the stdlib defines; it includes "nfev", scipy's OptimizeResult field (comment at tests/entities.py:5924)
- line 6218 (`ecff227b3f`): says "exactly ``modbus_prefill.infer``'s output". comment says the preview keys are exactly infer's output; infer also emits CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES (modbus_prefill.py:274-276), which the universe at tests/entities.py:6222 omits
- line 8784 (`523ab78477`): says ""unchanged" checks below". comment says the 'unchanged' checks below pin empty-install behaviour (8786); the checks in 8795-8982 test only presence, optionality and clearing, and no 'unchanged' check exists in this file (grep of 'unchanged' finds none there)
- line 8793 (`61cdf2a204`): says "the unpublished register below". comment says the unpublished register below names why the three keys are drawn directly (8795); _UNPUBLISHED_ROLES (8914-8939) lists none of CONF_HEAT_PUMP_BACKUP_HEATER/DHW_BOOSTER/CAPACITY_LIMITED_ENTITY, which are slots per 8858
- line 9053 (`9aae7fa1c6`): says "changes nothing but those". Says assigning every added key changes nothing but its slots' entity fields (9059-9060); with hot water on the code (9153-9160) accepts a plant change: pump_dhw part and recirc_in port added by the VVC key (D-3 exception).
- line 9368 (`f140f6281d`): says "set all four". Comment says set all four; the _sig_values dict at 9372-9381 sets nine keys.
- line 11528 (`a19ca8c1f4`): says "`errors.setdefault`". comment (tests/entities.py:11531) says the two mechanisms compose through `errors.setdefault`; no such call exists, the merge is `shown.setdefault` on local `shown` (config_flow.py:921, 926).
- line 11662 (`2846e2de1c`): says "after the four". comment (11662-11663) says it checks the questionnaire after the four submits above; code seeds the flow only from _noop (11664), the first submit.
- line 11686 (`8044df7663`): says "in all three files". comment (11686-11687) says the text is in 'all three files'; _CATALOGUES (11689-11694) holds strings.json plus one file per SHIPPED_LANGS, seven catalogues in all (12043).
- line 11867 (`94583a533c`): says "key_count". docstring (11867) says the first return value is key_count; the code returns sorted(raised), a list of keys (12028), not a count.
- line 15517 (`820c8afb36`): says "two slots with". Comment says each populated plan has two slots with active_now so next_slot_start reaches slots[1]; dhw_plan (15542-15546) has one slot and active_now False.
- line 15761 (`e48af5a8d6`): says "available exactly when it has a value". Comment says available exactly when a value is held; census (L15777-15778) only flags available-with-None and never checks unavailable-with-value, so the iff is one-sided.
- line 16155 (`e0847cc8c3`): says "actually published". Docstring says the keys those entities actually published; L16168-16169 skip the update for the two data-driven sets, so those classes return empty sets.
- line 16752 (`fb5c6bb499`): says "entity id and translation key are untouched". Says entity id is untouched; const.py:2127-2128 and entity.py:429-431 make suggested object ids for these meters lead with 'lifetime' (only translation keys and unique ids are untouched).
- line 17626 (`980eb94a51`): says "four platforms". Says no class pins _attr_icon on the four platforms; the _named_entities check (L16621-16628) covers six (sensor, binary_sensor, button, switch, datetime, climate).
- line 17893 (`26d2dcc2a6`): says "Only the three genuinely required fields are supplied". comment (17893-17894) says only the three required fields are supplied; line 17895 passes an empty dict {}, no field at all.
- line 18704 (`6a446fcb8f`): says "_translated_menu". comment (18704-18706) says the stub's _translated_menu resolves menu entries to step keys; no _translated_menu is defined or called anywhere in the repo (only this comment and dev/ files); 18711-18712 read menu_options directly.
- line 18740 (`2b30979572`): says "all three string files". comment (18740) says every validator error key exists in all three string files; the loop at 18749 covers strings.json plus six translations (harness.py:54-60 lists six .json files), and the key set 18741-18748 omits night_below_limit, which the validators use (18082).
- line 18829 (`1ec2855d50`): says "anything else is its default". comment (18829-18830) says anything other than numeric text, None or a numeric value becomes its default; the expected options keep silent_mode_power_fraction as "abc" (18836), a refused-number key left alone.
- line 20093 (`9ef8e795a6`): says "5-30". Comment says apply_schedule's comfort_temp_day check is a 5-30 range; the schema validator is option_range(comfort_temp_day), the options widget 16-26 (config_flow.py:1739, const.py:1501-1502).
- line 22074 (`8ded6ecdc1`): says "nightly_ha.py:544". Cites nightly_ha.py:544 for the log_file set-up; :544 is a THERMOMETER_KEYS entry, the log_file assignment is at :3082.
- line 24542 (`66753837ab`): says "keeps matching". comment 24546-24547 says a leading-phrase reword inside the window keeps matching; code 24587-24591 requires the control to FAIL on a reword (name in failures).
- line 26319 (`6af6584224`): says "over the listed non-gate workflows". Comment says the property is asserted over the listed non-gate workflows; code at 26329-26336 checks only .github/workflows/hassfest.yml and iterates no list (the all-workflow sweep is a separate unit at 26338-26348).
- line 27440 (`7d0f6a0c7d`): says "the host rows carry a script list". Comment says the host rows carry a script list, but row 'non-Linux, full' at 27443 gives scripts "" while claiming a host guard case.
- line 27554 (`c3fdf333cb`): says "`if: pull_request`". Comment says pr-contract is if: pull_request so a dispatched run skips it; pr-contract.yml has only on: workflow_call (18-19) and its job has no if: (40-43).
- line 27985 (`14f17dd442`): says "adds no network read". Comment says the check adds no network read; stable_pin_status with grace_hours>0 and no published_at calls _pypi_oldest_newer_published_at, a PyPI fetch (typing_ruler.py:477-482), and the stable arm passes --grace-hours 72.
- line 29815 (`80d76e1910`): says "tools/ is INERT". comment says tools/ is INERT (line 1 of unit); INERT lists only tools/audit/, tools/policy/, tools/pr/, tools/coverage/, tools/devices/, tools/plan/ (closure.py:354-394) with no tools/ entry; is_inert('tools/release/stamp.py') and is_inert('tools/merge/ledger_merge.py') are False
- line 31136 (`423f4d9038`): says "read by no gate script". comment at entities.py:31136-31137 says tools/plan is read by no gate script; closure.py:705-708 exempts tools/plan/replan.py and durations.json from INERT because the self-test tests/entities.py runs (state_docs.py) reads them, and closure.py:387-392 says gate scripts listed in INERT_EXCEPT open files under tools/plan/
- line 31237 (`fccb557790`): says "The four measured false positives". comment at entities.py:31237 says four measured false positives; the block pins five R.check cases (float 31240, integer 31246, boolean 31252, plan-list length 31258, never-populated schedule 31267)
- line 32641 (`b225d829bd`): says "no production constant behind it". Says HEAT_PUMP_ACTION_STATES is the one option list with no production constant behind it; const.py:1888 defines it and sensor.py:940 uses it as _attr_options.
- line 32757 (`ab9039782f`): says "three corrected user sentences". Says three corrected user sentences; the block pins at least five families (hot-water narrative, card labels, hysteresis help, rain multiplier, no-prices message).
- line 33006 (`c790581f9a`): says "in all three files". Says translations are checked in all three files; the check reads strings.json plus every TRANSLATED_LANGS file (da, de, fi, nb, sv), i.e. six files.
- line 33082 (`c383e12a73`): says "same three sensors". Says the same three sensors ENUM bounded; _ENUM_SENSORS has four keys and icons.json carries state sections for four (heat_pump_action, optimization_mode, plan_narrative, predictive_optimization_insight).
- line 33199 (`abd1b16ab7`): says "method NAME". Says the allow-table key is the method NAME; _P12_ALLOWED is keyed (call-site file, method name) per tests/entities.py:33234 and 33291.
- line 33484 (`9c77f58361`): says "AnnAssign covers". Says AnnAssign covers the annotated first binding in the coordinator's state init; coordinator.py:2720 binds _current_action unannotated, and the only AnnAssign matching the targets is the dataclass field solve_pipeline.py:89 (no value).
- line 33528 (`0299373ad8`): says "It reaches five". Says the derivation reaches five; the same algorithm over custom_components/heatpump_optimizer/*.py (readable files) reaches nine names: get_current_action, _idle_action, _fixed_mode_action, override_action, _async_update_data, _run_system_identification, cut, _pipeline, cast.
- line 35593 (`f767e7fc54`): says "> /tmp/pr-reds.txt". comment says the gh api | jq pipeline writes '> /tmp/pr-reds.txt'; the pipeline (pr-contract.yml:331-337) writes /tmp/pr-reds-api.txt and /tmp/pr-reds.txt is written only by the sort at :340
- line 38272 (`de085e248a`): says "a push to main". comment (L38289-38291) says a push to main gets its own group and (L38283-38286) names pr-contract.yml as serialised; code groups ci.yml push runs in one CI-main group (ci.yml:84) via _CC_COALESCED (L38339, L38370), and pr-contract.yml is a workflow_call callee with no concurrency (L38522-38524)
- line 39181 (`59050a1e89`): says "4780". comment cites stamp.py as a text read at policy_lint.mjs:4780; lines 4778-4779 hold a FIXTURE VACUOUS guard, and stamp.py is read via fs.readFileSync at :5274
- line 42470 (`d68c280e81`): says "all five lanes". Comment says all five lanes; _ng.LANES is a six-name tuple (nightly_gate.py:50-51) and line 42471 iterates all of it.
- line 42498 (`95b4d3ac06`): says "both derive all five". Comment says the gate job and this file both derive all five lanes; _ng.LANES has six names (nightly_gate.py:50-51).
- line 43410 (`18579e6ffb`): says "in either direction". Comment says completeness refuses ledger/inventory disagreement in either direction; the code refuses only a stale mark (mutation_table.py:2479) and an empty inventory (2472), and an undispositioned site passes (entities.py:43711; docstring 2469-2470 says that is the ratchet's count).
- line 44217 (`46fb1c30fb`): says "24 pinned, 2 left unpinned". Comment (L44217-44219) says the replay is on #2817's shape '24 pinned, 2 left unpinned'; the replay run at L44230 reads '24 pinned, 4 left unpinned (2 survived, ...)', a different count.
- line 45557 (`900e64cabe`): says "same line". comment says each mark names a mutant of the SAME LINE; code (45583-45584) matches only anchor key and old text, never the line, and de82e4ae63 states the line is not part of the mark
- line 46490 (`69f62e0db8`): says "these four checks". comment says the sentinel keeps 'these four checks' from erroring; six R.check calls read _mut_refuse/_mut_baseline output (46509, 46517, 46527, 46541, 46550, 46559)
- line 46991 (`a223a20210`): says "goes before a cheap driver". comment says features.py (holds the kills) goes BEFORE a cheap driver that killed nothing; the check at 47003 asserts tests/b.py (cheap, no kills) first, features.py second
- line 47198 (`64531e8080`): says "from the committed table". comment says the defect is reproduced 'from the committed table'; code uses the literal _RCA_SOLO = 800.2 (47188) and reads the committed table only in the null control (47227), not in this check
- line 47212 (`9867e9dad0`): says "reads flat on it". comment says the fix 'reads flat' on env_drift and it stays floor-bound; seed basis is max(0.9, 524)=524 so new bound is driver_timeout(1200,524)=max(1200,3x524)=1572, not the floor (entities 47232-47233; mutation_table seed max at 4108)
- line 50409 (`1be06d1b80`): says "without them it inherits". comment says a build job without its narrowed block inherits pages:write and id-token:write; the workflow top level is permissions: {} (pages.yml:46, also pinned at tests/entities.py:50123), so removing the build block grants nothing.
- line 50524 (`ca54c1a0b9`): says "with const.py". comment says tests/open_meteo.py runs open_meteo.py with const.py alone; it loads const, drift, replay_doc and open_meteo (tests/open_meteo.py:78-88). The TYPE_CHECKING guard at payload.py:44-45 itself is as described.
- line 50675 (`9984033635`): says "that is not ``plan_step.covering_index``". header says it lists every covering lookup that is not plan_step.covering_index's (tests/entities.py:50675-50676), but the dict's first entry, line 50681, is plan_step.py covering_index itself.
- line 50764 (`0cb8632b03`): says "the two lookups left". comment says two lookups remain (owner's and _weather_series's); _R10_COVERING_ALLOWED (tests/entities.py:50680-50689) lists four count-1 entries (plan_step covering_index, coordinator _weather_series, sysid experiment_interval, zone_learning _rows), and the verdict is exact equality, so four remain.
- line 54075 (`6b6b29bb25`): says "default follows collector". Comment says DebugFinalizeButton default follows collector; tests/entities.py:54105-54106 assert the registry default is True both with and without a collector; the collector gates only available (button.py:278).

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/entities.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-02 (low, hygiene) tests/stress.py: 18 of 281 comment units contradict the code (C1/C2)



- line 58 (`035edac413`): says "harness only imports stdlib". Says harness imports only stdlib and the pin (stress.py:81-83) precedes numpy; harness.py:40 imports heatpump_optimizer.thermal_model, which imports numpy (thermal_model.py:44), and stress.py:53 imports harness before the pin.
- line 964 (`ca5b558692`): says "Both production call sites pass every argument by keyword". Says both production call sites pass every argument by keyword, so the kwargs fallback fires; optimizer.py:5290-5292 passes power_matrix by keyword but optimizer.py:5320-5321 passes it positionally (as do :6010, zone_physics.py:682, thermal_model.py:3407), so args[2] is used there. Which two sites the comment means is not fixed by the packet.
- line 1003 (`9ded822df3`): says "which is how ``extend_dhw_temps``". Says extend_dhw_temps reaches the DHW primitive through a method-local alias; thermal_model.py:3277 calls self.simulate_dhw_step( directly, and no alias assignment exists in that method (the alias handling is generic, stress.py:1053-1054).
- line 1704 (`76378686dd`): says "builder-stub first". Docstring says the builder stub comes first; the loop at 1708-1710 prepends hastub and then custom_components, so custom_components ends first and hastub second.
- line 1795 (`b1a4f5039d`): says "every field is bytes". Says every field is bytes; rss_mb() returns MiB (stress.py:3518-3525, docstring 'in MiB'), the probe writes traced_mb in MiB (stress.py:3562), and the table fields are named _mb and printed as MiB (stress.py:1814-1816).
- line 1975 (`0e3298ac0d`): says "then solve". Docstring orders each re-solve as fresh sample, then unit() read, then solve, then divide; line 2015 evaluates one_solve(combo) before unit(), so the solve precedes the unit read (no value change, since unit() reads only the trailing median).
- line 2426 (`007f5ebc02`): says "B4 names: 60 solves". comment says B4 names a 60-solve measured window; D9-criteria.md:31-33 B4 names a 200-cycle warm-up and 52,560-cycle scaling, no 60-solve window
- line 2624 (`890ba04c40`): says "RELATIVE". comment says harness.py inserts the RELATIVE paths 'tests' and 'custom_components'; harness.py:28,30-31 inserts absolute os.path.join(_ROOT, ...) paths
- line 3089 (`01587361d0`): says "the whole solve only as the sweep's median". sweep_budget_verdict also judges the sum of solve CPU over the scenarios (2185-2190), beside the median.
- line 3824 (`b107889afa`): says "(summer, one zone where the shape allows)". The third member is a winter scenario (3868).
- line 4216 (`1419655a7b`): says "the live ceiling". comment 4226 calls 268.5 'the live ceiling'; code live_solve_budget_ratio() = 352.15 x 1.10 = 387.4 (244, 260, 269); the 255.2 check at 4231 itself holds
- line 4351 (`f334199539`): says "on the KERNEL channel". heading 4351 says 'on the KERNEL channel'; code 4358 drives sim=1.99 and checks sim_over at 4362 (simulate channel); the kernel arm is 4378 (unit 55f77d3e0c)
- line 4533 (`7bbe82a672`): says "then solve". comment 4533-4534 says order is sample, then unit, then solve; code 2015 evaluates float(one_solve(combo)) before unit(), so the re-solve runs sample, solve, unit
- line 4627 (`f804edd514`): says "inside". comment 4633-4635 says 1.003 is inside the 4.41e-5 to 2.24e-3 band; 1.003 is a 0.3% (3.0e-3) objective move (4636, 4309), above that band's top, so it is outside
- line 6212 (`2dfc62bd15`): says "three extra probe processes". comment says the fill check adds 'three extra probe processes'; intern_fill_readings (tests/stress.py:2479-2504) launches two probes (filled, bare); the fill reuses traced_by_label at 6218-6219.
- line 6545 (`538cf3b1fd`): says "a mean over fifty-one". comment says the sweep term is 'a mean over fifty-one'; _rec_sweep (6394) averages every recorded ratio, and tests/stress_budgets.json has 55 rows, all with ratio>0. The 3.0 per-scenario term (358) matches.
- line 6737 (`da36e81566`): says "The README's own table". comment says 'The README's own table, reproduced'; the figures live only in docs/how-it-works.md:1690 (README.md and tests/README.md contain no 19.4 figure).
- line 6860 (`7924b352ee`): says "all else equal". comment says 'a leakier house must cost more ... all else equal'; the compared presets (6861-6862) light_new and heavy_old differ in heated area 120 vs 200 m2 (865, 871), structure and emitter.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/stress.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-03 (low, hygiene) tests/setup_check.py: 13 of 122 comment units contradict the code (C1/C2)



- line 640 (`faf5dda967`): says "its name-plate capacity". claims 518 and 519 are a name-plate capacity; code maps 518/519 to CONF_SILENT_MODE_WINDOWS (modbus_prefill.py:241), night-mode hour/minute registers
- line 1233 (`9da51b520d`): says "exact AGREE_TOLERANCE boundary". comment says exact AGREE_TOLERANCE boundary; lines 1238-1239 test only cand == base (10.0 vs 10.0), no AGREE_TOLERANCE value
- line 1245 (`03492e4520`): says "exact AGREE_TOLERANCE". comment says exact AGREE_TOLERANCE boundary; lines 1246-1248 use effective 0.5 vs entered 0.3 (far outside tolerance), only the MIN_LOSS_SAMPLES boundary is exact
- line 1250 (`762e24594c`): says "implausible". comment lists _temperature implausible; lines 1251-1253 test None and unknown unit only, implausible is checked at 1351 in another unit
- line 1267 (`3d250e073a`): says "exact start == at.timestamp()". comment says exact start == at.timestamp(); lines 1267-1271 define t0 and t1 and assert only the None result, no exact-start check
- line 1287 (`366f83294b`): says "non-finite". comment lists a non-finite case; lines 1288-1297 use only finite inputs, no NaN or inf
- line 1332 (`22abecb3dd`): says "setup_check._stops". comment names _stops too; block (1333-1340) calls only outlet_limit, no _stops check
- line 1342 (`57242a4d34`): says "_min_power_suggestion". comment names _min_power_suggestion and _loss_suggestion; block (1343-1348) exercises only max-power and outlet
- line 1350 (`97b8c818dd`): says "_heaters empty". comment lists _heaters empty; block (1350-1354) never calls _heaters
- line 1362 (`a74a4cb924`): says "valve_store.wood_valve_position". names valve_store.wood_valve_position, which no module under custom_components defines (grep); the getattr fallback sets vs_ok = True (line 1370)
- line 1445 (`d9f2e72dd2`): says "exact SENSORS_DIFFER_K". comment says exact SENSORS_DIFFER_K refusal bound; block uses 50 vs 55 (5 K apart, not 1.0 K), so the bound is not exercised
- line 1449 (`713c57e4b3`): says "direction up vs down". comment says direction up vs down; block (1450-1452) asserts only the down case
- line 1454 (`8c294e4cfd`): says "_heaters exact length". comment says _heaters exact length; block (1457-1458) asserts only the unseen flag, no length boundary

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/setup_check.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-04 (low, hygiene) tests/setup_outcomes.py: 10 of 101 comment units contradict the code (C1/C2)



- line 2 (`309f8aea81`): says "``houses()``". Module docstring line 7 says the file uses generality_matrix houses(); setup_outcomes never calls M.houses() (only load_population at 2038/2084/2123; houses() appears in comments/docstrings at 2448, 2594).
- line 170 (`51b9deeaf5`): says "9074-9075". Comment cites coordinator.py:5416, 9074-9075 and 9514-9515 for the price_risk_lambda/comfort_weight/cycling_cost checks; coordinator.py has 8218 lines, 5416 and 9074+ do not hold those reads, and price_risk_lambda is read at :4001 (comfort_weight at :3158).
- line 194 (`9dada7419c`): says "combi_tank_active". Comment names combi_tank_active houses; no such symbol exists in the repo (grep empty); the gate at :209 tests ThermalParameters.one_store.
- line 213 (`7e3d8e0f6b`): says "printed explicitly as". Comment says switches are printed as 'config exercised; solver/plan effect not covered'; that text is printed nowhere (only the comment at :214); the code appends errs 'common_has_learner_switch=' at :1789.
- line 373 (`233b4f835b`): says "yesterday..tomorrow". Docstring says the Tibber payload covers yesterday..tomorrow; code builds rows from today 00:00 (:374) for today (:375-382) and tomorrow (:383-390, priceInfo :395) only, nothing for yesterday.
- line 1647 (`0c0390f8ed`): says "valve_store.single_valve_rates". Comment names valve_store.single_valve_rates; no such symbol in custom_components (grep empty), the only mention is a tests/features.py:12879 comment. The code itself (:1652-1655) adds the extra heat to s.T[0]/s.slab, not to the store top node, as the comment says.
- line 2544 (`c3cc28dbcf`): says "remaining reached houses". Docstring Pass 4 says fill with cheapest remaining reached houses; code (2677-2692) iterates only overflow_br (reached breadth rows that missed pass 3). Reached curated houses skipped in pass 1 (2615-2628) are never revisited.
- line 2630 (`2c80c8935d`): says "remaining reached curated houses". Comment says pass-2 pool is remaining reached curated houses; code pool (2632-2635) is all curated entries (cur_entries) not yet seen, with no reached filter.
- line 2897 (`0cbd820f2f`): says "via dict(config)". Comment says fault_hold.py reads the fault entity via dict(config); fault_hold.py:91 passes the mapping itself to InputReader(hass, config), and fault_hold.py has no dict(config) call.
- line 3081 (`2a52c7d7c3`): says "#4939 / #4941 D2 detector check". Comment names #4942/#4939/#4941 D2 detector check; section 10 (3082-3088) arms only the known-red guard and combi_4942, with no call to check_combi_step_size_4939_4941.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/setup_outcomes.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-05 (low, hygiene) tests/ha_contract.py: 7 of 142 comment units contradict the code (C1/C2)



- line 2 (`21718b7b18`): says "prints the unmodelled". docstring L46-47 says --compare prints the unmodelled public names of every module the stub touches; _report_unmodelled (L4233-4244) prints only the hand-kept UNMODELLED dict of whole areas (L901), not a computed per-module name list
- line 136 (`d6408b221a`): says "nothing else from tests/". comment L139-141 says the container mounts this file and nothing else from tests/; nightly_ha.py L177-183 also mounts tests/hastub
- line 493 (`efff6633be`): says "The nine DIVERGENT entries below". comment L493 says nine DIVERGENT entries below; INVENTORY has 7 D( entries after it (L509,520,572,579,592,597,882); the four-of-them production-reach claim is not checked
- line 1335 (`91fbe1f45a`): says "(registered, call)". docstring says the helper returns (registered, call); code at 1384 returns four values (registered, _Call, ran, schema)
- line 3333 (`77f8edda56`): says "const.AI_TASK_*". says production carries the upstream names as const.AI_TASK_*; const.py has no AI_TASK_ (grep count 0); the literals are in assistant_flow.py:49-51
- line 3554 (`da30905ced`): says "'subset'". docstring says rel is 'subset' or 'equal' only; line 3592 uses a third value subset_of_keys_equal_values, handled at 4150
- line 3781 (`46418102c7`): says "refuses a stub that grows one". docstring says completeness check refuses a stub that grows __version__; stub_symbols drops underscore names at 3948 so __version__ is never inventoried

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/ha_contract.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-06 (low, hygiene) tests/plants.py: 5 of 111 comment units contradict the code (C1/C2)



- line 1 (`10260286a6`): says "patches a production module at import". Docstring says nothing here patches a production module at import; import solve_state (plants.py:12) runs setattr on HeatPumpOptimizerCoordinator (solve_state.py:20-22).
- line 741 (`f254bcb8a2`): says "window covers the clock". Default window 08:00-09:00 (plants.py:729) does not cover the cycle clock, which is T0 06:00 plus 1 and 31 min (350, 854, 864); no caller passes windows for the null arm.
- line 743 (`08d7ac8cee`): says "reads no outdoor sensor". Comment says the harness reads no outdoor sensor; the config maps outdoor_temp_entity to sensor.outdoor (plants.py:742) and the fixture states set it (763).
- line 842 (`cd3b68e112`): says "window covers the clock". Says the circulation pump's window covers the clock; default window is 08:00-09:00 (729) while the cycle runs at 06:01 and 06:31 (350, 854, 864).
- line 1033 (`e1db85a908`): says "the winter_cold profile spans". Says the winter_cold profile spans -17 to -3 degC; profiles.py:83 gives -12 + 4 sin, i.e. -16 to -8 degC. The -17..-3 range is the learning band, not the profile.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/plants.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-07 (low, hygiene) tests/nightly_ha.py: 4 of 166 comment units contradict the code (C1/C2)



- line 463 (`0adc4cbde3`): says "built FROM `BLOCKING_AT_OURS`". Comment says BLOCKING_CALL is built FROM BLOCKING_AT_OURS; code (480) builds it from the shared string _BLOCKING_AT, not from the BLOCKING_AT_OURS object (479). Intent (no drift) holds; the named source does not.
- line 950 (`c4ea17f6eb`): says "over the payload alone". Docstring (951-955) says the fallback is json.dumps over the payload alone; code (967) wraps the payload as {"data": payload}.
- line 1326 (`871b12b7a3`): says "Five pages save nothing". Docstring says "Five pages save nothing" and lists five (setup_overview, factory_reset, find_setting, all_settings, assistant); code (1340) returns {} for six, adding setup_check.
- line 3481 (`e778ca42dd`): says "nine setup steps". comment says driving the nine setup steps; the golden _initial has 14 non-menu pages (tests/golden/config_flow.json), so the count does not match

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/nightly_ha.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-08 (low, hygiene) tests/nightly_status.py: 4 of 39 comment units contradict the code (C1/C2)



- line 2 (`bd479e3042`): says "whose event is not `schedule`". docstring (line 120-121) says --run refuses a run whose event is not schedule; code (712) refuses only events outside {schedule, workflow_dispatch}, so a workflow_dispatch run is accepted
- line 170 (`b6ad7c02d8`): says "a scheduled run of this workflow skips". comment says a scheduled run of this workflow (nightly.yml) skips fast, browser, typing, closure-scope by design; those jobs are defined in .github/workflows/tests.yml (189, 595, 777, 2011), not in nightly.yml, whose job keys are the ones listed
- line 189 (`7fa63f07d0`): says "all four lanes". comment says a pull_request run SKIPS all four lanes; nightly.yml on: (28-41) has no pull_request trigger, and REQUIRED_LANES lists nine lanes (185-187), not four
- line 671 (`4dd9333448`): says "every run created". docstring says the since query lists every run created on or after that date; code (679) sets per_page=30 with no paging, so at most 30 runs are returned

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/nightly_status.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-09 (low, hygiene) ledger.py: 3 of 105 comment units contradict the code (C1/C2)



- line 50 (`d4f3929713`): says "and the two". The module defines savings_plan, savings_stored, savings_comfort, two wood-free lines and a savings_fuel_ prefix, not two savings_ lines.
- line 277 (`24805718bb`): says "each answers ``None``". Says each price source answers None for what it does not know; spots (ledger.py:280, coordinator.py:4782) returns list[float] and never None, unknown starts are a shorter leading run.
- line 770 (`b721ff930c`): says "Every line of one month". Docstring says every line of the month is returned; the comprehension at ledger.py:783 drops every name starting with SCENARIO_LINE_PREFIX (scenario_).

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb custom_components/heatpump_optimizer/ledger.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-10 (low, hygiene) tests/lane_skip.py: 3 of 31 comment units contradict the code (C1/C2)

3 of the 31 comment and docstring units of tests/lane_skip.py state something the code at the baseline contradicts, or name a symbol it does not have. Examples: line 91: comment says tests/closures.json records no script reading a roster or delivery row; closures.json lists dev/programme/rosters/wave-r10-groups.json under a script (line 3904) and critical-path.json, wave-r9-groups.json under tests/entities.py (4895-4896); coverage is in RECORD_INERT_LANES (lane_skip.py:101) and also CLOSURE_LANES; line 188: comment says the fallback is for forged plans only; the select-refused path in _decide_cmd (lines 265-268) sets run to [] so the selectable_scripts() fallback is reached in a real run. The rows `false` of LEDGER.tsv list every one with its code literal. Executed: read_state on a state file holding the JSON list `[]` raises AttributeError where its docstring promises None (semantic.py).

- line 91 (`befea15d5a`): says "records no script reading either path". comment says tests/closures.json records no script reading a roster or delivery row; closures.json lists dev/programme/rosters/wave-r10-groups.json under a script (line 3904) and critical-path.json, wave-r9-groups.json under tests/entities.py (4895-4896); coverage is in RECORD_INERT_LANES (lane_skip.py:101) and also CLOSURE_LANES
- line 188 (`04917597a4`): says "forged plans only". comment says the fallback is for forged plans only; the select-refused path in _decide_cmd (lines 265-268) sets run to [] so the selectable_scripts() fallback is reached in a real run
- line 232 (`986cfe509a`): says "Malformed state is None". docstring says malformed state is None; a JSON non-object (e.g. []) makes state.get at line 240 raise AttributeError, which the except at line 243 does not catch

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/lane_skip.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-11 (low, hygiene) tests/profiles.py: 3 of 16 comment units contradict the code (C1/C2)



- line 17 (`96844fbf68`): says "07-09 and 17-20". Comment says sharp peaks at 07-09 and 17-20; code has the morning peak at 07-10 (line 21) and the evening peak from 16 (line 23).
- line 51 (`fd6bb08e8b`): says "0.12-0.25". Says every other curve has cheap:dear ratio 0.12-0.25; winter_moderate (69,71) is 0.95/1.85 = 0.51 and flat (74) is 1.0.
- line 65 (`7b5766b9da`): says "ratio 0.52". Comment says ratio 0.52; cheap:dear of these lines is 0.95/1.85 = 0.514, i.e. 0.51.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/profiles.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-12 (low, hygiene) tests/open_meteo.py: 2 of 57 comment units contradict the code (C1/C2)



- line 58 (`aec121417f`): says "only stores the reference". stub docstring says the client only stores the hass reference; async_refresh also passes it to async_get_clientsession (open_meteo.py:340).
- line 78 (`2099801d9d`): says "imports nothing from the package". docstring says drift imports nothing from the package; drift.py:26 imports from .const.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/open_meteo.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-13 (low, hygiene) tests/wood_advisor.py: 2 of 27 comment units contradict the code (C1/C2)



- line 129 (`7dc0bdc253`): says "_force_float". Comment (129-131) says COP folds to 0.0 through wood_fuel's own _force_float; no such symbol exists in the repo (grep). raw_heat_prices (heat_price.py:188) returns None for COP <= 0.
- line 657 (`b42a6a53fe`): says "at the step's space draw alone". Comment (657-659) says derated at the step's space draw alone; space_heat_cops passes dhw_power_schedule as other_draws and _heat_cops adds it to the level wherever space draw > 0 (heat_price.py:146), so the derate uses the combined level.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/wood_advisor.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-14 (low, hygiene) learner_progress.py: 1 of 31 comment units contradict the code (C1/C2)



- line 65 (`ae9108dd77`): says "passed in by the coordinator". Docstring says LearnerInputs is passed in by the coordinator; it is built only inside learner_progress_view (lines 284, 322, 327, 334), and coordinator.py:5437 passes raw counts/freezes, never LearnerInputs.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb custom_components/heatpump_optimizer/learner_progress.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-15 (low, hygiene) learning_freeze.py: 1 of 49 comment units contradict the code (C1/C2)



- line 178 (`3d5bf3806b`): says "for every other kind". Says _unpumped holds the two space-pump reasons for every other kind; _unpumped (learning_freeze.py:206-208) returns them only for _PUMPED_KINDS (plus STORE when mixed), and the additive entries (179-180) refuse only DELIVERED_RATIO.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb custom_components/heatpump_optimizer/learning_freeze.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-16 (low, hygiene) legionella.py: 1 of 102 comment units contradict the code (C1/C2)



- line 1 (`35ae988431`): says "the three repair notices it raises". The guard raises unreachable, unverified, overdue, mode_blocked and switch-lost notices: more than three.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb custom_components/heatpump_optimizer/legionella.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-17 (low, hygiene) tests/ha_floor.py: 1 of 42 comment units contradict the code (C1/C2)



- line 260 (`313b2be555`): says "A chain one deeper". docstring says a chain one deeper (z.C.n) is kind X; code at 368-369 emits kind Y for len(rest)==2, and Y is not in the docstring

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/ha_floor.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-18 (low, hygiene) tests/harness.py: 1 of 100 comment units contradict the code (C1/C2)



- line 48 (`5a48f08779`): says "Read relative". comment says paths are read relative to the working directory; code joins _ROOT, which line 27 anchors to the file tree, not the cwd

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/harness.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-19 (low, hygiene) tests/harness_headers.py: 1 of 35 comment units contradict the code (C1/C2)



- line 1168 (`12953842a4`): says "and nothing else". comment (1168-1172) says run.sh exports PYTHONPATH=$PWD/tests/hastub and nothing else; tests/run.sh:103 exports $PWD/tests:$PWD/tests/hastub:${PYTHONPATH:-}, so the tests/ insert is present

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/harness_headers.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-20 (low, hygiene) hastub/components/ai_task.py: 1 of 2 comment units contradict the code (C1/C2)



- line 43 (`26f449b004`): says "each accepted call". docstring (43-46) says the returned list records each accepted call; code appends every call at line 52 before the entity-id and feature checks at 54-59 raise ServiceValidationError, so calls those checks reject are recorded

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/hastub/homeassistant/components/ai_task.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-21 (low, hygiene) hastub/components/sensor.py: 1 of 8 comment units contradict the code (C1/C2)



- line 103 (`b12352a8b3`): says "the floor `hacs.json` declares". docstring says the transcription is from HA 2025.2.0, 'the floor hacs.json declares'; hacs.json:3 declares 2025.6.0

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/hastub/homeassistant/components/sensor.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-22 (low, hygiene) hastub/helpers/entity.py: 1 of 8 comment units contradict the code (C1/C2)



- line 16 (`03af70b1ac`): says "the one member that is modelled". docstring says entity_category is 'the one member that is modelled here'; Entity also defines hass (:28), async_added_to_hass, async_on_remove and async_write_ha_state (:54)

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/hastub/homeassistant/helpers/entity.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-23 (low, hygiene) hastub/util/dt.py: 1 of 7 comment units contradict the code (C1/C2)



- line 73 (`4cc9930602`): says "both clocks are naive". comment says that under the default identity-timezone stub both clocks are naive; now() returns aware (dt.py:60, DEFAULT_TIME_ZONE is timezone.utc at dt.py:29) and utcnow() returns aware (dt.py:69)

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/hastub/homeassistant/util/dt.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-24 (low, hygiene) tests/layout.py: 1 of 39 comment units contradict the code (C1/C2)



- line 523 (`86ff58f612`): says "two-commit repo per case". docstring says a two-commit repo per case; code makes one repo for all cases (layout.py:589) with one commit "base" (597) and each case stages its change on the index (600-609), no second commit

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/layout.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-25 (low, hygiene) tests/optimality.py: 1 of 54 comment units contradict the code (C1/C2)



- line 297 (`f3315e5815`): says "0.84%". comment (line ~340s) says the bound is half the 1.687% gap, 0.84%; the check at line 399 uses 1.0 - 0.0103, i.e. 1.03%.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/optimality.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-26 (low, hygiene) tests/physics_metamorphic.py: 1 of 26 comment units contradict the code (C1/C2)



- line 1 (`5c0def29ef`): says "marked strict ``xfail``". Docstring line 19 says pre-existing flat-price defects are marked strict xfail; no xfail marker exists in the file (grep: only line 19), and the flat-price checks at 554-636 are plain rec.check calls.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/physics_metamorphic.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-27 (low, hygiene) tests/solar_alignment.py: 1 of 18 comment units contradict the code (C1/C2)



- line 82 (`0bbeda378a`): says "starting at the current hour". Comment says hourly forecast starts at the current hour; code (86) builds each datetime from midnight (78), i.e. from 00:00 of the day.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/solar_alignment.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-28 (low, hygiene) tests/validate.py: 1 of 16 comment units contradict the code (C1/C2)



- line 167 (`9846615f01`): says "Reported rather than asserted on". Comment (168) says reported rather than asserted on; lines 175-177 call issue() (plan chatters) when total_starts > N*DT, which asserts.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/validate.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-29 (low, hygiene) tests/worker_deadlines.py: 1 of 48 comment units contradict the code (C1/C2)



- line 774 (`442b76f066`): says "the replay and the sensor advisor catch it and log at DEBUG". Comment says replay and sensor advisor log timeouts at DEBUG; replay is wrapped by async_call_held (coordinator.py:2626) which calls log_held(...,True,...) at WARNING (log_latch.py:124). Only the sensor advisor logs DEBUG (coordinator.py:1572).

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb tests/worker_deadlines.py (in memory, rewords the quoted claims of this file, as the fix would)`, observed 0.

### D5-s9-30 (low, hygiene) 529 comment units in 25 files of the D5-s9 cells hold a sentence over 40 words (C5)

529 of the 4377 comment units of this seat hold a sentence of more than 40 words, which criterion C5 of D5-criteria.md refuses. It resembles D5-k3-128 and D5-k3-158, which name the class at tests/features.py and not these files.

Perturbation: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py --perturb-c5 (in memory, ends every sentence at 20 words)`, observed 0.

## Non-findings

- Every anchor of a row marked true stands in the code-only text of its window: 6240 of 6240 literals. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py`
- No unit is skipped and a planted comment is refused: unrowed=0 orphan=0 malformed=0 plant_refused=1, exit 0. `python3 tools/audit/text_ledger.py check --dim D5 dev/audit/rounds/round13/D5/s9/LEDGER.tsv --plant --seat D5-s9 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- known open D5-s9-01 still reproduces: 6 units of tests/entities.py still name paths the tree does not hold. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py`
- sensor.py defines _gaps, which the fixture comment at tests/entities.py:275 names: row tests/entities.py#d7935a2b5e true. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py`
- The pump switch of the anti-legionella guard is released, not driven, in observe mode, as its comment says: row custom_components/heatpump_optimizer/legionella.py#7c0dd3bc16 true. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s9/ledger_m4.py`

## Unfinished

- 196 units are rowed unverifiable: they rest on past events, measurements, or Home Assistant, GitHub, CPython and scipy behaviour that the repository does not hold.
- A true row says that one to three code literals chosen beside the comment stand, not that every sentence of a long unit was executed. A blind second reading of 342 units found 4 more false ones, now rowed false, so about 1 in 100 of the rows marked true that were read once may still be wrong.
- C3 (restatement), C4 (history over half) and the undefined-term half of C5 were judged by one reading only, with no executed check; no finding rests on them. Issue numbers were not resolved, as the seat reads no GitHub.

## Coverage

- D5.M1: universe 0, examined 0. `python3 tools/audit/text_ledger.py outline --seat D5-s9 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 | grep -P '\tdocument\t'`. 0 rows: the 80 files of this seat are code, none is a document. Every redispatched item of this step names documents or files outside these cells; the seats that hold them decide it.
- D5.M2: universe 0, examined 0. `python3 tools/audit/text_ledger.py outline --seat D5-s9 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 0 rows: the 80 files of this seat are code, none is a document. Every redispatched item of this step names documents or files outside these cells; the seats that hold them decide it.
- D5.M3: universe 0, examined 0. `python3 tools/audit/text_ledger.py units --dim D6 --seat D5-s9 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 | grep -P '^\S+\.(md|mdc|html)#'`. 0 rows: the 80 files of this seat are code, none is a document. The step reads the D6 units of the documents outline prints, and there are none; without that filter the command prints 9250 string literals of the test files, which are D6 material. Docstrings that explain a mechanism are rowed under D5.M4. Every redispatched item of this step names documents or files outside these cells; the seats that hold them decide it.
- D5.M4: universe 4377, examined 4377. `python3 tools/audit/text_ledger.py units --dim D5 --seat D5-s9 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. dev/audit/rounds/round13/D5/s9/LEDGER.tsv, text_ledger.py check --plant exit 0 (unrowed=0, orphan=0, malformed=0, plant_refused=1). 3678 true, 159 false (6 of them the dead paths of the open D5-s9-01 in the brief), 196 unverifiable, 344 no-claim. 6240 code literals re-run, all stand. Redispatched items not_reached name files of other seats.

## Lead

- tests/features.py:12879 names `single_valve_rates`, which no file defines.

## Harnesses

- `ledger_m4.py` (reads rows.jsonl, files.txt, codeview.py; writes LEDGER.tsv)
- `semantic.py`

## Exposure

The seat's own brief with the titles of the open D5 findings; comments in the 80 files cite earlier finding and issue numbers; dev/governance and dev/audit/README.md. No GitHub, no earlier round's report.
