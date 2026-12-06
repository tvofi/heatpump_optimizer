# RV-D14 — round 11 schema re-intake, verifier

Main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22, baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692,
kit 55ace1b088ee1c36741d6c99a19d9d6553722902. Cloud probe container, linux. Harnesses run
from each worktree's root with `PYTHONPATH=tests/hastub`. Logs: `logs/`.

**D14-s2-04: reproduced, vote verify, low.** At main `tools/pr/prepr.sh:4301` still extracts
blk1a3 from `# --- 1a3.` to `# --- 1b0.`. That range ends inside the
`if [ -n "$REUSE" ]; then … else` opened at :4702–4704. The finder's
`prepr_1a3_eval.py` at main gives syntax_errors=1, block_lines=18, refuse_pin=1, null_pin=1
(load1 0.65, thread_factor 0.999). That matches the finder exactly. Its `--anchor`
perturbation gives 0 with both pins still 1. My own harness (`v2_s2_04_blockparse.py`) runs
`bash -n` on all 5 sed-range blocks the self-test extracts. One fails (blk1a3, "unexpected end
of file"). Evaluating that block leaves 1 stray `/tmp/prepr-recpy.<pid>` file. With the anchor
fixed, both counts are 0. The baseline gives the same 1/1. bash runs the leading complete
`if` before the parser reaches EOF, so the 1a3 pins still catch mutations of 1a3 itself. The
problem is a silent parse failure plus a stray file. Nothing is blinded, and hygiene/low is
the right grade. A second full `bash tools/pr/prepr.sh --self-test` at main (the first hit a 900 s timeout
under load) printed the eval syntax error (`eval: line 4343: syntax error: unexpected end
of file`) directly between the two passing 1a3 pins, `logs/selftest_main2.out` lines 533–536.

**D14-s3-02: reproduced, vote verify, medium.** At main the finder's `reap_lock.py`
gives reload3 17.00 s (2.83× one job), reload 5.00 s (1.00× the remaining time), stop
0.00 s, and null controls of 0.02/0.00 s. That matches the finder exactly. thread_factor is
1.82, which is structural rather than a BLAS effect: the harness runs a deliberate job thread
and an executor, and the timed jobs are sleeps. `--reap-on-unload` gives 0.02/0.03 s.
`--perturb` gives stop 5.00 s, the `_SHUTDOWN_LOCK_TIMEOUT_S` bound. My own harness
(`v2_s3_02_unload_orphans.py`) drives the real `HeatPumpOptimizerCoordinator.async_shutdown`
of three coordinators, each with an in-flight `_refresh_task`. It uses a real loop and a
ThreadPoolExecutor. All 3 orphaned worker jobs still ran to completion, and the next job
waited 11.40 s (3×4 s jobs). With a reap after async_shutdown: 0 orphans, 0.03 s. With no job
in flight: 0 orphans, 0.00 s. This is reachable in real HA. `async_unload_entry` (__init__.py:458)
awaits `async_shutdown`, which only cancels the task (coordinator.py:6433–6436). The reap runs
only at EVENT_HOMEASSISTANT_STOP and atexit. Medium stands: the cost is bounded (one discarded
solve per reload during a solve) and there is a workaround. This is distinct from D1-s3-04
(`_reap_killed` under the lock, bounded at main by `wait(timeout=…)`). Reaping on unload
does not move that mechanism; it exercises it, because the killed pipe drives the orphan into
the fault arm that releases the lock. And D1-s3-04's merged fix leaves this finding fully
reproducing at main.

**D14-s3-03: partially fixed at main, vote weaken, low.** At main, `p10_routes.py --arm
owner-1h` gives loop=0 and worker=5334, against the finder's 384. coordinator.py:10975 now
runs `whatif.reference_days` through `_await_off_loop` (D9-s1-04, commit 1c935b8d8a,
R11-SEAM-cycle-solve). At the baseline, with the harness copied in, it gives loop=384 at the
same seam and stack the finder reported. `P10_PERTURB_WHATIF=1` takes 384 to 0 at the
baseline; at main it stays 0, with nothing left to move. The null control (`--arm synthetic`
at main) gives 0 loop and 13794 worker. My own stack-keyed harness
(`v2_s3_03_refday_stack.py`) counts simulate_step under reference_day with no run_worker
frame on the stack. It gives 0 at main (2 reference-day calls, both in the worker), 384 at
the baseline, and 384 at the mutant. The test-gap half stands at main. The single-line
production mutation at coordinator.py:10975 calls `whatif.reference_days(...)` inline instead
of through `_await_off_loop`, which puts 384 kernels back on the loop. With it, all 5
`tests/replay.py` P10 verdicts PASS (loop=0 on each arm) and `tests/features.py` reports
"ALL 6460 FEATURE CHECKS PASSED". The barrier's only fixture never reaches the
fuse-advisor/what-if seam. The production half is the same seam and fix as D9-s1-04, which
the judge should treat as a duplicate. What remains is a detector-coverage gap in a recurring
class, with no user consequence until a regression lands: low.
