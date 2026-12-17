Hotfix R11-HOTFIX-10416-FAILED-UNLOAD (v10.4.16, live). With scenario savings enabled, every stop or options-save reload left the config entry `FAILED_UNLOAD` until Home Assistant restarted. `scenario_offer.register_backfill_runtime` registered `lambda: (bucket.pop(...), _BACKFILL_TASKS.pop(...))`. Home Assistant's `ConfigEntry._async_process_on_unload` runs `if job := callback(): self.async_create_task(hass, job, eager_start=True)`, so the lambda's 2-tuple raised `TypeError: a coroutine was expected`, skipped the callbacks still queued and failed the unload. The callback is now a `@callback def _drop() -> None`.

`tests/harness.py`'s `_process_on_unload` scheduled only an awaitable return and dropped any other truthy one, so no unload test could see the defect. It now hands every truthy return to `asyncio.Task(..., eager_start=True)` as upstream does, and `ha_unload_entry` sets `FAILED_UNLOAD` before re-raising. The class barrier is a census, `_r11ul_violations` in `tests/entities.py`, over every `async_on_unload` / `on_unload` registration in the package. The class is `N-unload-return` in `dev/audit/config/bugclasses.json`; its RCA is `dev/audit/rca/R11-N-unload-return.md`.

## Head

684527188a157587232676088f6e47f9880ead12, cut from main 99d5cea938fce3eb7836ee9f6c272274def7d642 (2026-12-17).

## Mutation proof

The diff draws no `LINE_REVERT`: the fix is not a 1:1 edit (`mutant_run.py --list --diff 99d5cea938...HEAD` draws CALL_DEL at `scenario_offer.py` lines 713, 714 and 716 only), so each mutant was applied by hand and restored, verified with `git diff --quiet -- custom_components`.

- Fix reverted (the tuple lambda put back), full `PYTHONPATH=tests/hastub python3 tests/entities.py`: `3 of 3148 ENTITY CHECKS FAILED`. The failures were `scenario-savings entry first load: unload returns True, ends NOT_LOADED` and `... reload: ...`, both `TypeError: a coroutine was expected, got ({'opt_config': ...`, plus `class barrier` with `scenario_offer.py:717 lambda body is not a call to a same-module function`.
- CALL_DEL 713 (`bucket.pop`): only `the unload drops the entry from the runtime bucket` fails.
- CALL_DEL 714 (`_BACKFILL_TASKS.pop`): only `the unload drops the entry's backfill task key` fails.
- CALL_DEL 716 (`on_unload(_drop)`): the Part 4 precondition and both drop checks fail.

The 713/714/716 runs drove the Part 4 block's text alone with a stub `R`, not the whole script.

## Null control

- Upstream, HA 2026.12.2 (`/opt/hpo/venv-ha`), `ConfigEntry._async_process_on_unload` on an entry holding an earlier callback plus the probe callback. A `(None, None)` return gave `TypeError: a coroutine was expected, got (None, None); earlier callback ran=False`. A `None` return gave `ok; earlier callback ran=True`, and a coroutine return did the same. The harness fidelity checks of the `_r11ul_` block (Part 2) assert the same three outcomes against `tests/harness.py`.
- v10.4.15 cannot run the reproduction: it has no scenario savings. The defect is absent there. `git show v10.4.15:custom_components/heatpump_optimizer/scenario_offer.py | grep -c "_BACKFILL_TASKS.pop((id(hass), eid), None)))"` prints `0`; at v10.4.16 the same prints `1`. `git log -S` names `3525360dbb` (R11-OWNER-SCENARIO-SAVINGS).
- Part 4's control: with `scenario_savings_enabled=False`, nothing is registered (`entry._on_unload` length 0) and the bucket stays untouched.
- Census positive control: a planted `entry.async_on_unload(lambda: (a.pop(1), b.pop(2)))` source is reported. Negative control: a `-> None` named callback passes.

D12 matrix: the change reaches one axis, scenario savings on or off, and no D12 hardware axis.
- Scenario savings on: the unload ends `NOT_LOADED` on first load and on reload (Part 1), and both keys are dropped (Part 4).
- Scenario savings off: no registration (Part 4 control).

No solver, plan or entity path moves, so goldens are untouched and no claim file changes.

## Figures

- On_unload registration sites in `custom_components/heatpump_optimizer/*.py`: 12, by the `_r11ul_violations` census in `tests/entities.py` (rule: an `ast.Call` whose callee is `.async_on_unload` or the name `on_unload`). Its preconditions assert that the alias forms are the `getattr(..., "async_on_unload")` → `on_unload` binding and the argument to `early_cutoff.arm`. Violations at the head: 0. At the base: 1 (`scenario_offer.py`, the lambda).
- Dispositions of the 12 sites: `scenario_offer.register_backfill_runtime` fixed here. The others are already compliant: `scenario_offer._cancel_started`, `fault_log._ended`, `coordinator._release_registrations` (named `-> None` defs), `early_cutoff.arm`'s `lambda: detach(held)` (`detach -> None`), `away._watch` (`-> Callable[[], None]`), and the HA unsubscribe factories in `__init__`, `coordinator`, `debugger`, `fault_log` and `notifier`.
- Full `PYTHONPATH=tests/hastub python3 tests/entities.py` at c689d7c40a (the head less its last commit, which only adds the class id to `finding.schema.json` and `audit-find.js`): `ALL 3153 ENTITY CHECKS PASSED`, 1120 s wall; with the fix reverted, `3 of 3148 ENTITY CHECKS FAILED` (`## Mutation proof`; Part 4 was added after that run).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.

## Red checks

none

## Unpinned sites

none: every added production line's mutant (CALL_DEL 713, 714, 716) is killed by the `_r11ul_` Part 4 checks in `tests/entities.py`.

## Forward-carry

none

## Friction

- fixer-identity: contradiction: the scheduled fire pins the git identity `hpo-fixer`, while PROMPT.md's standing terms say `tvofi`. The fire's line was followed. Carry: dismissed: the fire prompt is the later instruction; both use the same noreply email.
- frugal-routing: cost: the session's inline-read guard refused every read after the fifth, including reading back this seat's own edits, so every read went through subagents. Carry: dismissed: a harness setting outside this repository.

## Root cause

- State (c): the harness lane was followed and did not produce the intended result. `_process_on_unload` dropped a non-awaitable truthy return that upstream schedules and fails on, and no `tests/ha_contract.py` contract pins `_async_process_on_unload`.
- Countermeasure: the faithful harness plus the census. Cost test and analysis: `dev/audit/rca/R11-N-unload-return.md`.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
