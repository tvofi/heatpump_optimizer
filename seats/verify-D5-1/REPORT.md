# verify-D5-1: 54 findings of D5-s1

Votes: {'weaken': 3, 'verify': 51}. Baseline tree as handed over; 4 cores, counts only, load1 0.5 to 4.2, thread_factor 1.00.

## Harnesses

| file | what it does |
|---|---|
| `v1_perturb.sh` | every finding's perturbation of the finder's harnesses |
| `v2_units.py`, `v2_units.txt` | own clause and refuting literal for 295 of 296 units (the 296th is the whole-file unit of setup.md) |
| `v2_behaviour.py` | 26 production or tool behaviours executed against the text |
| `v2_flow06.py`, `v2_hooks.sh` | the review form and the hooks, run |
| `v2_style.py` | own comment reader and sentence splitter |
| `v3_seams.py` | every seam_rule, run |
| `sample.py` | the 30-row ledger samples, seed 13 |

Own perturbation: `v2_units.py --perturb tests/env_drift.py` takes finding 34 from 17 to 0 and leaves finding 35 at 21.
Leave-one-out: every aggregate is a plain sum of units; dropping any one moves it by one and turns no vote.

## Ledger samples (30 rows each, verdict `true`, seed 13)

| ledger | false or unsupported | miss rate | rows |
|---|---|---|---|
| `LEDGER_M3.tsv` (D5-s1) | 1 of 30 | 3.3 % | M3-30 `README.md#d6772756be` |
| `LEDGER_M4.tsv` (D5-s1) | 1 of 30 | 3.3 % | M4-5 `tools/plan/replan.py#159f67ea20` |

Each row was read beside the code its anchor matches; for long docstrings (M4-9, M4-13, M4-15) I checked the lead claims and not every clause, and the on-page order in M3-29 was taken from its anchor, not from a rendered card. The rates are therefore lower bounds.

Leads, not findings:

- `README.md#d6772756be` says the optimizer "gets steadily better with each one you add". Its only anchor is that a finish-now step exists, which supports nothing about getting better: unsupported.
- `tools/plan/replan.py#159f67ea20` says "each arm names what the old code did instead". The arms' names state the wanted behaviour ("an instrument S plans its class cell: 8 + 1 x 4 = 12 h"): false.
- Product lead beside D5-s1-03: `_command_frequency` and `_write_night_schedule` have no cooling guard.

## D5-s1-01: weaken, low

12 places in README, configuration, how-it-works and dashboard-card stop a reader or tell two things

- **Number:** 10 (finder 12). Reproduced: 12 places; README 5 -> 0, configuration 5 -> 0, how-it-works 1 -> 0, dashboard-card 1 -> 0, the others unchanged each time. Independent: 10 of 12 places hold when each quote is read against its source.
- **Metric:** places whose quote, read in context, sends the reader wrong or contradicts its named source.
- **Attacks:** Two of the 12 rows fail. (a) configuration.md 'when the pre-fill offer is switched on' is true: it describes the page after the optional-sensors screen, and line 30 already says Quick setup offers the pre-fill first; the harness only tests that the quick path exists in config_flow.py. (b) README 'the same options page' resolves: the frequency sensor and its lowest/highest range are both on Power and solar sensors; the harness only tests that 'compressor frequency' occurs in configuration.md (6 hits). Weakest of the ten kept: the AI Task entity is preselected where only one exists, so 'unless you pick an entity' is wrong though submit is still needed. Same ground as D5-s1-02 for the pre-fill order.
- **Reach:** A reader of the docs meets them; no runtime path.
- **Class:** I5. **Seam rule:** Runs and returns 24 rows for 12 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-02: verify, low

README, setup.md and configuration.md put the device pre-fill after Quick setup; the wizard runs it first (7 units)

