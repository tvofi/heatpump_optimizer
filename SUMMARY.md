STATUS: FINAL
# R12 pre-intake — D9, slice 1 of 3 (seat D9-s1)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. Slice rule (FIND.md): scopes.json gives D9 a
`seats` list {s1, s2, s3}; index 0 (`s1`) leaves remainder 0 = k-1, so this seat owns **s1**: step M1, axes
`sse_per_gradient, solves_per_cycle, gil_hold, loop_thread_work`, files `**`.

## Coverage

| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| M1 (4 axes) | `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D9-s1` | 129 cells (128 `*.py` + `www/heatpump-optimizer-card.js`) | 129 | 0 |

How each cell was examined: `harness/h_cell_census.py` prints one `CELL` line per universe file (129) with its
marker counts on all four axes (solver entries, simulate calls, off-loop submits, loop hooks, GIL yields, card service
calls); `harness/h_loop_thread_work.py`'s dynamic census (`CENSUS loop` / `CENSUS executor`) lists every file that
ran on the loop thread or an executor thread during real cycles. Files with a non-zero solve/sim marker were then
driven directly (optimizer.py, thermal_model.py, coordinator.py, dhw_planner.py, away.py, sysid.py, diagnosis.py,
topology.py); each simulate call outside optimizer was traced to an executor/process job (away.estimate_recovery_hours
-> process worker, coordinator.py:2255; topology.rank_sensor_advisor -> executor, coordinator.py:2277; sysid ->
`_sysid_step_off_loop`; diagnosis.diagnose_record -> worker job). The solve paths are `python3 tools/audit/enumerate.py
d9-solves` (25 lines), all reached by `h_solves_per_cycle.py` / `h_sse_per_gradient.py` / `h_duty_b1.py`.
universe=129 examined=129 (check_scopes command above; `grep -c ^CELL harness/out/h_cell_census.base.txt` = 129).

## Findings: 1

- **D9-k1-1** (medium, bug, solves_per_cycle / B1): a priced duty switch (learned stop + start price, including an
  on/off install with no cycling-cost option via `CLAMPED_DEFAULT_START_PRICE`) takes every full solve from 1-2 to 6
  `_multi_start_minimize` entries and ~4-5x CPU; real coordinator: 11/12 cycles over B1 (max 20.4 host s = 102 Pi s),
  with price tiles + fuse advisor 12/12 (max 49.3 host s = 246 Pi s). Perturbation (drop the unpriced descent in
  `_relaxed_plans`) moves msm 6 -> 4 and CPU down ~30%; duty-off null control unmoved. Details in `findings.jsonl`.

## Non-findings (held; command and number)

- **sse_per_gradient / B7**: `h_sse_per_gradient.py` — rows per batched gradient = 97 (n+1, the extra row is the
  objective value at x) in all 9 cells: two-zone DHW, single zone, single-zone DHW, zero-range cap fallback (96),
  manual pin (74), DHW co-opt small pump, three priced-duty cells (78-94); `scalar_jac_runs=0` everywhere; per DHW loop
  path (`_co_optimize` 82-94, `_commit_runs` 22-83, `_relaxed_plans` 53-94 sse/njev). `_dhw_build`,
  `_dhw_coil_wood_forecast`, `_avoid_priced_switches` simulate 0 rows of their own.
- **gil_hold / B2**: `h_gil_hold.py` — shipped process route longest hold 4.5-5.3 ms host (x5 = 26 ms Pi), full cycle
  11.6 ms (58 ms Pi); in-process thread fallback 14-19 ms (x5 = 70-94 ms: under 100 ms with little margin; fallback
  only); `--duty`: process 6.1 ms, thread 17.1 ms. idle control 3.7 ms (one 21 ms spike in the duty run's idle arm:
  box noise). Perturbation (process -> thread) moves 4.5 -> 18.7 ms as expected.
- **loop_thread_work / B3**: `h_loop_thread_work.py` — loop thread CPU per cycle incl. state writes and JSON: max
  23.2 / 36.0 / 32.5 ms (default / tiles_fuse / all_features) = 0.12-0.18 Pi s < 0.5 s. idle control 1.2 ms.
- **What-if on the loop**: `h_whatif_loop_block.py` — 0 `simulate_step` calls on the loop thread across 6 what-if
  cells; `schedule_days` loop CPU <= 0.017 ms.
- **Diagnose path**: `h_diagnose_refresh.py` — 0 `_multi_start_minimize` entries per diagnose press in 5 houses
  (one `diagnose_record` worker job, ~1 ms).
- **solves_per_cycle without a priced stop / B1**: `h_solves_per_cycle.py` default arm max 2 msm, 5.81 s host
  (29 Pi s); tiles_fuse max 8 msm, 8.54 s (42.7 Pi s); 0/12 cycles over.
- **What-if burst**: `h_whatif_backlog.py` — one card what-if starts 4 worker jobs; a burst of 4 starts 7 (2 answered
  by the rate limit), 4 under an in-flight guard; scheduled-solve latency 4.8x solo (3.5x guarded). No D9 budget
  prices a user-triggered burst; recorded, not filed. Under a priced duty switch each of these jobs inherits D9-k1-1.

## Harness gaps repaired (instrument drift since round 11, repaired in place in this ref's `harness/`)

- `h_solves_per_cycle.py`, `h_diagnose_refresh.py`: the duty arm's stand-in for `duty_switch.planner_fields` took one
  argument; production now calls `planner_fields(coord, cfg)`, so the duty arm raised inside every solve and read 0
  solves per cycle. Now wraps the real function and overrides the stop fields.
- `h_whatif_backlog.py`: `coordinator._run_in_process` gained a `cancelled` argument; the counting wrapper now passes it.
- `h_gil_hold.py`: `--duty` flag added. `h_duty_b1.py`: new (priced-duty per-solve grid, `--perturb drop_unpriced`,
  `--mode clamp`).

## Coverage gaps

None within the slice. Caveats: every CPU / wall / ref-solve figure is provisional (shared 4-vCPU box, load1 0.7-1.9;
`reference_solve` drifted 28-54 ms between runs, so ref-solve ratios carry about +-30%); counts are exact. F = 5 is
the criteria file's assumption, not measured on Pi hardware. Leads outside s1's axes: none recorded. DX0 matters: 0.

## Layout

`findings.jsonl`; `harness/*.py` (copy into `dev/audit/rounds/round12/D9/s1/` of a baseline worktree and run from
its root with `PYTHONPATH=tests/hastub`); `harness/out/*.txt` raw outputs (`*.base.txt` before the instrument repairs,
`*.fixed.txt` after; `h_duty_b1.{base,perturbed,clamp}.txt`, `h_gil_hold.duty.txt`).
