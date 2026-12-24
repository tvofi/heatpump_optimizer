# RCA: R11-N-unload-return

- **Class**: `N-unload-return` (production)
- **Level**: instance (released defect, `defect-root-cause.md` trigger 1) and class barrier
- **Date**: 2026-12-17
- **Trigger**: `R11` (`1` instance: `scenario_offer.py::register_backfill_runtime`, released in v10.4.16 by `3525360dbb`, R11-OWNER-SCENARIO-SAVINGS)
- **Status**: `done` (`barriered`)

## Mechanism and Cohort

Home Assistant's `ConfigEntry._async_process_on_unload` runs
`if job := callback(): self.async_create_task(hass, job, eager_start=True)`.
A callback returning any truthy non-coroutine raises
`TypeError: a coroutine was expected, got ...` inside `async_unload`; the
callbacks still queued (registered earlier, popped later) never run and the
entry is left `FAILED_UNLOAD` until Home Assistant restarts. Measured on
`/opt/hpo/venv-ha` (HA 2026.12.2): a `(None, None)` return raised that
`TypeError` and skipped the earlier callback; the controls (`None`, a
coroutine) unloaded and ran it.

`register_backfill_runtime` registered
`lambda: (bucket.pop(eid, None), _BACKFILL_TASKS.pop((id(hass), eid), None))`,
a lambda returning a 2-tuple. It runs only with scenario savings enabled, so
every stop or options-save reload of such an install failed its unload
(live report: 2026-12-17 HA stop, then options save -> `async_reload`).
Absent at `v10.4.15`, present at `v10.4.16`:
`git show <tag>:custom_components/heatpump_optimizer/scenario_offer.py | grep -c "_BACKFILL_TASKS.pop((id(hass), eid), None)))"` prints `0` and `1`.

Cohort: every registration site in `custom_components/heatpump_optimizer/`,
enumerated by the census `_r11ul_violations` in `tests/entities.py` (rule:
an `ast.Call` whose callee is `.async_on_unload` or a name `on_unload`, with
the two alias forms asserted as preconditions). At the fix's base it
returns this one site as a violation and no other.

## Process Cause (5 Whys)

State **(c)**: the process was followed and did not produce the intended
result. Unload is exercised through `tests/harness.py`'s `ha_unload_entry`,
whose `_process_on_unload` scheduled a returned value only when
`inspect.isawaitable(job)` and dropped every other truthy value silently.
Upstream schedules any truthy value. The harness was written to model
upstream, and no contract in `tests/ha_contract.py` pins
`_async_process_on_unload`, so its divergence was invisible: any unload test
reaching this site passed. Not (b): no step was skipped. Not (a): the
harness lane existed for exactly this path.

## Production Fix & Class Barrier

- Fix: the callback is a named `@callback def _drop() -> None`.
- Harness: `_process_on_unload` now hands every truthy return to
  `asyncio.Task(..., eager_start=True)` as upstream does (a non-coroutine
  raises), and `ha_unload_entry` sets `FAILED_UNLOAD` before re-raising, so
  every existing unload test now detects the class at any site it reaches.
- Barrier: the census `_r11ul_violations` (static, every site, whatever the
  configuration): a lambda registration must be a call to a same-module
  `-> None` def; a named callback must be a sync def annotated `-> None`
  returning no value; a call registration must be an HA unsubscribe factory
  or a same-module def returning `Callable[[], None]`. It runs on its own
  planted lambda-tuple as positive control.

## Cost test

`cost(countermeasure, recurring)`: one `ast.parse` pass over the package per
`tests/entities.py` run (seconds measured in the PR body's `## Figures`), no
CI job added. `cost(defect)`: the optimizer down on every install with
scenario savings from the first stop/reload until a manual HA restart, plus
a hotfix release cycle (dispatch, fix, review, stamp: about a working day of
seat time). `P(recurrence)`: estimated, no measured class frequency (first
instance); the package holds a double-digit number of registration sites
(the census count in `## Figures`) and every new feature adds one, each a
lambda away from the defect. The standing cost is below a second per run
against a day per occurrence, so the barrier pays at any recurrence
probability above about 1e-4 per run-equivalent: built.
