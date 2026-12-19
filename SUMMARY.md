STATUS: FINAL

# R12 pre-intake: D9, slice 3 of 3 (seat D9-s3, step M2)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. Slice: `dev/audit/config/scopes.json` gives D9 the seats [s1, s2, s3]. k=3 owns index 2, which is s3: step M2 ("does the stress gate as shipped detect a synthetic 2x regression? What can it not see?"), files `**`.

## Coverage
- Enumerator: `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D9-s3`, giving **universe=129 examined=129** (128 `custom_components/heatpump_optimizer/*.py` plus `www/heatpump-optimizer-card.js`). `not_reached`: none.
- Per cell: `CELLS.md` lists the calls each file executes under the stress gate's judged solves (`harnesses/cov.py`, over the 20 scenarios of `stress.calls_population`) and under cycle_lane cycles (`harnesses/loopfuncs.py`, 5 labels x 5 cycles, solve excluded), and which gate channel can see a cost change there.
- Classes: 8 solve-only, 13 solve+loop, 1 lane-metered (coordinator.py), 65 loop-side with no loop_calls metering (D9-k3-2), 41 not executed by any judged gate run, 1 JS card (no render-cost channel; card.mjs pins signature-gated renders).
- The gate as defined here is `tests/stress.py` (push to main and nightly; skipped on pull requests by #3885) plus `tests/cycle_lane.py` (parallel lanes).

## Findings: 5 (findings.jsonl)
| id | what the gate cannot see | severity |
|---|---|---|
| D9-k3-1 | retained growth below 16,384 B/cycle (82x B4); an 8 KiB/cycle leak passes 5/5 labels, 32 KiB fails 5/5 | medium |
| D9-k3-5 | retained growth per solve in the long-lived worker; each memory probe is one solve in a fresh process (2 KiB/solve leak: probe pass x3; the smallest leak it can see is 188,744 B/solve); cycle_lane's traced pass replays the solves | medium |
| D9-k3-2 | loop-side work outside coordinator.py (66.4% of the loop-side package calls); a 2x of const.finite_float leaves loop_calls identical | low |
| D9-k3-3 | a 2x whole-solve CPU regression confined to a family under half the sweep (tariff 8/54: 0 checks fired; dhw 36/54: median 1.867, 1 check fired) | low |
| D9-k3-4 | the warm-start path production runs every cycle (stress solves cold only); warm is 1.0645x the evaluations (median), up to 1.2010x | low |

## The M2 positive result (what the gate does see)
`harnesses/inj.py` applies stress's own verdict functions to all 54 sweep scenarios, plain and injected, interleaved, 3 rounds:
- `seam2x` (every kernel-seam call costs 2x CPU): `RESULT checks_fired 50 {work: 0, kernel: 49, scenario_cpu_budget: 0, sweep_solve_cpu_median: 1}`, max kernel 2.574, sweep median 1.748.
- `none` (null): `RESULT checks_fired 0`, max kernel 1.473, median 1.004.

So a 2x of the kernel seams, or of the whole solve on more than half the scenarios, is seen. The findings above are the shapes it misses.

## Non-findings, each examined with its number
- Count channels under CPU-only injection: evals and simulate stay at 1.0000 in every inj.py arm, as designed. Not a defect: the kernel and median channels carry CPU.
- cycle_lane solves, payload_b and yields channels: the lane's own `--arm` self-check covers them. Under every injection here they read unchanged (payload_b 87349-94345, yields 442-764 against floors of record/1.5).
- Baseline retained slope per solve (agent run, `harnesses/mem/retain.py`): 359 B/solve over solves 1-60 after 200 warm-up, 21-54 B/solve over solves 181-240. It is front-loaded and settles, and the reading depends on the window, so it is not filed. Lead for the D9 retained_bytes seat (s2): settle it on a longer multi-scenario run. Growth sites: thermal_model.py:1027 `_tabled_values` getattr, scipy Bounds arrays, threadpoolctl f-strings.
- Card JS: no CPU gate. tests/card.mjs pins `_signature`-gated renders (lines 4894 and 13577). No harness here, so not a finding.

## Leads (no harness; for the owning seats)
- 41 production files are executed by no judged gate run. Among them, entity platforms (sensor.py, climate.py, switch.py, binary_sensor.py) and payload.py: per-entity recorded attribute bytes (B6) have no gate channel, because cycle_lane's payload_b is the JSON of the coordinator dict. Also whatif.py (shadow solves) and process_worker.py (job pickle and IPC per cycle) are unmetered. Owner: D9 payload_bytes / solves_per_cycle seats.
- The cycle_lane clean retained reading of 2.1-3.1 KB/cycle is already over B4 (199 B/cycle) on 3 measured differences; with the replay off, a clean cycle reads 109,036 B/cycle. Owner: D9-s2 retained_bytes.

## Gaps
- CPU readings in D9-k3-3 are provisional: shared box, load1 1.2-3.6, thread-pinned. The verdicts are emulated in-process with stress's own functions, not a full `tests/stress.py` run (which adds a baseline worktree, remeasure rounds and the calls channel).
- D9-k3-4's perturbation moves the evaluation channel only: the duplicate start is memoised, so the simulate channel did not move.
- DX0 matters: 0.

Harnesses are in `harnesses/` and raw outputs in `logs/`. Run each from the baseline worktree root with `PYTHONPATH=tests/hastub`, threads pinned to 1.
