R11-REINTAKE-unload-reap, D14-s3-02 (verified medium, class N-reap-lock): an entry unload cancels its refresh (`HeatPumpOptimizerCoordinator.async_shutdown`), but the executor thread carrying the refresh's job kept `_PROCESS_LOCK` while the worker finished a solve nobody reads, so the reloaded entry's first job waited out the orphan. `_await_process` now hands `_run_in_process` a per-call cancel event. On `CancelledError` it sets the event under `_JOB_LOCK`, a lock held across no I/O. If that call's job is the one in the worker (`_JOB_IN_WORKER`), it kills the worker, the stop path's kill first. The executor thread then sees the dead pipe and reaps the worker through its own transport arm (`_reap_killed`, bounded by `_SHUTDOWN_LOCK_TIMEOUT_S`). A job still queued on `_PROCESS_LOCK` finds its event set and never reaches the worker. A peer's job in the worker is not touched, because the record is keyed by the event, not by the worker. A kill that lands after the reply was read goes the same way: the thread drops and reaps the worker instead of leaving a dead handle installed.

Alternatives: (a) reap from `async_shutdown` through `_shutdown_process_pool`, the harness's `--reap-on-unload` arm. It lost because the worker is shared by every entry. A reap on entry A's unload kills entry B's solve in flight, and the orphans queued on the lock still run one by one. (b) Move the whole worker transport out of `coordinator.py`. That would lower `module_excess_loc` the most, but tests and harnesses read or write the transport's globals on `coordinator` 76 times (`grep -rnoE "\b(_coord|cm|coordinator|_t6_coord_module|_f15_cmod|_g511_coord|coord_mod|mod)\.(PROCESS_REPLY_TIMEOUT_S|_PROCESS_WORKER|_ensure_worker|_SHUTDOWN_LOCK_TIMEOUT_S|_REPLY_FRAME_TIMEOUT_S|_REPLY_FRAME_MAX_BYTES|_PROCESS_LOCK|_reply_ready|_read_reply)\b" tests dev/audit/harnesses tools | wc -l`), and the mutation ledger keys every site on `coordinator.py`. That is a seam move outside this group's scope.

Budget: `module_excess_loc` sits at zero headroom, and the fix added 35 lines to `coordinator.py`. It is paid without a raise, by:
- a real de-duplication: the live solve (`_solve_record`) and the what-if (`_whatif_solve`) built the same `ForecastSeries` field by field. `ForecastArrays.series()` now builds it once, and the what-if's two comments say so in its docstring;
- two docstring sentences restating the `_CURRENT_ENTRY_ID` and `_WORKER_FALLBACK_CAUSES` comments;
- three blank lines past PEP 8's two.

`class_excess_loc` and `max_class_loc` each fall by 30 and are re-recorded, with the reason in commit bef365ee03.

D12 combination matrix. Rule: the changed production lines read no configuration (`git diff $(git merge-base origin/main HEAD)...HEAD -- custom_components | grep "^[+-]" | grep -E "_config|CONF_|options|entry\."` prints nothing; the same grep over `coordinator.py` whole prints thousands). The worker transport carries `(fn, args)` for every setup alike. `series()` reads only the horizon.
- external heat (wood or secondary heat) present or absent: `external_heat_kw` passes through `series()` unchanged, as the caller computes it. Driven by `tests/wood_advisor.py` (rc=0), and the forecast check in `tests/features_plan.py` compares every other field of both builds with the horizon.
- humidity forecast with data or without: `_humidity_with_data` is unchanged and still applied in `series()`. The new forecast check compares each build's `humidity is None` with `_humidity_with_data(horizon.humidity) is None`, and the existing #21 checks in `tests/features.py` pass.
- buffer, mixing valve, DHW, control surface, emitters, zones, cooling, and every other optional sensor: not reached, by the rule above.
- null control: `tests/golden.py` under `GOLDEN_MODE=drift` passes (rc=0). Every fixture is byte-identical, and neither claim file is touched.

## Head

