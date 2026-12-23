# D5-s5, round 12

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Scope: the 18 files of this seat changed since the r12pre intake baseline.

## Method

`common.py` lists the units with `text_ledger.py`. Each `checks/part_*.py` holds one check per unit, which drives the code the unit describes; `ledger_m4.py` runs them and writes `ledger_m4.tsv`. `mech.py` measures sentence length (C5) and unresolved citations (C2). `behaviour.py` gives one number per finding, each with a one-line perturbation applied in memory.

Set `AUDIT_GIT_CHECKOUT` to a full clone for the rows that read history. Measure with the baseline's own `dev/governance/roles/`: a newer `fixer.md` turns one `bus.sh` row false.

Result: 476 units, 371 true, 53 false, 1 unverifiable, 51 without a claim. 38 units hold a sentence over 40 words.

## Findings

| id | severity | class | number | perturbed | title |
|---|---|---|---|---|---|
| D5-s5-01 | medium | bug | 2 | 0 | mutant_run.py: same-length string fixes draw no LINE_REVERT; 11 units false |
| D5-s5-02 | low | hygiene | 2 | 0 | bus.sh: 20 comment units contradict the code |
| D5-s5-03 | low | bug | 1 | 0 | p2_fact_twice.py: documented --control raises on a stale plant anchor; 4 units false |
| D5-s5-04 | low | bug | 2 | 1 | n_step_grid.py: documented --perturb-write and --perturb-freq raise AssertionError |
| D5-s5-05 | low | bug | 1 | 0 | p11_write_record.py: accepted guard number_reading() is not None for unavailable; 3 units false |
| D5-s5-06 | low | bug | 1 | 0 | n_uncleared_issue.py: a clear gated through a local is not read as gated; 2 units false |
| D5-s5-07 | low | bug | 3 | 0 | n_silent_zero.py: family C1 never matches an n_ key it documents |
| D5-s5-08 | low | hygiene | 1 | 0 | n_swallowed_failure.py: "package helpers" are only same-file helpers; 2 units false |
| D5-s5-09 | low | hygiene | 1 | 0 | p1_nonfinite_input.py: header rules for window and dyn-timedelta differ from the code |
| D5-s5-10 | low | hygiene | 12 | 11 | n_staleness.py: QUIET lacks 12 keys its header says it was extended with |
| D5-s5-11 | low | hygiene | 3 | 2 | n_leaf_imports_solver.py: three header figures are wrong at the commits they name |
| D5-s5-12 | low | hygiene | 1 | 0 | n_finally_return.py: header names a hooked symbol and a RESULT key the run lacks; 3 units false |
| D5-s5-13 | low | hygiene | 1 | 0 | n_solve_recompute.py: lists a solar-client refresh as a planner solve; 2 units false |
| D5-s5-14 | low | hygiene | 2 | 0 | n_stale_step_actuation.py: the action is no longer cut once per solve |
| D5-s5-15 | low | hygiene | 38 | 10 | 38 comment units in 9 in-scope files hold a sentence over 40 words |

### D5-s5-01: mutant_run.py: same-length string fixes draw no LINE_REVERT; 11 units false

