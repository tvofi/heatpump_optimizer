STATUS: FINAL
# D16 slice 2 of 3 — seat s2 (steps M3 timing/order, M4 effect)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees. Slice rule: `dev/audit/config/scopes.json` gives D16 seats s1,s2,s3; index 1 (remainder k-1=1) is s2 = steps M3, M4 over files `**`.

Universe: `python3 tools/audit/enumerate.py d16-writes` = 47 sites; `--cells` = 658 lines (47 x 14 states). universe=658.
Harnesses: `dev/audit/rounds/round12pre/D16/k2/*.py` on this ref. Overlay them onto the baseline, then run each from the repo root with `PYTHONPATH=tests/hastub`. `m3_rig.py` is shared by the m3_step_tick/both_legs/switch_on_order/minrun_resolve harnesses; `m3_tail.py` is shared by m3_retry/m3_resolve.
The parent seat re-ran every unperturbed and perturbed reading quoted in findings.jsonl except those marked finder-run.

## Findings: 11 (findings.jsonl)
M3: D16-k2-4 heat-curve publish reports success on failure (retry deferred to next cycle); -5 failed tail write not retried in-step; -6 re-solve's rate-limited frequency dropped (tail answer discarded); -7 late actuation re-publishes step k-1 displace; -9 both-step hot-water leg never served after heating (float/now-based minimum leg); -10 set-points lag switch-on 60 s, tank asked on Heat+DHW selects; -11 idle row raises tank set-point while min-run holds pump on.
M4: -1 feedback loop lacks authority on an inlet-controlled pump (booked 2.5 kW delivers 3.81); -2 stop memory inert, restarts inside a planned run; -3 dhw-only step on a tank above start threshold delivers no run; -8 frequency map over-delivers (+6.3 %).
Severity: high 1, medium 7, low 3. DX0 matters: 0.

## Non-findings (examined, held)
- P1 instrument, partial after idle across step k end: `m3_step_tick.py` a_violations=0 (P1 `--perturb p1`: 5; oracle k=2 unmoved). Step-tick matrix 15 transitions: matrix_violations=1 (= D16-k2-9); p1: 37.
- Mode before supply: mode_before_supply_violations=0 in all six arms (`m3_switch_on_order.py`).
- Minimum run held across a re-solve: modbus_run_s=600, tuya_run_s=600 (`m3_minrun_resolve.py`).
- Step-tail writers at a normal boundary and on idle->partial entry: `m3_tail.py --scenario boundary` wrong=0 right=5; `--scenario idle_entry` wrong=0 right=5.
- Frequency rate-limit at the boundary retried inside the step: `m3_resolve.py --null` lands minute 22.
- Supply-controlled pump steady partial power within 0.25 kW: `m4_effect.py --cell grid` 0 of 12 cells outside; full delivers P (mono_full_mean_kw=4.0); min-cold-tank delivers f on supply control (0.938 kW).
- both then idle: hot water first (600 s) then house (295 s) inside step k.

## Coverage (cells = site x state, 658)
- Rowed "gates no write" (log latches on inputs, solver, persistence; state-independent): 18 sites x 14 = 252 cells.
- Executed by harness for M3/M4: pump_arbiter _write/_send_supply/write_mode in idle, partial, full, dhw-only, both (step-tick matrix, entry, re-solve, effect): 3 x 5 = 15 cells; tail writers heat_curve.py:256/274, inputs.py:844, coordinator.py:10588 in idle/partial/both/unavailable: 16 cells; hold sites heat_curve.py:429, coordinator.py:7590 in unavailable: 2 cells. Remaining hold sites examined by code (valve config refusal, heat-curve entity/dwell/cap latches): rows in the sub-finder table, release automatic except coordinator.py:7575 (option change; step 5, not this seat).
examined=285 (252 rowed + 33 executed).
## Gaps (not_reached), with reason
- pump_arbiter hold sites 528/553/565 and the 3 arbiter writers in min-cold-tank, boost-partial, disinfection, baseline, restart, upgrade, unavailable, observe, off: value (M2) or restore (M6) rows, timing cells not built in the window.
- off_restore.py 311/350/411/414: restore (M6), owned by seat s3.
- Tail writers in states other than idle/partial/both/unavailable; circulation.py:44 and coordinator.py:3497 examined by code only.
- assistant_flow.py:141: not an actuator (ai_task), rowed by code.
- M4 for the heat-curve displace: the plan books no kW for it (no oracle).
## Leads (no harness)
- D12: heat_curve.write_cap_per_day (heat_curve.py:376) assumes one publish per cycle, but the step tick can change the displace at every boundary.
- D17: VVC pump edges off the quarter-hour land at the next tick/boundary (coordinator.py:4582-4591).
- D2: the R2 sandwich merge serves a both->both step's booked space kW as hot water; whether the planner credits that is unverified.
- dhw_start owner: how often charge_running is true with no charge running.
