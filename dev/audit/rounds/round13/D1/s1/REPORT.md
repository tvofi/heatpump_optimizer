# D1-s1, round 13: the real-loop harness (M1) and the executor boundary (M4)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Machine: 4-vCPU cloud container, Linux 6.18, Python 3.14.

## Method

`rig.py` puts `tests/harness.py:FakeHass` on a real asyncio loop: executor jobs run in a `ThreadPoolExecutor`, tasks
start eagerly, `async_call_later` uses real timers, and each registration is recorded with its census line and struck
when it is removed. `house.py` is the configuration that reaches the registrations. The process worker, solver,
stores, pump arbiter and unload are production's. Only the three network fetches are answered locally.

The store stub was made to suspend as Home Assistant does. In the 2026.12.4 wheel, `helpers/storage.py:async_fetch`
answers a key with no file from its cache, with no suspension. A file on disk is read on the executor.

Every command runs from the export root as `PYTHONPATH=tests/hastub python3 <harness> [--perturb]`. `HPO_TREE` points a
harness at another tree. h1, h2 and h5 give the same counts on a `git archive` of the baseline commit.

## Findings

| id | severity | what | number | control | perturbed |
|---|---|---|---|---|---|
| D1-s1-01 | low | a fixed mode set while the experiment's step is off the loop is not commanded until the next scheduled cycle, and the refresh it asked for is dropped | h1 `stale_step`=2 of 2 cells | `stale_main`=0 of 2 | 0 |
| D1-s1-02 | medium | with scenario savings on and no store on disk, the coordinator's constructor runs a refresh; it uses up the solve-free first refresh, so the cold solve runs inside `async_setup_entry` | h2 `on_solves_in_setup`=1 | `off`=0 | 0 |
| D1-s1-03 | low | a debug collection finished just before a reload never gets its self-tests | h5 `reload_lost`=1 | `quiet_lost`=0 | 0 |

**D1-s1-01.** `run_solve` checks `mode_superseded` once, after the main solve. The plan is then committed and the
experiment awaited. A mode set in that await finds the gate solving, so `absorb_request` records a trailing refresh.
`end_solve` clears it, on the ground that the fixed mode's action was adopted, but only the earlier check does that.
With Comfort set, the pump was switched off where the mode asks for 3.5 kW. The next interval corrects it. The window
is small: 3-6 ms for the steps timed here (provisional). A step that sizes or fits the experiment does more work and
was not timed. The severity is low for that reason. The known open D1-s1-02 is similar, but its seam, the main solve's
await, gave 0 stale cells here.

**D1-s1-02.** The ledger load starts eagerly in `__init__`. With no file it does not suspend, so the backfill and its
`async_request_refresh` run inside the constructor. With one sensor `unavailable`, that refresh also raises
`AttributeError: ... no attribute '_input_returns'`, logs an error, and the pump switch is written during setup
(`ongap_failed_in_setup`=1, `ongap_pump_writes_in_setup`=1). It takes a first setup with savings enabled, or a lost ledger.

**D1-s1-03.** `finalize` stores `final: true` at once and runs the self-tests as an entry background task, which the
unload cancels. Setup loads the final collection and nothing runs the tests again.

## Coverage

- **M1**: 71 of 71 census lines. h3 and h4 together drive all 65 call lines (52 and 62, none in neither); h4 `entries`,
  h3 and the rig's domain setup drive the 6 entry points.
- **M4**: 4 of 4 census lines, by h6 and h1.
- C1 and C2 (redispatched) were examined as these whole steps.

## Non-findings

- h3: 76 cells (4 moments x 19 actions, eight state events during each unload): 0 leaked registrations, 0 live
  coordinators, 0 late writes, 0 escaped exceptions, 0 next instances whose first cycle failed. Perturbed: 836 leaked, 76 alive.
- h4: 12 scenarios leave 0. Perturbed: `retry` 187, `press` 12. The latest failed setup attempt stays referenced by
  `entry_tasks._LEFT` until the next setup; earlier attempts are freed. That is one object, by design, and not counted.
- h4 `reload`: an away override stored before a reload mid-solve is in force after the new instance's first solve.
- h4 `entries`: a removal inside the unload grace cancels the timer and writes the deferred hand-back.
- h4 `fallback`, `advisor`: an unload does not wait for an in-process fallback. The thread runs on with its own copies
  and commands nothing.
- h6: 40 (job, writer) cells: 0 jobs whose arguments changed during the await, 0 writes lost. `step_detached`, the room
  report and the advisor share objects with the coordinator, but no writer driven here edits them in place.

## Limits

- Home Assistant itself is not installed here. Unload order and store behaviour follow `tests/harness.py` and a reading
  of the 2026.12.4 wheel.
- `_hybrid_replay` cells are handed one real plan of the plain house, because the valve house's own solve takes 25-37 s here.
- Wall times are provisional. h3 takes about 80 s and h6 about 65 s on four cores.

## Exposure

- The lifecycle, store, except and parser censuses crash in the export as delivered: five AppleDouble `._*.py` files
  in the package are not UTF-8. The censuses were run on a `git archive` of the baseline with
  `enumerate.py --repo`. The five files are not in the baseline commit, so this is a fault of the export, not a finding.
- While looking into that, I compared the package with the baseline commit. Five production files differ:
  `comfort_band.py`, `defrost.py`, `dhw_draws.py`, `silent_mode.py`, `tank_memory.py`. I saw the changed lines. They are
  outside M1 and M4, and nothing here is derived from them. A recall measure that uses them should discount this seat.
- No earlier finding, register or GitHub record was read, beyond the known-open entry in the task.
