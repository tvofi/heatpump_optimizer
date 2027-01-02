# Update 2: one owner for each fact

Source: main 307d9a2dff98 against the plan's base 080843615d9, the round's open branches as they stood on 2 January, and the roster at 36911486dce2. Lists and constants were found with a script and the pairs then read by hand. Against Update 1: no group added, no group cut again, one edge added, five carries (on the roster, `dev/programme/rosters/wave-r13-groups.json`). Product paths are under `custom_components/heatpump_optimizer/`.

Did the plan use the rule? For the product yes: 18 facts have an owner and a group. For our own tools, tests and records only in part: three groups (records, one record, done from main), and no search for the rest.

## Count

| | found | of them disagree today | placed in a group | to the round-end triage |
|---|---|---|---|---|
| product | 11 | 2 | 11 | 0 |
| tools, tests, records | 9 | 4 | 4 | 5 |

One of the two product faults (P2) is on a branch and not released. T2 counts as disagreeing because of a branch too. Three of the product facts (P4, P7 and the names in P10) stood in the plan's survey already, under "further pairs", without a group.

## The plan's 18 rows

| state | rows |
|---|---|
| built, one owner or a comparing test (8) | whatif-limits-vs-solve-record, raised-floor-reason, day-comfort-max, wood-price-min, quiet-step, hot-water-min-35, card-fallback-hours-and-comfort, zone-names-and-traces |
| built, not wholly (3) | step-counts-as-running (P1), boost-hours (P9), next-sensor (P11) |
| not built, R13-ONE-FACT-ONE-OWNER has not started (7) | nine-solver-defaults (ten by now), manual-plan-window, modes-and-channels, room-limit-32, solar-gain-range, open-window-relief, retry-five-minutes |

The row step-counts-as-running names 0.05 kW. Main has two figures now, 0.1 for the pump and 0.05 for one circuit, and a test holds the card to both. The card does not read the published value, as the row says; that is good enough.

