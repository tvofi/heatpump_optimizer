STATUS: FINAL
# R12 pre-intake: D9 verifier, lens 2 of 3 (V2 independent)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktrees. Lens 2 = `verifier.md` steps 2 and 4.
Step 2 is an independent number from a harness this seat wrote, with its own metric definition. Step 4 is, for each
gate-gap claim, a single-line production mutation that was executed against the gate. Each finder harness, its
perturbation and its null control were also re-run.

Input: `r12pre/find/D9-k1` (1 finding), `D9-k2` (0), `D9-k3` (5), so 6 findings. Security/privacy findings dropped: 0.

The box is a shared 4-vCPU machine (load1 0.5-6.3) and thread_factor was 1.000. CPU, timing and RSS readings are
provisional; counts, bytes and ratios are final. The harnesses this seat wrote and their logs are under `harness/A|B|C/`.

| id | verdict | independent number (own metric) | step 4 / note |
|---|---|---|---|
| D9-k1-1 | confirm (weaken the "main solve alone" B1 part) | own builder (stress.build_case, 6 cells): priced duty switch costs 5.95x unpriced in CPU (median) and 3.94x in evaluations; `_multi_start_minimize` entries go from 1-2 to 2-10 per solve, all from `_relaxed_plans`. Clamped install (start_price 0.1 = CLAMPED_DEFAULT_START_PRICE): 4.86x | finder's msm counts reproduce exactly; drop_unpriced moves msm 6 -> 4. The B1 crossing depends on the ruler: reference_solve read 22.8 ms here against the finder's 43.7 ms, giving 0/10 grid cells over B1 here against the finder's 7/10. Coordinator duty arm: 2 of 6 cycles over B1 here, against the finder's 11 of 12. Tiles+fuse+duty: 5 of 6 over, max 158 Pi s. Not a test-gap claim. |
| D9-k3-1 | confirm (medium) | B4-style tracemalloc slope over 200 cycles after 200 warm-up: clean 239 B/cycle. A 200 B leak is resolved (+247 to +286). cycle_lane's estimator reads 1276-3150 clean and cannot separate leaks up to 1 KiB. Real detection threshold: 12.3-13.3 KiB/cycle (leak 12288: 0/5 labels red, 13312: 2/5, 14336: 4/5), which is 62-67x B4 rather than 82x | `coordinator.py:8076` `_build_data_dict` appends `str(data)[:4096]` to a list on self: slope +4141 B/cycle (21x B4). `tests/cycle_lane.py` "ALL 25 checks PASSED" |
| D9-k3-2 | confirm (low) | sys.monitoring PY_START over all package files on the loop side, solve excluded: coordinator.py is 0.288-0.295 of calls. The finder's 0.336 also counts coroutine/generator resumes | `const.py:1599` finite_float calls itself once more: const.py calls 866 -> 1732 per cycle, loop_calls bit-identical, cycle_lane "ALL 25 checks PASSED" |
| D9-k3-3 | refute (sent to judge) | finder's inj.py omits two binding stress CPU checks: the per-scenario ceiling `live_solve_budget_ratio()` 387.37x (stress.py:4960/5045) and the sweep budget SWEEP_BUDGET_RATIO 68.54x (stress.py:5687-5696), both through timing_check (graded). On the recorded table, tariff-only 2x puts 3 tariff scenarios over 387.37x (508.6/401.4/485.7) and the sweep at 66.45 (trips at 2.104x). The median half of the claim is right (8/54 at 2x: median 1.000) | `optimizer.py:4475` capacity_batch calls peak_cost_batch twice (tariff solves 1.08-1.30x): ceiling red (395.6 > 387.37) and sweep red (70.19 > 68.54). These reds are timing, so provisional. A narrower claim, a cheap family under half the sweep and far below the ceiling, is untested |
| D9-k3-4 | confirm (low) | no `_prev_shipped_plan` in stress.py; instrumented `_warm_start_starts` returned non-None 0 of 20 times in cold build_case. Counted from scipy results: warm/cold minimize runs 1.16x pooled, nfev median 1.0645 | `optimizer.py:5035` returns a second distinct warm start: every stress check bit-identical and green, warm evaluations 1.04-1.26x in 20/20 scenarios |
| D9-k3-5 | confirm (medium) | own in-process slope, 120 solves after 100 warm-up: clean 96 B/solve, 2 KiB leak 2180 B/solve (delta 2084) | `optimizer.py:4700` in `optimize` appends bytes(2048) to a module global: `stress.py --memory-probe` traced peak 1.1 MiB, 3/3 draws pass. Smallest leak the probe sees: 199,229 B/solve |

Finder re-runs moved under their own perturbations in all six findings; no finding is void. Per-finding readings,
definitions where they differ, and reasons are in `verdicts.jsonl`.

Lead (not verified): the clean stub coordinator's own 200-cycle retained slope (about 238 B/cycle, of which about
40-50 B is harness bookkeeping) sits close to B4's 199 B/cycle. Owner seat D9, `coordinator.py` collections.
