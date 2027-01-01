# D6-s1, round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Files: README.md, docs/configuration.md, RELEASE_NOTES.md, ROADMAP.md, DISCLAIMER.md, topology.py, docs.css, build_docs.mjs. Two sessions; this report holds both.

## How the claims were settled

4457 units, 3577 claims: **985 by a run, 2548 by reading the named lines, 44 unverifiable**. 49 claims are false.

| file | run | read | unverifiable | false |
|---|---|---|---|---|
| DISCLAIMER.md | 3 | 9 | 5 | 0 |
| README.md | 66 | 492 | 8 | 10 |
| RELEASE_NOTES.md | 89 | 667 | 25 | 9 |
| ROADMAP.md | 3 | 3 | 3 | 1 |
| custom_components/heatpump_optimizer/topology.py | 693 | 32 | 0 | 11 |
| docs/configuration.md | 131 | 1330 | 3 | 18 |
| tools/site/build_docs.mjs | 0 | 15 | 0 | 0 |

A `run:` row was decided by a harness or a command that computes the value. A `read:` row was decided by reading the code lines in its command; nothing was driven, so it shows what the code says, not what an install does. For RELEASE_NOTES.md the lines are mostly those of the release's own tag, in its code or in the suite check that drives the behaviour (the suites of old tags were read, not run), and a sentence with several clauses counts as read where its deciding clause was found. About 400 of those rows are one-line bullets on a merge: for each, the lines of the merge's own diff nearest to the bullet were read, which shows that the change was made, not that it has the effect. In topology.py the runs render every sentence on 3,948 configurations and show that it appears where its condition holds; what a sentence then says about the model was read in the code. An unverifiable row names its obstacle. The first session had marked 2,679 rows true from a shared word; those verdicts were dropped and each row was judged again. `build_ledger.py` now folds only the two verdict files, `judged.tsv` and `part2.tsv`.

## Findings

### D6-s1-01 (low) README.md: 9 statements the code contradicts

9 statements of README.md (learners said to run by default, two retired repair notices, a read-only set-up check, the disinfection target, six entities, a retry on every update, the order of the Quick setup screens) differ from what production does.

- Measured: 5 with `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/doc_probes.py`; with doc_probes.py --perturb cycle_above makes a cycle write the disinfection temperature alone: 4.
- README.md#b6724fac8e, line 57: Solar-aperture and internal-gains learning are off until switched on under Advanced learning features. (run: learners: solar aperture and internal gains learning off on a default install)
- README.md#4c15fe28c4, line 57: The comfort preference and the heat-curve correction are learned only after their options are switched on. (run: learners: comfort-preference and heat-curve learning off on a default install)
- README.md#81184b8af4, line 393: Quick setup opens the heat pump device page first and asks the house questions after it (run: quick_first: the first screen after choosing Quick setup is device_prefill, and the house questions follow it; the other arrows follow config_flow.py:3029-3106 and 3185-3262)
- README.md#a8a84dafa7, line 636: Eight more are disabled without a hot water tank: the six sensors and the DHW Boost and Block DHW switches. (run: 28 entities are off without hot water against 20 with it: the six named and the switches DHW Boost and Block DHW)
- README.md#07b45b56e6, line 885: Set-up check saves a suggested figure once it is confirmed; only the overview and the text page are read-only. (run: check_readonly: confirming a suggested figure wrote heat_pump_max_power=6.5 to the options)
- README.md#be83f3f2ab, line 1001: The turn-on is tried twice in one cycle, then not again until the next cycle. (run: disinfection_retry: 2 turn-on calls in 10 updates with a refusing service)
- README.md#b393b17f08, line 1012: A cycle writes the higher of the charge limit and the disinfection temperature. (run: cycle_above: disinfection 60 C, charge limit 65 C, cycle set-point 65 C)
- README.md#bc13bff1b1, line 1032: The notice was retired; the Set-up check's 'One sensor is chosen for two different waters' covers it. (run: return_shared: no shipped issue carries the title; setup_history.async_repairs clears the old id)
- README.md#9e067a3341, line 1033: The notice was retired; the Set-up check's 'A floor loop is warmer than floor heating gets' covers it. The reading is still ignored. (run: return_hot: no shipped issue carries the title; setup_history.async_repairs clears the old id)

