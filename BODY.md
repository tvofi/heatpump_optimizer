Registers the bug class `N-untracked-task` and puts a barrier on it: work that belongs to one config entry, spawned as a task that unloading the entry neither cancels nor awaits (group `R12-INSTR-UNTRACKED-TASK`, `ADR-R12-045`). `R12-SEAM-cycle-lifecycle` fixes the members and brings the count down. No product file changes.

- `tools/audit/classes/n_untracked_task.py` lists every task spawn in the package and leaves out only those it can show an owner for. It exits non-zero on a missing or empty package.
- `dev/audit/config/class_ratchet.json` holds the count, 9, and what the enumerator reads, so `tests/class_ratchet.py` refuses a tenth.
- `dev/audit/config/bugclasses.json` has the class with instances `R12 D1-s1-05` and `R12 D1-s1-71`. The finding schema and the block `tools/audit/fold_ledger.py sync` generates in `.claude/workflows/audit-find.js` accept its id. `.claude/workflows/audit-find.js` is the code-owned file here.

### The list: spawns that unload does not end

Paths are under `custom_components/heatpump_optimizer/`. The list has the same nine sites at the round-12 baseline `3b7bae2f98`.

| merge base | baseline | function | finding |
|---|---|---|---|
| `boost.py:1049` | `boost.py:1049` | `_schedule_persist` | D1-s1-71 |
| `circulation.py:47` | `circulation.py:47` | `_send` | none: found in the review of this pull request |
| `early_cutoff.py:345` | `early_cutoff.py:345` | `on_room_event` | D1-s1-71 |
| `fault_log.py:276` | `fault_log.py:273` | `_request_save` | D1-s1-71 |
| `fault_log.py:282` | `fault_log.py:279` | `_request_save._due` | D1-s1-71 |
| `fault_log.py:326` | `fault_log.py:323` | `async_setup._ended` | D1-s1-71 |
| `pump_arbiter.py:2326` | `pump_arbiter.py:2323` | `_listen._changed` | D1-s1-71 |
| `scenario_offer.py:287` | `scenario_offer.py:284` | `schedule_offer_discovery` | D1-s1-05 |
| `scenario_offer.py:298` | `scenario_offer.py:295` | `schedule_offer_discovery._on_started` | D1-s1-05 |

The texts of both findings are readable at `8b5cf8ff2e7fe881f1d8d140c2c7cd184d6e7286`. Every function they name is on the list: `on_room_event`, `_schedule_persist`, `apply` (spawned by `_listen._changed`) and `_save` (spawned from three places) for `D1-s1-71`, and both ways of `schedule_offer_discovery` for `D1-s1-05`.

`circulation.py`'s `_send` calls the switch service without `blocking`, so Home Assistant runs the call as a task nobody holds: the review measured it alive after the entry's unload, with the switch write landing later. It is the only service call in the package that does not block; the enumerator checks each of them, the one handed to `DisinfectionSwitch` included.

`fault_log.py` keeps the task of `_ended` in `rec.ending`, and the next setup awaits it. Unload does not, so it is listed.

### Every spawn left out, and what drains it

| merge base | baseline | function | owner |
|---|---|---|---|
| `__init__.py:350` | `__init__.py:350` | `async_setup_entry` | the config entry: its unload cancels it |
| `away.py:262` | `away.py:261` | `_watch._changed` | the config entry: its unload cancels it |
| `coordinator.py:3706` | `coordinator.py:3706` | `HeatPumpOptimizerCoordinator.__init__` | the config entry: its unload cancels it |
| `coordinator.py:3737` | `coordinator.py:3737` | `HeatPumpOptimizerCoordinator._spawn` | `_background_tasks`, which `async_shutdown` awaits |
| `coordinator.py:6039` | `coordinator.py:6041` | `HeatPumpOptimizerCoordinator._async_update_data` | the config entry: its unload cancels it |
| `coordinator.py:6820` | `coordinator.py:6823` | `HeatPumpOptimizerCoordinator._tibber_start_reauth` | Home Assistant's config-entry manager: a request for a reauthentication flow |
| `debugger.py:1032` | `debugger.py:1017` | `async_setup_debugger` | the config entry: its unload cancels it |
| `entity.py:419` | `entity.py:419` | `off_the_action` | the config entry: its unload cancels it |
| `notifier.py:343` | `notifier.py:340` | `async_setup_notifier` | the config entry: its unload cancels it |
| `scenario_offer.py:645` | `scenario_offer.py:642` | `schedule_backfill` | the config entry: its unload cancels it |
| `services.py:816` | `services.py:848` | `handle_set_boost` | the config entry: its unload cancels it |