The driver says each 1:1-modified line is reverted so the fix itself is a candidate mutant, but a change of one string for another of the same length draws none. 11 comment units of tools/audit/seat/mutant_run.py state what the code under them does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py mutant_masked_fix`
- Metric: 1:1-modified lines, of 2 swapping one string for another of the same length, that draw no LINE_REVERT
- Perturbation: behaviour.py mutant_masked_fix --perturb: the no-change test in _revert_mutants compares the lines instead of their masked text (2 to 0)
- Symbol: `tools/audit/seat/mutant_run.py:_revert_mutants`

- a3df702656 (line 2): a red NULL prints UNMEASURED NULL (KILLED NULL is never printed); `elif c:` becomes `elif False:`; a non-zero float is doubled (2.5 to 5.0); LINE_REVERT is drawn for a spacing-only change and not for a same-length string change; a renamed-and-edited file is not mutated (--diff-filter=AM with rename detection)
- ca079a4376 (line 268): it makes at most 20 kill rounds (range(20), 0.05 s apart) and then returns with members still listed
- 80b35338f2 (line 284): a command killed by a signal returns the negative signal number, so one that dies of SIGINT returns -2 (FORKCAP_RC) though nothing forked, and SIGHUP returns -1 (TIMEOUT_RC)
- f58b20f91e (line 345): the arithmetic holds, but 'the overlay' is defined nowhere a reader of the tool can resolve: no tracked script or workflow sets MUTANT_RUN_TIMEOUT_S
- 1f790d184c (line 496): each item is a 4-tuple (file, added line numbers, removed texts, hunk start line)
- 8a46cac3cd (line 589): a def or import inside a top-level if/try is left out although assignments there are collected, and comprehension variables are reported as module names
- 0004c85fb1 (line 606): for `import` statements only the `as` form is followed: after a plain `import m`, `m.gone` is not reported, so its revert is run (and killed by AttributeError) instead of being HAND-OWED
- dd6465af5d (line 634): the no-change test masks string literals and only strips line ends: a same-length string change draws no revert, and an inner spacing-only change draws one
- a6b7a3fa04 (line 788): it returns every existing file the command names, tracked or not (is_file() is the only test)
- 9a7fc6f480 (line 799): the line set is every line the spec's `old` text spans (plus one after a trailing newline), unchanged lines included, not the lines the mutant edits; a multi-line STMT_DEL gives only its first line
- ddb370d86e (line 681): within a rank and file, every STMT_DEL follows all the line-operator mutants (it is appended per file), so line numbers go back

### D5-s5-02: bus.sh: 20 comment units contradict the code

The usage header still says dispatch refuses a head with no delivery row, which it mints for; 20 comment units of tools/audit/seat/bus.sh state what the code under them does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py bus_refs_omitted`
- Metric: ref families bus.sh writes that snapshot(), commented "every bus ref", does not print
- Perturbation: behaviour.py bus_refs_omitted --perturb: snapshot's awk pattern also matches design and design-verdict (2 to 0)
- Symbol: `tools/audit/seat/bus.sh:snapshot`

- 2d02a5f902 (line 2): dispatch mints a nonce for a head with no delivery row (retired, lines 154-156, 791 ff); the script uses bash arrays (topic=() in carry_landed, arms=() in orphans); orphans calls `gh pr list` for the merged arm (a REST/GraphQL call with a token) unless HPO_BUS_MERGED is set; watch prints BUS undispatched/unconfirmed only with --post; app_comment.sh accepts a merge verdict at a head it carries to, not only at exactly the live head
- 98e38b1073 (line 154): delivery_row.sh's self-test never reads bus.sh; the comparison of the two ROW_DIR values is in bus.sh's own self-test (line 2224)
- cb3a41b6fb (line 169): the guard refuses at load, but not every ref-moving subcommand posts: push-design and push-design-verdict move design/<topic> and design-verdict/<topic> and nothing ever posts them through $POSTER
- 2a36448a82 (line 206): a pending head (classify rc 3) whose inherited read says INHERITED with tip=green returns 5 with REPAIR-OWED, not PENDING/3
- 4c25201f3f (line 506): the no-op behaviour holds, but post_verdict signs nothing: it only verifies; `<pr> <tree>` is signed in confirm_locked
- 959b33e06f (line 525): only handoff, handoff-body, review and verdict are listed; design/ and design-verdict/ refs are left out
- e8fe469c60 (line 924): cloud_relay.sh topic_verdict reads the topic:<topic> records, and dispatch-handoff with a known PR reads the live head through gh and CI through classify --stage review (review_gate)
- 030c34dac6 (line 1025): append_commit answers the existing tip for a same-tree replay (sametree), so verdict/<pr> does not move; post_verdict refuses 'already posted' without the pre-check having prevented any move
- 90c3770668 (line 1235): open_pr.sh's two spellings are fix/<topic> and fix/<topic>-pr; it never de-prefixes. bus.sh probes four names (exact, -pr, and both de-prefixed)
- ab51ba49db (line 1283): dispatch accepts a head with no row (card C5), and the loop writes rows for 7, 9, 12, 21, 22, 24 and 30-54, not only the six named
- 810e9f3adb (line 1381): raw() only writes the commit object in the seat clone and prints its sha; nothing reaches origin until a caller pushes it
- 26f36ef148 (line 1934): append_commit reads the tip with ls-remote BEFORE its fetch; there is no window between 'fetch of the bus ref' and 'its read of the tip'
- 2b49bc90d3 (line 2018): the guard behaves as said, but 'every other call in this self-test sets it' is false: the waiting-watch call sets only HPO_BUS_STATE
- b547f9f62c (line 2048): mkc commits a tree holding ONLY <file> (mktree of one entry): every other file of the parent is deleted
- f6cba51da1 (line 2053): mkd commits a tree holding ONLY <dir>/<file>: every other file of the parent is deleted
- e51626a21c (line 2215): dispatch requires no delivery row and reads no ROW_DIR (retired, card C5): it mints at a head with none
- bc574fe009 (line 2249): chk takes no arguments: it writes the stub that reads the name/status lines from $W/checks-in
- 2c7275df6d (line 2314): the pull request 30 arms are ABOVE this comment, not below
- 51d4da3a72 (line 2377): rounds are the DISTINCT blocked heads (blocked_rounds: sort -u), not the blocked commits
- b7c0ed9ba8 (line 2667): fx only commits and prints the head; the pull ref is pushed by aset