### D6-s1-02 (low) docs/configuration.md: 18 statements the code contradicts

18 statements of docs/configuration.md differ from what production does, among them the stale limit of a room source, a learned ceiling under the pump minimum and what Observe writes.

- Measured: 14 with `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/doc_probes.py`; with doc_probes.py --perturb fee_bound drops the currency scale of the fee bound: 13.
- docs/configuration.md#3bd3be8603, line 150: The pre-fill page comes first in Quick setup, before the house questions, as line 30 says. (run: quick_order: the first screen of Quick setup is device_prefill)
- docs/configuration.md#99ac75706c, line 384: Set-up check saves a confirmed figure, as the page's own section says further down. (run: check_readonly_cfg: confirming a suggested figure wrote heat_pump_max_power=6.5)
- docs/configuration.md#0862ae5798, line 384: Saving a changed derived value on a thermal page switches off deriving on the building page. (run: page_isolation: saving heat loss on Thermal model writes building_preset_enabled=False)
- docs/configuration.md#56b2ece27a, line 727: The window is suggested whenever the register is non-zero, day set or not. (run: dhw_day_bit: register 1 sets no day and still suggests 06:00-08:30)
- docs/configuration.md#2e32b20e3e, line 1086: An experiment serves its own heating or idle step, not the fallback row. (run: experiment_row: duty 'space' is served during the experiment)
- docs/configuration.md#aa873c5cce, line 1216: Observe writes no set-point or mode; the plan still switches the power switch. (run: observe_writes: switch.hp written on under Observe)
- docs/configuration.md#76056aacc3, line 1216: A Heating + DHW run with no tank rise reads as heating. (run: both_reads_dhw: a run with the select at Heating + DHW is booked as space)
- docs/configuration.md#aa6ebc4c79, line 1332: Without a readable indoor sensor the plan starts from the rooms' mean, whatever the setting. (run: rooms_only: without an indoor sensor the plan starts at 17 C or 23 C with the rooms)
- docs/configuration.md#36e5dc14f7, line 1360: The volume no longer enters the heat capacity; it only bears on the anti-legionella rule. (run: potable: 0.6960 kWh/C at 0 L and at 300 L)
- docs/configuration.md#767a64379b, line 1420: 60 minutes holds only for a sensor that polls; a surface sensor that reports on change goes stale after 6 hours and a power sensor never does (run: a source that reports only on change has a limit of 360 min for the surface sensor and none for the power sensor; 60 min holds only for one that polls)
- docs/configuration.md#3ad7f5da2d, line 1489: A power switch with no frequency entity counts as on/off, with or without a set-point. (run: switch_alone: a power switch with no set-point and no frequency entity reads as on/off)
- docs/configuration.md#59b7b453d0, line 1602: The ratio sets the floors' share of area; the solar split is a separate fixed fraction. (run: solar_ratio: solar rise 0.3734/0.2144 K at ratio 0.1 and at 0.9)
- docs/configuration.md#ab6dacf0fb, line 1665: A failed turn-on is tried twice per cycle and then not again until the next one. (run: disinfection_retry: 2 turn-on calls in 10 updates with a refusing service)
- docs/configuration.md#06c1a80690, line 1740: The ceiling is raised to an on/off pump's minimum power, so the pump still runs at those steps and no shortfall is reported. (run: capacity_off: a learned 3.0 kW ceiling under a 4.5 kW minimum reaches the solve as 4.5 kW, 0 of 4 steps off)
- docs/configuration.md#765f2287a9, line 1767: The bound is 10 scaled to the currency (500 for HUF). (run: fee_bound: largest rate SEK 10, EUR 10, HUF 500)
- docs/configuration.md#1b33070272, line 1914: On a combi store the hot water is fed from the heat pump's tank, not by the heat pump directly. (run: hp_feeds_dhw: a combi store's drawn edges are buffer_tank to dhw_tank, no edge from the heat pump)
- docs/configuration.md#4d81106e62, line 2154: Six self-tests run; the set-up check is the sixth. (run: self_tests: 6 run (stores, accuracy, solver, sensors, setup, feeds))
- docs/configuration.md#ab68c937be, line 2154: 'unavailable' and 'unknown' are kept too, and other text becomes a gap mark. (run: trace_text: 'unavailable' and 'unknown' are kept from a plain sensor)