`async_start_reauth` is left out for a reason, not missed: Home Assistant opens that flow for entries that are not loaded as well, removing the entry ends it, and the task runs none of the entry's own work. `async_schedule_reload` is left out alike, since the reload is what runs the unload; the package does not call it.

Home Assistant 2026.12.3's `ConfigEntry._async_process_on_unload` was read for the entry rows: it cancels the entry's background tasks, then waits up to 10 s for them and for the entry's other tasks. `async_shutdown` waits 5 s for `_background_tasks` and does not cancel what is left, so a slow task can still outlive it; that is awaiting by this class's definition, and `R12-SEAM-cycle-lifecycle` owns the shutdown order.

### What the enumerator reads

- Spawners: the names in its `SPAWNERS`, on any receiver, plus a name bound to one by an import, an assignment, `partial`, a lambda or `getattr`; a construction of `asyncio.Task`; and every service call without a literal `blocking=True`. Each call of an alias is its own site. A service caller handed to a package function or class passes only when every call made of it there blocks.
- An owner is `entry.<spawner>(hass, ...)`, a request to Home Assistant's config-entry manager, or a registry or registered `cancel` that the unload path cancels or awaits. The drain must name the same receiver and the same key, and an awaited call counts only when what it waits for is the held task. Emptying a registry is no drain.
- An unload call the tree does not resolve is not followed, so its spawns are listed rather than passed.
- A name `entry` bound to a call counts as the entry only when the call looks an entry up.

The names were checked against Home Assistant itself: `dev/audit/harnesses/ha_task_spawners.py` reads every `async_*` function in 2026.12.3's `core.py`, `config_entries.py` and `helpers/` that starts a task, and prints those the package calls. Four are names the enumerator reads. Two are not, and need no reading: `async_setup` matches a helper class's method by name only (the package calls its own), and `async_unload_platforms` is awaited by `async_unload_entry`.

Residue, stated in the docstring:

- Not read, since no line of the package spawns: tasks Home Assistant makes itself, for a coroutine listener, timer or dispatcher signal or inside a call the package awaits, and what `asyncio.gather`, `shield`, `wait` and `wait_for` wrap.
- Not decidable from the source, and so passed: a spawner whose name is computed; a slot overwritten while its task runs; a drain under a condition that does not hold; variable keys, or objects under one receiver name, that differ; a parameter or loop target named like the entry that is something else.

## Head

`ce0ff526dd797ab8f51cebaf2c11c85e77c6ec28` is the reviewed merge `6ba90174d5cb860091fb8c7a3c313ce22510a65c` with #4870's head `db8872358a83530931244f7591bed1cfcb068d04` and then `origin/main` `0bd38e01a5251f362eaae2743c6cb3df727f6787` merged in (2026-12-23T23:55Z). #4870 lands first; until it does, the diff against main shows its files too. Against #4870's head this pull request changes the same eight files as the authored code head below, with the same lines, plus the `reads` of `N-untracked-task` in `dev/audit/config/class_ratchet.json`.

The authored code head, which the "merge base" columns above and the mutation proof below describe:

