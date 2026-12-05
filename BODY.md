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

bba13a7ee91fcb6003b97317aeb2b3e20c3d6512, measured on origin/main 37086c73d8 (`date -u`: 2026-12-05T04:47Z).

## Mutation proof

`B=$(git merge-base origin/main HEAD)`, `PYTHONPATH=tests/hastub`:

- `python3 tools/audit/seat/mutant_run.py --probe --diff $B...HEAD --mutant 'custom_components/heatpump_optimizer/flow_meter.py:137 LINE_REVERT' --cmd "python3 tests/features_inputs.py"` (the run guard dropped from the flow read):
  `PROOF custom_components/heatpump_optimizer/flow_meter.py:137 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `python3 tools/audit/seat/mutant_run.py --probe --diff $B...HEAD --mutant 'custom_components/heatpump_optimizer/config_flow.py:3521 LINE_REVERT' --cmd "python3 tests/config_flow_steps.py"` (the probe rule unwired from the options save):
  `PROOF custom_components/heatpump_optimizer/config_flow.py:3521 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
- Every mutant `mutant_run.py --diff $B...HEAD --path custom_components --list` draws (50) is killed by one of three checks: `--cmd "python3 tests/features_inputs.py"` leaves 5 survivors, `config_flow.py:3521` (both operators) killed by `tests/config_flow_steps.py` and `inputs.py:1301`, `:1318` (the two `_set_problem` payments) and `:1532` (the `no_flow` word) killed by `tests/debug_collect.py`, whose own sweep leaves only `inputs.py:1347 CMP_BOUND`, which `tests/features_inputs.py` kills (0.02 kg/s exactly reads the drop rule).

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

## Architecture score

- `coord_footprint` 2472 -> 2473: the `observe_water` call in `_async_update_data` now hands the guard the compressor's settled class, `running_signal.running_now(running_signal.signal_for(self))`, a nested call `footprint._plumbing` does not read as plumbing; `running_signal` imports Home Assistant, so `flow_meter`, kept free of it, cannot read the class itself. No statement is added to the class (`logic_stmts` 1949 -> 1950 is that one call's classification).

## Raise justification

`module_excess_loc` 21676 -> 21683 (+7), the `flow_heat` capability in `thermal_model.py` (the `InstallCapability` field, `FLOW_HEAT_KEYS`, `probe_install`'s two lines). Approved under mandate 6893738184 on #3394 (scope all, until 2026-12-15T12:00Z); the reason is in commit 478877bba5's message.
Payments tried: InputReader's stamp-chain prose duplicated from `state_stamp` (taken, 5 lines), two hand-inlined `_set_problem` calls in `read_bool` and `read_power_kw` (taken, 2 lines; equal because neither class is in `OUTRANKS_STALE`); the options-flow probe rule placed beside `FLOW_HEAT_KEYS` in `flow_meter.py` rather than `config_flow.py` (taken, config_flow 4164 -> 4165); config_flow's doubled preset-warning sentence (taken, 1 line); a coordinator helper for the run state (refused: `coord_footprint` and `class_excess_loc` both rose by its 9 lines); `finite_float` in `_widen_to_fit` and the coordinator's `guard` (refused: both change behaviour for a bool); `FLOW_HEAT_KEYS` moved to `const.py` (refused: `const.py` sits at the 2000-line limit, the same price) or to `flow_lift.py` (refused: moving a constant away from its one reader to an unmeasured module is the move step 17 forbids). `inputs.py` and `flow_meter.py` sit under `MODULE_LOC_LIMIT`, so the class payments move only `class_excess_loc` (17011 -> 17009).
`tests/ci_budgets.json` `script_runs_per_push` 66 -> 68 and `script_runs_full_case_pr` 78 -> 80: `tests/features_inputs.py`, the inputs seam script `dev/audit/harnesses/features_freeze.py --seam` names for the flow-heat span, which the freeze refuses in `tests/features.py`; the reason is in commit e198c906c0's message. Payments tried for it: netting the span inside `tests/features.py` (refused: it deletes working checks); an existing seam script (refused: the freeze refuses a span outside its home). The edits to existing `tests/features.py` checks (n2) are netted inside the file, which stays at its recorded 106452 lines.
Architecture score: dS -0.0006 WORSENS

## Unpinned sites

Each is killed by `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` in the diff sweep under `## Mutation proof`; disposition for each: pinned by `mutation-autofix`.

- `custom_components/heatpump_optimizer/flow_meter.py:30 CONST`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:53 GUARD_OFF`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:55 GUARD_OFF`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:57 GUARD_OFF`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:59 RETURN_DEL`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:71 BOOLOP`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:72 GUARD_OFF`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:74 RETURN_DEL`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:92 GUARD_OFF`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:94 GUARD_OFF`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:125 GUARD_OFF`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/flow_meter.py:129 GUARD_OFF`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/inputs.py:1347 BOOLOP`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/inputs.py:1347 CMP_BOUND`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/inputs.py:1347 GUARD_OFF`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/thermal_model.py:1448 BOOLOP`: pinned by `mutation-autofix`, killed by `tests/features_inputs.py`

## Red checks

- `budget-raise-gate`: red by construction on this head until a mandated approval at it, for the two raises under `## Raise justification` (`module_excess_loc`, the CI script-run rows). It is itself the cheapest detector of an unapproved raise; no cheaper one exists.
- `mutation`: red on the 16 added sites listed under `## Unpinned sites` until the `mutation-autofix` commit pins them (`ci-autofix.md`); each is killed locally by `tests/features_inputs.py`. Its cheaper detector, `prepr.sh` step 6d, ran before the handoff and listed all 16; no cheaper one is owed.

## Forward-carry

- Carry 0: release notes, a one-time re-learning on every install in n2's set (the design's note for the fixer); `RELEASE_NOTES.md` is the stamp's (`CLAUDE.md` rule 4). Carry: dismissed: the stamp writes RELEASE_NOTES.md from the merged pull requests and this body's behaviour-moves paragraph records the one-time re-anchoring on those installs
- Carry 1: P2 (items d and f, the house-circuit meter) is the approved plan's second part, after R11-OUTSIDE-HYBRID-SOURCE part 1, its figures re-measured at its own merge base as the note states; landed as the brief carry of the new group R11-OWNER-FLOW-METER-HEAT-P2 on handoff/audit-r11-roster at cfe7478860. Carry: R11-OWNER-FLOW-METER-HEAT-P2

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
