Group R11-REINTAKE-test-barriers: two test-instrument findings re-taken at round-11 intake (judge record `dev/audit/rounds/round11/J/reintake1/JUDGE-reintake-b1.md` at 1ae846ba9a), and one re-measure.

- **D1-s1-02** (P11, low hygiene): `tests/harness.py`'s `ha_unload_entry` ran `async_on_unload` callbacks first-registered first and dropped a returned coroutine; `ha_setup_entry` ran none when setup raised. Now one helper, `_process_on_unload`, mirrors `ConfigEntry._async_process_on_unload`: pop last-registered first, start a returned coroutine as an eager task, await the tasks. `ha_unload_entry` calls it after a successful unload; `ha_setup_entry` calls it when setup raises `ConfigEntryNotReady` (state `SETUP_RETRY`) or `ConfigEntryAuthFailed` (state `SETUP_ERROR`), then re-raises. Upstream's `async_setup` runs the same processing in both except arms. `ConfigEntryError` is not in `tests/hastub`, so it is not modelled. Upstream waits up to 10 s and logs a task failure; the harness raises it instead. No passing upstream unload can trip that difference.
- **D14-s3-03 open part** (I1, low hygiene): `tests/replay.py`'s P10 barrier replayed only `synthetic-dhw-only.json`, which never reaches the fuse advisor's what-if. A new `whatif` arm replays half an hour of `owner-2026-10-30-away.json`: one cycle at the 30-minute step, and that first cycle prices the reference days. It requires the witness `whatif.py:reference_days` and 0 loop and 0 executor kernels. `KERNEL_ARMS` now maps each arm to (fixture, hours), and each arm's child process takes its own fixture's zone. `kernel_verdicts` keys verdicts by arm, so `python3 tests/replay.py --kernel-checks ARM...` runs a subset, exiting 1 on a failed arm. That command is the arm's killing check.
- **D13-s3-02 open part**: re-measured only, not fixed (see Figures and Forward-carry).

Alternatives considered for the P10 arm:
- A synthetic fixture forced into a steady what-if would need patched gates. The owner day reaches the seam with no patch: `p10_routes.py --arm owner-1h` patches nothing.
- Widening the `base` arm to two fixtures would mix two witnesses in one verdict.

D12 matrix: n/a. The diff touches nothing under `custom_components/` or `www/`, and no golden can move.

## Head

`6925e834f8` (merge base 78efa66b59feea611d1b3cb57ff3f090f762a1e4; origin/main 0dca3ae40a at measurement, 2026-12-07 UTC). It is the bot's closure re-record c4a53dfa61 plus one commit:

- 6925e834f8: `tests/harness.py`'s `_process_on_unload` passes `loop=asyncio.get_running_loop()` to its eager `asyncio.Task`, as `homeassistant.util.async_.create_eager_task` does. Without it Python 3.13 reads `None.is_running()` and raises `AttributeError` (3.14 resolves the running loop itself). The coverage lane runs on 3.13, so `coverage-ratchet` went red (Red checks).

Earlier head 64b2425f2f5d5db3a5860b569c6fa9e2cf346fca merged the authored code head `31c069c5c5f7f77ac7e10ad246946422931db786`.

