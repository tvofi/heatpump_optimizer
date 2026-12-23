Registers the bug class `N-untracked-task` and puts a barrier on it: work that belongs to one config entry, spawned as a task that unloading the entry neither cancels nor awaits (group `R12-INSTR-UNTRACKED-TASK`, `ADR-R12-045`). `R12-SEAM-cycle-lifecycle` fixes the members and brings the count down. No product file changes.

- `tools/audit/classes/n_untracked_task.py` lists every task spawn in the package and leaves out only those it can show an owner for. It exits non-zero on a missing or empty package.
- `dev/audit/config/class_ratchet.json` holds the count, 8, so `tests/class_ratchet.py` refuses a ninth.
- `dev/audit/config/bugclasses.json` has the class with instances `R12 D1-s1-05` and `R12 D1-s1-71`. The finding schema and the block `tools/audit/fold_ledger.py sync` generates in `.claude/workflows/audit-find.js` accept its id. `.claude/workflows/audit-find.js` is the code-owned file here.

### The list: spawns that unload does not end

Paths are under `custom_components/heatpump_optimizer/`. The list has the same eight sites at the round-12 baseline `3b7bae2f98`.

| merge base | baseline | function | finding |
|---|---|---|---|
| `boost.py:1049` | `boost.py:1049` | `_schedule_persist` | D1-s1-71 |
| `early_cutoff.py:345` | `early_cutoff.py:345` | `on_room_event` | D1-s1-71 |
| `fault_log.py:276` | `fault_log.py:273` | `_request_save` | D1-s1-71 |
| `fault_log.py:282` | `fault_log.py:279` | `_request_save._due` | D1-s1-71 |
| `fault_log.py:326` | `fault_log.py:323` | `async_setup._ended` | D1-s1-71 |
| `pump_arbiter.py:2326` | `pump_arbiter.py:2323` | `_listen._changed` | D1-s1-71 |
| `scenario_offer.py:287` | `scenario_offer.py:284` | `schedule_offer_discovery` | D1-s1-05 |
| `scenario_offer.py:298` | `scenario_offer.py:295` | `schedule_offer_discovery._on_started` | D1-s1-05 |

The texts of both findings are readable at `8b5cf8ff2e7fe881f1d8d140c2c7cd184d6e7286`. Every function they name is on the list: `on_room_event`, `_schedule_persist`, `apply` (spawned by `_listen._changed`) and `_save` (spawned from three places) for `D1-s1-71`, and both ways of `schedule_offer_discovery` for `D1-s1-05`.

`fault_log.py` keeps the task of `_ended` in `rec.ending`, and the next setup awaits it. Unload does not, so it is listed.

### Every spawn left out, and what drains it

| merge base | baseline | function | owner |
|---|---|---|---|
| `__init__.py:350` | `__init__.py:350` | `async_setup_entry` | the config entry: its unload cancels it |
| `away.py:262` | `away.py:261` | `_watch._changed` | the config entry: its unload cancels it |
| `coordinator.py:3706` | `coordinator.py:3706` | `HeatPumpOptimizerCoordinator.__init__` | the config entry: its unload cancels it |
| `coordinator.py:3737` | `coordinator.py:3737` | `HeatPumpOptimizerCoordinator._spawn` | `_background_tasks`, which `async_shutdown` awaits |
| `coordinator.py:6039` | `coordinator.py:6041` | `HeatPumpOptimizerCoordinator._async_update_data` | the config entry: its unload cancels it |
| `debugger.py:1032` | `debugger.py:1017` | `async_setup_debugger` | the config entry: its unload cancels it |
| `entity.py:419` | `entity.py:419` | `off_the_action` | the config entry: its unload cancels it |
| `notifier.py:343` | `notifier.py:340` | `async_setup_notifier` | the config entry: its unload cancels it |
| `scenario_offer.py:645` | `scenario_offer.py:642` | `schedule_backfill` | the config entry: its unload cancels it |
| `services.py:816` | `services.py:848` | `handle_set_boost` | the config entry: its unload cancels it |

Home Assistant 2026.12.3's `ConfigEntry._async_process_on_unload` was read for the entry rows: it cancels the entry's background tasks, then waits up to 10 s for them and for the entry's other tasks. `async_shutdown` waits 5 s for `_background_tasks` and does not cancel what is left, so a slow task can still outlive it; that is awaiting by this class's definition, and `R12-SEAM-cycle-lifecycle` owns the shutdown order.

### What the enumerator reads

- Spawners: the names in its `SPAWNERS`, on any receiver, plus a name bound to one by an import, an assignment, `partial`, a lambda or `getattr`. Each call of an alias is its own site.
- An owner is `entry.<spawner>(hass, ...)`, or a registry or registered `cancel` that the unload path cancels or awaits. Emptying a registry is no drain.
- An unload call the tree does not resolve is not followed, so its spawns are listed rather than passed.
- Not read, and said in the docstring: tasks Home Assistant makes itself for a coroutine listener or timer, and `asyncio.gather`.

## Head

`df43263889ee8dc085fe48a2b3de6bdd52d89748` (merge base `6502411cdb458605dea7a4404789603bb46815ff`, `origin/main` `6502411cdb458605dea7a4404789603bb46815ff`, measured 2026-12-23T11:54Z).

## Mutation proof

`python3 tests/class_ratchet.py N-untracked-task` in a second checkout of this head, one change at a time:

| change | result |
|---|---|
| none | `seams=8 at its recorded 8`, exit 0 |
| a function calling `hass.async_create_task` added to `early_cutoff.py` | `seams=9 above its recorded 8`, exit 1 |
| the `asyncio.wait` in the coordinator's `async_shutdown` removed | `seams=9 above its recorded 8`, exit 1 |
| `boost.py` `_schedule_persist` spawning through the entry | `seams=7 below its recorded 8: re-record count=7`, exit 0 |
| the enumerator file removed | `the enumerator printed no seams= line`, exit 1 |

The added lines are new code, so no `LINE_REVERT` applies. All 273 mutants `python3 tools/audit/seat/mutant_run.py --list --diff 6502411cdb458605dea7a4404789603bb46815ff...HEAD` draws were run against the class's gate controls (null, every plant, both refusals); the 22 that survived are under `## Unpinned sites`.

## Unpinned sites

- `tools/audit/classes/n_untracked_task.py:104 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:110 GUARD_OFF`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:111 CALL_DEL`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:112 RETURN_DEL`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:143 CMP_BOUND`: equivalent: `getattr` with fewer than two arguments is not a valid call
- `tools/audit/classes/n_untracked_task.py:195 CONST_SWAP`: equivalent: a lambda is never a statement of a class body
- `tools/audit/classes/n_untracked_task.py:197 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:211 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:285 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:331 RETURN_DEL`: equivalent: `None`, `False` and `""` read the same to every caller
- `tools/audit/classes/n_untracked_task.py:345 CONST_SWAP`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:362 CALL_DEL`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:364 CALL_DEL`: value check: printed text only (the function name, the `OWNED` line or a subpackage key), read in the lists of this body; no count moves
- `tools/audit/classes/n_untracked_task.py:556 GUARD_OFF`: the `--controls` convenience route only: the gate runs the same controls through `tests/class_ratchet.py`
- `tools/audit/classes/n_untracked_task.py:557 CALL_DEL`: equivalent when the file is run as a script, whose own directory is already first on the path
- `tools/audit/classes/n_untracked_task.py:557 CONST_SWAP`: equivalent when the file is run as a script, whose own directory is already first on the path
- `tools/audit/classes/n_untracked_task.py:559 RETURN_DEL`: the `--controls` convenience route only: the gate runs the same controls through `tests/class_ratchet.py`
- `tools/audit/classes/n_untracked_task.py:565 GUARD_OFF`: equivalent for the gate: an unknown shape still exits non-zero, by `KeyError` instead of the message
- `tools/audit/classes/n_untracked_task.py:566 STMT_DEL`: equivalent for the gate: an unknown shape still exits non-zero, by `KeyError` instead of the message
- `tools/audit/classes/n_untracked_task.py:585 GUARD_OFF`: pinned by `tests/class_ratchet.py`, which runs the file: with this gone it prints no `seams=` line, or its exit no longer refuses a broken package (the survivor run calls `main` in-process)
- `tools/audit/classes/n_untracked_task.py:586 CALL_DEL`: pinned by `tests/class_ratchet.py`, which runs the file: with this gone it prints no `seams=` line, or its exit no longer refuses a broken package (the survivor run calls `main` in-process)
- `tools/audit/classes/n_untracked_task.py:586 CONST_SWAP`: pinned by `tests/class_ratchet.py`, which runs the file: with this gone it prints no `seams=` line, or its exit no longer refuses a broken package (the survivor run calls `main` in-process)

## Null control

- The merge base has no such class: `python3 tests/class_ratchet.py N-untracked-task` there has no row to run.
- `--null` reads 0 on a fixture holding one correct counterpart of each ownership route: the entry called directly, through `partial` and through a lambda; a module dictionary; a module name; an attribute; a set; a list; a registered `cancel`; a registered callback; and drains reached through an import, a module and a lazily loaded module.
- Each planted shape moves the count by exactly one, or by two where the plant is two sites (`alias-twice`, `partial-alias-twice`, `attribute-alias-twice`, `exported-alias`).

## Figures

- `python3 tools/audit/classes/n_untracked_task.py` -> `RESULT seams=8 owned=10`; the same at the baseline's package with `--pkg`
- `python3 tools/audit/classes/n_untracked_task.py --controls` -> `RESULT controls_classes=1 failed=0`: null 0, 25 planted shapes, two refusals
- `python3 tests/class_ratchet.py` -> `RESULT classes=19 controls_run=16 void=2 failed=1`; the failure is `N-swallowed-failure`, see `## Red checks`
- `python3 tests/entities.py` -> `ALL 3256 ENTITY CHECKS PASSED`
- `python3 tests/doc_claims.py` -> exit 0
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `node tools/policy/check-wave-script.mjs` -> `310 passed, 0 failed`
- `python3 -I tools/policy/agreement_py.py --run` -> `divergent=0 unregistered=0 dead=0 refused=0`
- `python3 -I tools/audit/fold_ledger.py check` -> `0 violation(s)`
- `python3 tests/closure.py select --diff 6502411cdb458605dea7a4404789603bb46815ff --workdir "$D"` -> `MODE: SCOPED -- 3 script(s) run, 41 scoped out`: `tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`

## Red checks

- `code-scanning alert 85 (py/jinja2/autoescape-false)`: not raised by this change. It is on `main` at `6502411cdb`, `tests/entities.py:14955` (opened 2026-12-23T08:34Z), and this pull request does not touch that file. The flagged environment renders blueprint templates inside a test; its output is compared as text and is not served as a page. No cheaper detector exists here: the alert is CodeQL's own, and its disposition belongs with the change that added the line.
Locally `tests/class_ratchet.py` fails on `N-swallowed-failure`, 56 against its recorded 54. It fails the same way, with the same seams, on unmodified `6502411cdb` and on `11aa1bc382`, so this change does not cause it; no detector is owed here. Whether CI reads 54 or 56 there was not established.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