### D5-s5-03: p2_fact_twice.py: documented --control raises on a stale plant anchor; 4 units false

--control, documented to re-find every judged site, raises AssertionError at the baseline; 4 comment units of tools/audit/classes/p2_fact_twice.py state what the code under them does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py p2_stale_control_plants`
- Metric: PLANTS rows whose anchor text is not in the package exactly once
- Perturbation: behaviour.py p2_stale_control_plants --perturb: the D2-s1-01 plant is re-anchored on text the package holds (1 to 0)
- Symbol: `tools/audit/classes/p2_fact_twice.py:PLANTS`

- b44ae11f36 (line 1): --control dies on a stale plant anchor; --perturb is not +1 for F02, F03, F04, F13; F13 accepts a refresh anywhere in the function, before the run included
- 3f667de7af (line 191): only the two HOUSE_ONLY keys are examined; ZONE_ONLY is defined and never read
- 777406b332 (line 616): control() raises on a stale plant anchor instead of re-planting
- 93da69511f (line 827): coordinator.py holds no such InputReader(...) call, so the plant asserts and removes nothing; '5204's shape -> 9178's' resolves to nothing in the tree

### D5-s5-04: n_step_grid.py: documented --perturb-write and --perturb-freq raise AssertionError

1 comment unit of tools/audit/classes/n_step_grid.py states what the code under it does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py step_grid_modes_failed`
- Metric: of the two documented modes, how many raise before printing a count
- Perturbation: behaviour.py step_grid_modes_failed --perturb: the --perturb-write anchor becomes the text inputs.py holds (2 to 1)
- Symbol: `tools/audit/classes/n_step_grid.py:package_sources`

- 53f763b596 (line 1): --perturb-write and --perturb-freq both die with AssertionError (exit 1, no counts): the source text they replace is no longer in inputs.py or coordinator.py (n_step_grid.py:233-242); only --perturb moves the count

### D5-s5-05: p11_write_record.py: accepted guard number_reading() is not None for unavailable; 3 units false