`5aa8055014b8c2383b94b28cc23377f911491d6e`, merge base 7a0615c593c0398ae16c68a32314ece1196a5b63 (= origin/main as fetched at 2026-12-07T08:40Z).
- 5aa8055014 merges origin/main into f1777a7671, because `git merge-tree --write-tree origin/main f1777a7671` reported a content conflict in `tests/features_plan.py` (`tests/closures.json` resolved by the LEDGER-MERGE driver). Both sides appended a section at the file's end: this branch's D14-s3-02 section (unload mid-solve, forecast-series parity) and main's R11-MUTPIN-battery section. The resolution keeps both whole, this branch's first, each `R.check(` closed on its own. Rule: each distinct line `git diff 578ebe43c3 <side> -- tests/features_plan.py` adds (578ebe43c3 = merge base of the two sides), looked up in the file at 5aa8055014: 0 of 54 missing for f1777a7671, 0 of 114 missing for origin/main. Null control, the same lookup in each side's own file: f1777a7671 misses 106 of main's 114, origin/main misses 49 of the branch's 54 (the rest are lines such as `)` that already occur). Top-level `R.check(`/`R.section(` lines: side base 152, branch 154, main 160, merged 162 = 152 + 2 + 8. The PR's own production diff is unchanged: the 95 changed lines of `git diff 578ebe43c3 f1777a7671 -- custom_components` equal those of `git diff origin/main 5aa8055014 -- custom_components` (`diff <(…) <(…) && echo PRODUCTION-DIFF-IDENTICAL` printed it).
- Re-run at 5aa8055014, the steps the merge touches: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `ALL 161 FEATURE CHECKS (PLAN SEAM) PASSED`; the scripts whose measured closure reads it (`tests/closures.json`: `tests/doc_claims.py`, `tests/entities.py`) pass: `ALL 449 checks PASSED` and `ALL 2899 ENTITY CHECKS PASSED`, both rc=0; the K2 probes at the sites' merged lines: `mutant_run.py --probe --diff 7a0615c593...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:<site> STMT_DEL' --cmd K2` printed `PROOF ...:1613 STMT_DEL`, `PROOF ...:6177 STMT_DEL` and `PROOF ...:11060 STMT_DEL`, each `killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`. `vacuous_probe.py --head HEAD --base 7a0615c593`: `VACUOUS-PROBE: PASS`, rule A 0, B 0, C 0. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: rc=0, `CI PREDICT: no closures, fast, governance or instrument red predicted`, and it reports the diff adds no unpinned mutation site (the `## Unpinned sites` below were pinned by `mutation-autofix` before f1777a7671). `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- The figures and proofs below were taken at 0d735bca50 and stand as written for the production code, which the merge leaves unchanged; the K2 sites 1613 / 6177 / 11061 STMT_DEL there are drawn as 1613 / 6177 / 11060 STMT_DEL at 5aa8055014.

## Mutation proof

The killing checks:
- K: `env PYTHONPATH=tests/hastub python3 -c "import os, sys, importlib.util as u; sys.path[:0] = ['tests/hastub', 'tests', '.']; from harness import Results; s = u.spec_from_file_location('worker_deadlines', sys.argv[1]); m = u.module_from_spec(s); s.loader.exec_module(m); R = Results('worker deadlines'); m.run(R, os.getpid()); sys.exit(R.close('WORKER DEADLINE CHECKS'))" tests/worker_deadlines.py`. It runs `tests/worker_deadlines.py`'s `run()`, as `tests/features.py` calls it: `ALL 33 WORKER DEADLINE CHECKS PASSED`, 30 s.
- K2: `env PYTHONPATH=tests/hastub python3 tests/features_plan.py`: `ALL 154 FEATURE CHECKS (PLAN SEAM) PASSED` at 0d735bca50.

At 0d735bca50, the diff arm `mutant_run.py --diff 50280679d7...HEAD --report-only --cmd K` drew 24 mutants. 21 were killed, and 3 survived: `coordinator.py:1613 STMT_DEL`, `6177 STMT_DEL` and `11061 STMT_DEL`. Those three are `series()`'s return and the two builds' returns, which K does not drive and K2 does.