Cured on open branches: days in a month (r13-honest-saving-2), the price service's address (r13-seam-feeds-2), the fallback 45 for the peak price (r13-input-ranking-agy), and `critical-path.json` with round 11's groups (r13-derived-done-path deletes the file and works the path out; the roster's own copy goes when that lands).

## Product

| id | fact | where it stands twice | disagrees | goes to |
|---|---|---|---|---|
| P1 | hot water is being heated now | optimizer.py:6200 (a typed 0.1 kW on hot water alone); thermal_model.py:1314-1332 (own draw over 0.05 kW on a step whose total is over 0.1 kW) | yes: a step with 1.2 kW to the rooms and 0.08 kW to the tank: the plan rows say hot water runs, dhw_heating_active says no (by reading, not run) | R13-ONE-FACT-ONE-OWNER |
| P2 | why a price fetch failed (help page report) | help_page.py:80-81 on help-page-4 afef334cc5de (8 kinds); price_model.py:741-747 (10 kinds) | yes: Tibber refuses the sign-in (auth) or the account has several homes (several_homes): the copied report prints error=other (by reading, not run) | R13-ONE-FACT-ONE-OWNER |
| P3 | warm water at the tap is 40 degrees | help_checks.py:27 on help-page-4; const.py:408 DHW_MIXED_USE_TEMP | no: one of them is changed | R13-ONE-FACT-ONE-OWNER |
| P4 | when a plan is too old | coordinator.py:669-670 (3 intervals, 90 min); www/heatpump-optimizer-card.js:14172-14173 | no: one of them is changed; no test compares them | R13-ONE-FACT-ONE-OWNER |
| P5 | which modes heat | const.py:1887 HEAT_PUMP_ACTION_STATES; www/heatpump-optimizer-card.js:6999 ACTION_HEATING_MODES | no: a new mode: tests/entities.py makes const know it, the card draws it as not heating | R13-ONE-FACT-ONE-OWNER |
| P6 | the comfort targets a schedule sets | zone_solver.py:51 schedule_targets; price_tiles.py:282 levels (price_tiles already calls schedule_targets at :312) | no: a new comfort field added to one list only | R13-ONE-FACT-ONE-OWNER |
| P7 | debug collection lasts 7 days | debugger.py:88; www/heatpump-optimizer-card.js:15832 | no: one of them is changed; no test compares them | R13-ONE-FACT-ONE-OWNER |
| P8 | which sensor kinds can say yes or no | setup_slots.py:77 FLAG_DOMAINS; setting_ranges.py:433 on settings-table 94c26a12f483 (config_flow.py:1813 on main) | no: a kind added to FLAG_DOMAINS is then missing for the external heat sensor | R13-ONE-FACT-ONE-OWNER |
| P9 | longest boost, 8 hours | const.py:1221 BOOST_MAX_HOURS; www/heatpump-optimizer-card.js:14263-14264 (480 and the pill list), services.yaml max 480 | no: the limit is changed; the plan said the card reads a published limit, timed-wish 398e8a007299 publishes none | R13-TIMED-WISH |
| P10 | the names space and dhw | boost.py:147-148, manual_plan.py:50-51, heat_energy.py:43-44; wishes.py:23-24, new on timed-wish 398e8a007299 | no: hardly: a stored word nobody will rename; the branch adds a fourth copy | R13-TIMED-WISH |
| P11 | the order of how much a sensor helps | input_rank.py:40-41 on input-ranking-agy fe6012864dd2; www/heatpump-optimizer-card.js:15985 GAIN_ORDER | no: a fifth level: its sensors vanish from the card list | R13-INPUT-RANKING |

## Tools, tests and records

| id | fact | where it stands twice | disagrees | goes to |
|---|---|---|---|---|
| T1 | which settings stand behind a test axis | tools/audit/product_reads.py:50-53 OPTION_KEYS; tests/generality_matrix.py:106-113 OPTION_AXIS_KEYS | yes: 17 of 18 rows equal: combi_tank: one list has two settings, the other lacks combi_store | R13-AUDIT-UNIVERSE |
| T2 | which modules are the product surface | __init__.py:103-110 PLATFORMS; archscore/metrics/untyped_payload_keys.py:41, tests/entities.py:5937, tools/audit/enumerate.py:79 | on a branch: calendar.py on calendar-and-small 6eecee9d5dbf is in neither of the first two; enumerate.py does not name it either. Two of the lists also name number and select, which do not exist | R13-AUDIT-UNIVERSE |
| T3 | which words close an issue | batch_build.py:61 and seven more with the full form; remerge_main.sh:65 and handoff_push.sh:217 (three words); ha_typing_bump.py:59, record_row.py:133, selftest_absorb.py:924 (no colon) | yes: run on four lines, "Fixed #12", "close #13", "Fixes: #14", "Closes #15": the full form finds 4, record_row 3, the two scripts 1 | R13-RECORDS-ONE-READER |
| T4 | which results count as green | merge_train.py:390 and :992, ci_rerun.py:45; record_row.py:820, ruleset_cutover.py:78 | no: one of five is changed | R13-RECORDS-ONE-READER |
| T5 | which group stages are closed | tools/audit/seat/roster_lib.py:97; tools/audit/seat/sweep_gantt.py:53 | yes: a deferred group can be shown as idle; absorbed and refused ones are caught earlier, by the plan (replan.py self-tests) | PROPOSALS.md |
| T6 | last allowed attempt of a run, 45 | tools/ci/gate.py:81; tools/ci/sweep.py:112 | no: one of them is changed | PROPOSALS.md |
| T7 | the languages the code scan covers | .github/workflows/codeql.yml:186-188; tools/pr/codeql_scope.py:76, tools/ci/alert_list.py:151 (test data) | no: a fourth language in the workflow; I found no test that compares them | PROPOSALS.md |
| T8 | the headings a pull request text needs | tools/policy/policy_lint.mjs:7274; typed in record_row.py, selftest_absorb.py, ha_typing_bump.py | no: a new heading: three bots open red requests until each is changed | PROPOSALS.md |
| T9 | shell words in the figure checks | tools/policy/figure_lint.mjs:168 and :277; tools/policy/figure_census.mjs:42 and :44 | no: one of them is changed | PROPOSALS.md |

## Edge

`R13-ONE-FACT-ONE-OWNER` after `R13-HELP-PAGE`, for P2 and P3. If the delta review sends the help page back anyway, P2 is two lines there and the edge is not needed.

## Costs more than it gives

- Names of the weekdays (the hot water schedule, the quiet hours, the card): nobody will change them.
- 86400 seconds in a day, in about ten modules.
- Python 3.13 and 3.14 in the workflows: a shared value makes each workflow harder to read.
- Field names typed in the store's schema beside the module that writes them: the schema is meant to be a second, independent statement.
- `HA_CONVENTION_NAMES` in the score and in `tests/structure.py`: they differ on purpose.
- `FLAG_DOMAINS` in `inputs.py` (three kinds) and `setup_slots.py` (four): two different questions under one name.

## Tests

Nothing of the product was run, and no suite. Run: the search script on main, base and 43 branches, the two tables of T1 compared, and the patterns of T3 on four lines. P1 and P2 are read from the code; the carries ask for the failing test first.

A search like this finds equal names, equal lists and comments that say so. It does not find a rule written twice in different words, so the count is a lowest count.

## Dates

| | P50 | P80 |
|---|---|---|
| Update 1 | 25 January 12:00 | 28 January 19:00 |
| with this update | not simulated; I expect no change | the same |

Reason: the additions are small and sit in groups that are planned already. The new edge waits for a group whose last review is queued, and `R13-ONE-FACT-ONE-OWNER` waits for the settings table in any case. It would move only if the help page were held for long: the text group waits for `R13-ONE-FACT-ONE-OWNER`.

## Deviations

- v12.1.0 uses one of the round's three minor releases.
- Step 4 of the gate (the test box) is not built now.
- The beta plan, January 2027:

| version | date |
|---|---|
| v12.2 beta 1 | 4 January |
| v12.2 beta 2 | 5 January |
| v12.2 | 6 January |
| v12.3 beta 1 | 7 January |
| v12.3 | 8 January |
| v13.0 beta 1 | 12 January |
| v13.0 beta 2 | 14 January |
| v13.0.0 | 17 January |

- R13-NZONE-VALVE-HOUSES moved after R13-NZONE-ACTUATION (its design review measured no gain for a home before the first valve write).

The roster draft of the plan (`roster/` in this folder) is not copied to `main`: the live roster is `dev/programme/rosters/wave-r13-groups.json`, and the draft stays on `plan/r13`.
