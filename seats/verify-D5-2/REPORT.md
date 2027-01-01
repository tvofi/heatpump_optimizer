# verify-D5-2: votes on the 71 findings of seat D5-s2, round 13

verify 65, weaken 4, refute 2, unresolved 0.

The finder's harnesses reproduce exactly: claims.py 126 of 126 rows, 0 under --perturb; comment_check.py 4222 units, 569 long; card_idle_rule.mjs 2, then 0; expect_rerun.py 7 broken, 11 of 46 stale. Of the 126 statements my own checks confirm 121.

Code excerpts were partly located by read-only helpers; every check, number and judgement is this seat's. Harnesses: v2_docs.py, v2_card_tools.py, v2_harness_headers.py, v2_long_sentences.py, v2_broken_harnesses.py (run lines in each header); outputs beside them.

No finding here shares its fault with another seat's in this unit. Within the unit: -35 and -40 share the record-issue number; -20 and -63 name files that -71 reports as not running; -03 and -66 are the same page.

## D5-s2-01: weaken, low
README.md: 4 statements the code contradicts (C1)

- number: 3 of 4 (finder 4; reproduced 4 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_docs.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: One of the four is wrong: 'Eight more exist' is right. The finder's regex splits the one name 'Slab Temperature, Upper Floor (Estimated)' into 'Slab Temperature' and 'Upper Floor' and so counts 9; the sentence names 8 entities and sensor.py/switch.py create 8 under a condition. The other three hold: the repair-notice entry names a retired issue key (its successor is listed one page up), 'a few writes a day' against a default of 12 and a range to 48, and the price source's own page also has a required field. Nothing in the house goes wrong. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Yes: a reader document; no stub symbol decides it, the production code is read or called directly.
- class: I5 (docs or comments stale against the code), not a new class
- seam rule enumerates: false: it re-evaluates 4 hand-picked quote(s) of the file's 795 text units, so it finds no further false sentence
- rows:
  - holds: 'Eight more exist': entities the sentence names, matched to the translated names -> `8`
  - CONTRADICTED: 'one sensor is set as both' notice: a live issue key return_sensor_shared -> `False`
  - CONTRADICTED: 'a few writes a day': default cap and range -> `(12, (0, 48))`
  - CONTRADICTED: 'the one field ... will not proceed without': Required calls on the price source's page -> `1`

## D5-s2-02: verify, medium
docs/configuration.md: 12 statements the code contradicts (C1)

- number: 12 of 12 (finder 12; reproduced 12 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_docs.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: All 12 hold. What a household meets: the AI review form submitted unchanged SAVES every proposal (2 of 2 proposals kept in my run) where the page promises nothing is written; switching the optimizer off writes the fallback row once where the page promises no write; the rooms stand in for a missing indoor sensor (house level 16.0, not the held 22.0). Each is a setting or a pump write the user was told would not happen, seen on the one occasion of use; the form shows the values, which is what limits it. Weakest rows, kept: 'Manual Control' for 'Second Heat Source Manual Control', VAT 0 read as 1, the offer switch saved. Leave-one-out 11. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Yes: a reader document; no stub symbol decides it, the production code is read or called directly.
- class: I5 (docs or comments stale against the code), not a new class
- seam rule enumerates: false: it re-evaluates 12 hand-picked quote(s) of the file's 1733 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: review form submitted unchanged 'writes nothing' -> `{'wind_sensitivity': 0.05, 'heated_area': 180.0}`
  - CONTRADICTED: Set-up check is 'read-only': config-entry writes its steps can make -> `1`
  - CONTRADICTED: 'toward 35 C when no return sensor': inlet a buffer probe alone gives -> `['buffer_tank_temp_entity', 'floor_return_temp_entity', 'valve_outlet_temp_entity']`
  - CONTRADICTED: 'at least 5 K below the ceiling' with the lift option at 10 K and at 2 K -> `[10.0, 2.0, 5.0]`
  - CONTRADICTED: an experiment 'gets the fallback row' (None) -> `return _experiment_duty(inp, experiment)`
  - CONTRADICTED: turning off: 'not even the fallback row': calls of the mode-off hook / of the release -> `(True, True)`
  - CONTRADICTED: 'uses the rooms only with the setting below': level with [no indoor, indoor 20.5], lift unset, rooms 15-17, held 22 -> `[16.0, 20.5]`
  - CONTRADICTED: switch names the second source adds -> `['Second Heat Source Manual Control', 'Second Heat Source']`
  - CONTRADICTED: 'value x VAT': the multiplier at 0 / 0.5 -> `[1.0, 0.5]`
  - CONTRADICTED: 'if nothing is found, nothing is written at all': saving calls in the refusal -> `1`
  - CONTRADICTED: on/off pump, minimum 4 kW: the ceiling without / with the run floor the caller passes for it -> `[3.5999999999999996, 4.0]`
  - CONTRADICTED: 'on every layout the heat pump also feeds the hot water tank directly': source on a one-store plant -> `['"combi" if p.one_store else "tank"']`

## D5-s2-03: verify, low
docs/dashboard-card.md: 11 statements the code contradicts (C1)

- number: 11 of 11 (finder 11; reproduced 11 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: All 11 hold; two are the same wrong heading twice. The one with money in it: 5 units of wood moved the steady figure from -30.4 to +121.6 where the page says a wood change adds nothing. 'Only Simulate, Save and Apply reach Home Assistant' misses a 400 ms debounced solve on the sliders. Reader confusion only. Leave-one-out 10. Same document as D5-s2-66, other sentence. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Yes: a reader document; no stub symbol decides it, the production code is read or called directly.
- class: I5 (docs or comments stale against the code), not a new class
- seam rule enumerates: false: it re-evaluates 11 hand-picked quote(s) of the file's 736 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: planning pill 'at most one optimization interval': seconds the bound adds -> `1800.0`
  - CONTRADICTED: lane label -> `{lane} lane. Press Enter to add or edit a slot.`
  - CONTRADICTED: heading 'More advice, once turned on' (first mention) -> `More advice`
  - CONTRADICTED: 'only Simulate, Save and Apply reach Home Assistant': timer that calls run() -> `['400']`
  - CONTRADICTED: pressed pill reads Starting...: element carrying the text -> `[('span', 'boost-note')]`
  - CONTRADICTED: zoom-out stops at the plan's extent (48 h) 'rather than the configured width': max span at width 24 h / 72 h -> `[24, 48]`
  - CONTRADICTED: a wood change 'adds nothing to this figure': the figure without / with 5 kr of wood -> `[-30.4, 121.6]`
  - CONTRADICTED: heading (second mention) -> `More advice`
  - CONTRADICTED: 'the card computes no figure of its own': the peak it computes and prints -> `(True, True)`
  - CONTRADICTED: 'everything clickable is a real button': non-button elements given role=button -> `{'rect': 3}`
  - CONTRADICTED: 'the id you configured, if that entity exists': tests beside existence -> `['isPlanEntityForKind']`

## D5-s2-04: weaken, low
docs/how-it-works.md: 24 statements the code contradicts (C1)

- number: 22 of 24 (finder 24; reproduced 24 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_docs.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: 22 of 24 hold. Two are not contradictions: 'only when a buffer tank temperature sensor is configured' is a necessary condition and no learner folds the rate without one (the throttling valve is an omission); 'ends the window early once a hot top sits over a cold bottom' is the effect of averaging the pair (bulk surplus -4.5 K at 50/15 over a 35 C pump tank ends it, +13 K at 70/30 does not), so it is loose, not false. Two pairs state one fact twice (day-type split; two-column / first-order fit). Severity: a mechanism page that no setting follows from; nothing the house does differs, so low, not medium. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Yes: a reader document; no stub symbol decides it, the production code is read or called directly.
- class: I5 (docs or comments stale against the code), not a new class
- seam rule enumerates: false: it re-evaluates 24 hand-picked quote(s) of the file's 709 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'perturbed by one kWh' -> `0.05`
  - CONTRADICTED: external clamp 'without draw relief': q_draw in the allowance -> `1`
  - CONTRADICTED: draw quantiles 'weekdays and weekends separately': day-type names in the store -> `0`
  - holds: hot top over cold bottom ends the window: bulk surplus K at top 50 / bottom 15 / pump tank 35, and at 70 / 30 / 35 -> `(-4.5, 13.0)`
  - CONTRADICTED: 'calibrated by the data's own noise': the slab fit's prior width -> `(0.1, True)`
  - CONTRADICTED: open window 'eases the heating target': the key lowered -> `['unwidened_min_temp', 'min_temp']`
  - CONTRADICTED: 'the two tanks cost the same ... on every plant': COP gap at one 50 C water -> `[('none', False, 0.768), ('none', True, 1.066), ('manual', False, 0.768), ('manual', True, 1.066)]`
  - CONTRADICTED: lower zone 'carried forward by the model': value each cycle without a sensor -> `['lower_floor.value', 'state.room_temperature']`
  - holds: buffer rate learned 'only when a buffer sensor is configured' (a necessary condition): learners of it that read no buffer temperature -> `[]`
  - CONTRADICTED: 'degrades to the two-column form': fits production can reach with a declared plant -> `(['identify_slab', 'identify'], False)`
  - CONTRADICTED: 'All three detectors share one CUSUM' -> `2`
  - CONTRADICTED: 'once that is established': price after k=1,2,3 stops, not latched -> `[(1, 0.167, False), (2, 0.286, False), (3, 0.375, False)]`
  - CONTRADICTED: 'counts realised starts from the power meter': source with both configured -> `sensor.freq`
  - CONTRADICTED: 'measured only where both sides are meters': a COP sensor and no meters -> `True`
  - CONTRADICTED: 'monthly' fuse advisor -> `7`
  - CONTRADICTED: ThermalModel._zone_loss exists -> `False`
  - CONTRADICTED: switching off inside a window 'undoes nothing': the release returns the silent switch -> `True`
  - CONTRADICTED: meter/estimate setting does not change what learners train on -> `['measured_heat', 'metered']`
  - CONTRADICTED: 'cost accounting against a real meter': modules reading the energy meter -> `['config_flow.py', 'const.py', 'coordinator.py', 'setup_slots.py', 'thermal_model.py']`
  - CONTRADICTED: 'fits the first-order response': masses the production fit holds -> `True`
  - CONTRADICTED: table: draw quantiles 'Weekday/weekend split' -> `0`
  - CONTRADICTED: 'Everything below is built on those codes': reason codes read by the battery figures -> `0`
  - CONTRADICTED: unavailable mode entity 'changes nothing': freeze at 10 min and long after -> `['pump_cooling', None]`
  - CONTRADICTED: 'no lower bound tighter than moves toward the truth' -> `['0.05']`

## D5-s2-05: verify, low
docs/setup.md: 3 statements the code contradicts (C1)

- number: 3 of 3 (finder 3; reproduced 3 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_docs.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Third page, not second; both 'continues to the menu' sentences are false on the quick path only, and share one code fact. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Yes: a reader document; no stub symbol decides it, the production code is read or called directly.
- class: I5 (docs or comments stale against the code), not a new class
- seam rule enumerates: false: it re-evaluates 3 hand-picked quote(s) of the file's 225 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: Quick setup 'second page of the first group' -> `3`
  - CONTRADICTED: the device page 'continues to the menu' on every path -> `['async_step_quick_setup', 'async_step_finish_setup']`
  - CONTRADICTED: the device page 'continues to the menu' on every path -> `['async_step_quick_setup', 'async_step_finish_setup']`

## D5-s2-06: verify, low
tests/features_actuation.py: 3 statements the code contradicts (C1)

- number: 3 of 3 (finder 3; reproduced 3 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Three of three. The zone cannot rescue 'Minute 17 is 14:17': the clock is _SA_T0 at 06:00 UTC and nothing converts it; the case titles carry the same 14:xx. Test comments only. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 3 hand-picked quote(s) of the file's 476 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'every case's null control is the first row': null-control rows in that table -> `['null control: a live Cooling select is written Heating', 'null control: the same last good Cooling with the select readable: the write']`
  - CONTRADICTED: minute 17 on _SA_T0 -> `06:17`
  - CONTRADICTED: '5 K colder than the top' -> `2.0`

## D5-s2-07: verify, low
tools/pr/app_comment.sh: 'the last arg defaults to the case's own verdict file' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Extracted run() and called it with two arguments: the callee sees 2, so nothing is defaulted. All callers pass the file. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 13 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'the last arg defaults': argument count the callee sees for `run c o/r 7` -> `2`

## D5-s2-08: verify, low
tools/pr/app_push.sh: 'The stub gh: only the open-pull-request query' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The stub has a second case, 'auth token'. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 86 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: stub gh answers 'only the open-pull-request query': case patterns -> `['api repos/o/r/pulls?head=o%3Afix%2Fstub-x&state=open', 'auth token']`

## D5-s2-09: verify, low
tools/pr/ci_predict.py: 2 statements the code contradicts (C1)

- number: 2 of 2 (finder 2; reproduced 2 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Both hold: 6 drivers, and a third filter GRADER_EXEMPT_PROGS the docstring omits. '2.3 s' is a timing and was not judged. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 2 hand-picked quote(s) of the file's 168 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'the four drivers': drivers mutant_preds reads off governance.yml -> `6`
  - CONTRADICTED: 'every one but agreement's and GRADER_EXEMPT's': filters in grader_runs -> `['AGREEMENT_RUNS', 'GRADER_EXEMPT', 'GRADER_EXEMPT_PROGS']`

## D5-s2-10: verify, low
tools/pr/codeql_scope.py: 2 statements the code contradicts (C1)

- number: 2 of 2 (finder 2; reproduced 2 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Both hold: a lone .py outside the package is skipped though .py is not INERT for python; codeql.yml has one job, analyze. This is the comment of a security scan's skip rule, so a maintainer could believe more is scanned on a pull request than is; the push to main analyses it. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 2 hand-picked quote(s) of the file's 26 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'skips only when EVERY file is INERT': python leg on one .py outside the package -> `skip`
  - CONTRADICTED: codeql.yml's `scope` job -> `['analyze']`

## D5-s2-11: verify, low
tools/pr/lang_subsets.py: 'Exit 0 always (advisory)' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: rc 1 on a malformed --diff; the caller treats any non-zero as advisory. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 2 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: exit 0 always: rc on a malformed --diff -> `1`

## D5-s2-12: verify, low
tools/pr/outside.py: 'each body produced by the writer itself, never copied here' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The fourth body is a literal in the test, and its text has one home in merge_train.py; a change there would not reach this check. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 53 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'each body produced by the writer itself': the carry text copied as a literal / in its writer -> `[1, 5]`

## D5-s2-13: verify, low
tools/pr/preflight.sh: 'its `Before step 1:` line' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The named line occurs 0 times in fix-review.md, so a reader sent there finds nothing. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 12 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: fix-review.md's `Before step 1:` line -> `0`

## D5-s2-14: verify, low
tools/pr/prepr.sh: 3 statements the code contradicts (C1)

- number: 3 of 3 (finder 3; reproduced 3 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Three of three. The first is the one that matters: the comment says the check binds nowhere while pr-contract runs it without `|| true`. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 3 hand-picked quote(s) of the file's 446 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: pr-contract runs `preflight.sh ... || true` -> `[]`
  - CONTRADICTED: 7c 'runs after 7b': line of the read / of step 7b -> `(5096, 5640)`
  - CONTRADICTED: 'no step from 3 to 3h runs a program in the foreground': functions called in $() there that start one -> `['privacy_line', 'hazard_line', 'inline_walk_line']`

## D5-s2-15: verify, low
h8_single_scenario.py: 'is run three times over its own' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Four unconditional sweep() calls. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 9 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: sweep runs three times -> `4`

## D5-s2-16: verify, low
host_zone_features.py: 'when a zone other than UTC reads it red' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: A mutant red under UTC alone is also KILLED (UTC is in ZONES and run_tree does not exempt it); the module docstring itself says 'at least one zone'. Marginal. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 16 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: killed by 'a zone other than UTC': zones a mutant run reads, and whether the verdict excludes UTC -> `(('UTC', 'America/New_York', 'Asia/Tokyo', 'Europe/Stockholm'), False)`

## D5-s2-17: verify, low
hotfile_conflicts.py: 'refuses (exit 2)' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: sys.exit(<str>) is 1. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 3 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: refuses with exit 2: rc of sys.exit(<str>) as the refusal spells it -> `1`

## D5-s2-18: verify, low
lane_reads_delivery.py: 'under one `strace -f -y`' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: One strace per step; the file's own later comment says so. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 22 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: one strace over the lane: 'exec /usr/bin/strace' sits inside a per-step loop -> `['For']`

## D5-s2-19: verify, low
merge_collision_names.py: 'Exit 0 always' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: rc 2 with no argument. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 2 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: exit 0 always: rc with no argument -> `2`

## D5-s2-20: verify, low
mode_legs.py: 'redraws the hot water of the step being served and the next ' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Space kW is redrawn with the hot water. The same file is one of D5-s2-71's broken seven. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 7 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: re-solve redraws the hot water: kW columns _step returns into levels[j] -> `[2]`

## D5-s2-21: verify, low
prepr_slot_nested.py: 'no slot, no label (:4192)' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Line 4192 is a path assignment; the sentence is true of take_slot, only the line number is stale. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 9 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: prepr.sh:4192 is the slot-less take -> `_d = pathlib.Path("dev/audit/rounds/round4/D6")`

## D5-s2-22: verify, low
r10_advisor_steady_bracket.py: 'The last line times ``reference_day``' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The ERRORS line is last. Trivial. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 11 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: last printed line times reference_day -> `print('ERRORS', len(allrows) - len(ok), [(r['hour'], r['ask'`

## D5-s2-23: verify, low
r10_carry_sink_barrier.py: 'count under that live owner's stage' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The code prints the literal key 'live', which is no stage of roster_lib; 'that live owner's stage' sends a reader to a stage key that is not there. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 1 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'count under that live owner's stage': a literal label instead of a stage; is 'live' a stage? -> `(True, False)`

## D5-s2-24: verify, low
r10_channel_running_rule.py: 'on a payload carrying only ``dhw_schedule``' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The payload also carries horizon. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 3 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: payload carrying only dhw_schedule -> `[['dhw_schedule', 'horizon']]`

## D5-s2-25: verify, low
r10_ci_layout_u4/unitcheck.sh: 'the caller passes no `with:`' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The caller passes five inputs, so the stated premise of the control is gone. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 1 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: the caller passes no with: -> `[('governance', ['base', 'light', 'machinery', 'selftests', 'stand_down'], False)]`

## D5-s2-26: verify, low
r10_ci_layout_u5/unitcheck.py: 'Then three plants' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Four plants. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 8 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: three plants -> `['1', '2', '3', '4']`

## D5-s2-27: verify, low
r10_cop_gate_vent.py: 'Four arms, all through' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Seven arms run, three are described. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 34 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: four arms -> `['arm_flow_window', 'arm_draw_window', 'arm_buffer_window', 'arm_cop_window', 'arm_cusum', 'arm_latch', 'arm_learners']`

## D5-s2-28: verify, low
r10_cop_partload.py: 'Four parts:' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Three, both in the docstring's own numbering and in main. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 11 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: four parts: numbered in the docstring / called by main -> `(3, ['partload', 'burst', 'solves'])`

## D5-s2-29: verify, low
r10_cop_partload_equiv.py: 'every RESULT count above must read 0' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Ran --identity: equiv_cells=40 and equiv_ties=7 are not 0. A reader applying the sentence would reject a good run. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 7 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: --identity: every RESULT count reads 0 -> `{'equiv_cells': '40', 'equiv_differs': '0', 'equiv_config_differs': '0', 'equiv_ties': '7', 'equiv_sign_only': '0', 'equiv_control_differs': '0', 'equiv_control`

## D5-s2-30: verify, low
r10_dhw_charge_settle_p90.py: 'Draw 5 min after the last heated sample.' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: 10 minutes at the 5-minute sample. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 9 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: draw 5 min after the last heated sample: gap in minutes at a 5-min sample, charge 07:30 for 10 -> `10`

## D5-s2-31: verify, low
r10_dhw_start_hysteresis.py: 'and judges raw set-point' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: WRITTEN_C is floored whatever STEP_SUPPORTED reads: 55 is judged, not 58. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 4 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'unsupported ... judges raw set-point': the judged value's expression -> `SETPOINT_C if STEP_C is None else math.floor(SETPOINT_C / STEP_C + 1e-09) * STEP_C`

## D5-s2-32: verify, low
r10_gate_stale_jobs/recover.py: 'For each attempt whose every stale job was really success' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: It prints both labels, FALSE and TRUE-RED. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 1 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'each attempt whose every stale job was really success': labels it prints -> `['FALSE', 'TRUE-RED']`

## D5-s2-33: weaken, low
r10_gh_read_retry_mutants.py: 2 statements the code contradicts (C1)

- number: 1 of 2 (finder 2; reproduced 2 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: One of two. '-> n-1 (when >= 0)' has n-1 as its subject, and the code emits n-1 exactly when n-1 >= 0 (n = 0..3 all agree), so that sentence is true. The other holds: a Python-target mutant runs py_selftest, not app_approve.sh. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 2 hand-picked quote(s) of the file's 26 text units, so it finds no further false sentence
- rows:
  - holds: '-> n-1 (when >= 0)', subject n-1: does the code emit n-1 exactly when n-1 >= 0, for n = 0..3 -> `[(0, False, False), (1, True, True), (2, True, True), (3, True, True)]`
  - CONTRADICTED: 'each mutant runs app_approve.sh --self-test': the self-test a Python mutant gets -> `['selftest if t == TARGET else py_selftest']`

## D5-s2-34: verify, low
r10_i1_sweep_guards.py: 'get_current_action's twelve sites' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Seven such operands in the function; the rest moved to helpers. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 2 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: get_current_action's twelve sites -> `7`

## D5-s2-35: verify, low
r10_mandate_guard_instances.py: '`gh_comment.py post --dry-run` for #201' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: RECORD_ISSUE is 3394. Same renamed fact as D5-s2-40's first row. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 1 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: posts for #201: the record issue the code passes -> `3394`

## D5-s2-36: refute, low
r10_plan_page_mutants.py: 'and every one for M0' is contradicted by the code

- number: 0 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: 'and every one for M0' is true. For M0 the driver runs plan_page.py, replan.py and state_docs.py. The fourth file, plan_phases.py, has no --self-test: run with the flag it prints 0 lines, and its docstring says plan_page.py's self-test runs its arms. So 0 files with a self-test are left out. The finder's check only asks whether the name PHASES stands in the tuple. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: none: the statement is true (I5 is the class it would have had)
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 11 text units, so it finds no further false sentence
- rows:
  - holds: M0 runs every file's own --self-test: {file: (run for M0, output lines its --self-test prints)} -> `{'PAGE': (True, 7), 'PLAN': (True, 434), 'STATE': (True, 211), 'PHASES': (False, 0)}`
  - holds: M0 runs every file's --self-test: plan_phases.py has a --self-test of its own? -> `(False, False)`

## D5-s2-37: verify, low
r10_pusher_reap_launch_mutants.sh: 'exact-once, or exit 3' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Ran the function: rc 1. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 8 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: exit 3 when an anchor is not found once: rc of sys.exit(<str>) -> `1`

## D5-s2-38: verify, low
r10_roster_sync_base.py: 'The fixture is built twice' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Three builds. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 4 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: fixture built twice -> `['base', 'head', 'head_noapply']`

## D5-s2-39: verify, low
r10_sav_baseline_mutants.py: 'Three mutants are retired' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Two retired. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 3 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: three mutants retired -> `2`

## D5-s2-40: verify, low
r10_seat_selftests_mutants.py: 2 statements the code contradicts (C1)

- number: 2 of 2 (finder 2; reproduced 2 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Two of two: the record issue is 3394; both mutant anchors occur 0 times in ruleset_cutover.py, so -1 and -2 skip nothing and the driver cannot apply them. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 2 hand-picked quote(s) of the file's 97 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: the #201 line: record issue of record_beat.py -> `3394`
  - CONTRADICTED: ruleset_cutover -1/-2 'skip' a half: their anchors' occurrences in the instrument -> `[0, 0]`

## D5-s2-41: verify, low
r10_tick_owed_level.py: 'followed by four event lines' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Five lines of four kinds; the parenthesis lists the OWED and the POSTED as one. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 2 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: four event lines -> `5`

## D5-s2-42: verify, low
r10_train_raise_hold_mutants.sh: 'runs both self-tests' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: S1 and S2 run the replay's self-test alone. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 5 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: each mutant runs both self-tests: mutants (mutr) that run only the replay's -> `['S1', 'S2']`

## D5-s2-43: verify, low
r10_two_zone_hhl_inert.py: 'only when every two_zone_* line is 0' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Ran it: three two_zone_* lines are not 0 on a tree where the plan arm reads 0, so the stated rule can never be met. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 1 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: every two_zone_* line is 0 when inert: lines that read non-zero on this tree, where the plan arm reads 0 -> `['RESULT two_zone_sysid_steps=None,None,None', 'RESULT two_zone_heavy_sysid_steps=2.605,2.605,2.605', 'RESULT two_zone_plant=[(0.33, 2.26)]']`

## D5-s2-44: weaken, low
r10_vent_probe_companion.py: 'side=-1)`` -- the primitive's default' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The sentence has two readings. Read of `side`, it is false: the default is 1. Read of the 'bare' Cusum it describes (no reference), it is true: reference_hours defaults to None and the COP-health watch uses that. The parenthesis fits only the second reading, since that watch passes side=1. An ambiguous line, not a plain contradiction. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 5 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'side=-1 -- the primitive's default ... (the COP-health watch uses it)': side reading -> `{'default side': 1, 'default reference_hours': None, 'side=-1 alone leaves reference_hours': None, 'COP-health call': 'Cusum(threshold=COP_HEALTH_THRESHOLD, dri`

## D5-s2-45: verify, low
r10_weekday_range_twins.py: 'range with its own wrap' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The selector calls the shared cyclic_span, so the census's premise of two spellings is gone. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 4 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: weekday selector has its own wrap: calls of the shared cyclic_span -> `1`

## D5-s2-46: verify, low
r11_advisor_measures.py: 'beside the estimate's two ends at the loop's first solve' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The ends are asked at 09:00 of each loop day and averaged; the module docstring says so. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 18 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: ends 'at the loop's first solve': ends asked per loop day and averaged -> `['range(1, LOOP_DAYS + 1)']`

## D5-s2-47: verify, low
r11_dhw_unflagged_charge_heat.py: '(time, reading, heating, true_offset_k)' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Three-tuples; the docstring goes on to explain the absent field. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 8 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: rows (time, reading, heating, true_offset_k): width -> `{3}`

## D5-s2-48: verify, low
r11_nightly_gate_replay.py: 'against five lanes a night' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Six lanes; the code multiplies by len(LANES). Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 2 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: five lanes a night -> `6`

## D5-s2-49: verify, low
r11_owner_criteria.py: 'one met and one unmet plant per criteria file' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: D10 has two met plants; the other three files have one and one. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 1 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: one met and one unmet plant per criteria file -> `{'D10 met': 2, 'D10 unmet': 1, 'D4 met': 1, 'D4 unmet': 1, 'D5 met': 1, 'D5 unmet': 1, 'D9 met': 1, 'D9 unmet': 1}`

## D5-s2-50: verify, low
r11_owner_flow_meter_house.py: 'and PC +30.00 (as scale 1.30)' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Bias is against the true scale, so a right answer at 1.30 reads 0.00, and the code voids a run that does NOT read 0. The header states the opposite sign of a good run. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 1 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: PC reads +30.00 at scale 1.30: the code's bias there, and what it voids on -> `(0.0, True)`

## D5-s2-51: verify, low
r11_owner_scenario_savings.py: 'Analytical `flat` and `scaled`' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: No flat drive anywhere in the code. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 11 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: a `flat` analytical drive: string 'flat' in the code -> `0`

## D5-s2-52: verify, low
r11_owner_wood_cost_saving.py: 'Three arms, each printing' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Four arms, and the docstring itself lists four bullets. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 8 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: three arms -> `['arm_plan', 'arm_ledger', 'arm_floor', 'arm_removed']`

## D5-s2-53: verify, low
r12_capacity_envelope_solve.py: 'dev/audit/rounds/round12/D2/m2_capacity_solve.py' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The header's command names a file that is not in the tree, so copied as written it cannot start. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5; N-move-stale-path is near, but no executable consumer holds the path, only the header
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 4 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: the command's file exists -> `False`

## D5-s2-54: verify, low
r12_circulation_tank_stop.py: '``off`` (stands all day)' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: `return out >= 0`: not below freezing. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 22 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: ``off`` stands all day: the rule -> `['return out >= 0']`

## D5-s2-55: verify, low
r12_direct_slab_curve.py: 'refuses the row, but for an entity' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: No statement reads `unread` to refuse; it is stored in the row. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 9 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: an inert stored key refuses the row: raises/exits that read `unread` -> `[]`

## D5-s2-56: verify, low
r12_emitter_rows.py: 'its own ``emitter_evidence.EmitterEvidence``' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The product has no emitter_evidence module; the harness imports its own copy, so its figures are not the product's. The most consequential of the harness rows for a developer. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 10 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: the product's own emitter_evidence: a product module / the module imported -> `(False, ['emitter_evidence_p1'])`

## D5-s2-57: verify, low
r12_inherited_selftest_steps.py: 'The (conclusion, red step names) of the self-test job' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The whole row is returned; the caller reads indices 1 and 3. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 3 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: returns (conclusion, red step names): indices its caller reads off the row -> `['1', '3']`

## D5-s2-58: verify, low
r12_simplify_p09.py: '(30..120, multiple of 15)' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: 15 passes; 10 satisfies the lower bound and fails the multiple. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 8 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: every in 30..120 by 15: what the guard lets through -> `[15, 30, 45, 60, 75, 90, 105, 120]`

## D5-s2-59: verify, low
r12_slow_device_cycles.py: 'Not one line of ThermalModel is in the plant.' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The House plant takes its hot-water draw hours from ThermalModel.dhw_draw_rates (scaled and jittered); two further ThermalModel uses stand in the same source. An independence claim that is not met. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 16 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: no line of ThermalModel in the plant: ThermalModel calls inside the plant classes' source -> `3`

## D5-s2-60: verify, low
r9_rc_blas_kernel_red_f21_p3.py: 'every two-zone figure re-solved with the BLAS' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Two of the three two-zone figures; the seeded one is not. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 14 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: every two-zone figure re-solved pinned: two-zone figures taken / re-solved -> `(3, 2)`

## D5-s2-61: verify, low
room_lift_solve.py: 'B and C at theirs' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: C reads 4.4 K over its target, B 0.4 K. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 2 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: rooms B and C at their targets: |reading - target| -> `{'climate.b': 0.4, 'climate.c': 4.4}`

## D5-s2-62: verify, low
sav_reasons_booking.py: 'it always exits 0' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Non-zero when pointed at a directory that is no such tree; 0 on a proper run. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 4 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: always exits 0: rc pointed at a directory that is no such tree -> `2`

## D5-s2-63: verify, low
ux10_flow_into_model.py: 2 statements the code contradicts (C1)

- number: 2 of 2 (finder 2; reproduced 2 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Two of two. The same file is one of D5-s2-71's broken seven. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 2 hand-picked quote(s) of the file's 8 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: _single_zone_rates exists in production -> `0`
  - CONTRADICTED: one SCALE line per variant: figure lines printed a variant -> `11`

## D5-s2-64: verify, low
vendor_text_census.py: 'prints `thermia 1`' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: A letter's case. Trivial. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 1 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: prints `thermia 1` -> `Thermia`

## D5-s2-65: verify, low
docs/img/card/make_card_figures.mjs: 'so the generator needs no closure entry' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: The file is listed in closures.json under inert_reads, because tests/class_ratchet.py reads it; 'nothing under tests/ reads it' is false. It is still true that changing it selects no gate script. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 32 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: the figure generator 'needs no closure entry': entries naming it -> `1`

## D5-s2-66: verify, low
The card gives no idle reason for a 0.05-0.1 kW step dashboard-card.md calls idle

- number: 5 of 21 (finder 2; reproduced 2 draws of 6 (0.06, 0.09 kW); with --perturb 0)
- metric: draws on a 0.01 kW grid from 0 to 0.20 that channel_heating_steps calls idle and the card's RUNNING_KW test does not
- method: v2_card_tools.py (own check beside the finder's card_idle_rule.mjs); whole paragraph and code read
- attacks: Independent grid of 0.01 kW: 5 of 21 draws (0.06 to 0.10 kW) are idle to the plan and unexplained by the card. Reachable but rare: 36 of 8688 planned space steps in the golden plans lie in that band (0.4 %). The user sees no explanation on such a step; nothing is heated wrongly. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Yes: the card and the plan in a real install; no stub symbol decides it, the production code is read or called directly.
- class: P2 (one fact, two predicates that disagree); the finder's N-duplicated-rule needs copies that agree
- seam rule enumerates: true: the grep lists every use of the card's threshold
- rows:
  - CONTRADICTED: draws the plan calls idle and the card's hover leaves unexplained -> `[0.06, 0.07, 0.08, 0.09, 0.1]`

## D5-s2-67: refute, low
tests/features_actuation.py: 16 comment units hold a sentence over 40 words (C5)

- number: 0 of 476 (finder 16; reproduced 16 units; with --plant long rises 569 to 570)
- metric: units holding a sentence over 40 words once comment markers and noqa tags are removed
- method: v2_long_sentences.py (own check beside the finder's comment_check.py); whole paragraph and code read
- attacks: The 16 are an artefact of counting comment markers. The finder's splitter takes the joined text with its `#` line markers and `noqa: E402` tags: each `#` counts as a word, and a `#` after a full stop hides the sentence break. With the markers out, the same splitter and limit leave 1 unit of 476, and that one (line 8664) is a five-row table, not a sentence. The perturbation moves the count but cannot show this. Control: a planted 45-word comment still counts. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: none: the finding does not stand (N-comment-style is the class it would have had)
- seam rule enumerates: false: it lists unit rows by raw word count, 16 rows of which 0 are long sentences
- rows:
  - holds: units with a sentence over 40 words -> `{'over 40, split at . ! ?': 0, 'also split at ;': 0, 'blocks': 941}`

## D5-s2-68: verify, low
docs/architecture.md: 'Each is reached through a Home Assistant entity or service, ' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_docs.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: Open-Meteo and Tibber are reached by HTTP, one request site each; 'never imported' holds. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Yes: a reader document; no stub symbol decides it, the production code is read or called directly.
- class: I5 (docs or comments stale against the code), not a new class
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 108 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'each ... through a Home Assistant entity or service': HTTP requests in production -> `[('open_meteo.py', 1), ('price_model.py', 1)]`

## D5-s2-69: verify, low
tools/pr/cancel_superseded.py: 'sweep, pinned arm by arm (each names the mutant it kills)' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_card_tools.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: 14 sweep arms follow the comment and none names a mutant. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 49 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: 'each names the mutant it kills': arms after the comment / labels or comments there naming one -> `(14, 0)`

## D5-s2-70: verify, low
r10_product_page.mjs: 'What layout gives every element but the progress line' is contradicted by the code

- number: 1 of 1 (finder 1; reproduced 1 contradicted statements; with --perturb 0)
- metric: statements of the finding that my own check contradicts when the whole sentence is read
- method: v2_harness_headers.py (own check beside the finder's claims.py); whole paragraph and code read
- attacks: SVG elements are left out as well, so a layout change inside an inline SVG is not seen by that check. Perturbation: it edits the quoted text only, so it falls to 0 for a wrong check as well (it did for D5-s2-36); it proves the quote is delivered, not that the code disagrees. My check is the test of that. Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (docs or comments stale against the code); the finder's N-comment-style is for sentences over 40 words
- seam rule enumerates: false: it re-evaluates 1 hand-picked quote(s) of the file's 24 text units, so it finds no further false sentence
- rows:
  - CONTRADICTED: every element but the progress line: SVG elements excluded too -> `True`

## D5-s2-71: verify, low
7 of 29 harnesses re-run by their documented command fail at the baseline; 11 of 46 stated RESULT values not printed

- number: 7 of 7 (finder 7; reproduced broken=7 stated=46 stale=11; --repair broken=6; --perturb stale=42)
- metric: of the seven named harnesses, those whose header command, with the header's PYTHONPATH, exits nonzero in a clean clone
- method: v2_broken_harnesses.py (own check beside the finder's expect_rerun.py); whole paragraph and code read
- attacks: Seven of seven fail when run with each header's own PYTHONPATH and arguments; a healthy harness beside them exits 0. Four give a traceback, three a clean refusal, so 'gets a traceback' overstates. Repair arm: broken 7 to 6, and the null control then reads 0.674 as stated. The list is not complete: r10_duty_switch_section.py (NameError) and r10_plan_issues_chart_mutants.py (abort, 0 occurrences) also fail as documented (leads below). Contention: a count, immune (load1 0.5 to 2.7, thread_factor 1.0).
- reachable: Not in Home Assistant: a developer file (comment or header), read by whoever maintains or re-runs it.
- class: I5 (headers stale against the code)
- seam rule enumerates: false: it runs 29 chosen harnesses, and two harnesses outside that list also fail as documented

## Ledger sample (30 rows a ledger, seed 13, verdict `true`)

ledger_sample.py draws the rows and prints each sentence; ledger_checks.sh holds the executed checks, the rest were read beside the code.

| ledger | drawn | false | unsupported | miss rate |
|---|---|---|---|---|
| ledger_m3.tsv (documents) | 30 | 0 | 2 | 2/30 (7 %), none false |
| ledger_m4.tsv (comments) | 30 | 2 | 1 | 3/30 (10 %), two false |
| seat D5-s2 | 60 | 2 | 3 | 5/60 (8 %) |

- m4-26 `dev/audit/harnesses/r10_duty_switch_section.py#52aeaf5072`: false. 'Gives it the names the script had bound by then, and runs it': the header command ends in `NameError: name '_PaCoord' is not defined`, rc 1. Lead.
- m4-7 `dev/audit/harnesses/r10_plan_issues_chart_mutants.py#4f280a3fa9`: false. 'Each behaviour ... dies alone': the header command aborts at mutant not-first, whose text occurs 0 times, rc 2, so the later ones never run. Lead.
- m4-5 `tools/pr/prepr.sh#18d456726a`: unsupported. 'Failed once in five serial runs ... did not reproduce in 18 more' is history no check in the tree settles, yet the row says true.
- m3-20 `README.md#16ef0ca10b`: unsupported. 'Needs ...' omits a condition the code adds: flow_setpoint_driven also requires that the plan writes no compressor power.
- m3-27 `docs/configuration.md#e2cfd86c3c`: unsupported. 'About a week of daily firings settles it' is a figure the row's anchor does not carry; no check of it was found.

Confirmed by execution among the rest: m3-22 (experiment_interval: 60 to 30, 20 and 25 to 15, 10 to 10), m3-29 (power floor 0.8, 1.5 and 0.2 kW), m3-11 (range 0.02 to 5.0), m4-9 and m4-11 (self-test and run rc 0), m4-17 (RESULT, PRS and CLAUSE lines printed).
