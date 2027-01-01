# D11-s6: perturbation (M4) and mechanisation (M5) of tools/policy and tools/plan

Baseline `9b111749abb5`. 6 findings, 10 non-findings.

## Method

1. `site_mutants.py` lists every refusal site (error pushes, throws, non-zero returns and exits) outside self-test code through an AST, neuters one at a time in a private tree and runs the control CI runs for that tool.
2. `drive.py` takes survivors that matter, feeds the shipped and the neutered tool an input that breaks only that rule, and re-runs the control.
3. `union_controls.sh` applies every neuter of a class at once and asks the other CI controls (policy_lint, its mutants lane, ci_predict, check-wave, tests/entities.py, the prepr self-test up to its last policy row).
4. `data_mutants.py` and `prepr_fixtures.sh` remove each fixture and data file. `rot_absent.py`, `hook_verdicts.py` and `rot_lines.py` ask whether a rot fixture is refused for its own reason.
5. `wiring.py` and `vacuous_args.py` cover M5 and the command lines.

A `git grep` cache (`gitshim/git`) serves repeated greps of an unchanged tree; `NOCACHE=1` turns it off. The env-matrix takes 21 minutes a run, nearly all in child linters a mutant cannot change, so `envmatrix_replay.cjs` records those once and replays them.

## Findings

### D11-s6-01 (medium): Eight policy-gate verdict exits can be dropped with every control driven here still green

11 entry exits of ten tools/policy programs each turn a refused input into exit 0 when neutered while that program's own self-test step exits 0; three are held by another program's control (budget_raise_gate.py:2094 by policy_lint, figure_lint.mjs:665 by the prepr self-test, role_pack.py:371 by the session-start hook self-test), eight by none.

governance.yml runs `<tool> --self-test`, which calls the checking functions in-process and never starts the program on a bad input. The line that turns the verdict into an exit status is therefore driven by nobody: agreement.mjs:1438, agreement_py.py:584, rules_sync.mjs:460, fragments_sync.mjs:224 and :236, field_coverage.mjs:805, friction_issues.mjs:629, brief_lint.mjs:2033. For the Python tools the same line carries the self-test, so its step is green having run nothing. The site sweep shows the same for lanes that are their own control (policy_lint_envmatrix.mjs:350, check-wave-script.mjs:2428), which are not counted here. policy_lint.mjs alone has the answer: policy_lint_mutants.mjs entryExitControl drives the entry as a process on a red and a green input. Resembles D11-s3-03 (a status read without a tally), at another seam: the gates' own live verdict.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/drive.py` gives 11 entry exits silent under the tool's own control.
- Perturbation: NEUTER=0: every exit left as it ships; each violating input is then refused. Observed: 0.
- Property: Every program a CI step trusts by exit status has a control that starts it as a process on a red input and requires non-zero, and on a green input and requires 0.
- Proposed: One shared entry-exit driver (the entryExitControl shape) over a table of {program, red argv, green argv}, run in the self-test job; no per-tool copy.

### D11-s6-02 (medium): Refusal rules of seven policy and plan tools have no control row: deleting one admits its violation

16 rule-level refusals, each driven with an input that breaks exactly that rule, go from refused to accepted when the one line is neutered, with the tool's own control green; one of them (policy_lint.mjs:8282) is held by the prepr self-test, the others by no control driven here (policy_lint, its mutants lane, ci_predict, check-wave, entities, prepr).