### D6-s1-03 (low) RELEASE_NOTES.md: 9 change notes the merges or tags contradict

9 sentences of RELEASE_NOTES.md state a change its merge does not carry, a wrong config-entry version, or that no price is formed while the grid-fee entity is unread.

- Measured: 6 with `REPO=<full clone> python3 dev/audit/rounds/round13/D6/s1/release_prs.py`; with release_prs.py --perturb gives each merge, in memory, one line that carries the stated change: 0.
- RELEASE_NOTES.md#9ab1ce8012, line 134: The merge does not touch the card. (run: #4968: no file under www/ changed)
- RELEASE_NOTES.md#31a1644cdb, line 326: The plan prices such hours at the fixed fee alone; only the published fee and the bookings are withheld. (run: fee_gap: fee vector [0.25,...] with the entity absent; published fee None)
- RELEASE_NOTES.md#ddd02819ba, line 389: the migration is config entry 7.2 to 7.3 (run: const.py declares entry version 7 minor 2 at v11.0.5 and 7 minor 3 at v11.0.6)
- RELEASE_NOTES.md#c65194ce4b, line 739: The helper was in use; removing it lets an all-off plan that misses hot water be ranked. (run: #4289: one live call site removed)
- RELEASE_NOTES.md#de945cb52d, line 961: The seed change shipped earlier, with #4136 in v10.2.5. (run: #4120: one blank production line removed)
- RELEASE_NOTES.md#fb9263f129, line 1007: v10.2.5 has no DHW-path space-solve fix. (run: #4174: 0 changed production lines)
- RELEASE_NOTES.md#104eb5a870, line 1014: The merge carries no production change. (run: #4174: 0 changed production lines)
- RELEASE_NOTES.md#1fdc96e0a2, line 1015: The change gives the card's slots a minimum tap size. (run: #4169: 168 changed card lines, none about seeds)
- RELEASE_NOTES.md#dd669c5131, line 1095: On the two-tank layout the previous plan's estimate is used when no probe reads. (run: #4112: one added line passes the previous plan as a source)

### D6-s1-04 (low) ROADMAP.md says a house can have as many zones as it needs; the code refuses a 33rd

ROADMAP.md states no limit on zone groups, while zone_answers refuses more than 32.

- Measured: 1 with `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/doc_probes.py`; with doc_probes.py --perturb group_cap lifts the cap in memory: 0.
- ROADMAP.md#7116cbcff0, line 11: A house can have up to 32 groups. (run: group_cap: 33 groups refused, 'not a list of 1 to 32')

### D6-s1-05 (low) Setup overview says the buffer loss is modelled for two zones only; one zone loses the same

The setup overview text in topology.py says the standing loss without a mixing valve is modelled for two zones only, while a one-zone simulation loses as much.