- **Number:** 7 (finder 7). Reproduced: 7 units; 0 under --perturb-finding 02, the 49 others unchanged. Independent: 6 of 7 by v2_units.py; executed: the quick path opens device_prefill first and then quick_setup (v2_behaviour.py).
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. 5 of the 7 units carry the titled fault; d67697d905 is a wrong menu position (third page, not second) and 25cf989882 is the whole-file unit repeating the others, so the distinct sentences are 6. Consequence is confusion on one screen, not a wrong setting: low stands. D5-s1-01 names one sentence of the same fault.
- **Reach:** Real config flow, every first setup on the recommended path.
- **Class:** I5. **Seam rule:** Runs and returns 51 rows for 7 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-03: verify, medium

Docs promise nothing is written in Off, Observe or cooling; 9 units contradict pump_arbiter/supply_hold writes

- **Number:** 9 (finder 9). Reproduced: 9 units; 0 under --perturb-finding 03, the 49 others unchanged. Independent: 9 of 9; 7 behaviours executed, all contradicting, each with a control: Off writes the mode select and the hot-water set-point; in Cooling the four night registers and a 45 Hz frequency are written; with No cooling circuit, Observe and Off write Heating; a circulation pump found off is handed back off; a blocked idle step writes DHW.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. What the house does wrong: a household cooling in summer with frequency control on has its compressor frequency written by the heating plan while the docs promise nothing is written; nothing stops it but turning the control off. The other units mislead without acting against the user: the Off write comes at the switch-off, before a hand change, and configuration.md:1137 tells it; the No cooling circuit write is told at :1176, so the two Observe/Off sentences are contradicted by a documented exception. Medium holds on the cooling sentence alone. The missing cooling guard may be a product fault of D16's, not only a docs one.
- **Reach:** Yes: pump duty Control, frequency Control, or No cooling circuit, all ordinary options. _command_frequency and _write_night_schedule are reached from the cycle and the step tick with no cooling guard upstream; no stub behaviour is involved.
- **Class:** I5. **Seam rule:** Runs and returns 35 rows for 9 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-04: weaken, low

Docs say a heat pump power meter alone gives a real COP; cop_observability also needs heat or a COP sensor (5 units)

- **Number:** 5 (finder 5). Reproduced: 5 units; 0 under --perturb-finding 04, the 49 others unchanged. Independent: 5 of 5; executed: a power meter alone gives cop_measured False and not_measurable, a power and a heat meter give True, a COP sensor without heat gives a measured state.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. The title fits only 2 units (4f325978e8, 401bc82ee0). The other 3 err the other way: they deny a measured COP that a COP sensor, or flow with two probes, does give. What the house does wrong: nothing, plan and money are unchanged. What stops it: the Health tab says the COP cannot be measured, and how-it-works.md:1292 states the heat meter. A possible needless meter purchase is the whole cost: low.
- **Reach:** Yes: any install with a power entity and no heat reading.
- **Class:** I5. **Seam rule:** Runs and returns 70 rows for 5 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-05: verify, medium

Docs accept either wood-tank probe; a bottom probe alone gives no wood temperature and no free heat (5 units)

- **Number:** 5 (finder 5). Reproduced: 5 units; 0 under --perturb-finding 05, the 49 others unchanged. Independent: 5 of 5; executed: bottom probe alone free_heat_kw 0.0, top alone 2.0, both 2.0; a hot top (85) over a cold bottom (30) leaves a 10.5 K surplus, not spent.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. What the house does wrong: with only a bottom probe the burn is credited no free heat, so the pump buys heat the fire already gave, at every burn. Workaround: add the top probe; setup.md:246 says the bottom alone gives no estimate. Bounded cost with a workaround is medium. 2 of the 5 units are about stratification, a separate and harmless misstatement.
- **Reach:** Yes: the wizard accepts a bottom-only wood tank probe.
- **Class:** I5. **Seam rule:** Runs and returns 40 rows for 5 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-06: verify, medium

AI setup review: "leaving the form unchanged writes nothing", but it is pre-filled with proposals that save (2 units)

- **Number:** 2 (finder 2). Reproduced: 2 units; 0 under --perturb-finding 06, the 49 others unchanged. Independent: 2 of 2; executed (v2_flow06.py): an untouched review form writes price_weight 1.0 -> 2.5, a cleared one writes nothing.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. What goes wrong: a user who submits the page unchanged to decline saves every proposal, and the document told them nothing is written. Needs the AI assistant used first, and each value can be set back: medium, not higher. The second unit (comfort temperatures never proposed) is reachable only with room thermometers configured, where zones carry day_c and night_c.
- **Reach:** Yes: Home Assistant fills suggested_value into the form, so an untouched submit sends the proposals.
- **Class:** I5. **Seam rule:** Runs and returns 34 rows for 2 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-07: verify, low