The self-tests pin one representative refusal per function. Unpinned siblings: figure_lint.mjs:357 (a `git` subcommand that does not exist; only the `gh` arm has a fixture), fragments_sync.mjs:212 and :215 (GH_MERGE missing; GH_WRITE holding issue_read), agreement.mjs:812 (a grammar excused by a pair that does not exist), field_coverage.mjs:421, brief_lint.mjs:981 and :1283 (`carries` or `groups` not an array), policy_lint.mjs:1490 and :1524 (metric literal, unknown symbol) and its --commits-file and --existing-file refusals (8340, 8297); replan.py:411 (an after-edge naming no group, which its docstring says must be refused or a typo makes a dependency look met) and :2197, :2205, :2210 (a capacity window of unknown kind, a pause that ends before it starts, two that overlap). Site sweep: 259 of 518 neutered refusal sites survive their own control; the undriven ones are listed in results_*.jsonl and not claimed (those read were mostly fallbacks in front of a second refusal, or informational lines). The densest undriven cluster is replan.py check_plan, where 21 of 40 plan refusals (the stamp-cadence and summary families) survive.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/drive.py` gives 16 rule refusals silent when neutered.
- Perturbation: NEUTER=0: the refusal line left as it ships. Observed: 0.
- Property: Every refusal line of a policy gate is reached by a control row whose input breaks only that rule, so deleting the line turns a control red.
- Proposed: Commit the site sweep as a diff-scoped lane (neuter only refusal sites a pull request adds or edits; 1 to 60 s each) and add one fixture per site named here.

### D11-s6-03 (medium): policy_lint --hooks: four of five per-hook verdicts are masked by NOT WIRED in their own fixtures

BAD TYPE, UNREADABLE, MISSING and SELF-TEST FAILED can each be removed from cmdHooks with all 12 --hooks rows of prepr.sh --self-test, the policy_lint acceptance and the field_coverage hooks arm unchanged, and this repository's settings plus one such hook then pass.

Each rot fixture in fixtures/policy-rot/hooks/ wires only its defective hook, so the later required-hook check adds NOT WIRED and the run exits 1 whatever the intended verdict does; the rows assert only exit 1. The four passing fixtures (star-matcher and its siblings) do carry all four required hooks. Resembles D11-s3-03 but is another mechanism: that one is what the SELF-TEST verdict reads, this is that no control holds the verdicts.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/hook_verdicts.py` gives 4 unheld verdicts of 5.
- Perturbation: WIRED=1 adds the four required hooks beside each rot fixture's defect; each removed verdict then turns its own row red. Observed: 0.
- Property: A rot fixture is refused for the one defect it is named for and for nothing else.
- Proposed: Put the four required hooks in the six single-hook rot fixtures, and assert the verdict word as well as exit 1.

### D11-s6-04 (low): All 19 refusal-loop rows of the prepr self-test stay green with their rot fixture deleted

For each of the 11 body and 8 hook rot fixtures prepr.sh --self-test loops over, the asserted exit 1 is unchanged when the fixture file is removed.

`--pr-body` and `--hooks` exit 1 on an unreadable file, and the loops assert the status alone with output discarded. The upstream/ loop in the same self-test tests `[ ! -f "$c" ]` first and says a missing file is a FAIL, not a skip.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/rot_absent.py` gives 19 vacuous refusal rows.
- Perturbation: GUARD=1 requires the fixture to be present first, as the upstream loop does. Observed: 0.
- Property: A control row that asserts a refusal fails when the input it is named for is absent.
- Proposed: The `-f` test of the upstream loop in both loops, and a grep for the intended message.

### D11-s6-05 (low): The metric-literal rot line names a metric the budget file dropped, so that refusal has no fixture

Line 7 of fixtures/policy-rot/citations.md quotes coordinator_loc, which tests/structure_budgets.json no longer holds, so policy_lint.mjs reports 4 of the fixture's 5 defects and its acceptance still prints FIXTURE ok.

checkCitations skips a word that resolves to no budget metric (policy_lint.mjs:1488). The acceptance asks only that the citations check fires at all on the file, so a line that stopped drawing its refusal is not missed. With a live metric on the line the tally moves 98 to 99, and neutering the refusal still exits 0: the arm counts checks, not lines.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/rot_lines.py` gives 1 dead defect lines of 5.
- Perturbation: METRIC=coordinator_attrs puts a metric the budget file holds on that line. Observed: 0.
- Property: Every line a rot fixture presents as a defect draws its own refusal, and the acceptance fails when one stops.
- Proposed: Derive the metric on that line from the budget file at run time and pin one refusal per defect line.

### D11-s6-06 (low): agreement.mjs --only with a mistyped arm examines nothing and prints AGREEMENT ok, exit 0

`node tools/policy/agreement.mjs --only pair` runs neither arm, prints AGREEMENT ok and exits 0; 1 of 18 mistyped or missing selectors over the policy and plan tools passes this way.

