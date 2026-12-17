HOTFIX (owner item, 2026-12-17): after a Home Assistant restart, start-up waited about five minutes on this integration, then logged that something was blocking it from wrapping up the start-up phase. The tasks it listed were the coordinator's `_async_refresh` and a `Debouncer._handle_timer_finish` bound to it. Heating control was unaffected; `homeassistant_started` was late for every consumer.

**Cause, confirmed against upstream source at the 2025.6.0 floor tag.** `core.py` start-up waits on `hass._tasks` only (`asyncio.wait(self._tasks, timeout=TIMEOUT_EVENT_START)`), never on `_background_tasks`. `helpers/debounce.py` runs its job through `hass.async_run_hass_job(self._job, background=self._background)` and its trailing run through `async_create_task` unless `background`. `helpers/update_coordinator.py` builds its default request-refresh debouncer without `background`. So `entry.async_create_background_task(..., coordinator.async_request_refresh(), ...)` left only the outer task untracked: the solve it requested ran as a tracked job, and so did each refresh requested while Home Assistant started. The interval refresh was already a background task upstream.

**Fix.** Every refresh this integration launches runs as a background task:
- `coordinator.py`, `HeatPumpOptimizerCoordinator.__init__`: passes `request_refresh_debouncer=Debouncer(..., immediate=True, background=True)` with upstream's cooldown constant. Requests keep upstream's debouncing and absorb semantics (`async_request_refresh`, `solve_gate.absorb_request` unchanged); only the task bucket changes. This covers the deferred first solve and every later requested refresh.
- Three call sites wrapped a refresh in a tracked task, which would still have held start-up while it waited on the background job. Each now launches through the entry's `async_create_background_task`, which unload cancels: the input-return watch's request (`InputReturnWatch` lambda in `__init__`), the solve gate's trailing refresh (`_async_update_data`'s `finally`, `eager_start=False` kept), and the away watch (`away._watch`).
- `_spawn` lost its `**create` passthrough, which no caller uses now.

Alternatives considered:
- Running the first solve directly inside the background task, bypassing the debouncer, fixes the first solve only. A request arriving during start-up still ran tracked: an input returning after discovery, or a presence restore.
- Deferring the first solve to `EVENT_HOMEASSISTANT_STARTED` delays control by the length of start-up and leaves the later requests tracked.

## Head

