# Architect note: R12-SEAM-actuation-feedback

Issues 4402, 4403, 4404, 4405, 4654, 4728, roll-up 4747. Size L. Read at: origin/main `c2f41ca8ac`; predecessor #4859 `f81b7b73a2`; #4854 `28028f372e`; #4843 `8f4b36f271`.
All six findings reproduce at origin/main and at #4859's head with identical numbers; none closes as not reproduced. Harnesses: `dev/audit/rounds/round12pre/D16/k2/m4_effect.py` and `dev/audit/rounds/round12pre/D16/k2/m4_freq.py` at `6145088dca`, `harnesses/m2_priced_bothstep.py` at `a7718f8550`, `harness/probe.py` at `78d7066d6c`. "Spike" figures are in-memory patches at #4859's head, one process per cell.

## Owner
`custom_components/heatpump_optimizer/pump_arbiter.py` owns what a pass writes and books. It calls `duty_legs.py`, `dhw_start.py` and `freq_control.py`, each keeping its one rule. `coordinator.py` gains one call.

## 1. What the loop may move
**The controlled temperature is already declared.** `space_setpoint_unit` says *Flow* is a set-point the controller holds its supply at and *Return* its return-water target. No new option. The loop reads that temperature `cv`: on Return, `_flow_inlet_c`; on Flow, `heat_pump_supply_temp_entity`.

**Law**, for a running pump: `target = cv + 2.0 K/kW * (booked - drawn)`, on the latest meter reading. It replaces the 0.2 K/min nudge: at `booked = drawn` an integrating controller sees zero error and holds.
- **Up**: to the open-loop target `base`, and the ceiling, limits and cuts as today.
- **Down**: to `cv - FEEDBACK_DOWN_K` (0.3 K, unchanged), never at or below the gate. While `cv` is under the lowest heating write, the loop has no authority.
- **Stop memory**: `cv` at the last *running* pass less the target sent. Today it reads the inlet after the stop, hence -4.6 K.
- **Before the start**: write `min(base, MapInputs.floor_c)`, not `base`, so the pump does not saturate before the first correction. After `FEEDBACK_START_HOLD` without a draw, write `base`. The fallback is mandatory: with an unread 7 K hysteresis the floor alone never starts the pump (0.00 kW in 24 of 24 cells).
- **`cv` not read: no loop**, the open-loop target.

Finder's grid on its synthetic pump, 12 cells per arm, booked 2.5 kW, one planned run; "outside" is a mean over 0.25 kW off. The supply-read arm adds a supply sensor to the harness, which the fixer's copy needs too.

| arm | today: mean kW, outside, cells over 1 start | law: the same |
|---|---|---|
| Return, inlet above the gate (`--water0 40`) | 3.36-3.89, 12, 2 | 2.42-2.53, 0, 0 |
| Return, inlet starts below the gate (default water) | 3.43-3.91, 12, 1 | 2.30-3.58, 7, 6 (2 starts each) |
| Return, default water, entity minimum 15 | 3.31-3.87, 12, 4 | 2.41-3.15, 1, 1 |
| Flow, supply read | 2.32-2.42, 0, 10 (up to 11 starts) | 2.39-2.46, 0, 0 |
| Flow, supply not read | 2.32-2.42, 0, 10 | 3.02-3.54, 12, 4 (equals the loop switched off) |

At booked 1.5 and 3.4 kW the supply arm stays at 0 and 0. With 0.15 kW meter noise the third row reads 1 outside, 3 over one start.

The second row is the known limit: no permitted write regulates an inlet under the gate. The finder's 4402 command declares *Flow* on a pump that regulates its return. That misdeclaration reads 4.00 after the change (3.81 today). Acceptance uses the harness's own flags `--unit return --cv return --water0 40`.

`decision: owner` The last row. Default here: no loop where `cv` is not read. In 4403's cell that takes 5 starts to 1 and the mean from 2.32 to 3.54 kW. The alternative keeps today's loop and its restarts; a lower bound of inlet + 5 or + 9 K left 10 of 12 cells restarting.

## 2. What the arbiter books
Booked is the level of the leg being served. A new pure function in `duty_legs.py`, the leg level: `space + dhw` on a step with two legs, else `space`. `_step_kw` returns it, so `_level_kw`, `_feedback_on` and `_nudged`'s successor read one number. `ArbiterInputs` gains a leg rule (default `duty_legs.DEFAULT_RULE`), set from `duty_switch.leg_rule` in `_arbitrate`.
Measured: the harness's shortfall 0.399 (modulating 0.488) to 0.0000, space-only null 0.00e+00. Adding hot water on every step instead moves that null to -0.8 to -1.2 %, so the two-leg gate is required.