main() refuses an unknown flag and a missing value but never compares the value with pairs|discovery. field_coverage.mjs refuses the same slip with `no such arm`, exit 2. CI passes no --only, so the exposure is a seat running one arm by hand.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/vacuous_args.py` gives 1 vacuous selector rows.
- Perturbation: GUARD=1 adds field_coverage.mjs's own arm check to agreement.mjs in a private tree. Observed: 0.
- Property: A selector that names no arm is refused, never read as a run that found nothing.
- Proposed: One line in main(), with a self-test row.

## Secondary controls

| tree | exit statuses | rows failing beyond the null |
|---|---|---|
| null | policy_lint_rc=0, mutants_rc=0, ci_predict_rc=0, check_wave_rc=0, entities_rc=1, prepr_rc=0 | none |
| entry | policy_lint_rc=1, mutants_rc=1, ci_predict_rc=0, check_wave_rc=0, entities_rc=1, prepr_rc=1 | FIXTURE VACUOUS: the raise-justification arm on prepr/raise/bare-payments.md drew 0 error(s) (); budget_raise_gate.py refuses this body on i; MUTANTS: null control FAILED -- the unmutated acceptance returned 1, so no mutant below proves anything. First refusal: FIXTURE VACUOUS: the; FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['assign_entity__dup', 'export_tuning_brief__dup', 'suggest_setti; FAIL hb:positive_control  [a 600 ms spin read as 745.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]; FAIL hb:positive_control  [a 600 ms spin read as 605.2 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]; FAIL the template arm turns the acceptance red on a template that fails its own contract (and the real template keeps it green)  [a template; FAIL this repository's own wired hooks pass (null control) (got 1, wanted 0); FAIL the session-start self-test passes while git's clock ticks between its reports (null control) (got 2, wanted 0); FAIL a settings file whose PreToolUse matcher is star-matcher passes (null control) (got 1, wanted 0); FAIL a settings file whose PreToolUse matcher is no-matcher passes (null control) (got 1, wanted 0); FAIL a settings file whose PreToolUse matcher is empty-matcher passes (null control) (got 1, wanted 0); FAIL a settings file whose PreToolUse matcher is bash-matcher passes (null control) (got 1, wanted 0); FAIL a body whose figure command cannot resolve is refused (got 0, wanted 1); FAIL and the step's own output names the flag, so the step runs the figure check (got 1, wanted 0); FAIL and it reached a verdict rather than examining nothing (null control) (got 1, wanted 0) |
| entry_rest | policy_lint_rc=0, mutants_rc=0, ci_predict_rc=0, check_wave_rc=0, entities_rc=1, prepr_rc=0 | FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['diagnose_interval__dup', 'export_tuning_brief__dup', 'set_therm; FAIL hb:positive_control  [a 600 ms spin read as 742.1 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]; FAIL hb:positive_control  [a 600 ms spin read as 601.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)] |
| rule | policy_lint_rc=0, mutants_rc=0, ci_predict_rc=0, check_wave_rc=0, entities_rc=1, prepr_rc=1 | FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['clear_manual_plan__dup', 'reset_heat_loss_learners__dup', 'set_; FAIL hb:positive_control  [a 600 ms spin read as 721.9 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]; FAIL hb:positive_control  [a 600 ms spin read as 608.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]; FAIL a path list that derived nothing is refused, not read as "touches no policy file" (got 0, wanted 1) |

`entities_rc` is 1 in the null tree too: these are throwaway clones, so only rows beyond the null count. Of those, the `a8` and `hb` rows are entities.py probes of its own instruments whose printed figures vary per run; the figure rows are figure_lint.mjs:665, the hook rows role_pack.py:371, the bare-payments rows budget_raise_gate.py:2094, the path-list row policy_lint.mjs:8282.

## Refusal sites per tool

| tool | noticed | survived |
|---|---|---|
| tools/plan/group_costs.py | 2 | 1 |
| tools/plan/replan.py | 34 | 41 |
| tools/plan/size_durations.py | 4 | 2 |
| tools/policy/agreement.mjs | 18 | 16 |
| tools/policy/agreement_py.py | 3 | 9 |
| tools/policy/agy_hook_bridge.py | 1 | 1 |
| tools/policy/brief_lint.mjs | 39 | 20 |
| tools/policy/budget_raise_gate.py | 8 | 7 |
| tools/policy/check-wave-script.mjs | 7 | 8 |
| tools/policy/counts.mjs | 13 | 1 |
| tools/policy/dependabot_contract.mjs | 5 | 1 |
| tools/policy/field_coverage.mjs | 13 | 14 |
| tools/policy/figure_census.mjs | 0 | 4 |
| tools/policy/figure_lint.mjs | 12 | 17 |
| tools/policy/fragments_sync.mjs | 5 | 9 |
| tools/policy/friction_issues.mjs | 4 | 14 |
| tools/policy/policy_lint.mjs | 63 | 51 |
| tools/policy/policy_lint_envmatrix.mjs | 10 | 10 |
| tools/policy/policy_lint_mutants.mjs | 0 | 8 |
| tools/policy/record-predicate/row_files_replay.py | 1 | 1 |
| tools/policy/record-predicate/sweep.mjs | 2 | 5 |
| tools/policy/render_md.mjs | 5 | 0 |
| tools/policy/role_pack.py | 7 | 6 |
| tools/policy/rules_sync.mjs | 3 | 13 |

A survivor is not by itself a defect: many are a fallback in front of a second refusal, or an informational line. Only the driven ones are claimed.

## Mechanisation proposals, ranked

| change | finding | standard it moves | cost |
|---|---|---|---|
| Shared entry-exit driver over a table of programs | 01 | D11 control per mechanism (0018 section 1) | one table, about 10 process starts per governance run |
| Diff-scoped refusal-site lane from `site_mutants.py` | 02 | the same | one control run per refusal site a pull request touches; none otherwise |
| Required hooks in six fixtures, verdict word asserted | 03, 04 | the same | no added runtime |
| Metric name derived at run time in the rot line | 05 | the same | no added runtime |
| Arm check in `agreement.mjs` | 06 | the same | one line |

## Non-findings

- Every policy and plan control is green on the unmutated baseline (the null of every row above). `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/site_mutants.py run`: 24 of 24 tools rc 0.
- Neutered refusal sites a tool's own control does notice. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/site_mutants.py run; python3 dev/audit/rounds/round13/D11/s6/summary.py`: 259 of 518 sites turn the control red.
- budget_raise_gate.py: the deleted-budget-file refusal (line 406) survives its self-test but hides nothing: every live budget file draws leaf raises when deleted. `file_raises(path, text, None) over the 11 tracked *_budgets.json, with and without line 406`: 11 of 11 files still refused, 2 to 224 raises each.
- Path selectors of the policy tools still select tracked files after the tree move (tests/layout.json canon). `node --expose-internals dev/audit/rounds/round13/D11/s6/path_selectors.mjs`: 42 selectors, 1 dead: the `tools/audit/briefs/*.(json|txt|png|svg)` asset guard, which has no such asset to exempt; decisions seen 18 of 18 under both spellings.
- The 13 upstream/ and red-ancestry/ fixtures are load-bearing. `bash dev/audit/rounds/round13/D11/s6/prepr_fixtures.sh null; bash dev/audit/rounds/round13/D11/s6/prepr_fixtures.sh removed`: failed rows 0 -> 27.
- Data and fixture files whose removal turns a control red. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/data_mutants.py run`: 75 of 97; of the 22 others, 19 lie under policy-rot/prepr/ and policy-rot/hooks/ and are named by prepr.sh --self-test, which this harness does not run (its refusal loops are D11-s6-04); sunset-healthy.md, bound.donotdelete and markdown-it.LICENSE change no exit status.
- brief_lint.mjs:694 (dotted symbol), rules_sync.mjs:93 (unmapped hook command) and field_coverage.mjs:406 (stamp rule 4 gone) survive their control, but a second arm still refuses the violating input. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/drive.py`: all three neutered_rc=1.
- M5: every policy and plan tool but two is executed by the machinery; row_files_replay.py and sweep.mjs run only their --self-test. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/wiring.py`: selftest_only=2 of 24; both are measuring instruments for the record predicate, run by hand when it changes, so no wiring is proposed.
- The two accelerators of the site sweep change no verdict: the git-grep cache (brief_lint.mjs rows re-taken with NOCACHE=1) and the env-matrix child replay (rows also run in full). `NOCACHE=1 SITES=784,791,981,1283 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/site_mutants.py run brief_lint.mjs; ENVMATRIX_REPLAY=<dir> PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/site_mutants.py run envmatrix`: 5 of 5 uncached rows agree; the 6 env-matrix cells also run in full, the null among them, agree.
- known open D11-s3-03 still reproduces. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s6/known_s3_03.py`: accepted=1 with pre-edit.sh replaced by `exit 0`; refused with `exit 1`.