889f7b5733f0cd9748acd5070d3908899bd36818, base 173db73555bcffc771bffa235a073468fe63deec (origin/main's tip when measured, 2026-12-17). Production is unchanged since e23f354f; only tests/ and the hastub changed after it.

## Mutation proof

Hand mutants, one worktree each at d0456195, each running `PYTHONPATH=tests/hastub python3 tests/entities.py` (scratch driver, one replacement per mutant). The mutation lines are added or reworded lines, not the 1:1 `LINE_REVERT` that `mutant_run.py --list` draws. Each mutant's red is the check named for its seam:
- `coordinator.py` debouncer `background=True` -> `background=False`: `FAIL HOTFIX-STARTUP-TRACKED: setting an entry up schedules no refresh among the tasks Home Assistant's start-up waits on`; also `FAIL ... a request landing on a running solve is followed by one trailing refresh`.
- `coordinator.py` input-return lambda -> `hass.async_create_task(self.async_request_refresh())`: `FAIL ... an input returning while Home Assistant starts asks for its refresh through an entry background task  [{'input return': [], ...}]`; also the setup check.
- `coordinator.py` trailing launch -> `self.hass.async_create_task(self.async_refresh(), eager_start=False)`: `FAIL ... a request landing on a running solve is followed by one trailing refresh, launched as an entry background task`; also the setup check.
- `away.py` `_watch` -> `hass.async_create_task(refresh())`: `FAIL ... a presence change asks for its refresh through an entry background task, never a tracked one  [(['_su_away_change.<locals>.refresh'], [], [])]`.
In every mutant the light-refresh null control stayed `ok`.

The exact base-text reverts that `mutant_run.py --list` draws as `LINE_REVERT`, each a hand mutant in its own worktree at 889f7b57 running `tests/entities.py`. `mutant_run.py --probe` could not measure them: its git-archive copy has no `.git`, `tests/entities.py` exits 1 there unmutated, and the probe prints `VACUOUS ... rule B ... UNMEASURED`.
- custom_components/heatpump_optimizer/away.py:245 LINE_REVERT: killed (`away.py:245`, `_watch` called without `entry`): rc=1, `TypeError: _watch() missing 1 required positional argument: 'refresh'`, raised from the away startup check's `watch_away_inputs` call.
- custom_components/heatpump_optimizer/away.py:249 LINE_REVERT: killed (`away.py:249`, `_watch` signature without `entry`): rc=1, `TypeError: _watch() takes 4 positional arguments but 5 were given`, the same call.
- custom_components/heatpump_optimizer/coordinator.py:3673 LINE_REVERT: killed (`coordinator.py:3673`, `hass.async_create_task(self.async_request_refresh())`): the same text as the input-return mutant above, red on its check.
- custom_components/heatpump_optimizer/coordinator.py:3704 LINE_REVERT: killed (`coordinator.py:3704`, `async_create_task(coro, **create)`): rc=1, `NameError: name 'create' is not defined`, at setup's first `_spawn`.
- custom_components/heatpump_optimizer/coordinator.py:6035 LINE_REVERT: killed (`coordinator.py:6035`, `self._spawn(self.async_refresh(), eager_start=False)`): `FAIL HOTFIX-STARTUP-TRACKED: a request landing on a running solve is followed by one trailing refresh, launched as an entry background task`. `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `0 new unpinned site(s)`.

## Null control

Production at the base, with this PR's tests and stub (`git checkout <head> -- tests` over 173db735): the startup check is red. `tests/entities.py` prints `FAIL HOTFIX-STARTUP-TRACKED: setting an entry up schedules no refresh among the tasks Home Assistant's start-up waits on`, and its tracked list holds the debounced job. That run printed `1 of 3115 ENTITY CHECKS FAILED`. The light-refresh control is green at both ends: setup still awaits the light first refresh, returns with its payload published, and leaves exactly one background task, the deferred solve, unstarted. `tests/golden.py` at the head prints `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`. No solve changed, so every install's goldens are byte-identical.

D12 matrix. The change sits on task scheduling, the same on every install. These rows reach it:
- Away presence entity or holiday calendar configured: the away-watch check drives `_watch`. Unconfigured: no listener, as the existing `R10-HOTFIX-AWAY-PRESENCE` checks in `tests/features.py` pin.
- An optional input absent at the first read, then returning: the input-return check.
- A request landing on a running solve: the trailing check, plus `tests/features.py`'s `D1-s1-03`.
- No optional input configured: the setup check itself.
No other axis (buffer, secondary heat, mixing valve, DHW, control surface, emitters, zones, cooling) reaches the changed lines.

## Figures

- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"`. It printed `MODE: SCOPED -- 36 script(s) run, 6 scoped out`.
- At 25be632e (production as at the head), each with `PYTHONPATH=tests/hastub`: `tests/entities.py` `ALL 3118 ENTITY CHECKS PASSED`; `tests/features.py` `ALL 6489 FEATURE CHECKS PASSED`; `tests/guard_pins.py` `ALL 602 GUARD PIN CHECKS PASSED`; `tests/features_actuation.py` 205, `tests/features_plan.py` 348, `tests/features_surface.py` 768 and `tests/block_duty.py` 282 checks, all passed; `tests/structure.py` `STRUCTURE RATCHET PASSED`; `tests/ha_contract.py` passed.
- At the head 889f7b57: `PYTHONPATH=tests/hastub python3 tests/entities.py` printed `ALL 3118 ENTITY CHECKS PASSED`.
- `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/entities.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, each kernel `ALL 3118 ENTITY CHECKS PASSED`. It started at 25be632e; the working tree reached 889f7b57 during the run, and those commits changed only tests.
- At 1278420e (the head less the away check's rewiring through `watch_away_inputs`): `tests/doc_claims.py` printed `ALL 473 checks PASSED`.
- At e23f354f (the head's production): `tests/golden.py`, `tests/features_cycle.py`, `tests/features_inputs.py` and `tests/features_model.py` passed.
- The structure ratchet first refused `max_class_loc` and `class_excess_loc` (+13), then `module_excess_loc` (+5). It was paid without a raise. The two entry launches are inlined rather than given a new coordinator method. `_spawn`'s dead `**create` and its docstring clause are gone. The import is one line.
- `tests/features.py` `D1-s1-03` first read the rerouted trailing refresh as nested, `(())`. The cause was the shared `FakeEntry.async_create_background_task`, which dropped `eager_start` on its way to the fake hass. Upstream passes it on, and the fake now does too. `features_block.py --prelude 'import asyncio as _sg_aio' "class _SgUpstreamDebouncer:"` then printed the check `ok`.
- `PYTHONPATH=tests/hastub python3 tests/ha_contract.py` passes the new `Debouncer` contract. The contract drives the class with `background` True, then False, and asserts the job's bucket. Upstream's nightly lane runs it against the real package.
- `python3 tests/ha_floor.py check` printed `RESULT checked=153 missing=0 unrecorded=0 undecidable=0`. The two new names, `update_coordinator.Debouncer` and `REQUEST_REFRESH_DEFAULT_COOLDOWN`, were answered from home-assistant/core at tag 2025.6.0: `ha_floor.py record`, with its `gh api contents` reads served by `git show 2025.6.0:<path>` from a blobless clone (scratch wrapper). Only those two keys were committed. The full re-record also dropped three `helpers.typing` keys from main's record; they were left untouched.
- `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin`.

## Red checks

none

## Forward-carry

none

## Friction

- gh-floor-record: cost: `tests/ha_floor.py record` needs `gh api` on home-assistant/core, and a cloud seat's token does not reach that repository. The same bytes came from an anonymous git clone at the tag. The instrument could take a `--git <clone>` source. Carry: dismissed: one-off for a hotfix seat; the record's REMEDY line already names the hand-on path.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
