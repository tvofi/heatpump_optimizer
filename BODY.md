Group R11-REINTAKE-test-barriers: two test-instrument findings re-taken at round-11 intake (judge record `dev/audit/rounds/round11/J/reintake1/JUDGE-reintake-b1.md` at 1ae846ba9a), and one re-measure.

- **D1-s1-02** (P11, low hygiene): `tests/harness.py`'s `ha_unload_entry` ran `async_on_unload` callbacks first-registered first and dropped a returned coroutine; `ha_setup_entry` ran none when setup raised. Now one helper, `_process_on_unload`, mirrors `ConfigEntry._async_process_on_unload`: pop last-registered first, start a returned coroutine as an eager task, await the tasks. `ha_unload_entry` calls it after a successful unload; `ha_setup_entry` calls it when setup raises `ConfigEntryNotReady` (state `SETUP_RETRY`) or `ConfigEntryAuthFailed` (state `SETUP_ERROR`), then re-raises. Upstream's `async_setup` runs the same processing in both except arms. `ConfigEntryError` is not in `tests/hastub`, so it is not modelled. Upstream waits up to 10 s and logs a task failure; the harness raises it instead. No passing upstream unload can trip that difference.
- **D14-s3-03 open part** (I1, low hygiene): `tests/replay.py`'s P10 barrier replayed only `synthetic-dhw-only.json`, which never reaches the fuse advisor's what-if. A new `whatif` arm replays half an hour of `owner-2026-10-30-away.json`: one cycle at the 30-minute step, and that first cycle prices the reference days. It requires the witness `whatif.py:reference_days` and 0 loop and 0 executor kernels. `KERNEL_ARMS` now maps each arm to (fixture, hours), and each arm's child process takes its own fixture's zone. `kernel_verdicts` keys verdicts by arm, so `python3 tests/replay.py --kernel-checks ARM...` runs a subset, exiting 1 on a failed arm. That command is the arm's killing check.
- **D13-s3-02 open part**: re-measured only, not fixed (see Figures and Forward-carry).

Alternatives considered for the P10 arm:
- A synthetic fixture forced into a steady what-if would need patched gates. The owner day reaches the seam with no patch: `p10_routes.py --arm owner-1h` patches nothing.
- Widening the `base` arm to two fixtures would mix two witnesses in one verdict.

D12 matrix: n/a. The diff touches nothing under `custom_components/` or `www/`, and no golden can move.

## Head

15c2b60ee80a9912e223e3ee200c469dc7b5b864 (merge base 0718b3c629e8df7da8167fb20d604ccd7ca593e5 = origin/main at measurement, 2026-12-06 UTC).

## Mutation proof

All lines below are from `tools/audit/seat/mutant_run.py --probe --diff 0718b3c629...HEAD`. Its drawn-mutant pass skips `tests/`, so every mutant is a hand spec (`{name, file, old, new}`). Each one is `PROOF` = killed, green on the head and on an inert edit (the NULL). All were run at 15c2b60ee8.

Harness lines (`tests/harness.py`). Killing check: `features_block.py` over the new block, `'# D1-s1-02: the harness runs' '# The solve runs in an executor thread while learners'`, with the prelude `--emit-prelude` derives.
- `PROOF fifo-pop`: `on_unload.pop()()` -> `on_unload.pop(0)()`
- `PROOF no-await-tasks`: `await asyncio.gather(*tasks)` -> `pass`
- `PROOF not-eager`: `eager_start=True` -> `eager_start=False`
- `PROOF setup-skips-on-unload`: `ha_setup_entry`'s `await _process_on_unload(entry)` -> `pass`
- `PROOF authfailed-not-caught`: `except (ConfigEntryNotReady, ConfigEntryAuthFailed)` -> `except (ConfigEntryNotReady,)`
- `PROOF state-swap`: `SETUP_RETRY` -> `SETUP_ERROR`
- `PROOF unload-skips-processing`: `ha_unload_entry`'s `await _process_on_unload(entry)` -> `pass`

`no-await-tasks` first SURVIVED. The check's coroutine suspended on `sleep(0)`, and that queued step still ran before `asyncio.run` stopped. Commit 003131419f makes it suspend on a 10 ms timer, and the mutant is now killed.

Fix reverted (`git stash -- tests/harness.py`, same block): `3 of 3 FEATURES BLOCK FAILED`:
- `ran ['first', 'second', 'third']`
- `ran [], left 4, state ConfigEntryState.SETUP_IN_PROGRESS`, twice

P10 arm, the brief's mutant `custom_components/heatpump_optimizer/coordinator.py` `_maybe_run_fuse_advisor`'s steady branch:
- Mutation: `whatif.schedule_days(*await _await_off_loop(self.hass, whatif.reference_days, _scratch({})[:2], (scratch, inputs)))` -> `whatif.schedule_days(*whatif.reference_days(_scratch({})[:2], (scratch, inputs)))`.
- Killing check: `python3 tests/replay.py --kernel-checks whatif`: `PROOF whatif-reference-days-on-loop: killed by tests/replay.py`.
- On the mutant copy the arm reads `FAIL ... {'loop': 384, 'loop:simulate_step': 384} {'loop optimizer.py:_compute_baseline_power simulate_step': 384}`, rc 1, at 1 h. The same 384 appear at 0.5 h (`kernel_routes('whatif', ..., 0.5)` on the mutant: `cycles` 1, `loop` 384), which is why the arm replays one cycle.

## Null control

At the merge base (unmodified tree):
- `m1_lifecycle.py --unload harness` reads 1 shutdown per unload `[1, 1, 1]`, 3 dropped coroutines and 10 saves.
- `--unload faithful` reads 2 `[2, 2, 2]` / 0 / 13.
- `m1_notready.py --setup harness` reads 12 leaked registrations and 3 failed attempts alive; `--setup faithful` reads 0 / 0.