The P11 rule counts a number_reading() is-None test as an availability guard, but that reader answers an unavailable state with an object; 3 comment units of tools/audit/classes/p11_write_record.py state what the code under them does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py p11_guard_misses_unavailable`
- Metric: 1 when number_reading returns an object for an unavailable state
- Perturbation: behaviour.py p11_guard_misses_unavailable --perturb: number_reading answers None for the unavailable state (1 to 0)
- Symbol: `custom_components/heatpump_optimizer/inputs.py:number_reading`

- 6db2ff78aa (line 2): number_reading returns None only when there is no state object; an unavailable or non-numeric state returns NumberReading(value=None, ...)
- c0ed08f244 (line 39): number_reading returns None only when there is no state object; an unavailable or non-numeric state returns NumberReading(value=None, ...)
- affd742694 (line 83): three passes (range(3)), not a fixed point: a wrapper chain of depth 4 or more is not a writer

### D5-s5-06: n_uncleared_issue.py: a clear gated through a local is not read as gated; 2 units false

The comment says a local bound from a module global counts; it never does. 2 comment units of tools/audit/classes/n_uncleared_issue.py state what the code under them does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py uncleared_local_gate_missed`
- Metric: 1 when a clear behind `cause = G.pop(k); if not cause: return` reads as not gated
- Perturbation: behaviour.py uncleared_local_gate_missed --perturb: a local bound from a module global adds that global to the tested names (1 to 0)
- Symbol: `tools/audit/classes/n_uncleared_issue.py:_restart_gated`

- 350a8fb7ad (line 2): Ids raised through SetpointNotices.report are folded into one '$issue_id' entry, not listed; restart_gated is reported only for persistent issues (n_uncleared_issue.py:172), so it is no seam condition of its own; and _clear_worker_fallback, the given example, is not restart_gated at this tree
- 4ea73757d2 (line 97): Such a local does not count: it is added to `names`, but the test is `names & globs` and the local is not a module global, so the clear is not marked restart_gated (n_uncleared_issue.py:97-104)

### D5-s5-07: n_silent_zero.py: family C1 never matches an n_ key it documents

1 comment unit of tools/audit/classes/n_silent_zero.py states what the code under it does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py silent_zero_n_keys_missed`
- Metric: of 3 planted n_<noun> keys, how many MEAS does not match
- Perturbation: behaviour.py silent_zero_n_keys_missed --perturb: MEAS alternative ^n_ becomes ^n_\w+ (3 to 0)
- Symbol: `tools/audit/classes/n_silent_zero.py:MEAS`

- bc2ba8debd (line 1): C1 does not match an n_ key: MEAS anchors '^n_' with '$', so only a key that is exactly 'n_' counts. D2 flags every `.get(k) or {}|[]` under tools/, including one whose emptiness is checked on the next line.

### D5-s5-08: n_swallowed_failure.py: "package helpers" are only same-file helpers; 2 units false

2 comment units of tools/audit/classes/n_swallowed_failure.py state what the code under them does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py swallowed_cross_file_helper`
- Metric: seams reported for a handler whose helper in another module logs at WARNING
- Perturbation: behaviour.py swallowed_cross_file_helper --perturb: the helper lookup reads every package module (1 to 0)
- Symbol: `tools/audit/classes/n_swallowed_failure.py:main`

- edff5776f2 (line 2): Only helpers defined in the handler's own file count (n_swallowed_failure.py:201-203 looks in funcs[f]); a handler calling a WARNING-logging helper from another package module is still listed as a seam
- 82165ac89f (line 201): The lookup covers one level of functions in the handler's own file only, not package helpers (n_swallowed_failure.py:202 funcs[f].get(name))

### D5-s5-09: p1_nonfinite_input.py: header rules for window and dyn-timedelta differ from the code

1 comment unit of tools/audit/classes/p1_nonfinite_input.py states what the code under it does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py p1_inline_read_missed`
- Metric: 1 when timedelta(hours=raw["h"]) is not listed as a seam
- Perturbation: behaviour.py p1_inline_read_missed --perturb: the dyn-timedelta rule also takes a subscript expression (1 to 0)
- Symbol: `tools/audit/classes/p1_nonfinite_input.py:scan_module`

- b6720a6b37 (line 2): window: FLAG unless some name anywhere in the function is compared with two operands, related to the window or not, and a function comparing nothing is flagged; dyn-timedelta: only a bare name assigned from .get()/['k'] is a seam

### D5-s5-10: n_staleness.py: QUIET lacks 12 keys its header says it was extended with

1 comment unit of tools/audit/classes/n_staleness.py states what the code under it does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py staleness_quiet_missing`
- Metric: limits real() lists that have no QUIET entry
- Perturbation: behaviour.py staleness_quiet_missing --perturb: one missing key is given a QUIET entry (12 to 11)
- Symbol: `tools/audit/classes/n_staleness.py:real`