Since 15c2b60ee8:
- Merge of origin/main and the bot's closure re-record 304e09dda0 (UNDER-SCOPED, `tests / closures`).
- d2263f9da9: the D1-s1-02 block moves whole out of `tests/features.py` into a new seam script, `tests/features_cycle.py`. The freeze refused 74 new lines in features.py (106456 against the manifest's cap of 106383, `tests / fast 2/4`). `features_freeze.py --seam` names `cycle` as the block's home: the span names no production module except `const` and the package. `tests/features.py` is byte-identical to the merge base. The script is wired the way the freeze docstring states: a `tests/run.sh` run line, a `case_select.SCRIPTS` entry, and its closure (`derive_closures.sh --single tests/features_cycle.py`).
- fc48c85c75: two `tests/harness.py` docstring sentences are split under the comment ratchet's 40 words (`tests/doc_claims.py`, `tests / fast 3/4`).
- 31c069c5c5: `tests/entities.py`'s closure re-recorded on Linux (`derive_closures.sh --single tests/entities.py`, 632 files). It now lists `tests/features_cycle.py`, which case_select.py's self-test reads; prepr's CI predict had read `tests / closures` UNDER-SCOPED.

## Mutation proof

All lines below are from `tools/audit/seat/mutant_run.py --probe --diff 78efa66b59...HEAD`, run at fc48c85c75. Its drawn-mutant pass skips `tests/`, so every mutant is a hand spec (`{name, file, old, new}`). Each one is `PROOF` = killed, green on the head and on an inert edit (the NULL).

Harness lines (`tests/harness.py`). Killing check: `env PYTHONPATH=tests/hastub python3 tests/features_cycle.py`. Each line also prints `ADVISORY rule C` (advisory only).
- `PROOF fifo-pop`: `on_unload.pop()()` -> `on_unload.pop(0)()`
- `PROOF no-await-tasks`: `await asyncio.gather(*tasks)` -> `pass`
- `PROOF not-eager`: `asyncio.Task(job, eager_start=True)` -> `asyncio.Task(job, eager_start=False)`
- `PROOF setup-skips-on-unload`: `ha_setup_entry`'s `await _process_on_unload(entry)` -> `pass`
- `PROOF authfailed-not-caught`: `except (ConfigEntryNotReady, ConfigEntryAuthFailed)` -> `except (ConfigEntryNotReady,)`
- `PROOF state-swap`: `entry.state = (ConfigEntryState.SETUP_RETRY` -> `entry.state = (ConfigEntryState.SETUP_ERROR`
- `PROOF unload-skips-processing`: `ha_unload_entry`'s `await _process_on_unload(entry)` -> `pass`

`no-await-tasks` first SURVIVED. The check's coroutine suspended on `sleep(0)`, and that queued step still ran before `asyncio.run` stopped. Commit 003131419f makes it suspend on a 10 ms timer, and the mutant is now killed.

Fix reverted: the head tree with the merge base's `tests/harness.py`, same script, reads `3 of 3 FEATURE CHECKS (CYCLE SEAM) FAILED`, rc 1:
- `ran ['first', 'second', 'third'], left 0`
- `ran [], left 4, state ConfigEntryState.SETUP_IN_PROGRESS`, twice

P10 arm, the brief's mutant `custom_components/heatpump_optimizer/coordinator.py` `_maybe_run_fuse_advisor`'s steady branch (measured at 15c2b60ee8; neither the arm nor production has changed since):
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

## Raise justification

`tests/ci_budgets.json` `script_runs_per_push` 68 -> 70 and `script_runs_full_case_pr` 80 -> 82. That is +2 each for the new seam script `tests/features_cycle.py`: the closures instrument measures it once, the coverage fast stage measures it once, and each full-case pull-request run adds one more. The raise is requested under mandate 6893738184 (scope all). Its approval is the orchestrator's, not this seat's.

Payments tried: (1) raise nothing by placing the block in an existing seam script: tested in a scratch tree with the block appended to `tests/features_surface.py`, and `features_freeze.py --check` refused it (`seam: tests/features_surface.py holds span "D1-s1-02 ..." whose home is tests/features_cycle.py`), the same for any seam other than cycle. (2) raise nothing by placing the block in an existing non-seam script that already drives `ha_setup_entry`/`ha_unload_entry`: tested in a scratch tree with the block appended to `tests/entities.py` and `features_cycle.py` with its wiring and both budget rows reverted. `score.py --diff 78efa66b59` read `dS +0.0000 NULL` and `tests/structure.py` passed, so the score does not read it worse. Judged not sounder: it grows the 46738-line entity-platform script with a harness-lifecycle test that has nothing to do with entities, and it steps around the freeze's own rule that new feature tests go to their seam script. Taking it would buy the budget row and nothing in the code. (`tests/config_flow_steps.py` and `tests/manual_plan.py` are config-flow and manual-plan scripts, so neither is a home either.) (3) raise the freeze manifest's `lines` 106383 -> 106456 instead: that is itself a budget raise, and it grows the frozen file the freeze exists to stop. (4) net the 74 lines out inside `tests/features.py`: that deletes working checks, which CLAUDE.md rule 2 forbids. (5) fold the check into `tests/harness.py` itself: that is a shared library, not a run script, so nothing would run the check.
Re-run after this pass at 6925e834f8 against the merge base: unchanged from the fc48c85c75 reading.
Architecture score: dS +0.0000 NULL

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

At fc48c85c75 (and ed853ea90f for entities.py):
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. `tests/features.py` is byte-identical to the merge base.
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 3 FEATURE CHECKS (CYCLE SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 449 checks PASSED`. At ed853ea90f it read 1 of 449 failed: `tests/harness.py` long units 2 -> 3.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at ed853ea90f, run in full (18 min): `1 of 2897 ENTITY CHECKS FAILED`. The one failure is `these force the FULL suite when touched: RESUME.md`, the cloud seat's note, which e320884c69 deletes. The other `FAIL` lines in its log are the nested self-test fixtures' own output.
- `tests/closure.py select`: `MODE: FULL`. `tests/run.sh` and `tests/case_select.py` are gate files, as at the features_actuation.py precedent 79c31bf5f8.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff 78efa66b59 HEAD`: `Architecture score: dS +0.0000 NULL`.

At 6925e834f8, the coverage-lane repair (`/usr/local/bin/python3.13`, 3.13 as `tests / coverage` pins):
- `PYTHONPATH=tests/hastub python3.13 tests/features_cycle.py` at c4a53dfa61: exit 1, `AttributeError: 'NoneType' object has no attribute 'is_running'` at `_process_on_unload`. At 6925e834f8: exit 0, `ALL 3 FEATURE CHECKS (CYCLE SEAM) PASSED`. Null control: on 3.14 it passes at both heads (`tests / fast (3.14)` at c4a53dfa61, locally at 6925e834f8), so the interpreter, not the check, moved.
- At 6925e834f8 on 3.13: `tests/features_surface.py` `ALL 507 FEATURE CHECKS (surface) PASSED`; `tests/config_flow_steps.py` `ALL 765 checks PASSED`; `tests/entities.py` ran to the 900 s `timeout` without finishing (the full run is 18 min, above): 2365 `ok` lines and no `is_running` AttributeError in its log (`grep -c is_running` 0); not a completed reading, CI's `coverage` run at this head is. CI's coverage run 47771456934 read each of these `exit=1` (wall 2 s, 60 s, 95 s), which left `package coverage 92.33 %` and 49 modules under the floor.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `tests/closure.py select`: `MODE: FULL` (gate files, as above).
- `python3 tools/audit/archscore/score.py --diff 78efa66b59`: `Architecture score: dS +0.0000 NULL`, at 6925e834f8, as at fc48c85c75 above (the commit touches only `tests/`).

## Red checks

At c4a53dfa61 (run 47771456934, budget-raise-gate run 47791920460):
- `tests / coverage-ratchet`: this branch's. `_process_on_unload` built `asyncio.Task(job, eager_start=True)` with no `loop=`, which raises on Python 3.13, the coverage lane's interpreter; `tests / fast` runs 3.14 and stayed green. Scripts reaching the unload path exited early under coverage (features_cycle, features_surface, config_flow_steps, entities), so package coverage read 92.33 % against 96.0 % and config_flow.py 95.07 %. Repaired by 6925e834f8 (Figures). Cheaper detector: a 3.13 run of one harness-driving script (`features_cycle.py`, 1 s wall in run 47771456934). `tests / fast` runs 3.14 only (tests.yml `fast` matrix, whose comment records the 3.13 leg's retirement), so the `coverage` lane is where these scripts met 3.13. Its standing cost and form are for the round-end instrument triage; not built here. Carry: R11-REINTAKE-test-barriers
- `budget-raise-gate / budget-raise-gate`: this branch's. `tests/ci_budgets.json` `script_runs_per_push` 68 -> 70 and `script_runs_full_case_pr` 80 -> 82; the approval it reads is on 64b2425f2f5d, not the head, and an approval covers only its own commit. Owed: the approval re-given at 6925e834f8 under `## Raise justification`. No cheaper detector: the raise is the change itself.
- `gate`: its log names one failing input, `budget-raise-gate` (run 47791920460); it clears with that approval.
- `governance / instrument-self-tests`: inherited from main. `FAIL SCOPES null` (owner_only_channel.py) and `FAIL D1/D2 mode=cells` (check_scopes.py): D5 ledger seat s6 holds 4504 of 4500 units at main 9cd3b1e4, in no file this diff touches. Owner: hotfix PR #4182.
- `tests / nightly-status`: inherited from main. Scheduled nightly run 47725304194 (head a470a20) concluded `failure` on its `slow` job; main's lane, not this diff.
- `pr-contract / pr-contract`: derivative; it refuses a body whose reds are unanswered, which this section answers.

At c2a16757c4, the previous head before 304e09dda0's merge:
- `tests / fast (3.14, 2/4)`: the features.py freeze refused the D1-s1-02 block. Repaired by d2263f9da9; `features_freeze.py --check` HOLDS.
- `tests / fast (3.14, 3/4)`: `tests/doc_claims.py`'s comment ratchet (`tests/harness.py` long units 2 -> 3). Repaired by fc48c85c75; the script passes.
- `tests / closures`: UNDER-SCOPED on five scripts. Repaired by the bot re-record 304e09dda0.
- `tests / coverage-ratchet`: package 92.03 % against 96.0 %. Same cause as at c4a53dfa61 above (the 3.13 eager-Task raise; the block's `_process_on_unload` was already in the tree); repaired by 6925e834f8.
- `tests / replay`: cycle_cost on `owner-2026-10-30-away` (cpu_ratio 593.3 against 589.7). Not this diff's. The CI job runs plain `python3 tests/replay.py`, whose `run_fixture` path the diff leaves unchanged, and `replay.py` imports nothing from `harness.py`. The job is unrequired.

## Forward-carry

- Carry 0, the D13-s3-02 re-measure (body item 65a7bbd5): D13-s3-02's open part reproduces at this head: the `instrument-self-tests` drift step (`tools/ci/selftest_scope.py check`) runs under 0 of 3 pull-request-facing events (perturbation 0 -> 3, null 3 of 3; Figures). A refusal the absorbed table cannot repair (UNMEASURED or EXTRA step, STALE with no new read) is therefore first seen on main. Reported for the round-end instrument triage; not fixed in this group, per the brief. This group's id stands for that pending ruling (`fixer.md`: `Carry: <own group>` names a pending owner or orchestrator ruling). Carry: R11-REINTAKE-test-barriers

## Friction

brief-carry-marker: contradiction: Carry 1, the brief names the D13-s3-02 destination as `Carry: D13-s3`, and `carry_audit.py` refuses it (`BAD-DEST ... D13-s3 is not a group of the roster or of origin/handoff/audit-r11-roster`, roster 88761ac040). No roster group stands for the round-end instrument triage, so the item names this group as the pending ruling. Carry: R11-REINTAKE-test-barriers

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



