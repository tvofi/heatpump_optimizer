Design review: revise a3d9d10caa2e18605823f542bdff3ef0694996d9: one timeout can leave a machine that finishes today on shortened plans for good, 291 installs miss hot water they do not miss today, and the matrix lacks D12 rows and an independent plant

Read at the note's own base (49013a0abf50 merged with 858965462243, clean merge) and against its stored rows in `proto/out/`. Four solves were run with the spike. The full tables and the independent-plant walk were not rerun. The counted unit, a solver without a clock, the drop order and `work_budget=None` as today's path are sound: keep them.

## Revise points

1. **architecture-unsound. A machine that finishes today can be kept on a shortened plan** (design.md, "Setting the budget", third and fourth bullets). The next budget is speed times 1200 s, rounded down to a power of two, and it is lifted only when a budgeted solve drops nothing. A full solve that takes 1200 to 1800 s finishes today, but the rule's budget is then always below its need, so something is dropped every time and the lift never comes.
   - Computed from `mnone.jsonl`: the budget is below the full need on 432 of 432 installs at 1300 s, 309 at 1100 s, 138 at 900 s and 73 at 700 s.
   - One kill is enough to enter this state. The note's own spread between runs (1.36) kills a solve that normally takes 1324 s or more now and then; so does a loaded box. Today the next cycle solves in full and the plan is kept (stale limit 90 min).
   - Size of the loss: stored rows with a budget of 0.46 to 0.92 of the need are up to 17 to 21 % dearer in the objective (houses 24 and 21 at 41000), and 40 % in cell 15 at 18750.
   - It breaks the order that a smaller budget applies only where the full solve would not have finished. The 432-row table hides it, because it takes the pump alone as "before" on every row.
   - Even a budget above the need cuts: house 6 at 1.04 times its need drops a repair (0.5 % dearer), and at 75000 ten of the 38 rows whose need fits still move, up to 2.9 times over. Once a capped descent is recorded, as the note asks, those rows count as "dropped" too and lift even later.
   - Fix wanted: the lift is decided by whether the full solve is expected to finish within the timeout, not by an empty `dropped`. The entry's last full spend is known on any machine that has ever finished; where it is not, retry the full solve on a stated schedule from the first kill. Say what one isolated kill costs, and add the row "full solve takes 700 to 1800 s, killed once" with today's behaviour as its "before", plus a multi-cycle test of it.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

2. **product-tradeoff-regression. 291 of 432 installs miss hot water that they do not miss today** (design.md, "One strict breach"). Recomputed: 291, up to 2280 priced (two tank, tanks 750/750/300 L). The owner's decision of 25 December already covers it: missed hot water is never bought with money, and a worse row blocks or the feature stays off there. That today's full plan misses as much does not help, because on these machines the note's own "before" is the pump alone. Six of the 12 pair rows with a baseline do the same.
   - Fix wanted: either the shortened plan serves what the pump alone serves (find why a 50 C start misses 0.4 K for two quarters, since the same fault sits in the full plan), or the feature hands back to the pump on those installs, by name. If neither is possible, only a quoted ruling lets it pass.
   - `decision: owner`, open: whether a miss the full plan also has may ship under a budget. No ruling is on record here, so the written rule stands.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

3. **class-open. The setup matrix lacks supported rows** (design.md, "Every install combination").
   - Second heat source: "the fixer's rows; not in a table here". It enters the objective (`priced_source`, `end_price` in `optimizer.py`), so it needs before and after numbers now.
   - PV, tariff, start cost and fuse cap: compared with the full plan only (54 stress setups), never with the "before" the note uses elsewhere.
   - Zone groups: `matrix.py` returns no pump-alone walk for them, so 12 of the 24 pair rows have no "before".
   - Climate, price shape and house size are D12 axes. Every one of the 432 rows is one day of -2 C plus or minus 4, one two-level price and no sun. The note names neither `check_scopes.py --population` nor `enumerate.py d12-cells --pairs`.
   - Only the minimum budget was walked over the 432. The first budget after a kill (75000) and the speed-derived ones, which most slow machines would run on, were not.
   - Fix wanted: those rows with numbers, or each axis named with the reason it cannot change what a budget does. `d12_no_worse/` on `handoff-wip/r12-d12-no-worse` already carries a row set to start from.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

4. **harness. No walk in an independent plant** (design.md, "Parts and evidence", last row: "owed by the fixer"). The order asks for it per row before design approval. Both the plan and the "pump alone" schedule come from the optimizer's own model (`_compute_baseline_power` and `_baseline_dhw_economics`, walked in `ThermalModel`), over one open-loop day, so neither the comparison nor its noise is independent. `d12_no_worse/` also walks in `ThermalModel` and does not close this alone.
   - Fix wanted: a plant that is not `ThermalModel`, several cycles in closed loop, before and after per row: the one number, hours under the minimum, overshoot, starts, hot water, and the null control's noise.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

5. **architecture-unsound. On the slow machine that was measured, no background what-if would ever run** (design.md, "Background what-ifs", first bullet). It is admitted only if four times the main solve's time fits before the next cycle. At the default 30 minutes with a 526 s main solve, 1274 s are left and 2104 s are asked for. So the daily tile never refreshes and the fuse adviser never runs, in silence. An ordinary tile is one solve; only the cap tile and the adviser are steady (`coordinator.py`, `_maybe_refresh_price_tile`).
   - Fix wanted: ask for the job's own number of solves, and say what the user sees when even that never fits.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

6. **class-open. One solver site is outside the meter** (design.md, "Sibling sites": "Every scipy run passes `_lbfgsb_run`: one cap, one charge"). `dhw_planner.py:1495` calls `linprog` in `_plan_dhw_min_cost` on every hot-water build. The spike neither charges nor caps it. Measured on two combi rows at the minimum budget: 31 and 49 calls, 0.07 of 0.84 s and 0.14 of 1.18 s of the solve, so 8 to 12 %, and that share does not shrink with the budget.
   - Fix wanted: charge it, or name it as uncharged with this measurement and correct the sentence.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

## Notes for the fixer

- `ProcessWorkerTimeout` is also raised when a job cannot be sent or a reply frame stalls (`worker_pipe.py:80` and `:113`). Those say nothing about solve length and must not reach `after_timeout`; nor should a user's what-if.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- One worker and one lock serve all config entries, while `SolveGate` is per entry. A background job sized to its own entry's next cycle can still delay another entry's solve.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- The minimum spends up to 87950 units over the 432 (the note's 80388 is the 51 rows), more than the 75000 before it. For such combi stores the step from the first budget to the minimum gains little; test two kills in a row there.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- `matrix.py` keeps the objective of the last `_solve_objectives` call. Show that it is the same function for both plans being scored.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- The solve-frame note (`design/r12-move-m6-solve-frame`) does not mention the meter it is said to carry. Tell that group before part 1 lands.
  Carry: R12-MOVE-M6-SOLVE-FRAME
- The broken merge of `_multi_start_minimize` (`descents`, removed by lockstep) is real at this base and is not this group's fault.
  Carry: R12-SEAM-solver-tank-credit

## Checked and in order

- Recomputed from the stored rows and equal to the note: 291 rows, 18 rows with a dearer number than the pump alone, p95 10.0 %, hours under the minimum 732 to 568, starts 2269 to 2019.
- Seam: one new pure module, no write into another module's state. None of the 46 other `design/*` refs searched claims `admit_background`, `SolveLimits` or the worker timeout.
- No card view changes, so no previews are due.
- Token count: not reported by this harness.