how-it-works.md describes a one-state sysid regression that production never runs (5 units)

- **Number:** 5 (finder 5). Reproduced: 5 units; 0 under --perturb-finding 07, the 49 others unchanged. Independent: 5 of 5; executed: SLAB_INTERCEPT_PRIOR_SD_KW is 0.1, and the run uses identify_slab whenever the plant declared a slab pair, which seeding sets.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. The one-state fit still exists, so the text describes code, but not the code a live experiment runs. Explanatory text; no setting follows from it.
- **Reach:** Yes, a live experiment.
- **Class:** I5. **Seam rule:** Runs and returns 31 rows for 5 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-08: verify, low

README lists two repair notices that are retired and only ever cleared (2 units)

- **Number:** 2 (finder 2). Reproduced: 2 units; 0 under --perturb-finding 08, the 49 others unchanged. Independent: 2 of 2 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. The two notices are only ever cleared; a reader waits for a notice that cannot come. One loop holds all retired ids.
- **Reach:** The sentence is read by users of the documentation; the code it misdescribes is production code.
- **Class:** I5. **Seam rule:** Runs and returns 8 rows for 2 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-09: verify, low

README.md: 5 further sentences contradict the code

- **Number:** 5 (finder 5). Reproduced: 5 units; 0 under --perturb-finding 09, the 49 others unchanged. Independent: 5 of 5 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Executed for 09f83e7379: with a EUR feed on a SEK instance the figure currency is EUR.
- **Reach:** The sentence is read by users of the documentation; the code it misdescribes is production code.
- **Class:** I5. **Seam rule:** Runs and returns 8 rows for 5 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-10: verify, low

docs/architecture.md: 4 further sentences contradict the code

- **Number:** 4 (finder 4). Reproduced: 4 units; 0 under --perturb-finding 10, the 49 others unchanged. Independent: 4 of 4 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** The sentence is read by users of the documentation; the code it misdescribes is production code.
- **Class:** I5. **Seam rule:** Runs and returns 5 rows for 4 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-11: verify, low

docs/configuration.md: 22 further sentences contradict the code

- **Number:** 22 (finder 22). Reproduced: 22 units; 0 under --perturb-finding 11, the 49 others unchanged. Independent: 22 of 22 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Executed for 4: HUF bound 500, combi hot-water edge from the buffer, switch alone is on/off, a mode set by anybody is marked own. No unit changes what the house does; 6a117f9d52 and 51346b7059 are the two a user could act on.
- **Reach:** The sentence is read by users of the documentation; the code it misdescribes is production code.
- **Class:** I5. **Seam rule:** Runs and returns 34 rows for 22 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-12: verify, low

docs/dashboard-card.md: 35 further sentences contradict the code

- **Number:** 35 (finder 35). Reproduced: 35 units; 0 under --perturb-finding 12, the 49 others unchanged. Independent: 35 of 35 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. 35 units is a large count of small misses; none has a wrong money figure. The planning wait is bounded by the interval plus 1800 s (coordinator.py:3959), read in code.
- **Reach:** The sentence is read by users of the documentation; the code it misdescribes is production code.
- **Class:** I5. **Seam rule:** Runs and returns 35 rows for 35 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-13: verify, low

docs/heat-curve.md: 1 further sentences contradict the code

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 13, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** The sentence is read by users of the documentation; the code it misdescribes is production code.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-14: verify, low

docs/how-it-works.md: 20 further sentences contradict the code

- **Number:** 20 (finder 20). Reproduced: 20 units; 0 under --perturb-finding 14, the 49 others unchanged. Independent: 20 of 20 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Executed for 4: weekly fuse advice, 8 kW beside a 9 kW peak bills above 4.0 kW, draw labels carry no day type, 20 C idle floor. 65af954395 misstates when a peak costs money, the strongest unit here.
- **Reach:** The sentence is read by users of the documentation; the code it misdescribes is production code.
- **Class:** I5. **Seam rule:** Runs and returns 31 rows for 20 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-15: verify, low