- 42f90f55ef (line 2): QUIET has not been extended with every key the package has gained: many seams have no entry and are flagged 'unknown' whatever their limit (including unbounded ones)

### D5-s5-11: n_leaf_imports_solver.py: three header figures are wrong at the commits they name

1 comment unit of tools/audit/classes/n_leaf_imports_solver.py states what the code under it does not do.

- Command: `AUDIT_GIT_CHECKOUT=<full clone> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py leaf_figures`
- Metric: header figures that differ from the module's own counters at the named commits
- Perturbation: behaviour.py leaf_figures --perturb: "over 105 modules" becomes "over 95 modules" (3 to 2)
- Symbol: `tools/audit/classes/n_leaf_imports_solver.py:main`

- 37a01e9557 (line 1): At 92d38ecb the package has 95 modules, not 105. At 234087a510^1 the 7 leaf seams do not include store (it loads neither optimizer nor scipy there). store.py is imported by 15 modules at 99eb4ec1c3, not 22. A module that imports the optimizer directly and also the coordinator is counted via_coordinator, not as a seam.

### D5-s5-12: n_finally_return.py: header names a hooked symbol and a RESULT key the run lacks; 3 units false

3 comment units of tools/audit/classes/n_finally_return.py state what the code under them does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py finally_result_keys`
- Metric: RESULT keys named under Expected: that main() never prints
- Perturbation: behaviour.py finally_result_keys --perturb: the re-introduction RESULT is printed under the documented key (1 to 0)
- Symbol: `tools/audit/classes/n_finally_return.py:main`

- 1c1ed75bfa (line 1): main() never calls tests/nightly_ha.py:_async_check_a4; it runs a synthetic coroutine built from text. The runtime keys are runtime_swallowed_control and runtime_swallowed_reintroduced, not runtime_swallowed.
- 794ad40ae4 (line 66): CLEAN holds one finally, which both releases the lock and breaks inside its own loop; there are not two.
- c72c459370 (line 134): Neither arm drives the R9 seam; both run the synthetic coroutine shaped(), built from text.

### D5-s5-13: n_solve_recompute.py: lists a solar-client refresh as a planner solve; 2 units false

2 comment units of tools/audit/classes/n_solve_recompute.py state what the code under them does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py solve_recompute_not_planner`
- Metric: sites seams() lists whose receiver is the Open-Meteo client
- Perturbation: behaviour.py solve_recompute_not_planner --perturb: async_refresh leaves TRIGGERS (1 to 0)
- Symbol: `tools/audit/classes/n_solve_recompute.py:seams`

- 56b0ab4ca6 (line 1): Calls are matched by name only: coordinator.py:6994 self._open_meteo.async_refresh (the solar data client, no solve) is listed as a seam.
- 385a748909 (line 50): The branch is a no-op and is not the argument case: an executor call has a name. Arguments are matched by the loop over node.args below, for every call.

### D5-s5-14: n_stale_step_actuation.py: the action is no longer cut once per solve

1 comment unit of tools/audit/classes/n_stale_step_actuation.py states what the code under it does not do.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py stale_step_recuts`
- Metric: re-cuts of the action over two step boundaries with no solve between
- Perturbation: behaviour.py stale_step_recuts --perturb: step_gate answers False (2 to 0)
- Symbol: `custom_components/heatpump_optimizer/pump_arbiter.py:_step_writes`

- 91a6333c34 (line 1): The action is not cut once per solve: the arbiter's one-minute step tick calls coordinator._cut_action again at each new plan step where step_gate holds (pump_arbiter.py:2136-2193, coordinator.py:7631-7636), so a later write reading _current_action carries the covering step's value, not the last solve's cut

### D5-s5-15: 38 comment units in 9 in-scope files hold a sentence over 40 words

38 of the 476 units hold a sentence over 40 words, the limit of criterion C5.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/mech.py --list`
- Metric: units holding a sentence of more than 40 words, lists, tables and usage lines excluded
- Perturbation: mech.py --split: a clause break (semicolon, colon, dash) ends a sentence (38 to 10)
- Symbol: `tools/audit/text_ledger.py:enumerate_units`