`mutant_run.py --probe --diff 50280679d7...HEAD --mutant '<site>' --cmd <K|K2>` at 0d735bca50 printed:
- `PROOF custom_components/heatpump_optimizer/coordinator.py:2024 LINE_REVERT: killed by tests/worker_deadlines.py, which the diff changed; green on the head and on an inert edit` (the fix's own revert: `_run_in_process` loses its cancel argument)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:2042 LINE_REVERT: killed by tests/worker_deadlines.py, which the diff changed; green on the head and on an inert edit` (`global _PROCESS_WORKER` without `_JOB_IN_WORKER`)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:2114 GUARD_OFF: killed by tests/worker_deadlines.py, which the diff changed; green on the head and on an inert edit` (the cancel no longer kills its job's worker: the defect itself)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:1613 STMT_DEL: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (K2)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:6177 STMT_DEL: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (K2; advisory rule C)
- `PROOF custom_components/heatpump_optimizer/coordinator.py:11061 STMT_DEL: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit` (K2; advisory rule C)

The same probes at 4ec03401aa (merge base 0718b3c629, the same transport lines) also printed `PROOF ... killed by tests/worker_deadlines.py` for `2070 GUARD_OFF`, `2068 STMT_DEL`, `2071 STMT_DEL` and `1758 STMT_DEL`. The merge changed none of those lines, and the diff arm above kills each of them at 0d735bca50.

Spec run, `mutant_run.py --spec <3 mutants> --cmd K2`: `SURVIVED NULL`, then `KILLED series_return_none`, `KILLED whatif_forecast_none`, `KILLED live_forecast_none`. These are `series()` returning `None`, and the what-if's and the live build's `forecast=` lines set to `None`.

The first diff arm (`--diff 0718b3c629...bef365ee03`, run with the worker block of `tests/features.py`) left 6 of 24 alive: 2070 GUARD_OFF, and 1613, 1758, 2068, 2071 and 11062 STMT_DEL. Commits 24905b9e49, 057785fc5a and d8549e7aaf each add the check that kills its survivors. Run by hand on the mutated tree, each new check failed for the reason the fix states:
- 2070 `if False:`: the late-cancel check reads `{'cancelled': True, 'handle_dead': True}`, a dead worker left installed.
- 1758 deleted: the fresh-interpreter check reads no `CANCELLED`; the cancel handler raises `NameError: name '_JOB_IN_WORKER' is not defined`.
- 2068 deleted: the after-leave check reads `handle_alive: False`.
- `forecast=None` in the live build: the forecast check lists every field as mismatched.

## Unpinned sites

The `tests / mutation` sites step 6d draws on added lines. Each is killed by K above (the D14-s3-02 checks in `tests/worker_deadlines.py`, run by `tests/features.py`), and each is pinned by `mutation-autofix`:
- `custom_components/heatpump_optimizer/coordinator.py:2055 BOOLOP`: pinned by `mutation-autofix`. `or` refuses every job whose call carries an event, so K's first `_await_process` raises `ProcessWorkerUnavailable: job cancelled before it reached the worker`.
- `custom_components/heatpump_optimizer/coordinator.py:2055 GUARD_OFF`: pinned by `mutation-autofix`. The queued cancelled job runs, and the queued-cancel check reads `after_peer` near 6 s.
- `custom_components/heatpump_optimizer/coordinator.py:2069 BOOLOP`: pinned by `mutation-autofix`. `killed` reads True for every job carrying an event, so K raises `ConnectionAbortedError: job cancelled; its worker was killed`.
- `custom_components/heatpump_optimizer/coordinator.py:2070 GUARD_OFF`: pinned by `mutation-autofix` (PROOF above).
- `custom_components/heatpump_optimizer/coordinator.py:2114 BOOLOP`: pinned by `mutation-autofix`. The cancel kills whichever worker holds a job, and K's run ends in `EOFError: Ran out of input`.
- `custom_components/heatpump_optimizer/coordinator.py:2114 GUARD_OFF`: pinned by `mutation-autofix` (PROOF above).
- `custom_components/heatpump_optimizer/coordinator.py:2116 RAISE_DEL`: pinned by `mutation-autofix`. The cancel is swallowed, and all five D14-s3-02 checks fail (`cancelled: False`).