docs/setup.md: 3 further sentences contradict the code

- **Number:** 3 (finder 3). Reproduced: 3 units; 0 under --perturb-finding 15, the 49 others unchanged. Independent: 3 of 3 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. 8 pictures for the screens named; 8 temperature fields, not 7.
- **Reach:** The sentence is read by users of the documentation; the code it misdescribes is production code.
- **Class:** I5. **Seam rule:** Runs and returns 9 rows for 3 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-16: verify, low

.claude/hooks/pre-bash.sh: 3 comment units contradict the code (C1)

- **Number:** 3 (finder 3). Reproduced: 3 units; 0 under --perturb-finding 16, the 49 others unchanged. Independent: 3 of 3 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Hook run: a subshell cd followed by git pull is let through (exit 0) where a bare git pull is refused (exit 2).
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 3 rows for 3 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-17: verify, low

.claude/hooks/pre-edit.sh: 2 comment units contradict the code (C1)

- **Number:** 2 (finder 2). Reproduced: 2 units; 0 under --perturb-finding 17, the 49 others unchanged. Independent: 2 of 2 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 2 rows for 2 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-18: verify, low

.claude/hooks/session-start.sh: 2 comment units contradict the code (C1)

- **Number:** 2 (finder 2). Reproduced: 2 units; 0 under --perturb-finding 18, the 49 others unchanged. Independent: 2 of 2 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 2 rows for 2 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-19: verify, low

.claude/hooks/stop-selfcheck.sh: 3 comment units contradict the code (C1)

- **Number:** 3 (finder 3). Reproduced: 3 units; 0 under --perturb-finding 19, the 49 others unchanged. Independent: 3 of 3 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Self-test run on two copies: with the red stub kept both arm cases still pass, so the comment that they fail with rc 2 is wrong; 19 helper cases pass before the end-to-end ones here (20 by the finder, one is skipped or counted apart), not 13.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 3 rows for 3 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-20: verify, low

custom_components/heatpump_optimizer/off_restore.py: 4 comment units contradict the code (C1)

- **Number:** 4 (finder 4). Reproduced: 4 units; 0 under --perturb-finding 20, the 49 others unchanged. Independent: 4 of 4 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 4 rows for 4 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-21: verify, low

custom_components/heatpump_optimizer/open_meteo.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 21, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-22: verify, low

custom_components/heatpump_optimizer/optimizer.py: 15 comment units contradict the code (C1)

- **Number:** 15 (finder 15). Reproduced: 15 units; 0 under --perturb-finding 22, the 49 others unchanged. Independent: 15 of 15 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. 168fe97d51 is the weakest unit: its text half-covers the re-solves, and only the served-space run is plainly missing from it.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 15 rows for 15 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-23: verify, low

custom_components/heatpump_optimizer/whatif.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 23, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-24: verify, low

custom_components/heatpump_optimizer/work.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 24, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-25: verify, low

custom_components/heatpump_optimizer/zone_answers.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 25, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-26: verify, low

custom_components/heatpump_optimizer/zone_groups.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 26, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-27: verify, low

custom_components/heatpump_optimizer/zone_learning.py: 3 comment units contradict the code (C1)

- **Number:** 3 (finder 3). Reproduced: 3 units; 0 under --perturb-finding 27, the 49 others unchanged. Independent: 3 of 3 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 3 rows for 3 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-28: verify, low

custom_components/heatpump_optimizer/zone_physics.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 28, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-29: verify, low

custom_components/heatpump_optimizer/zone_solver.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 29, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-30: verify, low

docs/img/card/make_card_figures.mjs: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 30, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Half true: the real clock does trip the fallback, but it is later than the first sample, not earlier.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-31: verify, low

tests/arch_score.py: 2 comment units contradict the code (C1)

- **Number:** 2 (finder 2). Reproduced: 2 units; 0 under --perturb-finding 31, the 49 others unchanged. Independent: 2 of 2 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 2 rows for 2 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-32: verify, low