- Measured: 1 with `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/doc_probes.py`; with doc_probes.py --perturb zones_only gives the loss to two-zone houses alone: 0.
- custom_components/heatpump_optimizer/topology.py#dfe1a849ae, line 154: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)
- custom_components/heatpump_optimizer/topology.py#f5dac16a71, line 156: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)
- custom_components/heatpump_optimizer/topology.py#dfe1a849ae.1, line 319: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)
- custom_components/heatpump_optimizer/topology.py#e2fdec7737, line 320: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)
- custom_components/heatpump_optimizer/topology.py#dfe1a849ae.2, line 419: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)
- custom_components/heatpump_optimizer/topology.py#407f3bf2ce, line 420: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)
- custom_components/heatpump_optimizer/topology.py#dfe1a849ae.3, line 518: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)
- custom_components/heatpump_optimizer/topology.py#b97adf1440, line 519: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)
- custom_components/heatpump_optimizer/topology.py#dfe1a849ae.4, line 618: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)
- custom_components/heatpump_optimizer/topology.py#79ae1cb551, line 619: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)
- custom_components/heatpump_optimizer/topology.py#dfe1a849ae.5, line 799: The loss is modelled the same with one zone and with two. (run: zones_only: 11.654 K lost with one zone, 11.654 K with two)

README.md#cf23ea8ed6 is false as well and is not counted above: it is known open D6-s1-85. D6-s1-03 resembles known open D6-s8-02, whose one-line entry names no sentence, so an overlap could not be ruled out.

## Checked and held

- Entity names, categories, default-off list (20) and the README tables agree with the entities the platforms create: 84 entities, 20 off by default, 25 diagnostic (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/facts.py; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/entity_rows.py`)
- The option tables of docs/configuration.md agree with the field registry in default, range and domain: 388 rows checked; 18 differ in formatting only; 91 rows have no registry field and were judged by reading (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/config_tables.py`)
- Every text topology.py can emit reaches a rendered layout, in each language: 570 string and language pairs, 0 never emitted, 0 mismatches (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/topology_strings.py`)
- The service table agrees with the registered schemas: 18 services, 10 admin, 14 with entry_id (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/service_schemas.py`)
- The change sentences that name a key and the merge counts of RELEASE_NOTES.md hold at their tags: 18 key sentences, 0 contradicted; 40 counts, 1 differs by its counting rule (v10.4.10: 4 merges, 5 commits name a pull request) (`python3 -I dev/audit/rounds/round13/D6/s1/release_keys.py <full clone> RELEASE_NOTES.md`)
- Bullets listed as development-only whose merge changed the syntax tree of shipped files: 14; the list is a grouping and its sentences were not rowed false on this count (`python3 -I dev/audit/rounds/round13/D6/s1/development_only.py <full clone> RELEASE_NOTES.md`)
- Internal links and anchors resolve: 137 links, 0 broken; 84 with --perturb (`REPO=<full clone> python3 dev/audit/rounds/round13/D6/s1/links.py`)
- External links on hosts that answer: 9 of 14 answered 200; 5 github.com repositories answered 403 to this box (`REPO=<full clone> python3 dev/audit/rounds/round13/D6/s1/links.py --net`)
- known open D6-s1-85 still reproduces: read, not run: the unload calls off_restore.async_unload for every armed writer, while README.md#cf23ea8ed6 says the last command stays (`sed -n 436,443p custom_components/heatpump_optimizer/__init__.py`)

## Not finished

- D6.M2: host blocked (img.shields.io, developer.tibber.com, my.home-assistant.io, www.python.org, hacs.xyz, buymeacoffee.com): the HEAD check of each external link to these hosts
- D6.M2: host blocked (github.com for the repositories strutsfarm/heatpump_optimizer, strutsfarm/ecl110, tvofi/ha-nuclear-whatif, tvofi/esphome-heating-monitor, tvofi/tuya_heat_pump): this box's GitHub access answers 403 for repositories outside its scope, so the HEAD check of these links says nothing about them
- D6.M2: 44 claim rows stay unverifiable: RELEASE_NOTES.md 25, docs/configuration.md 3, README.md 8, DISCLAIMER.md 5, ROADMAP.md 3; each row names its obstacle
- D6.M2: Install-dependent claims were run on the states the probes build or read in the deciding code, not on each of the 35 levels check_scopes.py --population prints, nor in a live Home Assistant or a browser

## Leads

None.