## Harnesses

- `dev/audit/rounds/round13/D11/s6/data_mutants.py`
- `dev/audit/rounds/round13/D11/s6/drive.py`
- `dev/audit/rounds/round13/D11/s6/envmatrix_replay.cjs`
- `dev/audit/rounds/round13/D11/s6/hook_verdicts.py`
- `dev/audit/rounds/round13/D11/s6/js_sites.cjs`
- `dev/audit/rounds/round13/D11/s6/known_s3_03.py`
- `dev/audit/rounds/round13/D11/s6/path_selectors.mjs`
- `dev/audit/rounds/round13/D11/s6/prepr_fixtures.sh`
- `dev/audit/rounds/round13/D11/s6/prepr_upto.sh`
- `dev/audit/rounds/round13/D11/s6/rot_absent.py`
- `dev/audit/rounds/round13/D11/s6/rot_lines.py`
- `dev/audit/rounds/round13/D11/s6/site_mutants.py`
- `dev/audit/rounds/round13/D11/s6/summary.py`
- `dev/audit/rounds/round13/D11/s6/union_controls.sh`
- `dev/audit/rounds/round13/D11/s6/vacuous_args.py`
- `dev/audit/rounds/round13/D11/s6/wiring.py`
- `dev/audit/rounds/round13/D11/s6/gitshim/git`

## Not finished

Nothing in this seat's cells.

## Exposure

No GitHub history or API read by the finder; git log -S once, for the commit that dropped coordinator_loc (16e8fef927). The harness trees restore the files the seat export strips because CI lints the whole tree; the finder did not read them. Inventory and extraction helpers were told not to open earlier rounds.
