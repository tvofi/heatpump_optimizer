R11-CLOSEOUT-CLEANUP part 2, carry 43 (#4329 body item 0a7807da). `tests/nightly_ha.py`'s `_async_check_a9` sampled `asyncio.all_tasks` after `hass.async_block_till_done()`, which waits on `hass._tasks` only. Since #4329 a reload's first solve runs as a background task (the entry's launch plus the debouncer's `background=True` job), so each sample counted the solve still in flight and `a9:no_growth` read growth on the real-Home-Assistant lane. Each A9 sample, the first included, now goes through `_async_settle`: `hass.async_block_till_done(wait_background_tasks=True)` under `asyncio.wait_for(..., A9_SETTLE_S)`. The bound keeps a leaked task that never ends counted rather than hanging the lane.

Alternatives considered:
- Counting only the integration's tracked tasks would make the check blind to a leaked background task, the bucket every refresh now lives in.
- An unbounded `wait_background_tasks=True` hangs the lane on a leaked background task, until the driver's 1500 s timeout reports `run:driver_reported` instead of `a9:no_growth`; hand mutant M4 below shows the hang.

Part 2's other code items are already on main, per the orchestrator's ruling of 2026-12-17 answering seat fixer-r11-closeout-cleanup-p2-1217 (evidence on `handoff-wip/r11-closeout-cleanup-p2-1217`): the SELF_GROUP derivation landed in #3942, with that seat's null control reading the r11 against the r10 roster names. Carries 22 and 23 duplicate the implemented carries 2 and 3 and are marked duplicates. The non-code carries stay pending for part 3 at round end.

## Head

`7a7e7f4b15505eb30d31733a44c1d859f482d190`, base `1a50e099de2c2955cd79d06721002e18b7d9e1fc` (origin/main's tip when measured, the merge of #4329), 2026-12-17T17:52Z.

## Mutation proof

The diff adds no line outside `tests/`, so `mutant_run.py --list --diff "$(git merge-base origin/main HEAD)...HEAD"` draws none. Hand mutants on `tests/nightly_ha.py`, one at a time, each running the new `tests/entities.py` check `a9:no_growth samples after the reload's background work settles, and a leak still grows` (sliced from `class _A9Hass` to that check, run with `PYTHONPATH=tests/hastub`):
- M1, the revert: the in-loop `await _async_settle(hass)` back to `await hass.async_block_till_done()`: KILLED, `bounded solve=[False, '... max t/l/s=6/1/1']`.
- M2, `wait_background_tasks=True` to `False`: KILLED, `bounded solve=[False, ...]`.
- M3, the first sample's settle deleted: KILLED, `leak under setup work in flight=[True, 'ceiling tasks=7 ...']`: the ceiling holds setup's in-flight work and hides the leak.
- M4, the bound `A9_SETTLE_S` to `None`: KILLED by a 30 s timeout, the background leak holding the unbounded wait.
`python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: nothing to pin` (`0 new unpinned site(s)`).

## Null control

At the base `1a50e099` the new check fails: `PYTHONPATH=tests/hastub python3 tests/entities.py` printed `FAIL a9:no_growth samples after the reload's background work settles, and a leak still grows  [bounded solve=[False, 'ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1'] ...]`.

The real-Home-Assistant lane, `python3 tests/nightly_ha.py --image homeassistant/home-assistant:<tag>` (Docker; container egress recipe under `## Friction`):
- stable (2026.12.2), base `1a50e099`: `FAIL a9:no_growth  [ceiling tasks=1 listeners=93 stop=57; max t/l/s=3/93/57]`, the finding's reading reproduced. `FAILED: 4 of 66 checks: ['a4:bridged', 'a4:recovered', 'a9:no_growth', 'run:exit_status']`.
- stable, head: `ok   a9:no_growth  [ceiling tasks=1 listeners=93 stop=57; max t/l/s=1/93/57]`, `ALL 66 checks PASSED`.
- stable, head plus a planted leak (scratch only: `async_setup_entry` starts `hass.async_create_background_task(asyncio.Event().wait(), ...)`, never cancelled): `FAIL a9:no_growth  [ceiling tasks=2 listeners=92 stop=57; max t/l/s=7/92/57]`, `FAILED: 2 of 66 checks: ['a9:no_growth', 'run:exit_status']`. The carry's control holds: a per-reload leak stays red after the change.
- floor (2025.6.0), base `1a50e099`: `FAIL a9:no_growth  [ceiling tasks=1 listeners=47 stop=19; max t/l/s=3/47/19]`, the finding's CI reading exactly. `FAILED: 3 of 66 checks: ['a9:no_growth', 'hb:positive_control', 'run:exit_status']`.
- floor, head: `ok   a9:no_growth  [ceiling tasks=1 listeners=47 stop=19; max t/l/s=1/47/19]`. `FAILED: 2 of 66 checks: ['hb:positive_control', 'run:exit_status']`.

Two reds outside A9 read the same at both ends, so neither is this change: floor's `hb:positive_control` (`sampler rc=0 names it: False; try 3 of 3`) is red at the base and at the head in this sandbox; stable's `a4:bridged` and `a4:recovered` (`stuck=['button.heat_pump_optimizer_learning_finalize_debug']`) were red in the base run only and passed in the head run and in the leak run, whose production is the base's plus the planted line. The diff does not touch A4 or the heartbeat.

D12 matrix: n/a, the diff is under `tests/` only and reaches no D12 axis; no golden moves.

## Figures

- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` printed `MODE: SCOPED -- 5 script(s) run, 37 scoped out`.
- At the head, each with `PYTHONPATH=tests/hastub`: `tests/entities.py` printed `ALL 3134 ENTITY CHECKS PASSED`; `tests/config_flow_steps.py` `ALL 930 checks PASSED`; `tests/debug_collect.py` `ALL 200 DEBUG COLLECT CHECKS PASSED`; `tests/doc_claims.py` `ALL 473 checks PASSED`; `tests/harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`.
- `python3 /tmp/vp.py --repo . --head HEAD --base $(git merge-base origin/main HEAD) --body BODY.md` (the round's `proto/vacuous-probe`) printed `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

none

## Friction

- environment: cost: this sandbox has no DNS and a MITM egress proxy, so the lane's containers could not install the integration's requirements (`Requirements for heatpump_optimizer not found: ['threadpoolctl>=3.5.0']`). A scratch `docker` wrapper ahead on PATH added `--network host`, the proxy, its CA as `SSL_CERT_FILE`, and `UV_EXTRA_INDEX_URL=https://pypi.org/simple` in place of the image's wheels index, which the proxy refuses. The driver and the repository are unchanged by it. Carry: dismissed: a property of this cloud sandbox, not of the repository or CI.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