- Per file: tools/audit/classes/n_dropped_refresh.py 1, tools/audit/classes/n_finally_return.py 1, tools/audit/classes/n_leaf_imports_solver.py 1, tools/audit/classes/n_mode_coupled_write.py 1, tools/audit/classes/n_step_grid.py 1, tools/audit/classes/n_swallowed_failure.py 1, tools/audit/seat/bus.sh 28, tools/audit/seat/mutant_run.py 3, tools/audit/seat/nightly_ha_local.sh 1. The longest: mutant_run.py line 2 (82 words), bus.sh line 713 (73).

## Non-findings

- The ledger rows every unit and a planted unit is refused: units=476 rows=476 unrowed=0 orphan=0 malformed=0 plant_refused=1 (`python3 tools/audit/text_ledger.py check dev/audit/rounds/round12/D5/s5/ledger_m4.tsv tools/audit/classes/n_dropped_refresh.py tools/audit/classes/n_finally_ret...`)
- 371 comment units are true of the code under them: true=371 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/ledger_m4.py`)
- n_dropped_refresh.py, n_mode_coupled_write.py, ratchet.py and nightly_ha_local.sh hold no false unit: no false[<file>] line for the four (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/ledger_m4.py`)
- MECHANICAL_CLASSES in bus.sh is the set fixer.md lists, at the baseline fixer.md: true=1; a newer fixer.md over the baseline export reads false, a gap of the export and not of the code (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/ledger_m4.py --only 'bus.sh#cb1e23b643'`)
- bus.sh self-test at a full checkout of the baseline: 262 checks, 0 failed (`bash tools/audit/seat/bus.sh --self-test`)
- the P1 class controls hold: controls_classes=1 failed=0 (`PYTHONPATH=tests/hastub python3 tools/audit/classes/p1_nonfinite_input.py --controls`)

## Coverage

- D5.M1: universe 0, examined 0. The 18 files are Python and shell; none is a document, so the enumerator prints no line. No reader path runs through them. The round-12 scope ruling limits this seat to 18 files; every redispatched item left not_reached names a file or area outside them.
- D5.M2: universe 0, examined 0. The 18 files are Python and shell; none is a document, so the enumerator prints no line. They hold no heading or link. The round-12 scope ruling limits this seat to 18 files; every redispatched item left not_reached names a file or area outside them.
- D5.M3: universe 0, examined 0. The 18 files are Python and shell; none is a document, so the enumerator prints no line. Mechanism paragraphs in their docstrings are rowed under D5.M4. The round-12 scope ruling limits this seat to 18 files; every redispatched item left not_reached names a file or area outside them.
- D5.M4: universe 476, examined 476. dev/audit/rounds/round12/D5/s5/ledger_m4.tsv: 371 true, 53 false, 1 unverifiable (needs a macOS interpreter), 51 no-claim; text_ledger.py check: unrowed=0 orphan=0 malformed=0 plant_refused=1. C2 and C5 by mech.py. C3 and C4 were judged by reading each unit, not by an executed check: none failed. The round-12 scope ruling limits this seat to 18 files; every redispatched item left not_reached names a file or area outside them.

## Unfinished

- D5.M4: mutant_run.py#61430e9bc9 (os.waitid WNOWAIT is not on macOS) needs a macOS interpreter; rowed unverifiable.
- D5.M4: C3 (restatement) and C4 (history share) were judged by reading all 476 units; no executed check exists for either.

## Leads

- D5-s6: `tools/audit/text_ledger.py` scan_c_like: a backslash-newline inside a quoted string is skipped without counting the line, so every later unit is listed at a line too low: 126 of the 257 units of tools/audit/seat/bus.sh
- unknown: `tools/audit/classes/p1_nonfinite_input.py` main --plant: the undocumented --plant mode raises AssertionError: its inputs.py anchor `return window is None or window[0] <= value_c <= window[1]` is not in the package

## Exposure

D5.md, D5-criteria.md, COMMON.md and dev/audit/README.md; finding ids of earlier rounds cited in the comments and docstrings of the 18 files; the redispatched list of the task.