tests/arch_score_head.py: 2 comment units contradict the code (C1)

- **Number:** 2 (finder 2). Reproduced: 2 units; 0 under --perturb-finding 32, the 49 others unchanged. Independent: 2 of 2 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 2 rows for 2 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-33: verify, low

tests/assistant.py: 3 comment units contradict the code (C1)

- **Number:** 3 (finder 3). Reproduced: 3 units; 0 under --perturb-finding 33, the 49 others unchanged. Independent: 3 of 3 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 3 rows for 3 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-34: verify, low

tests/env_drift.py: 17 comment units contradict the code (C1)

- **Number:** 17 (finder 17). Reproduced: 17 units; 0 under --perturb-finding 34, the 49 others unchanged. Independent: 17 of 17 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Executed for 3: a byte-identical inherited list passes, MAY_DRIFT_ALLOWED holds 3 more names than listed, two rewritten shape lines are both kept.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 17 rows for 17 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-35: verify, low

tests/features_plan.py: 21 comment units contradict the code (C1)

- **Number:** 21 (finder 21). Reproduced: 21 units; 0 under --perturb-finding 35, the 49 others unchanged. Independent: 21 of 21 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. b3cd8eb71d: the rounds are _DESCENDED_PRICING_ROUNDS + 3 = 9.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 21 rows for 21 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-36: verify, low

tests/features_surface.py: 22 comment units contradict the code (C1)

- **Number:** 22 (finder 22). Reproduced: 22 units; 0 under --perturb-finding 36, the 49 others unchanged. Independent: 22 of 22 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 22 rows for 22 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-37: verify, low

tests/finite_boundary.py: 18 comment units contradict the code (C1)

- **Number:** 18 (finder 18). Reproduced: 18 units; 0 under --perturb-finding 37, the 49 others unchanged. Independent: 18 of 18 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. The cited line numbers are the easiest to refute and all moved.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 18 rows for 18 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-38: verify, low

tests/structure.py: 10 comment units contradict the code (C1)

- **Number:** 10 (finder 10). Reproduced: 10 units; 0 under --perturb-finding 38, the 49 others unchanged. Independent: 10 of 10 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 11 rows for 10 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-39: verify, low

tools/audit/classes/n_record_before_send.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 39, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-40: verify, low

tools/audit/classes/n_registry_leak.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 40, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-41: verify, low

tools/audit/classes/n_stale_step_actuation.py: 4 comment units contradict the code (C1)

- **Number:** 4 (finder 4). Reproduced: 4 units; 0 under --perturb-finding 41, the 49 others unchanged. Independent: 4 of 4 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 4 rows for 4 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-42: verify, low

tools/audit/classes/n_step_grid.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 42, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-43: verify, low

tools/audit/classes/n_uncleared_issue.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 43, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-44: verify, low

tools/audit/classes/n_unreleased_hold.py: 2 comment units contradict the code (C1)

- **Number:** 2 (finder 2). Reproduced: 2 units; 0 under --perturb-finding 44, the 49 others unchanged. Independent: 2 of 2 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 2 rows for 2 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-45: verify, low

tools/audit/classes/p11_write_record.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 45, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-46: verify, low

tools/audit/classes/p1_nonfinite_input.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 46, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-47: verify, low

tools/audit/classes/p7_dst_compare.py: 1 comment units contradict the code (C1)

- **Number:** 1 (finder 1). Reproduced: 1 units; 0 under --perturb-finding 47, the 49 others unchanged. Independent: 1 of 1 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 1 rows for 1 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-48: verify, low

tools/plan/group_costs.py: 3 comment units contradict the code (C1)

- **Number:** 3 (finder 3). Reproduced: 3 units; 0 under --perturb-finding 48, the 49 others unchanged. Independent: 3 of 3 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 3 rows for 3 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-49: verify, low

tools/plan/replan.py: 15 comment units contradict the code (C1)