`5bb2857deda39aaca17e7f5810e2adb54c421a98` (merge base `3938f8d7d18771a3200b4f18f1765b1f9e280caf`, `origin/main` `0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d`, measured 2026-12-23T14:39Z; `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main is not merged in).

Over the reviewed head `1486de06f3583db0a69437344f1f17c4c8143403` it adds four commits: the rewritten predicate with its plants and the new count, two that pin mutation survivors, and one that changes only how the census harness finds the repository root.

## Mutation proof

`python3 tests/class_ratchet.py N-untracked-task` in a second checkout of `HEAD~1`, one change at a time (the last commit changes only the census harness's root lookup; the unchanged row was read again at this head):

| change | result |
|---|---|
| none | `seams=9 at its recorded 9`, exit 0 |
| a function calling `hass.async_create_task` added to `early_cutoff.py` | `seams=10 above its recorded 9`, exit 1 |
| a function calling `hass.services.async_call` without `blocking` added to `early_cutoff.py` | `seams=10 above its recorded 9`, exit 1 |
| `blocking=True` dropped from `DisinfectionSwitch`'s write, which reaches the service through a handed-on caller | `seams=10 above its recorded 9`, exit 1 |
| the `asyncio.wait` in the coordinator's `async_shutdown` removed | `seams=10 above its recorded 9`, exit 1 |
| `blocking=True` added to `circulation.py`'s `_send` | `seams=8 below its recorded 9: re-record count=8`, exit 0 |
| `boost.py` `_schedule_persist` spawning through the entry | `seams=8 below its recorded 9: re-record count=8`, exit 0 |
| the enumerator file removed | `the enumerator printed no seams= line`, exit 1 |

Failing first: with the new plants and null counterparts added and the predicate of `1486de06f3583db0a69437344f1f17c4c8143403` unchanged, it fails: over the 29 new plants that predicate misreads 27 (it already saw `attribute-of-an-item` and `entry-alias-no-hass`), and it reads 2 on the new null fixture instead of 0.

The added lines are new code, so no `LINE_REVERT` applies. All 350 mutants `python3 tools/audit/seat/mutant_run.py --list --diff 3938f8d7d18771a3200b4f18f1765b1f9e280caf...HEAD` draws were run against the class's gate controls (null, every plant, both refusals) and the tree count; the 26 that survived are under `## Unpinned sites`. The run was at the second of the four commits; at the third, which changes the null fixture only, the survivors were run again, which killed one more.

## Unpinned sites

- `tools/audit/classes/n_untracked_task.py:144 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:150 GUARD_OFF`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:151 CALL_DEL`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:152 RETURN_DEL`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:176 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:195 CMP_BOUND`: equivalent: `getattr` with fewer than two arguments is not a valid call
- `tools/audit/classes/n_untracked_task.py:250 CONST_SWAP`: equivalent: a lambda is never a statement of a class body
- `tools/audit/classes/n_untracked_task.py:252 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:266 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:280 CONST_SWAP`: equivalent: a lambda is never a statement of a class body
- `tools/audit/classes/n_untracked_task.py:372 CONST_SWAP`: equivalent: any start below zero enters the loop
- `tools/audit/classes/n_untracked_task.py:393 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:433 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:447 CONST_SWAP`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:465 CALL_DEL`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:467 CALL_DEL`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:469 CALL_DEL`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:735 GUARD_OFF`: the `--controls` convenience route only: the gate runs the same controls through `tests/class_ratchet.py`
- `tools/audit/classes/n_untracked_task.py:736 CALL_DEL`: equivalent when the file is run as a script, whose own directory is already first on the path
- `tools/audit/classes/n_untracked_task.py:736 CONST_SWAP`: equivalent when the file is run as a script, whose own directory is already first on the path
- `tools/audit/classes/n_untracked_task.py:738 RETURN_DEL`: the `--controls` convenience route only: the gate runs the same controls through `tests/class_ratchet.py`
- `tools/audit/classes/n_untracked_task.py:744 GUARD_OFF`: equivalent for the gate: an unknown shape still exits non-zero, by `KeyError` instead of the message
- `tools/audit/classes/n_untracked_task.py:745 STMT_DEL`: equivalent for the gate: an unknown shape still exits non-zero, by `KeyError` instead of the message
- `tools/audit/classes/n_untracked_task.py:764 GUARD_OFF`: pinned by `tests/class_ratchet.py`, which runs the file: with this gone it prints no `seams=` line, or its exit no longer refuses a broken package (the survivor run calls `main` in-process)
- `tools/audit/classes/n_untracked_task.py:765 CALL_DEL`: pinned by `tests/class_ratchet.py`, which runs the file: with this gone it prints no `seams=` line, or its exit no longer refuses a broken package (the survivor run calls `main` in-process)
- `tools/audit/classes/n_untracked_task.py:765 CONST_SWAP`: pinned by `tests/class_ratchet.py`, which runs the file: with this gone it prints no `seams=` line, or its exit no longer refuses a broken package (the survivor run calls `main` in-process)

## Null control

- The merge base has no such class: `python3 tests/class_ratchet.py N-untracked-task` there has no row to run.
- `--null` reads 0 on a fixture holding one correct counterpart of each ownership route: the entry called directly, through `partial` and through a lambda; a module dictionary; a module name; an attribute; a constant and a variable key; one half of a tuple binding; a set; a list; a registered `cancel`; a registered callback; drains reached through an import, a module and a lazily loaded module; service calls that block, directly and through a class and a function they are handed to; and the two config-entry manager requests.
- The reviewer's own 29 plants (`ev/attack.py` of the verdict on `df43263889`) read 27 as wanted, against 20 at that head. The two left are a slot overwritten while its task runs and a spawner whose name is computed, both in the residue.
- Each planted shape moves the count by exactly one, or by two where the plant is two sites (`alias-twice`, `partial-alias-twice`, `attribute-alias-twice`, `exported-alias`, `tuple-alias-twice`).

## Figures

Taken at the merged head `ce0ff526dd797ab8f51cebaf2c11c85e77c6ec28`, except the baseline reading and `ha_task_spawners.py`, taken at the authored code head, and `entities.py`, taken at `1d34c096468c23f240b1ae5eccf1136e1dc6a35f`, before main's last two pull requests (dependency pins and one survivor ledger entry) were merged in.

- `python3 tools/audit/classes/n_untracked_task.py` -> `RESULT seams=9 owned=11`; the same at the baseline's package with `--pkg`
- `python3 tools/audit/classes/n_untracked_task.py --controls` -> `RESULT controls_classes=1 failed=0`: null 0, 54 planted shapes, two refusals
- `python3 dev/audit/harnesses/ha_task_spawners.py <Home Assistant 2026.12.3 source>` -> `RESULT known=4 left=2`
- `python3 tests/class_ratchet.py` -> `RESULT classes=24 controls_run=21 void=2 failed=0`
- `python3 tools/pr/ci_predict.py --class-reads` -> `CLASS READS: 24 class(es), 0 unselected read(s), 0 stopped early`
- `python3 tests/entities.py` -> `ALL 3291 ENTITY CHECKS PASSED`
- `python3 tests/doc_claims.py` -> exit 0
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `node tools/policy/check-wave-script.mjs` -> `310 passed, 0 failed`
- `python3 -I tools/policy/agreement_py.py --run` -> `divergent=0 unregistered=0 dead=0 refused=0`
- `python3 -I tools/audit/fold_ledger.py check` -> `1 violation(s)`, from #4870, see `## Red checks`
- `python3 tests/closure.py select --diff 0bd38e01a5251f362eaae2743c6cb3df727f6787 --workdir "$D"` -> `MODE: SCOPED -- 6 script(s) run, 38 scoped out`: `tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`, `tests/plan_view.py`, `tests/card.mjs`

## Red checks

- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It is on `main` at `6502411cdb`, `tests/entities.py:14955` (opened 2026-12-23T08:34Z), and this pull request does not touch that file. The flagged environment renders blueprint templates inside a test; its output is compared as text and is not served as a page. No cheaper detector exists here: the alert is CodeQL's own, and its disposition belongs with the change that added the line.
- `tests / closures` is red at three commits of #4870 that this branch merged in, never at one of its own. At `794b5d7880cf409bc5202d30ff9c673d15663294` the job did not fail: its run was cancelled while recording, before the comparison step, because that head was being replaced. Each cause was read from the job's log, and its repair is in `ce0ff526dd797ab8f51cebaf2c11c85e77c6ec28`:
  - `cc3280d1` (job 158400198932, 84 min), `INERT READS UNDER-APPROXIMATED`: `tests/class_ratchet.py`, through #4870's wider enumerator, opened 27 inert scripts that its `inert_reads` entry in `tests/closures.json` did not list. All 27 are listed at the head.
  - `189e8cf0` (job 158733371806, 85 min), an inert file inside a recorded closure: `tests/closures.json` still listed `audit-fix.js` and `audit-wave.js` from `.claude/workflows/`, which main had deleted before that merge. `33e8c57140` pruned them; the head lists neither.
  - `c08ddfe8` (job 158954000732, 78 min), `UNDER-SCOPED`: `tests/entities.py` read five new enumerators its closure did not list. The closures autofix added the five in `f4351f9564`; the head lists them, and this pull request's `n_untracked_task.py` too.
  - Process state: (c) for all three. A static check before the handoff exists, `tools/pr/ci_predict.py`, and it does not predict the first or the third; the check that sees the second runs only after the recording. The repairs were checked in the committed table; the whole job has not run at this head, so its run on the pushed head decides.
  - Cheaper detector, first and third: none exists. `tools/pr/ci_predict.py` with each commit's own merge base predicts no closures red at either (217 s and 388 s). These reads are seen only by recording the script, which is the job itself; the autofix job repairs what it can.
  - Cheaper detector, second: `inert_closure_violations` in `tests/closure.py` over the committed table names both files at `189e8cf0` and none at this head, in 0.4 s. It runs today only after the full recording. As a pre-handoff step its standing cost is 0.4 s a run against 85 min for the red, so it pays above one such red in about 12,000 runs. It is not built here, because the tool is outside this group; it goes to the round-end proposals.
- `governance / instrument-self-tests` is predicted red: `fold_ledger.py check` prints `UNRECORDED-BARRIER: N-instrument-locator`. It is not from this change: #4870's head `db8872358a83530931244f7591bed1cfcb068d04` prints the same alone, and `6ba90174d5cb860091fb8c7a3c313ce22510a65c` and `origin/main` print none. The repair belongs in #4870.

## Forward-carry

n/a: landed in this diff. The coroutine timer actions the review names, `pump_arbiter.py`'s two `_tick` actions and `off_restore.py`'s `_due`, are written into the class's `residual` in `dev/audit/config/bugclasses.json` for `R12-SEAM-cycle-lifecycle`. That group is on no roster in the tree, so its brief, which the orchestrator holds, should name them too.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.


