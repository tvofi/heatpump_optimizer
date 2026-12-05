R11-OWNER-FLOW-METER-HEAT, P1 of the approved design (decision 0014: `design/r11-owner-flow-meter-heat` 2651b7376e), items (a) to (c). Owner report (tvofi, 2026-12-04); no finder harness: the failing checks are the design's own (its "Evidence plan"), in the new inputs seam script `tests/features_inputs.py`, since `tests/features.py` is frozen; four existing `tests/features.py` checks that pinned the old rank are rewritten to n2.

(a) A flow meter with both heat-pump water probes is measured heat, ranked under the heat counter and the thermal power entity and above every inference, whatever electrical signal the install has. The `cap.measured_power or cap.frequency` exclusion in `flow_meter.read_heat_output_kw` is deleted; `probe_install` gains `flow_heat` (`FLOW_HEAT_KEYS` set, no counter, no thermal entity) and `measured_heat` widens to include it. The thermal-entity branch keys on `CONF_THERMAL_POWER_ENTITY` itself (design n1).
(b) Placement stated in `const.py`'s `CONF_FLOW_METER_ENTITY` comment, `strings.json`, the three translations and `docs/configuration.md`: the heat-pump loop, on the probes' water, upstream of any valve or secondary source; after a diverter on the space side (recommended) or before it with `heat_meter_sees_dhw` on, whose label widens to "meter or flow sensor". The options flow refuses a flow sensor without both probes (`flow_meter_needs_probes`), judged on the pages saving any of the three keys (`flow_meter.needs_probes`).
(c) A run guard: `flow_meter.metered_run` resolves the compressor's settled class (`running_signal.running_now`), the observed duty (`heat_energy.observed_duty`) and `heat_sees_dhw`; `thermal_output_kw` reads stopped as 0.0 at any flow, a hot-water run past a space-side meter as `None`, and on a metered run a flow under `MIN_RUN_FLOW_KG_S` (0.02 kg/s, 1.2 L/min) is the reader's new `no_flow` problem and `None`. An unknown compressor reads today's rule. The `observe_water` call moves after `_observe_heat_energy`, so it reads this cycle's mode.

Departures from the note, each the reading that makes two of its own sentences hold together; the reviewer judges them:
- Four run states, not three. The note's helper returns `None` both for "unknown compressor" (its `None` row: today's rule, the null control) and for "DHW duty on a space-side meter", which its prose and its failing test require to read `None` with no problem. Today's rule at zero flow and a 5 K drop reads 0.0, so one `None` cannot carry both; `RUN_UNSEEN` carries the second. A running compressor on an unknown duty (no mode entity, combined mode) stays `None`, today's rule, so an install without a mode entity still reads flow heat.
- The flow-absent problem is a reader class (`InputReader.read_flow_kg_s(min_kg_s=)`, `"no_flow"`), so it publishes through `InputHealth`, `PROBLEM_WORDS`, the card's `health.p_no_flow` (en, sv, de) and `tests/debug_collect.py`'s precedence census, the existing mechanism; the reader applies the floor only on `RUN_METERED`.
- `observe_water` takes the running class and this cycle's `pump_signals` read and resolves the duty itself, so the coordinator passes inputs and computes nothing.
- A stored flow key without both probes no longer reads the flow entity at all (it read it into `InputHealth` before and never used the figure); the save rule now refuses that config.

Behaviour moves (design n2) on every install with the flow key and both probes and no counter or thermal entity: `replay_freeze` lifts `UNMETERED_POWER_FREEZE`, `_async_earn_heat_basis` re-anchors once, `cop_sample(None)` refuses (`None`) instead of `False`, `accuracy.cop_observability` reads COP as observable. With a power or frequency signal those installs also gain a measured heat (they read `None` before). The null set is every install without that key triple.

## Head

`b454807cd5d393fe48bccfb3e44d0ad7d91ee27d`, measured on origin/main `2d6151ee6755c3b477828f2bac966286e4f02a7f` (`date -u`: 2026-12-05T13:06Z). A repair of the blocked head `ba0bbae916987c48cf567ce8015c0d7eb61f277f`, which is its ancestor, through two bot commits and two of this repair:

- `85c3aba161` `ci: re-record closures` and `d58c565d9a` `ci: pin killed mutants` (12 of the 16 added sites), both github-actions on the pull-request branch.
- `a5ce27bcd1`: `tools/pr/ci_predict.py`'s `null_control_self_test` plants its own fixtures (the `instrument-self-tests` red).
- `b454807cd5`: the four sites `mutation-autofix` left unpinned, pinned in `tests/mutation_ledger/killed_by/`.

