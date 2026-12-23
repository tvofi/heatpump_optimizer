# D5-s9, round 12

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Cells: the four files of the seat's scope that changed since the intake baseline: `tests/entities.py`, `tests/nightly_ha.py`, `tests/plant_cells.py`, `tests/plants.py`.

## Method

- D5.M1 to D5.M3: `text_ledger.py outline --seat D5-s9` prints no row, so their universe is 0.
- D5.M4: `text_ledger.py units --dim D5` lists 2299 units. Each was read against the code by one of twelve parallel readers, who recorded up to three code anchors for it. `m4_semantic.py` runs the anchors on the files with comments and docstrings removed. The seat then read every row marked false or stale again and withdrew 43 (`adjudicated.json`).
- `m4_battery.py` checks that each cited path and name exists (C2) and counts sentences over 40 words (C5). It splits at `.`, `!`, `?`, `:` and `;`, so it undercounts.

## Results

| file | units | true | contradicted (C1) | unverifiable | no claim | missing names (C2) | over 40 words (C5) |
|---|---|---|---|---|---|---|---|
| `tests/entities.py` | 2058 | 1741 | 143 | 73 | 101 | 16 | 162 |
| `tests/nightly_ha.py` | 156 | 135 | 4 | 9 | 8 | 1 | 7 |
| `tests/plant_cells.py` | 3 | 2 | 0 | 0 | 1 | 0 | 0 |
| `tests/plants.py` | 82 | 67 | 2 | 1 | 12 | 0 | 2 |

`text_ledger.py check --plant` on `ledger.tsv`: unrowed 0, orphan 0, malformed 0, planted unit refused.

## Findings

### D5-s9-01: 143 comment units in tests/entities.py contradict the code they sit on

In tests/entities.py 143 of 2058 comment units state something the code contradicts; 16 units cite a path or name the baseline does not hold, and 162 units have a sentence over 40 words.

Checks were moved, inverted or widened and the comment above them was not. Examples: line 39107 says the disposition refusal can set the record job's status, and the check under it requires continue-on-error: true; line 23788 cites a pin on SEAT_AUTHOR_TOKEN that no code in the file carries; lines 20404, 20493 and 25810 name docs/HANDOVER.md where the check reads dev/programme/HANDOVER.md; line 6261 gives the Home Assistant floor as 2025.2.0 where hacs.json declares 2025.6.0; line 45477 gives six sites a shard and at most ten where the code has 5 and 12.

Perturbation: In the comment at line 20404 replace docs/HANDOVER.md with dev/programme/HANDOVER.md: the unit's id changes, so its stale row no longer matches a unit; m4_battery.py's c2_gone falls from 16 to 15 with it. Count 143 -> 142.

### D5-s9-02: 4 comment units in tests/nightly_ha.py contradict the code they sit on

In tests/nightly_ha.py 4 of 156 comment units state something the code contradicts; 7 units have a sentence over 40 words.

The module docstring says the lane is nightly only, though tests.yml also runs it for pull requests; line 158 says /opt/hpo holds only the driver and the seed, though the roster, ha_contract.py and hastub/ are copied there; option_resubmit's docstring says four pages save nothing, though it returns {} for five; line 3298 cites _publish_ecl110, which no production module defines.

Perturbation: Replace 'Four pages save nothing' with 'Five pages save nothing' in option_resubmit's docstring and _publish_ecl110 with the publishing function's name at line 3298. Count 4 -> 2.

### D5-s9-03: 2 comment units in tests/plants.py contradict the code they sit on

In tests/plants.py 2 of 82 comment units state something the code contradicts; 2 units have a sentence over 40 words.

Line 399 points at 'every order and whole-step case above', but those cases are in tests/features.py; line 987 says the winter_cold profile spans -17 to -3 degC, while tests/profiles.py builds it as -12 with a 4 degree swing.

Perturbation: In the docstring at line 987 write the profile's own span, -16 to -8 degC. Count 2 -> 1.

### The contradicted units

