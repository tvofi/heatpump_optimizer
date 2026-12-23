# D5-s8, round 12

Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Eleven files under tests/ (the round's trimmed scope). Steps M1, M2 and M3 have an empty universe: the seat holds no document.

## Method

`text_ledger.py units --dim D5` prints 2567 units. Each has a row in `ledger_m4.tsv`. `battery.py` resolves every path and identifier a unit names. Every unit was read beside its code, and each contradiction kept here was then executed by `claims.py`, which compares the quoted statement with a fact taken from the live code. A `true` row carries the command that was run. Commands in the ledger are condensed notes, not all of them runnable as written. A unit that was only read is `unverifiable`, not true.

| result | units |
|---|---|
| false | 57 |
| stale | 30 |
| true, by a command | 374 |
| no claim | 122 |
| read beside the code, no executed check | 1843 |
| candidate contradiction, not executed | 59 |
| history or walled source | 82 |

One further contradiction, card.mjs line 3201, sits in a comment the enumerator omits, which makes 88.

## Findings

### D5-s8-01 (low): tests/card.mjs: 27 comment units state what the live tree contradicts

In tests/card.mjs, 27 comment or docstring units state a count, name, path or behaviour that the code they describe contradicts.

Measured 27; under the perturbation 26. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py`

| line | statement | measured from the code | what is so |
|---|---|---|---|
| 1367 | `_onSaveSchedule` runs `_onSlotEdit` itself | False | WhatIf.onSaveSchedule / onSlotEdit |
| 6402 | `_openSlotMenu` needs real chart geometry | False | lanes.openMenu |
| 8381 | _attachSetupEvents | False | SetupPage.attach |
| 9246 | which is `_extraFields` + `_lineLabel` | False | extraFields and lineLabel |
| 9193 | _onLegendClick | False | Legend.onChipClick |
| 9638 | The SAVE path and the Apply button both call `_onSlotEdit` first | False | WhatIf.onInput, onSlotEdit and run |
| 9723 | never called `_closeSlotMenu` at all | False | lanes.closeMenu |
| 962 | only the Simulate and Save buttons reach Home Assistant | 1 | the slider's onInput schedules run(), which calls simulate_plan |
| 1527 | is a fixed 46 viewBox units and does not grow with the font | False | every value axis is drawn on the left, one per panel; solar has none |
| 1547 | with solar hidden there is no second right-hand axis | False | no right-hand axis is drawn, solar shown or hidden |
| 4004 | (wrapExtra breaks above 34 | False | wrapExtra breaks on the measured width captionW |
| 5434 | the layout editor has no keyboard route | 1 | the canvas has a keydown route |
| 6370 | absent, the SEK fallback holds | 'config.currency first' | the card config's and Home Assistant's own currency come before SEK |
| 7315 | The tangent is measured off the ACTUAL drawn path by central difference | False | the test differentiates the control points exactly |
| 7603 | against contour walls at x+2 and x+w-2 | False | the box border is drawn at x and x+w, so the margin is 16 |
| 7629 | b.h = 24 + 8 + 17 * drawn rows, still | False | b.h also adds the chip row, cfgH + 2 |
| 7687 | are actually painted with (x+2 and x+w-2) | False | painted at x and x+w |
| 7814 | it is still an OPEN composition: no header rule, no side walls | False | the outdoor box is the same bordered card with a divider; no kind-outdoor markup exists |
| 10639 | measures four TEXT sites at 4.5:1 under HA_LIGHT only | False | card_browser.mjs also measures graphics, in both themes |
| 11102 | that is the live bug: set_away is called and the signature ignores the switch | 1 | awaySignature reads the switch |
| 11878 | Since bug 7 the measured past draws as held steps (L only) | False | the past is drawn with smoothLine |
| 12701 | so these assert the SIBLING's rule | 'false' | env_drift.py judges each claim file by its own rule, so an integration-only diff is not judged for card claims |
| 12718 | a branch touching only integration Python is judged for its card claims there | False | moves_card_claimable is False for it |
| 13244 | the other filled series at the card's 18% | '0,stepBars 0.35' | the others are 0 (unfilled) or stepBars at 0.35 |
| 3201 | Forward-only: there is no recorded history to scroll back into | False | the view pans left into up to 48 h of recorded history |
| 14211 | Two of the twelve live in the slot menu | 13 | ACTS holds 13 |
| 14851 | its real caller is the Setup page's Configure chip | 4 | four callers |

### D5-s8-02 (low): tests/closure.py: 18 comment units state what the live tree contradicts

In tests/closure.py, 18 comment or docstring units state a count, name, path or behaviour that the code they describe contradicts.

Measured 18; under the perturbation 17. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py`

| line | statement | measured from the code | what is so |
|---|---|---|---|
| 85 | this file is the only per-script timing table in the tree | False | the seconds are files under tests/closures_recorded/ |
| 175 | tools/audit/w5-partition/coverage_tree.sh, an instrumented re-run | False | tools/coverage/coverage_tree.sh |
| 3516 | tools/audit/w5-partition/coverage_tree.sh's script list | False | tools/coverage/coverage_tree.sh |
| 656 | tests/entities.py runs check-wave-script.mjs | False | entities.py never runs it; governance.yml and prepr.sh do |
| 1007 | harness path is six parts (round5/D13/seat-a/dora_cfr.py) | 7 | seven parts, under the dev/audit/ prefix |
| 1118 | Six path parts, so `_is_header_corpus` does not reach it | 7 | seven parts; the predicate tests for six |
| 1196 | reads the head of every match | False | it reads the whole file |
| 1988 | keep every real shrink, quietly | False | the shrink is printed to stderr, file by file |
| 2058 | The one reader, mutation_table.recorded_seconds() | 2 | gate_lock.py and ci_predict.py read them too |
| 3079 | a wrong closure survives longer than one merge | False | rule 1 says a wrong closure reddens main at the next full push |
| 3402 | The FULL run on every push to main still re-checks every skip | False | tools/ci/prelude.py makes a push that touches no production file light |
| 3559 | whose expected base is HEAD^1 | False | the base is the push's range base; HEAD^1 is the fallback |
| 4248 | restores the parent push's entry | False | it restores the range base's entry |
| 231 | in fact SLOW-gated in run.sh | False | entities.py only checks the nightly's step |
| 432 | shipped, read by users, read by no gate script | 5 | gate scripts read them by recorded closure |
| 379 | no gate script opens it. An inert home | 2 | two gate scripts read tools/plan/ files |
| 526 | none sets a gate variable and none runs a gate script | 4 | nightly.yml runs gate scripts |
| 164 | Its own `delivery-status` job runs this on every pull request | False | no workflow defines that job |

### D5-s8-03 (low): tests/config_flow_steps.py: 13 comment units state what the live tree contradicts

In tests/config_flow_steps.py, 13 comment or docstring units state a count, name, path or behaviour that the code they describe contradicts.

Measured 13; under the perturbation 12. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py`

| line | statement | measured from the code | what is so |
|---|---|---|---|
| 1 | the fifteen-step OPTIONS flow | 29 | 29 option pages, no advanced menu |
| 150 | Three required fields and one identity-bearing optional one | 3 | FIRST_SCREEN has three keys; the switch is in USER_SENSORS |
| 252 | Valid answers for the fifteen options pages | 29 | 29 option pages |
| 273 | (config_flow.py:2658) | 3838 | line 3838 |
| 617 | the fifteen options-flow steps | 25 | the tuple holds 25 |
| 3700 | at the declared 2025.2.0 floor | '2025.6.0' | the declared floor is 2025.6.0 |
| 5084 | builds its entity fields through a local ``_entity`` helper | False | every row goes through _field_marker |
| 5103 | One stored value per entity field reached through a page's ``_entity`` helper | False | one shared _field_marker |
| 5418 | Deriving the two menus from one column | 10 | ten menus: the root and nine submenus |
| 5437 | The one control a page renders that is NOT a registry row | 5 | five pages are in the transient allowance |
| 5956 | every form result, including the menus and aborts | {'form'} | only async_show_form is wrapped |
| 9655 | with the spellings ``float()`` refuses | 2 | True and nan are in the list and float() accepts both |
| 10072 | One install pair per ``when`` predicate | 15 | fewer pairs than distinct predicates |

### D5-s8-04 (low): tests/doc_claims.py: 8 comment units state what the live tree contradicts

In tests/doc_claims.py, 8 comment or docstring units state a count, name, path or behaviour that the code they describe contradicts.

Measured 8; under the perturbation 7. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py`

| line | statement | measured from the code | what is so |
|---|---|---|---|
| 2 | for seven claim shapes | 9 | nine shapes are listed |
| 77 | the audit-* pages and backlog.md are measurement RECORDS | False | docs/ holds none of them, so the filter excludes nothing |
| 1312 | function-level import is the deliberate exception | False | inputs.py imports nothing from homeassistant |
| 1830 | Hold both censuses to exact results | 3 | three censuses are held |
| 2603 | (`cp docs/index.html _site/` | False | pages.yml copies the tracked docs in a loop |
| 4817 | tests/harness.py puts the relative package first on sys.path | False | harness.py anchors sys.path to its own tree, not to the cwd |
| 5035 | in all four string files | 7 | seven string files ship |
| 5729 | is `params:<field>` (a fresh | 4 | the pairs also use an hours: prefix the text omits |

### D5-s8-05 (low): tests/mutation_table.py: 8 comment units state what the live tree contradicts

In tests/mutation_table.py, 8 comment or docstring units state a count, name, path or behaviour that the code they describe contradicts.

Measured 8; under the perturbation 7. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py`

| line | statement | measured from the code | what is so |
|---|---|---|---|
| 526 | and so does env_drift.py when no ref survived the skip check | ['--all', 'origin/main'] | it runs with --all origin/main |
| 540 | The marks live in tests/mutation_budgets.json | False | one file per mark under tests/mutation_ledger/survivor_triage/ |
| 2580 | is a refusal, not a verdict | 'counts 0' | failing_count returns 0, so the run is no kill |
| 2931 | before tests/features.py, which holds 197 of the ledger's 232 kills | (4599, 9466) | 4599 of 9466 |
| 4088 | features.py holds 197 of the ledger's 232 kills, so every site's | (4599, 9466) | 4599 of 9466 |
| 4480 | the 3816 sites the sampled pool never draws | 10751 | the inventory holds 10751 sites |
| 3953 | in tests/closures.json cannot state | False | recordings are files under tests/closures_recorded/ |
| 3852 | --scope full keeps the eager refusal | ('tests/harness_headers.py', 'tests/stress.py') | --scope full drops every EXCLUSIVE driver |

### D5-s8-06 (low): tests/run.sh: 6 comment units state what the live tree contradicts

In tests/run.sh, 6 comment or docstring units state a count, name, path or behaviour that the code they describe contradicts.

Measured 6; under the perturbation 5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py`

| line | statement | measured from the code | what is so |
|---|---|---|---|
| 573 | tools/audit/w5-partition/coverage_tree.sh -- an instrumented re-run | False | tools/coverage/coverage_tree.sh |
| 294 | runs under (run_cases), never the script | False | the function is cases_sampled |
| 378 | in closures.json's recordings | False | recordings are files under tests/closures_recorded/ |
| 567 | `delivery-status` job runs it on every pull request | False | no workflow defines that job |
| 831 | opens INERT docs (docs/backlog.md, docs/audit-2026-09.md) | False | both left docs/ |
| 685 | Four #805 survivors that are not in coordinator.py or optimizer.py | False | guard_pins.py also pins two optimizer.py mutants |

### D5-s8-07 (low): tests/derive_closures.sh: 3 comment units state what the live tree contradicts

In tests/derive_closures.sh, 3 comment or docstring units state a count, name, path or behaviour that the code they describe contradicts.

Measured 3; under the perturbation 2. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py`

| line | statement | measured from the code | what is so |
|---|---|---|---|
| 2 | Two scripts are recorded with cheap arguments on purpose | 3 | three: arch_score.py runs with --smoke |
| 86 | the nightly re-records the table | False | no workflow runs --cases |
| 216 | records one script at a time into a shared out-dir | False | the scoped job makes one --scripts-from lane run |

### D5-s8-08 (low): tests/card_browser.mjs: 3 comment units state what the live tree contradicts

In tests/card_browser.mjs, 3 comment or docstring units state a count, name, path or behaviour that the code they describe contradicts.

Measured 3; under the perturbation 2. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py`

| line | statement | measured from the code | what is so |
|---|---|---|---|
| 85 | a REQUIRED list of four contrast selectors | 5 | REQUIRED holds five |
| 2946 | the four REQUIRED names | 5 | REQUIRED holds five |
| 2126 | setting _dialogPage alone | False | card.dialog.page |

### D5-s8-09 (low): tests/assistant.py: 2 comment units state what the live tree contradicts

In tests/assistant.py, 2 comment or docstring units state a count, name, path or behaviour that the code they describe contradicts.

Measured 2; under the perturbation 1. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/claims.py`

| line | statement | measured from the code | what is so |
|---|---|---|---|
| 484 | (R2, shape, nameplate, money, protective, heat_curve, cooling, away) | False | no cooling key is in the refused set |
| 493 | Plus heat_curve / cooling / units / mode / away / holiday / money checks | False | extra_never holds no cooling, holiday or money key |

### D5-s8-10 (medium): text_ledger.py never lists 334 of card.mjs's comments

units_of omits 334 of the 3122 comments Node's parser finds in tests/card.mjs, so its completeness check and the comment ratchet pass without reading them.

Measured 334; under the perturbation 0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/skipped_comments.py`

scan_c_like has no regex-literal state. A quote inside a regex literal opens a string that runs on to the next quote, and every comment inside it is taken as string text. The module docstring says such a unit is still rowed under D6's string kind; the D5 list omits it, `check` reports unrowed=0, and tests/comment_ratchet.py:long_units reads the same list.

### D5-s8-11 (low): 227 comment units in six of the seat's files hold a sentence over 40 words

tests/comment_ratchet.py:long_units returns 227 units over the seat's 11 files: closure.py 79, config_flow_steps.py 34, derive_closures.sh 8, doc_claims.py 31, mutation_table.py 61, run.sh 14.

Measured 227; under the perturbation 226. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s8/long_sentences.py`

The ratchet refuses growth only, so the units that were long when it landed stay.

## Non-findings

- class_ratchet.py and card_drift.mjs hold no executed contradiction: 0 and 0 units.
- Identifiers no code holds that are not defects: invented names and Home Assistant's own (hreflang, _async_configure, prefix_token, fork_exec, pool_recorded, SCRIPTS_TSV): 11 units nominated by symbol, 5 contradicted (card.mjs renames).
- Paths no tracked file holds that are not defects: artifact names, file names at an earlier commit and an upstream repository's file: 39 units nominated by path.
- A lead that the three fixtures closure.py keeps INERT are absent was the stripped export: the baseline commit tracks prs_graphql.json: present.

## Harness results

```
RESULT assistant.py_contradicted=2 units
RESULT card.mjs_contradicted=27 units
RESULT card_browser.mjs_contradicted=3 units
RESULT card_drift.mjs_contradicted=0 units
RESULT class_ratchet.py_contradicted=0 units
RESULT closure.py_contradicted=18 units
RESULT config_flow_steps.py_contradicted=13 units
RESULT derive_closures.sh_contradicted=3 units
RESULT doc_claims.py_contradicted=8 units
RESULT mutation_table.py_contradicted=8 units
RESULT run.sh_contradicted=6 units
RESULT total_contradicted=88 units
RESULT unmatched=0 quotes
RESULT controls_contradicted=0 of 6
RESULT thread_factor=1.000 ratio
RESULT load1=0.88 load
RESULT swapins=0 count
RESULT assistant.py_long=0 units
RESULT card.mjs_long=0 units
RESULT card_browser.mjs_long=0 units
RESULT card_drift.mjs_long=0 units
RESULT class_ratchet.py_long=0 units
RESULT closure.py_long=79 units
RESULT config_flow_steps.py_long=34 units
RESULT derive_closures.sh_long=8 units
RESULT doc_claims.py_long=31 units
RESULT mutation_table.py_long=61 units
RESULT run.sh_long=14 units
RESULT total_long=227 units
RESULT thread_factor=1.044 ratio
RESULT load1=1.07 load
RESULT swapins=0 count
RESULT card.mjs_units=852 count
RESULT card.mjs_comments=3122 count
RESULT card.mjs_skipped_comments=334 count
RESULT card_browser.mjs_units=133 count
RESULT card_browser.mjs_comments=510 count
RESULT card_browser.mjs_skipped_comments=0 count
RESULT thread_factor=1.000 ratio
RESULT load1=1.07 load
RESULT swapins=0 count
```

## Unfinished

- D5.M4: C1 has no executed check for 1984 units: 1843 were read beside the code and agree, 59 are candidate contradictions nobody executed, 82 state history or a walled source. C3 and C4 were judged by reading only (8 and 97 units marked in the ledger's truth column) and give no finding.
- D5.M4: Redispatched items C4 to C200, C203, C204, C206, C207, C209 and C211 name files outside the 11 files round 12 gives this seat, or remainders spread over them; none was measured outside those files.
- D5.M1: C1 and C202 concern docs/ reader paths; the seat holds no document this round.
- D5.M3: C2, C3, C201, C205, C208 and C210 concern docs/ or docstrings of files outside the seat's 11 files.

## Exposure

Comments of the seat's files cite earlier finding ids. dev/audit/config/bugclasses.json, read for class ids, names earlier findings per class, among them N-instrument-locator, whose mechanism (wrong line numbers from an audit instrument) concerns the same scanner as D5-s8-10. The seat's prompt carries the round before's unreached items. No earlier register, report, issue or pull request was opened.