## Null control

At the merge base 50280679d7, run in a detached worktree with the head's tests, the checks that state the defect fail:
- in-worker cancel: `since_cancel` 5.50 s against a 3 s bound;
- queued cancel: `after_peer` 6.00 s;
- unload mid-solve (`async_shutdown` on the real refresh, in `tests/features_plan.py`): `next_job_wall` 6.21 s, `1 of 154 FEATURE CHECKS (PLAN SEAM) FAILED`.

At 0d735bca50 all three pass, and the peer's job keeps its worker: `peer_pid == pid_before == next_pid`.

Three of the other four new checks pass at the merge base: cancel after leave, a fresh interpreter's first cancel, and the forecast parity. Each pins an arm the fix adds, or a fold that changes no value, so at the base the property holds vacuously. The late-cancel check read `cancelled: False` at 50280679d7 (the reply returned before the cancel landed) and passed at 0718b3c629, so its base result depends on timing. These four checks get their null control from the mutant runs above, where each turns red on its own line.

Every probe's NULL and inert edit stayed green. In the harness below, the null arms read the same at both ends.

## Figures

- Finding harness `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D14/s3/reap_lock.py` (in tree, sha1 07291cf97993c5a0afa428b995238f7743ec4d1d). Walls are `time.sleep` in the real worker, so the timing is provisional.
  - merge base 50280679d7: `reload3_first_job_wall_s=17.00`, `reload_first_job_wall_s=5.00`, `reload_ratio_to_remaining=1.00`, `stop_wall_s=0.00`; null `reload_null_wall_s=0.03`, `stop_null_wall_s=0.00`; `thread_factor=1.773`, `load1=1.84`. The first merge base, 0718b3c629, read the same 17.00 / 5.00.
  - head 0d735bca50: `reload3_first_job_wall_s=0.04`, `reload_first_job_wall_s=0.05`, `reload_ratio_to_remaining=0.01`, `stop_wall_s=0.00`; null `reload_null_wall_s=0.04`, `stop_null_wall_s=0.00`; `thread_factor=1.951`, `load1=1.20`.
  - The judge's `--reap-on-unload` perturbation read 0.03 s at main. The fix reaches it without the perturbation.
- Scope: `python3 tests/closure.py select --diff 50280679d7` prints `MODE: SCOPED -- 29 script(s) run, 11 scoped out`. All 29, plus the `run_always` `tests/layout.py`, passed rc=0 at 0d735bca50 (`GOLDEN_MODE=drift`): 30 of 30, among them `ALL 6463 FEATURE CHECKS PASSED`, `ALL 2896 ENTITY CHECKS PASSED` and `ALL 154 FEATURE CHECKS (PLAN SEAM) PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, `module_excess_loc 21669 <= 21669`. Against the merge base's budgets, `class_excess_loc` goes 16987 -> 16957 and `max_class_loc` 7627 -> 7597, recorded.
- `python3 tools/audit/archscore/score.py --diff 50280679d7 HEAD`: `Architecture score: dS +0.0000 NULL`.

## Red checks

- `tests / mutation`: predicted red by `ci_predict.py`, before any run, for the seven added sites under `## Unpinned sites`. Each is killed by K (each verified by hand above) and is unpinned only because pinning is `mutation-autofix`'s job (`ci-autofix.md`). The stale `_await_process` pin that would also have reddened it is deleted in 6712ffbb29. The cheaper detector exists and ran: `prepr.sh` step 6d, which costs about 25 s per run and named every site before the push. No further countermeasure is owed.

## Forward-carry

none

## Friction

- fixer.md-step-2: unenforced: SIGTERM to an in-place `mutant_run.py --spec` run (killed by PID) left a mutant in `custom_components/heatpump_optimizer/coordinator.py`. The run then went on to apply the next mutant after a manual `git checkout`, and the new forecast check caught it before any commit. Carry: dismissed: a local tool-use event, recorded; the tree at every pushed head is mutant-free (`git diff` empty before each commit)

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