The production diff and every figure not marked as re-taken below are the authored code head `bba13a7ee91fcb6003b97317aeb2b3e20c3d6512`'s, measured on origin/main 37086c73d8; `834d4239f1` merged origin/main `2d6151ee67` into it automatically.

## Mutation proof

`B=$(git merge-base origin/main HEAD)`, `PYTHONPATH=tests/hastub`:

- `python3 tools/audit/seat/mutant_run.py --probe --diff $B...HEAD --mutant 'custom_components/heatpump_optimizer/flow_meter.py:137 LINE_REVERT' --cmd "python3 tests/features_inputs.py"` (the run guard dropped from the flow read):
  `PROOF custom_components/heatpump_optimizer/flow_meter.py:137 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `python3 tools/audit/seat/mutant_run.py --probe --diff $B...HEAD --mutant 'custom_components/heatpump_optimizer/config_flow.py:3521 LINE_REVERT' --cmd "python3 tests/config_flow_steps.py"` (the probe rule unwired from the options save):
  `PROOF custom_components/heatpump_optimizer/config_flow.py:3521 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
- Every mutant `mutant_run.py --diff $B...HEAD --path custom_components --list` draws (50) is killed by one of three checks: `--cmd "python3 tests/features_inputs.py"` leaves 5 survivors, `config_flow.py:3521` (both operators) killed by `tests/config_flow_steps.py` and `inputs.py:1301`, `:1318` (the two `_set_problem` payments) and `:1532` (the `no_flow` word) killed by `tests/debug_collect.py`, whose own sweep leaves only `inputs.py:1347 CMP_BOUND`, which `tests/features_inputs.py` kills (0.02 kg/s exactly reads the drop rule).
- Re-taken at this head, the four sites the bot left: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 4` prints `pinned custom_components/heatpump_optimizer/flow_meter.py:30 CONST -- killed by tests/features_inputs.py`, the same for `:59 RETURN_DEL`, `:129 GUARD_OFF` and `inputs.py:1347 BOOLOP`, and `PIN KILLED: 4 pinned, 0 left unpinned`, with `baseline tests/features_inputs.py: rc=0 failed=0` and the null control `flow_meter.py:27 NULL_COMMENT survived every driver`.
- Repair of `instrument-self-tests` (the `ci_predict --self-test` red, 2 failed at `ba0bbae916`): `null_control_self_test` named `flow_meter.py` as its comment-free fixture, which this diff documents with whole-line comments. The self-test now plants a comment-free and a commented file under a scratch `mutation_table.ROOT`. Hand mutation of the predicate it pins, `null_control_preds`'s `if files and m.null_for(...) is None:` to `if False and ...`, run through `null_control_self_test` alone: `FAIL a pool of only a comment-free file is predicted red`, `FAIL an unpinned site in a comment-free file is refused, rc=1`, `bad = 2`; unmutated, `bad = 0`.

## Null control

- `tests/env_drift.py --all 37086c73d8` in the scoped gate: every value-bearing golden byte-identical (no golden carries the flow key with both probes and a heat-reading path that moves); `tests/golden/claimed_drift.txt` and `card_claimed_drift.txt` untouched.
- The new checks run against main's production code (this branch's `tests/features.py` in a worktree at 37086c73d8): the block fails at the first new check (`read_heat_output_kw() got an unexpected keyword argument 'run'`), and the (a) arms read `None` there by the deleted exclusion.
- In the block: the flow key unset reads `None`; one probe short reads `None`, no `flow_heat`, no `measured_heat`, `cop_sample(None)` stays `False` and the freeze stands; an unknown run reads today's rule (0 flow is a measured 0.0, 0.3 kg/s the drop rule); a page saving none of the three keys is not refused for a stored one.

## Figures

- Scoped gate: `D=$(mktemp -d); python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"; cat "$D/scope.txt"` prints `MODE: SCOPED`; its scripts run with `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`.
- Golden null control: `python3 tests/env_drift.py --all $(git merge-base origin/main HEAD)` ok in that gate.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: all checks pass at the head; at origin/main's production code (this branch's tests in a worktree of 37086c73d8) it raises at the first new call, `read_heat_output_kw() got an unexpected keyword argument 'run'`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS`, tests/features.py at its recorded 106452 lines.
- `python3 tests/structure.py`: every row ok after the recorded raise (`module_excess_loc 21683 <= 21683`).
- `python3 tools/audit/archscore/score.py --diff origin/main HEAD`: `Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2472->2473)`, explained under `## Architecture score`.
- `python3 -I tools/pr/ci_predict.py --self-test`: `ci_predict self-test: 0 failed` at the head; CI's `governance / instrument-self-tests` read `ci_predict self-test: 2 failed` at `ba0bbae916` (job 145643519825), the control.
- Gate scope of the repair delta: `python3 tests/closure.py select --diff 85c3aba161 --workdir "$D"` prints `MODE: SCOPED -- 0 script(s) run, 40 scoped out` (one changed file, `tools/pr/ci_predict.py`); its owning check is the self-test above.

