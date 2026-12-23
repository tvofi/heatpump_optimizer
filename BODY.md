Implements `R12-INSTR-CLASS-BARRIERS` (`ADR-R12-039`): the class-ratchet enumerators fail closed, the drifted ones are repaired, and four classes that owed a barrier get one (`N-order-coupling`, `N-record-before-send`, `N-restore-race`, `N-unbudgeted-background`). This is round 2, answering the verdict at `f446f34269da02ce487dd7f3a4bf68b77e5f7ac3`.

### Each verdict point, and where it is answered

- **1, P11 detects less at the head than at the base**: `tools/audit/classes/p11_write_record.py`, class `Package`. Lambdas, callback parameters, callable fields, held objects, dispatch tables and local aliases are followed; an untyped receiver matches every namesake method, a callable handed to code outside the package counts as run, and an awaited callable nothing names counts as a write. Controls `lambda`, `held-object` (the reviewer's plants) and `direct` run on the gate. The 21 sites are listed below. The count is 19.
- **2, `D14-s2-03`, a log string after the write counts as a guard**: `p11_write_record.py`, class `Guard`. Only a condition on the write's own path that refuses it when the target is unavailable counts, and every recorded write is judged, not only the first. Controls `text-after-write`, `text-before-write`, `guard-elsewhere`, `guard-inverted`, `guard-namesake`, `second-write`.
- **2, `D14-s2-02`, same-named methods dropped**: `n_step_grid.write_seams` keeps every function of a name. Control `--perturb-dup`.
- **3, fail-closed guards with no control**: `exit_controls` in `tests/class_ratchet.py` plants an enumerator that exits 3 while printing `seams=0` and checks the tree, null, perturbation and refusal runs each fail on it, and pass on the same enumerator exiting 0. The step-grid return-code and missing-file guards and the leaf `import_errors` exit are `refuse` entries in `dev/audit/config/class_ratchet.json`, run on every gate.
- **3, one plant per enumerator shape**: `PLANTS` in the four new enumerators, one `perturb` entry each.
- **Note `figure`**: see "Figures that rest on a committed control" below.
- **Note `record`**: the `N-staleness` barrier text has its `tests/features.py` arm back; three new classes carry their real issue (#3772, #4751, #3765) and `N-record-before-send`, which has none, carries none and prints no `(#…)`; `bugclasses.json` differs from main only in the entries this change means to change, and the `(#N)` its residual lines had lost is restored.

### The 21 sites that left the P11 count in round 1

Paths are under `custom_components/heatpump_optimizer/`.

| site | disposition |
|---|---|
| `circulation.py` `command` | guarded here, line 61 |
| `coordinator.py` `_command_frequency` | guarded here, lines 10562-10563; removing that guard now fails the gate |
| `pump_arbiter.py` `_write` | guarded here, line 1635 |
| `freq_control.py` `FrequencyWatchdog.command` | still listed; its one caller guards at `coordinator.py` 10562-10563, which the enumerator does not credit |
| `mixing_valve.py` `ValveTarget.command` | still listed; its one caller guards at `coordinator.py` 7577, which the enumerator does not credit |
| `coordinator.py` `_async_update_data` | still listed |
| `disinfection.py` `DisinfectionSwitch.turn_on` | still listed |
| `disinfection.py` `DisinfectionSwitch.release` | still listed |
| `disinfection.py` `DisinfectionSwitch.release_blind` | still listed |
| `legionella.py` `LegionellaGuard._drive_switch` | still listed |
| `legionella.py` `LegionellaGuard.async_track_cycle` | still listed |
| `off_restore.py` `async_restore` | still listed |
| `early_cutoff.py` `on_room_event` | writes a device at line 345, its last statement: nothing is recorded after the write, so it is not the class's shape. The old flag was the listener drop at line 317 |
| `early_cutoff.py` `arm` | writes no device: it registers the listener above |
| `early_cutoff.py` `detach` | writes no device: it drops the listener |
| `assistant_flow.py` `async_step_assistant_setup_ai_task` | writes no device: `ai_task.generate_data`, a response read |
| `assistant_flow.py` `async_step_assistant` | writes no device: the same call |
| `coordinator.py` `_fetch_weather_forecast` | writes no device: `weather.get_forecasts`, a response read |
| `dhw_learning.py` `UnflaggedCharge.step` | writes no device: learner state |
| `fault_log.py` `async_setup._ended` | writes no device: saves its own store |
| `settings_index.py` `find_step.step` | writes no device: a flow form |

The 19 are the 9 still listed above, the 2 that never left (`_update_current_state`, `async_publish_ecl110_command`), and 8 the old bare-name match never reached: `coordinator.async_set_mode`, `DisinfectionSwitch._write`, `heat_curve._write_persistent_target`, `off_restore.async_arm`, `off_restore._arm_restorer`, `off_restore.async_unload`, `pump_arbiter._listen`, `services.handle_run_optimization`. Main records 23, so 19 raises nothing. Not read, and stated in the module's docstring: which entity a condition tests, a service reached by `getattr` or by a computed name that is not awaited, and modules below the package's top level.

### Sibling sweep

`grep -nE '\{ *[a-z_]+\.name *:|\[[a-z_]+\.name\]' tools/audit/classes/*.py` (a function kept per bare name), `grep -nE '(search|findall|match)\(|_has_lock|_is_guarded|awaited|has_cache_lookup' tools/audit/classes/*.py` (an exemption read from the whole function) and `grep -nE 'subprocess\.(run|Popen|check_output)|returncode' tools/audit/classes/*.py` (an exit code not read), run at the first round-2 commit:

| seam | disposition |
|---|---|
| `n_order_coupling` `finally_pops`, last namesake wins | fixed here; control `eager-task-namesake` |
| `n_order_coupling` `awaited`, an await before the cancel exempts it | fixed here; control `await-before-cancel` |
| `n_restore_race` `_has_lock`, any lock in the function exempts | fixed here; controls `tidy-lock-elsewhere`, `note-lock-elsewhere` |
| `n_restore_race` `has_cache_lookup`, any subscript or `.get` exempts | fixed here; control `lookup-elsewhere` |
| `n_restore_race` release check after the effect exempts | fixed here; control `guard-after-effect` |
| `n_unbudgeted_background` `_is_guarded`, a guard anywhere exempts | fixed here; control `guard-elsewhere` |
| `p2_fact_twice` `meth` | already guarded: keyed inside one class body, where the last definition is the one that runs |
| `p2_fact_twice` regular expressions over a whole body | a distinct finding, not touched here: that enumerator is not in this diff, and its count is unchanged |
| `n_silent_zero` regular expressions | already guarded: they select sites, none exempts one |
| every `subprocess` call in `tools/audit/classes/` | already guarded: each checks the return code or passes `check=True` |

The four classes' tree counts did not move with these repairs (5, 3, 17, 1).

### What else the change does

- `n_step_grid.py` adds `on_entity_grid` to `SNAP` and follows a snapped value into sibling lambda parameters; `n_uncleared_issue.py` reads `ast.AnnAssign` and `module.CONST`; `n_stale_step_actuation.py` accepts `plan_step_index` and `covering_index`; `n_staleness.py` matches `CONF_*_ENTITIES` and classifies 12 more on-change keys.
- `enumerate.d17` walks section-nested options; `product_reads.HOLD_MODULES` adds `store`, `log_latch` and `pv_forecast`; `enumerate.d1solve` finds the executor callers and refuses when there are none.
- `n_order_coupling`'s early-return scan inside a `try` is gone: the scan around it already reports the same sites, so no plant could tell them apart.
- Of the changed files, `.claude/workflows/audit-find.js` is the code-owned one (regenerated by `tools/audit/fold_ledger.py sync`).

## Head

`a60e7960d6e601b679fa948c71cfcbc1978ec02d` (merge base `c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00`; `origin/main` was `d61fb33c08b266c1ac2491076769d8ee5d32e895` and merges cleanly; measured 2026-12-23T06:35Z).

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00...HEAD --mutant '<site> LINE_REVERT' --cmd '<check>'`:

- `PROOF tools/audit/classes/n_step_grid.py:55 LINE_REVERT: killed by tests/class_ratchet.py, which the diff changed; green on the head and on an inert edit` (`--cmd 'env PYTHONPATH=tests/hastub python3 tests/class_ratchet.py N-step-grid'`)
- `PROOF tools/audit/classes/ratchet.py:80 LINE_REVERT: killed by tests/class_ratchet.py, which the diff changed; green on the head and on an inert edit` (`--cmd 'env PYTHONPATH=tests/hastub python3 tests/class_ratchet.py N-unbudgeted-background'`)
- `PROOF tools/audit/product_reads.py:59 LINE_REVERT: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit` (`--cmd 'python3 -I tools/audit/product_reads.py --self-test'`)

By hand, one mutant per copy of the tree, each arm of the detector or guard switched off and the committed control run. Unmutated: exit 0. Each of these exits 1:

| mutant | control that fails |
|---|---|
| P11 lambda bodies not read | `lambda`, `callback-parameter` |
| P11 untyped receiver matches nothing | `held-object` |
| P11 callback parameters not followed | `callback-parameter` |
| P11 callable fields not followed | `callable-field`, `sync-field` |
| P11 discarded call to a synchronous field | `sync-field` |
| P11 aliases, dispatch tables, awaited unknowns, outside callees, `async_call` on a renamed `services` (one mutant each) | `alias`, `dispatch-table`, `unfollowed`, `outside-callee`, `services-alias` |
| P11 guard is any text in the body | null, `text-after-write` |
| P11 guard ignores which way the condition goes | `guard-inverted` |
| P11 only the first write judged | `second-write` |
| P11 any word containing "unavailable" | `guard-namesake` |
| P11 `return_response`, `READ_ONLY_DOMAINS`, `number_reading`, `and`/`or` reading (one each) | null |
| `ratchet.count` return-code guard | `exit: the tree run exiting 3 read as a pass` |
| `ratchet.self_test` null return code | `exit: the null run exiting 3 read as a pass` |
| `ratchet.self_test` perturbation return code | `exit: the perturb run exiting 3 read as a pass` |
| `ratchet.refusals` return code | the `exit` control's refuse run |
| step-grid return-code guard; missing-file guard | `refuse --broken exit`; `refuse --broken missing` |
| step-grid keeps one function per name | `--perturb-dup` |
| leaf `import_errors` exit | `refuse --broken` |
| each of the 17 shape arms of the four new enumerators | that shape's own plant |
| the seven whole-function exemptions of the sweep, restored one at a time | that seam's control above |

Planted in the real package, `tests/class_ratchet.py P11` reads 20 above 19 and exits 1 for each of: the reviewer's lambda write, held-object write and direct write; an unguarded write followed by a log line saying "unavailable"; `delivers_to` removed from `_command_frequency`, from `circulation.command`, and from `pump_arbiter._write`.

The predicate's input domain, as a generated corpus run by hand at this head: 19 ways to write (direct, wrapper, held object, lambda, callable argument, `partial`, task, `gather`, alias, conditional, table, returned callable, nested function, comprehension, `and`, walrus, `super()`, keyword domain, renamed `services`) times 31 guard forms (14 that refuse an unavailable target, 17 that do not or are no guard), 589 functions. No unguarded write passes, and no guarded one is flagged. One combination was relabelled by reading it: `v and await write()` after `if v is not None: return` can never write, so it counts as guarded. Its first run found the renamed `services` object, now the `services-alias` control.

## Null control

- The unmodified merge base records 23 for P11 and refuses the lambda and held-object plants (24); the round-1 head passed both at 2. This head refuses both.
- Every class's null control reads 0 at this head. P11's null holds four guarded writers (through a lambda, inside an `if`, by an early return, by a reading compared with None) and two read-only service calls; the new enumerators' nulls hold the correct counterpart of each plant.
- The finder's harnesses, published by the reviewer under `ev/finder/` on `refs/heads/probe/rev-4839-5d316371`, merge base then this head: `p11_write_record_audit.py` `post_write_log_escape` 1 then 0; `n_step_grid_drift.py` `dup_method_dropped` 1 then 0, `false_unsnapped_writes` 2 then 0, `missing_step_grid_rc` 0 then 1; `n_uncleared_issue_annassign.py` `phantom_no_clear_seams` 1 then 0. Under `--null` each defect count reads 0. `ratchet_selftest_wiring.py` reads `unrun_control_classes=3` at both ends: three slow classes still run their perturbations only under `--self-test`, which this change leaves alone.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` -> `RESULT classes=18 controls_run=15 void=2 failed=0`; `P11=19`, `N-step-grid=1`, `N-uncleared-issue=10`, `N-staleness=18`, `N-stale-step-actuation=30`, `N-swallowed-failure=54`, `N-leaf-imports-solver=0`, `N-order-coupling=5`, `N-record-before-send=3`, `N-restore-race=17`, `N-unbudgeted-background=1`
- `python3 tools/audit/classes/p11_write_record.py` -> `RESULT seams=23`, `RESULT flagged=19`; about 9 s on four cores
- `python3 tools/audit/classes/p11_write_record.py --controls` -> null 0 and 17 planted instances, each 1
- `python3 -I tools/audit/enumerate.py --self-test` -> `SELF-TEST passed (167 arms)`
- `python3 -I tools/audit/product_reads.py --self-test` -> `SELF-TEST passed (87 arms)`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `node tools/policy/policy_lint.mjs --budgets` -> exit 0
- `node tools/policy/check-wave-script.mjs` -> `310 passed, 0 failed`
- `python3 -I tools/audit/fold_ledger.py check` -> `0 violation(s)`
- `python3 tools/pr/ci_predict.py` -> no closures, fast, governance or instrument red predicted
- `python3 tests/closure.py select --diff c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00 --workdir "$D"` -> `MODE: SCOPED -- 7 script(s) run, 37 scoped out`; all seven exit 0 at this head, `tests/entities.py` with `ALL 3254 ENTITY CHECKS PASSED`

Figures that rest on a committed control: the harness for each of `D14-s2-01`, `D17-s1-06`, `D16-s1-05` and `D1-s1-77` as this body first cited them is not on origin, so round 1's `$EXPORT` readings are withdrawn. What stands in their place:

- `D14-s2-01` (an enumerator that dies reads as zero): `exit_controls` and the three `refuse` entries above.
- `D17-s1-06` (section-nested options): `python3 -I tools/audit/enumerate.py --self-test`, whose `d17-features` arms fail when the section walk is removed.
- `D16-s1-05` (hold modules): `python3 -I tools/audit/product_reads.py --self-test`, which fails when `HOLD_MODULES` loses the added modules.
- `D1-s1-77` (executor callers): `python3 -I tools/audit/enumerate.py --self-test`, whose `d1-solve-state` arms count the callers. The reviewer's mutant of its "none found" refusal survived there, was not blocked on, and is still unpinned.

## Red checks

- `governance / wave-script` (job `158127829042` at `38e5dbdb054a686741583c03738e9c44faae9a0c`): failed `class_guess is exactly the tools/audit/bugclasses.json ids plus "new"`; `agreement.mjs` also diverged on `finding-class-id` (`finding.schema.json` and `.claude/workflows/audit-find.js`), and `fold_ledger.py check` flagged `DRIFT: N-record-before-send.trigger.cross_round`. Fixed in `f49e057f84d03dcb5fa3ec084401b0f6994afe38` by adding `N-record-before-send` to `dev/audit/config/finding.schema.json`, running `fold_ledger.py sync` on `.claude/workflows/audit-find.js`, and setting `N-record-before-send.trigger.cross_round` to `true` in `dev/audit/config/bugclasses.json`.
- `governance / instrument-self-tests` (job `158127829002` at `38e5dbdb054a686741583c03738e9c44faae9a0c`): failed `ci_predict self-test: 5 failed`; all 5 failures were `PREDICT governance / wave-script AGREEMENT DIVERGENT finding-class-id "N-record-before-send"` from the same omission, fixed in `f49e057f84d03dcb5fa3ec084401b0f6994afe38`.
- `gate` (job `158129106787`, run `51196007411` `KIND: edit`): exited 1 only because run `51196002345` at `38e5dbdb054a686741583c03738e9c44faae9a0c` was still running (`run(s) [51196002345] at this head are still being judged; their gate decides`).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