- **Number:** 15 (finder 15). Reproduced: 15 units; 0 under --perturb-finding 49, the 49 others unchanged. Independent: 15 of 15 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py; for the behaviours named in independent_value or attacks, the production function run with a null control (v2_behaviour.py, v2_flow06.py).
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Executed: substantive() is True on a whitespace-only change to a code line. 4 of the 15 units are one fault (batches, not fixes, drive the patch cadence). No XS in the r10 to r13 rosters.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 15 rows for 15 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-50: verify, low

tools/plan/size_durations.py: 3 comment units contradict the code (C1)

- **Number:** 3 (finder 3). Reproduced: 3 units; 0 under --perturb-finding 50, the 49 others unchanged. Independent: 3 of 3 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. The list named unmeasured is built nowhere in the script.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 3 rows for 3 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-51: verify, low

tools/release/stamp.py: 2 comment units contradict the code (C1)

- **Number:** 2 (finder 2). Reproduced: 2 units; 0 under --perturb-finding 51, the 49 others unchanged. Independent: 2 of 2 units by v2_units.py.
- **Metric:** units whose quoted clause still stands in the unit text and whose refuting literal stands in the named code (comments and docstrings blanked in .py), by v2_units.py.
- **Attacks:** The harness's perturbation removes the finder's own judged rows, so it proves the counter and not the judgement; I therefore tested clause and code apart from it. Each clause was read beside the code it describes; no unit came out true.
- **Reach:** Not a runtime path: a comment or docstring, read by developers.
- **Class:** I5. **Seam rule:** Runs and returns 2 rows for 2 counted. It selects the finder's own false rows of the ledger, so it repeats the judgement and would not find a new false sentence.

## D5-s1-52: verify, low

183 comment units in 30 files hold a sentence over 40 words (C5)

- **Number:** 183 (finder 183). Reproduced: 183 units; 184 with the plant. Independent: 168 units in 23 files with own reader and splitter (sentence ends at . ! ?); 83 units in 15 files under the definition the finding states (: and ; always split).
- **Metric:** comment units holding a sentence of more than 40 words, a sentence ending at . ! ? or at a blank line, list item or table row.
- **Attacks:** The stated metric does not match the harness: mech.py splits at : and ; only before a capital, backtick, quote or bracket, so many ':'/';' joins count as one sentence. Under C5's own wording (a sentence over 40 words) my 168 supports the phenomenon and its four main files (optimizer, stamp, env_drift, structure). Part of it is metric tables and usage blocks inside docstrings, which are long only to a splitter.
- **Reach:** Not a runtime path; readers of the source.
- **Class:** N-comment-style. **Seam rule:** Runs and returns 183 rows for 183 counted. It lists long units by the same splitter, so it does enumerate its phenomenon under that splitter.

## D5-s1-53: verify, low

10 comment units in 3 files only restate the statement they sit on (C3)

- **Number:** 10 (finder 10). Reproduced: 10; 10 -> 2 perturbed. Independent: 10 of 10 read by me with the statement beneath them.
- **Metric:** units whose every fact is in the identifiers and literals of the statement beneath.
- **Attacks:** All ten say what the name and signature say (Initialize the optimizer. on __init__, Time step in hours. on dt_hours). No docstring lint that would refuse the deletion was found at the root. The screen is a word-overlap test, so 10 is a floor.
- **Reach:** Not a runtime path.
- **Class:** N-comment-style. **Seam rule:** Runs and returns 454 rows for 10 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.

## D5-s1-54: weaken, low

4 comment units in 3 files hold only history (C4)

- **Number:** 2 (finder 4). Reproduced: 4; 4 -> 2 perturbed. Independent: 2 of 4 meet C4 when read: features_plan.py#9d8b4eca4a and replan.py#791d0ace8d.
- **Metric:** units more than half history whose deletion loses no reason or constraint.
- **Attacks:** The other two state a reason that deletion loses, which C4 excludes: arch_score_head.py#fd246efbc5 says why the table is empty (the write goes to a new context, which is no site), and replan.py#3519b45419 says why no mutation covers the admission order and which arm pins it instead.
- **Reach:** Not a runtime path.
- **Class:** N-comment-style. **Seam rule:** Runs and returns 454 rows for 4 counted. It greps the whole question, not the phenomenon: most rows are candidates to read.