| line | unit | verdict | what the code does |
|---|---|---|---|
| 4682 | `tests/entities.py#e643393b4f` | false | Only three lists must be empty (stray, owners missing, stale dispositions) with dead False; the fourth field, hits, is normally non-empty (tests/entities.py:4696-4705). |
| 19655 | `tests/entities.py#a9b5962768` | false | An expired slot whose named process is alive is NOT reclaimed: only a dead pid or a pid-less legacy slot is freed (tests/gate_lock.py:698 _free_slot), and this function plants only a dead owner pid. |
| 20227 | `tests/entities.py#d24848f472` | stale | resource_r5.py no longer exists in the tree, so there is nothing for _d308_pairs (entities.py:20226) to re-derive from. |
| 20567 | `tests/entities.py#8ded6ecdc1` | stale | nightly_ha.py:544 is inside Checks.check; the log_file setting is at tests/nightly_ha.py:2865. |
| 36147 | `tests/entities.py#5f23238733` | false | The evaluator also accepts `!=`, `not`, commas, integers and `format()` (tests/entities.py:36156-36161), not only literals, ==, && and &#124;&#124;. |
| 223 | `tests/entities.py#5a9b3cb136` | stale | Three platforms declare 1 (climate, switch and datetime, tests/entities.py:240), not two, and no `_optimization_running` guard exists: the coordinator serialises solves through solve_gate (coordinator.py:3618). |
| 276 | `tests/entities.py#303305c5bf` | false | Only the month totals are set here (tests/entities.py:279); the counting-since date comes from DATA['energy_totals_counting_since']. |
| 742 | `tests/entities.py#b72f72b80e` | stale | The options menu has 29 pages now (README.md:1014 'menu of 29 pages'; the check compares it with len(_OPTION_PAGES), tests/entities.py:786), not 21. |
| 1487 | `tests/entities.py#ea29921a13` | stale | The License badge's link target is now absolute (README.md:14), so the '](LICENSE)' relative-link defect it calls still unfixed no longer exists. |
| 1665 | `tests/entities.py#31477e4410` | stale | The listed store files are compared with store.DOMAINS, not with the coordinator's own Store keys (tests/entities.py:1736-1743); the coordinator walk is only a subset control. |
| 1781 | `tests/entities.py#85d214eaf7` | stale | services.py registers ten admin actions and nine of them pass supports_response (services.py:1702-1830), not seven of eight. |
| 1790 | `tests/entities.py#66dd3cfa98` | false | The floor is 3.13 (README.md:198) but not every job runs on it: `fast`, arch-instrument and typing use 3.14 (.github/workflows/tests.yml:244, 562, 821). |
| 1877 | `tests/entities.py#0f47c13507` | stale | No widening check precedes this comment in tests/entities.py, and the register is no longer INERT: tests/closure.py only lists it in NEVER_WIDENED and this file now reads it. |
| 3197 | `tests/entities.py#0d803756a5` | false | The unsensed lower floor is not published as the ThermalState default: the check asserts it equals the indoor temperature (tests/entities.py:3211). |
| 3377 | `tests/entities.py#455e48debd` | stale | The untouched config flow now leaves hot water off (tests/entities.py:3542), so it no longer produces an install with 'hot water on with a 200 L tank'. |
| 3404 | `tests/entities.py#b81b7a3a85` | stale | An untouched flow stores the 200 L tank with hot water OFF, not on; the file asserts it at tests/entities.py:3538-3545. |
| 3454 | `tests/entities.py#4c0845ce32` | false | The first screen marks only name and weather entity vol.Required; the Tibber token is vol.Optional (config_flow.py:1216-1222). |
| 3928 | `tests/entities.py#781c6f9c06` | false | _P2_FENCED is not every fenced step: the coordinator also fences self._command_valve_target, async_publish_current_action and others (coordinator.py:7533-7538) that the set omits, and only listed steps are scanned (tests/entities.py:4159). |
| 4527 | `tests/entities.py#80bd54cfc5` | false | Two of the census entries point at this same script (tests/entities.py:4563 waits_for_evidence_value and :4567 dhw_window_flat_consumers), not at another script. |
| 4733 | `tests/entities.py#c52c87b8f1` | false | Not each fact gets a sibling plant: _P2_PLANTS covers only some registry facts (none for e.g. killed_worker_reap, planned_split, water_heat_capacity, evidence_cap) and the check iterates only _P2_PLANTS (tests/entities.py:4737-4836). |
| 4787 | `tests/entities.py#d4c1bc5eb1` | stale | The matcher now reads more than three spellings (literal comparison, literal parameter default, the constant's name, a module-level constant) and there are seven channel plants (tests/entities.py:4790-4798). |
| 5357 | `tests/entities.py#32561824f0` | false | EntryConfig does declare building keys: heated_area_m2 (CONF_HEATED_AREA) and upper_floor_area_ratio are parsed fields (custom_components/heatpump_optimizer/entry_config.py:310,327). |
| 5380 | `tests/entities.py#68716c623a` | false | services.py, listed in this set, reads loaded entries' stored configuration ({**entry.data, **entry.options} in _refuse_quiet_conflicts, services.py:455-458). |
| 6130 | `tests/entities.py#2f114fb390` | false | A 10 h old stamp is not older than every limit: pv_forecast_entities allows 1440 min and hybrid_source_cost 1560 min (const.py:1853,1959). |
| 6261 | `tests/entities.py#08bd646a97` | stale | hacs.json declares the floor 2025.6.0, not 2025.2.0 (hacs.json; tests/ha_floor_names.json tag 2025.6.0). |
| 8323 | `tests/entities.py#8f2d26cfde` | stale | The three keys do have slot rows now: the file asserts they are in ASSIGNABLE_KEYS and ASSIGNED_ONLY (tests/entities.py:8385-8390; setup_slots.py:206-210). |
| 8397 | `tests/entities.py#4f1d797109` | stale | The two water keys are card slots: the same file asserts they are topology slots in ASSIGNABLE_KEYS (tests/entities.py:8371-8376). |
| 8861 | `tests/entities.py#f140f6281d` | stale | The round trip sets and clears all nine pump-page entities (_sig_values: four signals, three pump-only, two temperatures), not four (tests/entities.py:8866-8876). |
| 8967 | `tests/entities.py#41fe01e895` | false | describe_setup drops slots whose place is absent or whose slot_driven gate is closed, so this configuration yields 31 of the 48 table slots, not every one (topology.py:1085-1088). |
| 9568 | `tests/entities.py#adad409f62` | stale | _numeric_samples has no isinstance filter; it drops holes with `_as_float(value) is not None` (sensor.py:2862). |
| 9857 | `tests/entities.py#fa9d7d001f` | false | rank_sensor_gaps prices the absence of UNconfigured slots; a configured slot ranks 0.0 (topology.py:1412-1434). |
| 10949 | `tests/entities.py#a19ca8c1f4` | stale | No errors.setdefault appears above in this test file; the composition is `shown.setdefault` in config_flow.py:875. |
| 10989 | `tests/entities.py#a67e62d77f` | stale | Only four of the ten derived keys are on the expert (thermal_model) page; the two-zone ones are rows of the separate thermal_model_zones page (config_flow.py:1795-1801). |
| 11107 | `tests/entities.py#8044df7663` | stale | _CATALOGUES holds strings.json plus one translation per shipped language, seven files, not three (tests/entities.py:11110-11116). |
| 11182 | `tests/entities.py#5f23c8b126` | stale | Six of the ten derived keys are not on the expert page: they are rows of the thermal_model_zones ('Two-zone model') page (config_flow.py:1795-1801). |
| 11280 | `tests/entities.py#dee2b341c4` | false | A double-escaped sequence loads as the six characters backslash-u-0-0-b-0, which is what the regex matches; the comment displays a single degree sign as the 'six literal characters' (tests/entities.py:11282-11287). |
| 11374 | `tests/entities.py#41126891d2` | false | Not every rule reads every surface: placeholder drift and title case read only the JSON catalogues, never the card STRINGS, services.yaml or blueprints (tests/entities.py:11423, 11508-11510). |
| 11782 | `tests/entities.py#97c37464c1` | stale | The key-identity check compares strings.json with every shipped translation (six, listed from the translations directory), seven files, not three (tests/entities.py:11242-11249). |
| 12254 | `tests/entities.py#4b9ebec426` | false | A new number field need not be named: _ss_findings only checks that the mapped fields still exist, and an unmapped, non-exempt field gets the bounds probe then `continue` with no finding (tests/entities.py:12281-12298). |
| 12819 | `tests/entities.py#b648c640f0` | false | The walk never asks a coordinator: it calls comfort_band.violations directly with an empty config, and the FakeCoordinator it builds is unused (tests/entities.py:12822-12838). |
| 12839 | `tests/entities.py#5b35cdbd48` | false | Overrides are not the learner's only evidence about comfort_weight: quiet periods are recorded too, via record_quiet_period (coordinator.py:10722). |
| 14215 | `tests/entities.py#c2729f6ccf` | stale | An entity in the population may also take sensor._MixingValveGate, a third accepted gate the sentence omits (tests/entities.py:14265). |
| 14501 | `tests/entities.py#820c8afb36` | stale | The coordinator builds the plan dicts near coordinator.py:4975-5000, not ~2470, which is now the solve-bundle and tariff-field code. |
| 15182 | `tests/entities.py#1ade3c4e05` | false | The sensor's state has five literal values, not four: no forecast, solar_anticipation, pre_heating, normal and unknown (sensor.py:1397-1414). |
| 15261 | `tests/entities.py#93c2f80f27` | stale | Both plan states now share ten keys (sensor_advisor and wood_fuel were added), not eight, and no check at line 751 reads dhw_windows_spec (it is at tests/entities.py:2448-2490). |
| 15398 | `tests/entities.py#3dd4ae73cb` | stale | Six translation files ship (da, de, en, fi, nb, sv), all loaded over SHIPPED_LANGS, not the three files named (tests/entities.py:11212). |
| 15495 | `tests/entities.py#fb5c6bb499` | stale | D8-s2-02 later changed the entity id: it is now heat_pump_optimizer_lifetime_cost_total_heating (tests/entities.py:15857). |
| 15540 | `tests/entities.py#b80f921ceb` | stale | The contiguity check runs over every language in SHIPPED_LANGS with six collations, not only English and Swedish (tests/entities.py:15571-15666). |
| 15657 | `tests/entities.py#6e8eb2634a` | stale | The check now pins every family in all six shipped languages, not 'both' (tests/entities.py:15666). |
| 15707 | `tests/entities.py#752fbe8126` | stale | Ids are no longer exactly the v4.x ones: #1227, #1333 and D8-s2-02 moved several for new installs, and this check only tests the prefix and translation-key suffix (tests/entities.py:15716-15724). |
| 15758 | `tests/entities.py#2438fbdff4` | stale | Several of the pinned slugs are post-v5.0.0 (plan_* from #1227/#1333), not pre-v5.0.0 ones (tests/entities.py:15760-15777). |
| 15978 | `tests/entities.py#bad8f58bd4` | stale | The loops read every translated language's catalogue (_tr_entities over TRANSLATED_LANGS), not only sv.json (tests/entities.py:16012-16033). |
| 16287 | `tests/entities.py#980eb94a51` | stale | The check covers six platforms (sensor, binary_sensor, button, switch, datetime, climate), not four (tests/entities.py:15364-15371). |
| 16548 | `tests/entities.py#26d2dcc2a6` | false | No fields are supplied at all: the schema is called with an empty dict (tests/entities.py:16550). |
| 17359 | `tests/entities.py#6a446fcb8f` | stale | The helper is settings_index.translated_menu; no _translated_menu exists (settings_index.py:145). |
| 17395 | `tests/entities.py#2b30979572` | stale | The loop checks strings.json plus all six translation files, not three files (tests/entities.py:11212, 17404). |
| 18255 | `tests/entities.py#ef341a3dc9` | stale | The check pins three config-flow forms (zones, thermal_model_zones, building_preset; four field slots), not two (tests/entities.py:18308-18321). |
| 19498 | `tests/entities.py#df84c4e545` | false | run.sh leases more than stress.py exclusively: gate_lock.MACHINE_MEASURING is (tests/stress.py, tests/harness_headers.py) (tests/gate_lock.py needs_lease), and run.sh:390 leased() sends slot scripts to the pool. |
| 20206 | `tests/entities.py#64db96ee65` | stale | The cited source dev/audit/rounds/round5/D3/resource_r5.py is not in the tree (round5 has no D3 directory); the pair predicate lives only in entities.py:20226 _d308_pairs. |
| 20389 | `tests/entities.py#fd1f92c5d6` | false | The four places are not exclusive and the check does not test exclusivity: orphan_files (tests/closure.py:1293) only reports files in none of them, and gate files such as .github/workflows/nightly.yml also sit in recorded closures. |
| 20404 | `tests/entities.py#bb90e480be` | stale | CLAUDE.md has no 'One living handover' section (it is in dev/governance/rules/writing-for-agents.md:43) and the handover the check reads is dev/programme/HANDOVER.md, not docs/HANDOVER.md (entities.py:20425). |
| 20493 | `tests/entities.py#4619f978a1` | stale | The handover check the comment points to reads dev/programme/HANDOVER.md, not docs/HANDOVER.md (entities.py:20425); nightly_ha.py stays on NOT_A_TEST and is imported here. |
| 20517 | `tests/entities.py#04fa801df2` | stale | The cited contract tools/audit/briefs/fixer.md is gone; step 11 is in dev/governance/roles/fixer.md:151. |
| 22921 | `tests/entities.py#99fc8ad8f8` | false | The reword is planted inside the probe window, not after it (entities.py:22966 _nightly_window(_nightly_reword)), and it keeps the leading phrase, cutting the text after ', line 56:' (entities.py:20842). |
| 23191 | `tests/entities.py#12cbcc8e12` | stale | The script is tools/pr/preflight.sh (entities.py:23200), not tools/audit/preflight.sh, so the INERT tools/audit/ rationale no longer applies to it. |
| 23771 | `tests/entities.py#d033cdada1` | false | tests.yml is no longer the only workflow that acts as a gate file: GATE_FILES also lists ci.yml, gate-sweep.yml and nightly.yml (tests/closure.py:539-556). |
| 23788 | `tests/entities.py#42dee0417f` | false | There is no 'ledger-lane pin' requiring SEAT_AUTHOR_TOKEN in no workflow file: entities.py code never mentions SEAT_AUTHOR_TOKEN (only this comment does). |
| 23884 | `tests/entities.py#26d3bfbc39` | false | stamp.py is not loaded above this block: its spec_from_file_location load is at entities.py:29124, below. |
| 23900 | `tests/entities.py#34e1c3d078` | false | There is no stamp.py load above; it is at entities.py:29124, below this line. |
| 24649 | `tests/entities.py#68d8f3a6ce` | false | The property is asserted only over _NON_GATE_WORKFLOWS plus governance.yml and release.yml, not every non-gate workflow: e.g. pages.yml, main-cancel.yml and arch-score.yml are not in the loop (entities.py:23803, 24671). |
| 25389 | `tests/entities.py#6d508158fd` | false | The second log is no longer a46a91c's quiet INERT READS run: _AF8_NULL_LOG is now #1864's log and is asserted to redden as skip-manual-repair-owed (tests/entities.py:25416-25450). |
| 25671 | `tests/entities.py#52c1242281` | stale | The merge train's batch proof dispatches ci.yml with -f recheck=true (tools/audit/seat/merge_train.py:1629); tests.yml is workflow_call only and is called by it. |
| 25810 | `tests/entities.py#72f83a5609` | stale | Only ci.yml is dispatched, from its own step after the approve step (not Tests, Hassfest, Validate and CodeQL from the push step), so governance is no longer refused a dispatch (tests/entities.py:25834-25835; tests.yml 'Dispatch the umbrella when no held run was approved'). |
| 25983 | `tests/entities.py#4ea7027b19` | stale | codeql.yml now has a second paths-ignore entry on every run, tests/features.py, which parses and is excluded from the node --check rule (tests/entities.py:26005-26006). |
| 25994 | `tests/entities.py#3538bcfc91` | false | The full-run list is not workflow scripts only: it also holds tests/features.py (tests/entities.py:26004, 26022). |
| 26121 | `tests/entities.py#b78c1d9e3f` | false | The typing job does not install nothing: it builds a venv and pip-installs tests/requirements-typing.txt (.github/workflows/tests.yml, typing job 'Install the pinned toolchain'). |
| 26502 | `tests/entities.py#04a7dbde00` | stale | run.sh does not skip env_drift entirely when the ref is unreachable: it always runs env_drift.py --claims-only (tests/run.sh:595), which calls claim_version_error first; only the capture comparison is skipped. |
| 26644 | `tests/entities.py#67c56f3cb0` | stale | The inherited-claims rule runs via check_claims_hygiene before any baseline worktree is built, and also under --claims-only, not only in --all mode (tests/env_drift.py:3004, 3052-3060). |
| 27257 | `tests/entities.py#3baeb21fa6` | stale | closures-autofix dispatches ci.yml with -f pr and -f base and no recheck (tests.yml 'Dispatch the umbrella when no held run was approved'); tests.yml is workflow_call only and has no recheck dispatch arm of its own. |
| 27924 | `tests/entities.py#e70977b867` | stale | The ledger driver now covers more than three measured JSON ledgers: .gitattributes also routes closures_recorded/**, bugclasses.json, case_closures.json and the D6 claims files to ledgermerge. |
| 28689 | `tests/entities.py#971d37cd1a` | stale | dev/programme/HANDOVER.md has no 'trap 11'; its traps section is not numbered (the shallow-clone trap is an unnumbered bullet). |
| 29111 | `tests/entities.py#4c363624ef` | stale | tests/entities.py is about 50,700 lines, not ~7000. |
| 29704 | `tests/entities.py#e03cc4085b` | false | The second screen (user_sensors) offers only sensor pickers; target_temp is asked on the temperature step (custom_components/heatpump_optimizer/config_flow.py:1251-1305, 3020-3045). |
| 30572 | `tests/entities.py#4f74b8c5b2` | false | The first run in the payload is two steps (2.0, 1.5), not three, followed by one idle and one trailing step (tests/entities.py:30566-30571). |
| 30713 | `tests/entities.py#6cbdc849e5` | false | There are five named producers (get_current_action, _idle_action, _fixed_mode_action, _run_system_identification, override_action), not four (tests/entities.py:30720-30725). |
| 31031 | `tests/entities.py#c790581f9a` | stale | The loop checks strings.json plus five translations (da, de, fi, nb, sv), not three files (tests/entities.py:31033-31048, 15419-15422). |
| 31055 | `tests/entities.py#5f5a04d8cc` | false | _solver_status's docstring says the ABNORMAL line-search abort "fires routinely" and is then classed optimal, not that the suboptimal branch fires routinely (custom_components/heatpump_optimizer/optimizer.py:3112-3126). |
| 31078 | `tests/entities.py#229843cc59` | stale | icons.json already carries state variants for the three sensors; the checks right below require them (tests/entities.py:31122-31142). |
| 31098 | `tests/entities.py#a760ecc831` | false | The worse-than-start path is the exceptional one; per _solver_status the routine ABNORMAL abort returns "optimal" (custom_components/heatpump_optimizer/optimizer.py:3112-3126). |
| 31111 | `tests/entities.py#c383e12a73` | stale | sensor.py now has six ENUM sensors (also DutyStep, HybridSource, ModelStatus), not the three in _ENUM_SENSORS (sensor.py:971-1009, 2072). |
| 31477 | `tests/entities.py#82f9566e20` | stale | The derivation reaches eleven names (also _fixed_mode_action, override_action, adopt_action, _cut_action, _init_runtime_state and others), not five (computed from tests/entities.py:31430-31475 over the package). |
| 31782 | `tests/entities.py#8977db8129` | stale | The classifier now has more than four states (FAILED, PASSED, RUNNING, ABSENT, NEW, plus UNREADABLE) (tests/nightly_status.py:220-225). |
| 32025 | `tests/entities.py#88ffab1b1a` | stale | nightly.yml has no `fast` job and tests.yml has no schedule, so `fast` is not a schedule-skipped lane (.github/workflows/nightly.yml, tests/entities.py:31954). |
| 32760 | `tests/entities.py#960b8813f6` | stale | Row files live at dev/programme/delivery/<N>.md, not docs/delivery/ (tests/delivery_status.py:593, tools/policy/policy_lint.mjs:2011). |
| 33218 | `tests/entities.py#9fc5139099` | false | Exactly two jobs override the floor (pr-contract, record), not three, and there is no publishing lane (tests/entities.py:33238-33243). |
| 33444 | `tests/entities.py#60f1db6d5c` | stale | CLAUDE.md no longer calls any red-check trigger "enforced"; the word does not appear in it. |
| 33541 | `tests/entities.py#f767e7fc54` | stale | The listing now pipes gh_read_run.py's `gh api --jq` output through sort into /tmp/pr-reds-api.txt and then builds /tmp/pr-reds.txt with `sort -u` over that and /tmp/pr-alerts.txt, with no `jq ... > /tmp/pr-reds.txt` pipeline (.github/workflows/pr-contract.yml, step 'List the red checks'). |
| 33797 | `tests/entities.py#8af5e9e93d` | stale | The record-autofix job that runs record_row.py is in .github/workflows/nightly.yml, not tests.yml (tests/entities.py:34119 reads it from _NIGHTLY_YML), and rows now live in dev/programme/delivery/. |
| 33961 | `tests/entities.py#00d632db01` | stale | The generator's write surface is dev/programme/delivery/<N>.md (tools/audit/seat/record_row.py:102 ROW_PATH; tests/entities.py:33990 asserts it), not docs/delivery/<N>.md. |
| 34106 | `tests/entities.py#5fb31eb1d1` | stale | The pinned write set is `git add dev/programme/delivery` (derived from _rr.row_path) and the comment goes to issues/$RECORD_ISSUE, with `issues/201/comments` required absent (tests/entities.py:34128, 34424-34425). |
| 35468 | `tests/entities.py#0e0107d221` | stale | autofixCommit also accepts a two-parent `ci: merge main` commit in the chain, and `mayAdd` messages may add files under their directories, so 'one parent, only modifications' no longer holds for every commit (tools/policy/policy_lint.mjs:6985, 7004-7014). |
| 35804 | `tests/entities.py#a96f7638ab` | stale | Only two jobs override the floor now (pr-contract and record; card C5 deleted the publishing lane), so record is not 'one of the three overrides' and there is no publishing-lane pin above (tests/entities.py:33240-33242). |
| 35814 | `tests/entities.py#ac09b39f56` | stale | There are no 'two publishing-lane pins above': the publishing lane was deleted (card C5), leaving the two-job override set and the pr-contract permissions pin (tests/entities.py:33240-33242). |
| 35833 | `tests/entities.py#d069340d66` | false | The disposition refusal carries `continue-on-error: true` (.github/workflows/governance.yml:2258) and cannot redden the job; the 'pin below' asserts exactly that (tests/entities.py:39120-39122). |
| 35860 | `tests/entities.py#41ea99f5f5` | stale | The disposition refusal is `continue-on-error: true`, so it no longer fails the job and later steps without `if:` would not be skipped by it (.github/workflows/governance.yml:2258; tests/entities.py:39120-39122). |
| 35975 | `tests/entities.py#1c4ac51087` | stale | The only workflow listing `edited` is ci.yml, whose 13 jobs the check lists; pr-contract.yml is workflow_call only, so 'every such file defines exactly one job, pr-contract' is false (tests/entities.py:36004-36016). |
| 36122 | `tests/entities.py#de085e248a` | false | pr-contract.yml is a workflow_call callee with no concurrency and no `serialised` route exists (_CC_TWIN_ROUTE names only ci.yml), and ci.yml's `per-run` group does share and cancel: synchronize pushes use CI-pr-<n> with cancel-in-progress (.github/workflows/ci.yml concurrency). |
| 36183 | `tests/entities.py#fa2b921b62` | false | ci.yml puts a PR's synchronize runs in the shared group CI-pr-<number>; only other events get a run-id group (.github/workflows/ci.yml concurrency). |
| 36488 | `tests/entities.py#e179d71013` | stale | The autofix jobs dispatch ci.yml (not Tests) with `-f pr= -f base=`, and the merge train dispatches ci.yml with `-f recheck=true` (.github/workflows/tests.yml:2818; tools/audit/seat/merge_train.py:1629). |
| 36905 | `tests/entities.py#54c8735d32` | false | The `if:` replacement is a no-op: the D-5 step reads `if: github.event_name == 'push' && steps.standin.outputs.ok != 'true'`, so the string `== 'push'\n` is absent and only the restore is undone; the refusal comes from the stand-in step (.github/workflows/codeql.yml:274; tests/entities.py:36908). |
| 37031 | `tests/entities.py#59050a1e89` | stale | policy_lint.mjs reads stamp.py as text at line 5064, not :4780. |
| 38173 | `tests/entities.py#2fac5d1c90` | false | _CFR_QUOTE is a string literal typed in tests/entities.py:38176 and only checked for presence in the workflow's record job; it is not read out of the workflow. |
| 38326 | `tests/entities.py#8617c07705` | stale | The exclusion artifact is at dev/governance/config/cfr_exclusions.json (tests/entities.py:38168), not .claude/workflows/cfr_exclusions.json. |
| 38395 | `tests/entities.py#3ec4cdad81` | false | The merge-keyed 0.226 and head-keyed 0.129 differ by 0.097, which is 3 of 31 merges and not the 4/31 the comment says lies between them (tests/entities.py:38461-38466; the same comment later gives 0.097). |
| 39107 | `tests/entities.py#f27fec92a9` | false | The check asserts the refusing step does carry continue-on-error: true, so the disposition refusal cannot set the record job's status (tests/entities.py:39120-39122, owner card C5), the opposite of the header. |
| 39244 | `tests/entities.py#27edbe6319` | stale | The check pins only the old pathspec '.claude/workflows/*.mjs' (tests/entities.py:39274); policy_lint.mjs and the other graders now live in tools/policy/ (.github/workflows/governance.yml restore step, 'tools/policy/*.mjs'), so dropping the token that names them would not fail this check. |
| 40080 | `tests/entities.py#e8dd8f0424` | stale | mutation-nightly is defined in .github/workflows/nightly.yml:129, not tests.yml, and REQUIRED_LANES is pinned to nightly.yml's lanes (tests/entities.py:31957). |
| 40423 | `tests/entities.py#332a1c30e9` | false | No check in entities.py reads env_drift.py's source for printed forms: the check below drives verdict_form_problems over synthetic drivers only (tests/entities.py:40473-40500), and the real drivers are checked by mutation_table.py main() at run time. |
| 42116 | `tests/entities.py#1a3bfe6d51` | false | Not every dispatch of nightly.yml reaches them: both jobs' `if:` carry `inputs.lanes != 'beat'` (.github/workflows/nightly.yml:270,339,473), so a lanes=beat dispatch reaches neither; the test only evaluates inputs.lanes="all". |
| 42240 | `tests/entities.py#dde274a5a3` | stale | The #1218 block no longer pins full-package closure to the deployment-shape lane alone: it admits tests/arch_score_head.py and tests/entities.py too, so this script's measured closure already is the whole package (tests/entities.py:20250-20262). |
| 42292 | `tests/entities.py#aedd6f7bdb` | stale | The commit sent may also modify tests/mutation_survivors.json, not killed_by rows only: drain_push_problems admits adds under DRAIN_ROWS plus a modification of SURVIVORS_REL (tests/mutation_table.py:2082-2092) and the push step stages both. |
| 42833 | `tests/entities.py#362d9656b5` | stale | Triage marks are not keyed like the recorded survivor table: marks use the content anchor ledger_key (`FILE:SCOPE KIND DIGEST`), while the table's survivor_lines use triage_key `FILE:LINE KIND` (tests/mutation_table.py:565-571,649,5045). |
| 42901 | `tests/entities.py#308f0bd72a` | stale | The required key form is `FILE:SCOPE KIND DIGEST[#N]`, not `FILE:LINE KIND` (tests/mutation_table.py:559-561,721-723); a FILE:LINE KIND key would itself be refused. |
| 43244 | `tests/entities.py#ccf9aca7fd` | stale | selftest_wiring.py now scans every self-testing file under tools/, not tools/audit/seat/ only (tools/audit/seat/selftest_wiring.py:48,60-64); it still does not cover tests/. |
| 43849 | `tests/entities.py#69f62e0db8` | stale | More than four checks go through _mut_refuse/_mut_baseline: six follow (pull-request scope, names the script, names each check, no-FAIL-line reason, nightly refusal, green baseline; tests/entities.py:43865-43926). |
| 44088 | `tests/entities.py#b10d2edd58` | stale | gate-scoping.md no longer says 'every other script runs unleased' and gives harness_headers.py the exclusive lease too (dev/governance/rules/gate-scoping.md:21-22, tests/gate_lock.py MACHINE_MEASURING); only mutation_table's own LEASED is stress.py alone. |
| 44572 | `tests/entities.py#9867e9dad0` | stale | env_drift.py's committed recording is 1.0 s (tests/closures_recorded/tests/env_drift.py.json), not 0.9 s; the floor-bound conclusion still holds. |
| 44936 | `tests/entities.py#3ee6d6c847` | false | mutation-ledger-plan passes --budget-minutes 200 under timeout-minutes: 150 (.github/workflows/nightly.yml:273,304); there the budget only sizes the shards (deadline is None under --make-plan, tests/mutation_table.py:4409). |
| 45166 | `tests/entities.py#a39e0f3cce` | false | Completion order is not the inverse of driver order: the list is a, features, b, env_drift with costs 10/500/40/90, so completion is a, b, env_drift, features (tests/entities.py:45172-45175). |
| 45477 | `tests/entities.py#116e557f8e` | stale | Five sites a shard and at most twelve shards, not six and ten (tests/mutation_table.py:1096; the check expects [1,1,2,2,12,12]). |
| 45618 | `tests/entities.py#e1aa2a380c` | stale | sampled_pool no longer leaves triaged sites out: a triaged site is still driven by every driver except TRIAGE_JUDGE (tests/entities.py) and is dropped only if that was its sole driver (tests/mutation_table.py:3652-3686). |
| 45813 | `tests/entities.py#46b8da37c7` | false | _mut_anchor also replaces mutation_table.load_budgets and load_closures (tests/entities.py:45896-45903), not only the worktree builder and the driver runner. |
| 46170 | `tests/entities.py#8132c0465c` | false | The census also counts finite_float() calls, not only float() and _as_float() (tests/entities.py:46258). |
| 46309 | `tests/entities.py#d2520b76eb` | false | Only the const symbol is checked through an import; the optimizer checks are substring tests that optimizer.py's own comment at line 6528 satisfies, so renaming min_electrical_power on the model would not fail them. |
| 46673 | `tests/entities.py#5fc98ed67a` | stale | The judge brief is dev/governance/roles/judge.md and the wave-script check is tools/policy/check-wave-script.mjs; neither tools/audit/briefs/judge.md nor .claude/workflows/check-wave-script.mjs exists. |
| 46925 | `tests/entities.py#9c977f9e4e` | stale | diagnostics.py has no private coordinator reads left: it is in _EGB6_COLLABORATORS and the scan must find none (tests/entities.py:47098-47109). |
| 47111 | `tests/entities.py#01974bf25f` | false | The planted text holds two in-place writes (coord._current_action and coordinator._skip_solve_once), one snapshot read and one getattr fallback, four hits in all (tests/entities.py:47115-47120). |
| 47848 | `tests/entities.py#ca54c1a0b9` | stale | tests/open_meteo.py loads const, drift and replay_doc before open_meteo (tests/open_meteo.py:87), not const.py alone. |
| 48411 | `tests/entities.py#9401bcd06e` | stale | There is no vetting of imports: door.py's marshal, code and runpy imports are not refused (tests/entities.py:48417-48424, 48460); only text that names a logger is. |
| 48427 | `tests/entities.py#0d9f61b476` | stale | rebound.py, which rebinds re by a parameter and calls another object's compile, is not refused: it is absent from the expected refusals (tests/entities.py:48429, 48460). |
| 48432 | `tests/entities.py#e4167e1a76` | stale | The barrier has no vetted roots any more; hints.py, evalstr.py, fwdref.py and pickled.py are refused for the logger-naming text, whatever module runs it (tests/entities.py:48060-48067 docstring payload rule, 48433-48440). |
| 48456 | `tests/entities.py#f46a21aaf5` | false | bfrom.py is refused: the expected set holds ('bfrom.py', '"_LOGGER.error('x')"') because its run() string names a logger (tests/entities.py:48541). |
| 49992 | `tests/entities.py#ac900ccf51` | stale | dev/audit/harnesses/r11_confounded_learner_census.py is not in the tree, so nothing there execs this block. |
| 2 | `tests/nightly_ha.py#5efd03d5e8` | false | The lane also runs on pull requests (.github/workflows/tests.yml:1485), so not 'nightly only'; the form count comes from _MENU_NODES with many submenus, not '_OPTION_PAGES plus the two menus' (tests/nightly_ha.py:1065-1075); the container mounts more than 'two' driver files (tests/nightly_ha.py:3478-3492). |
| 1293 | `tests/nightly_ha.py#cd32fe5473` | false | Five pages return {} from option_resubmit (setup_overview, factory_reset, find_setting, all_settings and assistant), not four (tests/nightly_ha.py:1306). |
| 158 | `tests/nightly_ha.py#f8367e00c8` | false | /opt/hpo also holds nightly_a3_roster.json, ha_contract.py, hastub/ and (heartbeat boot) py-spy (tests/nightly_ha.py:3484-3492). |
| 3298 | `tests/nightly_ha.py#d02b7a1649` | stale | No _publish_ecl110 exists; the displace goes through coordinator.async_publish_ecl110_command to heat_curve.publish (custom_components/heatpump_optimizer/heat_curve.py:290), which does not return early on empty topics. |
| 987 | `tests/plants.py#e1db85a908` | false | The winter_cold profile spans -16 to -8 degC (tests/profiles.py:83), not -17 to -3; those are the temperatures the fixture observes (tests/plants.py:990). |
| 399 | `tests/plants.py#7f2d6ee55e` | stale | There are no order or whole-step cases above in tests/plants.py; the leg_ends check and its cases are in tests/features.py:93330-93348. |

### Units citing a missing path or name

- `tests/entities.py#04fa801df2`
- `tests/entities.py#12cbcc8e12`
- `tests/entities.py#27edbe6319`
- `tests/entities.py#4619f978a1`
- `tests/entities.py#5a9b3cb136`
- `tests/entities.py#5fc98ed67a`
- `tests/entities.py#64db96ee65`
- `tests/entities.py#72f83a5609`
- `tests/entities.py#8617c07705`
- `tests/entities.py#a4c65e850a`
- `tests/entities.py#a532bf50ab`
- `tests/entities.py#ac900ccf51`
- `tests/entities.py#bb90e480be`
- `tests/entities.py#bbfde7788c`
- `tests/entities.py#d24848f472`
- `tests/entities.py#f27fec92a9`
- `tests/nightly_ha.py#d02b7a1649`

## Non-findings

- No comment unit of tests/plant_cells.py is contradicted, cites a missing name or has a sentence over 40 words: 0 of 3 units (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s9/m4_semantic.py; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s9/m4_battery.py --repo <clone>`).
- The units rowed true hold on their anchors: 1945 units true, 0 failed anchors (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s9/m4_semantic.py`).
- Restatement (C3) and history over reason (C4) are rare: read over all 2299 units, not executed: 9 units flagged C3 and 1 flagged C4, all short labels or helper docstrings; not raised (`grep -hcE '"c3": true|"c4": true' dev/audit/rounds/round12/D5/s9/rows/*.jsonl`).
- Units first read as false and withdrawn on a second reading: 43 units moved to unverifiable (`cat dev/audit/rounds/round12/D5/s9/adjudicated.json`).
- Most names no code holds belong to other projects, to scratch files a check writes, or to quoted history: 78 units flagged, 17 left after reading each (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s9/m4_battery.py --repo <clone>`).

## Leads

- D3-s3, `tests/entities.py`, `_PRW_D5`: The null control says it undoes both the push-only if: and the base restore of codeql.yml's D-5 step. Its first replace matches nothing, because that if: line continues with && steps.standin.outputs.ok != 'true', so only the restore is undone.
- D3-s3, `tests/entities.py`, `_ss_findings`: The comment at line 12254 says a new simulate_plan number field must be dispositioned by name. The function takes the else branch for an unmapped, non-exempt field and reports nothing.
- D3-s3, `tests/entities.py`, `_optimizer_src`: The comment at line 46309 says renaming either symbol re-breaks the check. The optimizer half is a substring test that a comment in optimizer.py satisfies.
- unknown, `custom_components/heatpump_optimizer/topology.py`, `rank_sensor_advisor`: Its docstring says the gap ranking prices what the configured sensors' absence costs; rank_sensor_gaps gives a configured slot 0.0 and prices the unconfigured ones.

## Unfinished

- D5.M1: Handed-over items C1 and C202 concern docs/, outside this round's four files.
- D5.M3: Handed-over items C2, C3, C201, C205, C208 and C210 concern documents or modules outside this round's four files, or groups that reach past them.
- D5.M4: 83 units (not_reached) are rowed unverifiable: they rest on history, a runtime measurement, an outside fact, or a wording no executed check settles.
- D5.M4: C1 was executed as one to three code anchors a unit, chosen by reading the code; a true row says those anchors hold, not that every sentence of a long unit was executed. The suites themselves were not run.
- D5.M4: C5's undefined-term half was not judged, and issue numbers were not resolved, since the seat has no GitHub access. C3 and C4 were judged by reading only, with no executed criterion.
- D5.M4: Every other handed-over D5.M4 item is outside this round's four files; C209 is done for tests/entities.py and tests/nightly_ha.py only.

## Exposure

Comments in the four files cite issue numbers and finding ids of earlier rounds. The task text listed the items the round before left. No register, issue, pull request or other seat's return was read.

## Harnesses

- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s9/m4_semantic.py`
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s9/m4_battery.py --repo <a clone holding the baseline>`