These reproduce the judge's figures exactly.

The `whatif` arm at the head reads `loop` 0 and `executor` 0, with `worker:simulate_step` 768. That is 384 more than the mutant's 384 at the same 0.5 h, which shows the same 384 calls move route rather than vanish.

The D13 enumerator's null control is a step known to run on pull requests: `Show the self-test scope (tools/ci/selftest_scope.py) refusing its own fixtures` reads `pr_facing_events_running_step=3 of 3`.

## Figures

D1 harnesses. `$M` is `dev/audit/rounds/round11/D1/s1/m1_lifecycle.py` (sha1 bb04b395c2d79cdfa10201dddadf11b1e3707fbc) with one change: the diagnostic-only line 472 read of the removed `co3._optimization_running` becomes `getattr(co3, "_optimization_running", None)`, as the verifier did (copy sha1 58cf2bc2b54956640afa67458de537cb25c5a705). `m1_notready.py` is sha1 a7cb5278a88dc1d74d1555a704b2243b21cc17f1.
- `PYTHONPATH=tests/hastub python3 $M --unload harness`, merge base -> head: `shutdown_runs_per_unload` 1 -> 2, `dropped_coroutines` 3 -> 0, `unload_saves` 10 -> 13. Null: `--unload faithful` reads 2 / 0 / 13 at both ends. thread_factor 1.017 / 1.025.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D1/s1/m1_notready.py --setup harness`, merge base -> head: `failed_attempt_leaks` 12 -> 0, `failed_attempts_alive` 3 -> 0, `retry_ok` 1 -> 1. Null: `--setup faithful` reads 0 / 0 at both ends.

D14 harness:
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D14/s3/p10_routes.py --arm owner-1h` (sha1 a13c09cdd457f70cd087f9bdd6054695e5312934) at the merge base reads `owner-1h_loop=0`, `owner-1h_worker=5334`, `wall_s=182.8`. Production is unchanged by this diff, so it reads flat at the head. Its companion is the new arm: green at the head, and 384 loop kernels on the mutant (Mutation proof).
- Cost of the new arm, `python3 tests/replay.py --kernel-checks base fallback sysid away learner whatif` at 15c2b60ee8: 6 of 6 `ok`, 58 s wall (load1 about 1.1). Null control: the five old arms alone take 7 s, so the barrier adds +51 s to `tests/entities.py`, whose `tests/closures.json` record is 2481.5 s (+2.1%). At 1 h of replay the arm took 195 s against 8 s; that is why the arm was cut to one cycle.

D13-s3-02 re-measure. The enumerator (scratch, sha1 55e8ee3b37c0bb7399c2f73e6adc3d909f5c08ad) works as follows:
- It reads `.github/workflows/ci.yml`'s `on:` keys other than push, workflow_dispatch and schedule: pull_request, pull_request_review and merge_group.
- For each event and each `inputs.light` in {'', 'true'}, it evaluates the `instrument-self-tests` job's `if:`, its `env`, and the named step's `if:`. `!cancelled()` reads true; a `steps.*.outputs.*` operand reads 'true' and any other `inputs.*` reads '' (the widest scope).
- It counts the events under which the step runs.

Readings for `Refuse a self-test read set the committed table misses` (the step running `selftest_scope.py check`):
- At the head: `pr_facing_events_running_step=0 of 3` (skipped on all three, because `SELFTEST_TRACE` is `github.event_name == 'push' && ...`).
- Perturbation: the same file with `github.event_name == 'push'` -> `github.event_name != 'schedule'` reads `3 of 3`, up as stated.
- Null: the `static` step reads `3 of 3`.

The open part reproduces: a pull-request head never runs the drift check.

Scoped gate (`tests/closure.py select --diff 0718b3c629`): `MODE: SCOPED -- 28 script(s) run, 12 scoped out`. Run locally were the scripts that call the changed helpers:
- `tests/config_flow_steps.py`: `ALL 765 checks PASSED`
- `tests/manual_plan.py`: `ALL 132 manual plan checks PASSED`
- `tests/features_surface.py`: `ALL 504 FEATURE CHECKS (surface) PASSED`
- `tests/features.py`: `ALL 6463 FEATURE CHECKS PASSED` (1005 s)
- `tests/entities.py`: not completed locally. Its background run hit the 30-minute task limit before reaching its P10 block. That block's only call, `_replay.kernel_checks()`, was run directly (6 of 6 `ok`, above); the rest of entities.py and the other scoped scripts go to CI.

`python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

none

## Forward-carry

- Carry 0, the D13-s3-02 re-measure (body item 65a7bbd5): D13-s3-02's open part reproduces at this head: the `instrument-self-tests` drift step (`tools/ci/selftest_scope.py check`) runs under 0 of 3 pull-request-facing events (perturbation 0 -> 3, null 3 of 3; Figures). A refusal the absorbed table cannot repair (UNMEASURED or EXTRA step, STALE with no new read) is therefore first seen on main. Reported for the round-end instrument triage; not fixed in this group, per the brief. This group's id stands for that pending ruling (`fixer.md`: `Carry: <own group>` names a pending owner or orchestrator ruling). Carry: R11-REINTAKE-test-barriers

## Friction

brief-carry-marker: contradiction: Carry 1, the brief names the D13-s3-02 destination as `Carry: D13-s3`, and `carry_audit.py` refuses it (`BAD-DEST ... D13-s3 is not a group of the roster or of origin/handoff/audit-r11-roster`, roster 88761ac040). No roster group stands for the round-end instrument triage, so the item names this group as the pending ruling. Carry: R11-REINTAKE-test-barriers

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