## 3. A step the pump cannot start
Dropped, never forced. `dhw_start.py` gains a new function, charge_open(open before, tank, start temperature), the execution-time twin of `startable_steps`: a run opens on a tank below its start temperature and stays open to the run's end. It is judged at each step's first pass; no tank or hysteresis read means open. The latch lives on `duty_switch._Record`. After a restart mid-run it is unknown, and a metered running pump or no meter counts as open.
`_arbitrate` replaces the pass's plan with a copy whose hot water is zero to the end of a run that is not open. Hot-water-only becomes idle, both becomes heating at `space`; boost, disinfection and experiment duties are untouched. The ledger is handed the duty before the drop, so `not-startable` stays its verdict.
The solver sees the same fact: where no duty is observed and the running class is unsettled, `solve_fields` passes the latch as `dhw_charge_under_way` in place of the planned draw, and `drop_unstartable` removes the charge. No new solve trigger: the tank is warm and the next scheduled solve drops it.

| case (set-point 48, start below 43) | today | forced | dropped |
|---|---|---|---|
| tank 45, hot water booked 1 step | 0 kWh, DHW mode written | 0.73 kWh, tank to 53 | 0 kWh, no mode write |
| tank 45, both step x4 (1.5 kWh space booked) | space 0.23 kWh | 0.23 kWh, tank to 53 | space 1.65 kWh |
| null: tank 36, 4 steps, crossing 43 under way | 1.10 kWh, tank 48 | 1.57 kWh, tank 53 | 1.10 kWh, tank 48 |

**Why 4404's harness rewards the unsound fix**: it holds the plan fixed and scores draw against it, so only making the pump draw can move it. Raising the write does that by heating past the 48 the plan simulated. Here it reads 0 runs at both ends; the companion harness is the acceptance.

## 4. Frequency
`FrequencyMap.recommend` answers where the line between adjacent evidenced mids crosses the target. `prework/r12/4405` is that change and is sound: bias +6.30 % to -0.44 %, steps over plan 15 to 0 of 16, null unchanged at -0.75 %. The target stays `space + dhw`, already the leg level on a two-leg step. `_commanded_split` makes the one coordinator call, so a dropped charge leaves the target too. 4728 is a missing test only.

## 5. Setups (`tools/audit/enumerate.py d12-cells`)
| row | behaviour |
|---|---|
| `space_setpoint_unit` indoor | no loop, no level; the drop applies |
| Flow, supply read / not read | law on supply / open loop |
| Return, inlet read / not read | law on inlet / open loop as today |
| no power meter, or feedback off | no loop, as today; level and drop apply |
| `compressor_modulation` | same leg level, measured on all three |
| buffer, mixing valve, two zones, extra heat | the unit still names `cv`; the house-side supply rung is never `cv` |
| no hot water; tank or hysteresis not read | never dropped, byte-identical plan |
| diverter or combi tank | same latch; the mode row is unchanged |
| **null**: none of these keys | no write, booking or solve input changes |

## Alternatives that lost
- **Seed near the inlet, or retune rate and down bound** (4402's suggestion): 12 of 12 supply cells miss, or starts double. **Re-reference the stop memory alone** (4403's): 10 of 12 cells still restart (both measured on the prework branches).
- **Estimate supply from the inlet and the draw**: right at the true 3.5 K/kW, but half that gives 30 starts.
- **Add the inlet's rise per pass to the down bound**: one start in every default-water cell, but Return misses go from 7 to 12.

## Evidence plan
- `tests/features_plan.py`: failing first, the leg level through `_map_inputs` on a two-leg and a whole step; charge_open over the three cases above; prework 4405's crossing check; 4728's check, readings 0.04 and 0.06 kW/Hz in one decile giving 0.05.
- `tests/features_actuation.py`: the law's sign, both bounds, the start fallback, `cv` missing, the stop memory's sign. The loop checks in `tests/features.py` pin the nudge: rewrite them, stating why.
- Harnesses at both ends: the finder's four, and a companion under `dev/audit/harnesses/` running the third table with a re-solve after it, one process per case (patches leak between cases in a reused worker).
- Mutation targets: the sign and both clamps of the law, the fallback's time test, the two-leg test, charge_open's comparison and its latch, the interpolation, `freq_control.py`'s `count < FREQ_MIN_SAMPLES`.
- Goldens: no drift expected; claim any that appears.
- Text: the feedback option's description in `strings.json`, its translations and `docs/configuration.md` describe the nudge; `tests/doc_claims.py` reads them.
- 4747 has no enumerator: member fixes and a sweep of the arbiter's `power_schedule` readers.

## Order, hot files, carries
After #4859, which touches none of `dhw_start.py`, `duty_legs.py` or the start-lift functions; relied on: `_step_kw`'s electrical kW is unchanged. #4854 edits `_write` and `switch_supply`; relied on: a write to an unavailable entity stays owed only on a release. #4843 shares `tests/features_actuation.py` only. Rebase over both.
Hot files beyond the roster's: `duty_legs.py`, `dhw_start.py`, `duty_switch.py`, `arbiter_record.py`, `coordinator.py` (one call), `strings.json` and translations, `tests/features_actuation.py`.
No budget raise: the law replaces `_nudged` and the sampling window.
Fixer note: after a hot-water leg `cv` is still hot, so keep the start target while `flow_anchor.py`'s anchor is in force.