## Architecture score

- `coord_footprint` 2472 -> 2473: the `observe_water` call in `_async_update_data` now hands the guard the compressor's settled class, `running_signal.running_now(running_signal.signal_for(self))`, a nested call `footprint._plumbing` does not read as plumbing; `running_signal` imports Home Assistant, so `flow_meter`, kept free of it, cannot read the class itself. No statement is added to the class (`logic_stmts` 1949 -> 1950 is that one call's classification).

## Raise justification

`module_excess_loc` 21676 -> 21683 (+7), the `flow_heat` capability in `thermal_model.py` (the `InstallCapability` field, `FLOW_HEAT_KEYS`, `probe_install`'s two lines). Approved under mandate 6893738184 on #3394 (scope all, until 2026-12-15T12:00Z); the reason is in commit 478877bba5's message.
Payments tried: InputReader's stamp-chain prose duplicated from `state_stamp` (taken, 5 lines), two hand-inlined `_set_problem` calls in `read_bool` and `read_power_kw` (taken, 2 lines; equal because neither class is in `OUTRANKS_STALE`); the options-flow probe rule placed beside `FLOW_HEAT_KEYS` in `flow_meter.py` rather than `config_flow.py` (taken, config_flow 4164 -> 4165); config_flow's doubled preset-warning sentence (taken, 1 line); a coordinator helper for the run state (refused: `coord_footprint` and `class_excess_loc` both rose by its 9 lines); `finite_float` in `_widen_to_fit` and the coordinator's `guard` (refused: both change behaviour for a bool); `FLOW_HEAT_KEYS` moved to `const.py` (refused: `const.py` sits at the 2000-line limit, the same price) or to `flow_lift.py` (refused: moving a constant away from its one reader to an unmeasured module is the move step 17 forbids). `inputs.py` and `flow_meter.py` sit under `MODULE_LOC_LIMIT`, so the class payments move only `class_excess_loc` (17011 -> 17009).
`tests/ci_budgets.json` `script_runs_per_push` 66 -> 68 and `script_runs_full_case_pr` 78 -> 80: `tests/features_inputs.py`, the inputs seam script `dev/audit/harnesses/features_freeze.py --seam` names for the flow-heat span, which the freeze refuses in `tests/features.py`; the reason is in commit e198c906c0's message. Payments tried for it: netting the span inside `tests/features.py` (refused: it deletes working checks); an existing seam script (refused: the freeze refuses a span outside its home). The edits to existing `tests/features.py` checks (n2) are netted inside the file, which stays at its recorded 106452 lines.
Architecture score: dS -0.0006 WORSENS

## Unpinned sites

None at this head: `python3 tools/pr/ci_predict.py --base 2d6151ee6755c3b477828f2bac966286e4f02a7f --only mutation` prints `CI PREDICT: no closures, fast, governance or instrument red predicted` (control: the same command at `a5ce27bcd1`, before this repair's pins, printed `ADDED UNPINNED` for `flow_meter.py:30 CONST`, `:59 RETURN_DEL`, `:129 GUARD_OFF` and `inputs.py:1347 BOOLOP`). Twelve sites are pinned by `mutation-autofix` (`d58c565d9a`, its log `pinned ... -- killed by` `tests/features_inputs.py`, `tests/features.py`, `tests/config_flow_steps.py` or `tests/debug_collect.py`); four by this repair (`b454807cd5`), each `killed by tests/features_inputs.py`.

## Red checks

- `governance / instrument-self-tests`: red at `ba0bbae916` on `ci_predict self-test: 2 failed` (job 145643519825: `FAIL a pool of only a comment-free file is predicted red`, `FAIL an unpinned site in a comment-free file is refused, rc=1`). Cause: the self-test used `custom_components/heatpump_optimizer/flow_meter.py` as a comment-free fixture and this diff adds whole-line comments to it; repaired in `a5ce27bcd1` (`## Mutation proof`). The cheaper detector exists and keyed it: at `ba0bbae916`, `python3 tools/pr/ci_predict.py --base 2d6151ee67 --only step-replay` names `Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal` among `LEFT TO CI 28 of 38 instrument-self-tests step(s) the diff keys, past the 600 s replay budget (HPO_STEP_REPLAY_BUDGET_S)`, because the recorded `ci-predictor` closure in `tools/ci/selftest_closures.json` lists `flow_meter.py`. State (c): followed, and the replay budget left the step to CI; no new countermeasure is built here, as the planted-fixture repair takes away this self-test's read of a production file.
- `tests / mutation`: red at `ba0bbae916` on 16 added unpinned sites. `mutation-autofix` pinned 12 at `d58c565d9a`; its shard 1 read `tests/features_inputs.py` red at a lazy baseline (`MUTATION TABLE INCONCLUSIVE`, the guard table reading 0.02 kg/s as `no_flow`) and left 4, pinned here. Its cheaper detector, `prepr.sh` step 6d, lists added unpinned sites before the handoff; no cheaper one is owed.
- `tests / closures`: red at `ba0bbae916` on `UNDER-SCOPED: tests/doc_claims.py really reads 1 file(s) the committed closure does not list: tests/features_inputs.py` (job 145644057826); `closures-autofix` read `AUTOFIX: changed` and pushed `85c3aba161`, which adds that path to the closure, and `tests / closures` is green at `85c3aba161`. `ci-autofix.md` assigns this repair to the bot once the pull request exists; the cheaper detector is `prepr.sh`'s closures step, whose full derive this environment may not run (it skipped as `the diff cannot be scoped`), so none cheaper is owed.
- `gate`: aggregate; at `ba0bbae916` it printed `FAIL run(s) [47510030009] at this head are still being judged; their gate decides`, the two reds above and `budget-raise-gate`.
- `budget-raise-gate / budget-raise-gate`: red by construction on this head until a mandated approval at it, for the two raises under `## Raise justification` (`module_excess_loc`, the CI script-run rows); untouched by this repair. It is itself the cheapest detector of an unapproved raise; no cheaper one exists.

## Forward-carry

- Carry 0: release notes, a one-time re-learning on every install in n2's set (the design's note for the fixer); `RELEASE_NOTES.md` is the stamp's (`CLAUDE.md` rule 4). Carry: dismissed: the stamp writes RELEASE_NOTES.md from the merged pull requests and this body's behaviour-moves paragraph records the one-time re-anchoring on those installs
- Carry 1: P2 (items d and f, the house-circuit meter) is the approved plan's second part, after R11-OUTSIDE-HYBRID-SOURCE part 1, its figures re-measured at its own merge base as the note states; landed as the brief carry of the new group R11-OWNER-FLOW-METER-HEAT-P2 on handoff/audit-r11-roster at cfe7478860. Carry: R11-OWNER-FLOW-METER-HEAT-P2

## Friction

- PROMPT.md: contradiction: the pre-existing `handoff-wip/r11-owner-flow-meter-heat` held the previous build's stop (its last commit adds only `BLOCKED.md`; its code commits are ancestors of `ba0bbae916`), so this repair's steps could not fast-forward onto it and were not step-pushed; nothing was forced. Carry: dismissed: the ref is deleted after this body lands, per the dispatch's return protocol
- ci-autofix.md: cost: `tests/mutation_table.py`'s lazy baseline runs on a worker tree right after a mutant's restore, and `run_script` neither sets `PYTHONDONTWRITEBYTECODE` nor clears `__pycache__`. On this diff the four sites in one shard drew a red `features_inputs.py` baseline reading 0.02 kg/s as `no_flow`, which a mutated `MIN_RUN_FLOW_KG_S` produces, twice: CI's shard 1 at `85c3aba161` and `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --jobs 4` here; with `PYTHONDONTWRITEBYTECODE=1` the same command reads the baseline `rc=0` and pins all four. A sub-second driver after a same-width CONST mutant keeps a source of equal size and whole-second mtime, so the mutant's bytecode is plausibly reused; the stale `.pyc` itself was not inspected. Carry: R11-CLOSEOUT-CLEANUP

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

