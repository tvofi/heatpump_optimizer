head=00adb22ce8979fcbc45216b13846088acdfbb644
target=00adb22ce8979fcbc45216b13846088acdfbb644
main=744e9a7735ba788ef6ce750e2d32f242361a0a5b
tree=9a7ad00bddc93c2482a98645c82395c3e679ceb7
merged=6101f083b4b85f1d40acba83cd01dddb35271f40
run.sh rc=124
structure rc=0
class_ratchet rc=0
features rc=0
features_plan rc=0
features_surface rc=0
features_inputs rc=0
features_model rc=0
features_actuation rc=0
features_cycle rc=0
features_dhw rc=0
entities rc=0
guard_pins rc=0
policy_lint rc=0
closure no-copies rc=0
fold_ledger check rc=0
mutation_table rc=1
stress rc=1
derive_closures rc=1
closure-check rc=0
ist-3 rc=0
ist-5 rc=0
ist-6 rc=0
ist-7 rc=0
ist-8 rc=0
ist-9 rc=0
ist-10 rc=0
ist-11 rc=0
ist-12 rc=0
ist-13 rc=0
ist-14 rc=0
ist-15 rc=0
ist-16 rc=0
ist-17 rc=0
ist-18 rc=0
ist-19 rc=0
ist-20 rc=0
ist-21 rc=0
ist-22 rc=0
ist-23 rc=0
ist-24 rc=0
ist-25 rc=0
ist-26 rc=0
ist-27 rc=0
ist-28 rc=0
ist-29 rc=0
ist-30 rc=0
ist-31 rc=0
ist-32 rc=0
ist-33 rc=0
ist-34 rc=0
ist-35 rc=0
ist-36 rc=0
ist-37 rc=0
ist-38 rc=0
ist-39 rc=0
ist-40 rc=0
ist-41 rc=0
ist-42 rc=0
ist-43 rc=0
ist-44 rc=0
ist-45 rc=0
ist-46 rc=0
ist-47 rc=0
ist-48 rc=0
ist-49 rc=0
ist-50 rc=0
ist-51 rc=0
ist-52 rc=0
ist-53 rc=0
ist-55 rc=0
ist-56 rc=0
ist-57 rc=0
ist-58 rc=0
ist-59 rc=0
ist-60 rc=0
ist-61 rc=0
ist-62 rc=0
ist-63 rc=0
ist-64 rc=0
ist-65 rc=0
ist-66 rc=0
ist-67 rc=0
ist-68 rc=0
ist-69 rc=0
ist-70 rc=0
ist-71 rc=0
ist-72 rc=0
ist-73 rc=0
ist-74 rc=0
ist-75 rc=0
ist-76 rc=0
ist-77 rc=0
ist-78 rc=0
ist-79 rc=0
ist-80 rc=0
ist-81 rc=0
ist-82 rc=0
ist-83 rc=0
ist-84 rc=0
ist-85 rc=0
ist-86 rc=0
ist-87 rc=0
ist-88 rc=0
ist-89 rc=0
ist-90 rc=0
ist-91 rc=0
ist-92 rc=0
ist-93 rc=0
ist-94 rc=0
ist-95 rc=0
ist-96 rc=0
ist-97 rc=0
ist-98 rc=0
ist-99 rc=0
ist-100 rc=0
ist-101 rc=0
ist-102 rc=0
ist-103 rc=0
ist-104 rc=0
ist-105 rc=0
ist-106 rc=0
ist-107 rc=0
ist-108 rc=0
ist-109 rc=0
ist-110 rc=0
ist-111 rc=0
ist-112 rc=0
ist-113 rc=0
ist-114 rc=0
ist-115 rc=0
ist-116 rc=0
ist-117 rc=0
ist-118 rc=0
ist-119 rc=0
ist-120 rc=0
ist-121 rc=0
ist-122 rc=0
ist-123 rc=0
ist-124 rc=0
ist-125 rc=0
ist-126 rc=0
ist-127 rc=0
ist-128 rc=0
ist-129 rc=0
ist-130 rc=0
ist-131 rc=0
ist-132 rc=0
ist-133 rc=0
ist-134 rc=0
ist-135 rc=0
ist-136 rc=0
ist-137 rc=0
ist-138 rc=0
ist-139 rc=0
ist-140 rc=0
ist-141 rc=0
ist-145 rc=0
wave-3 rc=0
wave-4 rc=0
wave-6 rc=0
wave-7 rc=0
wave-8 rc=0
### details for failing steps
--- run.sh
log tail:
  [09:37:19] ok     python3 tests/backtest.py (206s)
  [09:37:19] start  python3 tests/boost_drift_replay.py
  [09:43:57] ok     python3 tests/env_drift.py --all origin/main (1106s)
  [09:43:57] start  python3 tests/arch_score.py
  [09:45:37] ok     python3 tests/boost_drift_replay.py (498s)
  [09:45:37] start  python3 tests/optimality.py
  [09:58:56] ok     python3 tests/optimality.py (799s)
  [09:58:56] start  python3 tests/plan_view.py
  [09:58:58] ok     python3 tests/plan_view.py (2s)
  [09:58:58] start  python3 tests/frontend.py
  [09:58:58] ok     python3 tests/frontend.py (0s)
  [09:58:58] start  node tests/card.mjs
  [10:05:07] ok     node tests/card.mjs (369s)
  [10:05:07] start  node tests/card_drift.mjs origin/main
  [10:05:24] ok     node tests/card_drift.mjs origin/main (17s)
  [10:10:14] ok     python3 tests/features.py (2676s)
  [10:10:14] start  python3 tests/features_plan.py
  [10:43:25] ok     python3 tests/arch_score.py (3568s)
  [10:43:25] start  python3 tests/arch_score_head.py
  [10:45:22] ok     python3 tests/arch_score_head.py (117s)
  [10:45:33] ok     python3 tests/features_plan.py (2119s)
  [10:45:33] start  python3 tests/features_surface.py
  [10:47:15] ok     python3 tests/features_surface.py (102s)
  [10:47:15] start  python3 tests/features_inputs.py
  [10:48:19] ok     python3 tests/features_inputs.py (64s)
  [10:48:19] start  python3 tests/features_model.py
  [10:51:15] ok     python3 tests/features_model.py (176s)
  [10:51:15] start  python3 tests/features_actuation.py
  [10:51:21] ok     python3 tests/features_actuation.py (6s)
  [10:51:21] start  python3 tests/features_cycle.py
  [10:51:22] ok     python3 tests/features_cycle.py (1s)
  [10:51:22] start  python3 tests/features_dhw.py
  [10:51:23] ok     python3 tests/features_dhw.py (1s)
  [10:51:23] start  python3 tests/entities.py
  [11:18:13] ok     python3 tests/entities.py (1610s)
  [11:18:13] start  python3 tests/block_duty.py
  [11:18:39] ok     python3 tests/block_duty.py (26s)
  [11:18:39] start  python3 tests/boost_duration.py
  [11:18:40] ok     python3 tests/boost_duration.py (1s)
  [11:18:40] start  python3 tests/doc_claims.py
--- mutation_table
log tail:
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:661 CLAMP_DROP: return min(self.buffer_max_temp, self.pump_max_outlet_c or self.buffer_m
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:661 RETURN_DEL: return min(self.buffer_max_temp, self.pump_max_outlet_c or self.buffer_m
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:2237 RETURN_DEL: return float(combi_net_floored_kw(store, temp, charge - draw - refused, 
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:2246 GUARD_OFF: if ceiling is None or not heat_kw > 0.0:
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:2248 CLAMP_DROP*3: return min(heat_kw, max(ceiling - temp, 0.0) * store.capacity_kwh_per_c 
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:2248 RETURN_DEL: return min(heat_kw, max(ceiling - temp, 0.0) * store.capacity_kwh_per_c 
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:3697 GUARD_OFF: if self.params.pump_max_outlet_c is not None:  # the pump never lifts th
    ADDED UNPINNED custom_components/heatpump_optimizer/valve_store.py:191 CLAMP_DROP: per_hour = max(dt_hours, 1e-6)
    ADDED UNPINNED custom_components/heatpump_optimizer/valve_store.py:192 CLAMP_DROP: dT_cap = np.maximum(0.0, p.buffer_max_temp - T_buf) / per_hour
    ADDED UNPINNED custom_components/heatpump_optimizer/valve_store.py:193 GUARD_OFF: if p.pump_max_outlet_c is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/valve_store.py:195 CLAMP_DROP*2: dT_cap = np.minimum(dT_cap, np.maximum(dT_buf - kept_kw / c_buf, (p.pump
    ADDED UNPINNED custom_components/heatpump_optimizer/valve_store.py:196 CLAMP_DROP*2: return np.minimum(dT_buf, dT_cap), np.maximum(0.0, dT_buf - dT_cap) * c_
    ADDED UNPINNED custom_components/heatpump_optimizer/valve_store.py:196 RETURN_DEL: return np.minimum(dT_buf, dT_cap), np.maximum(0.0, dT_buf - dT_cap) * c_
    ADDED UNPINNED custom_components/heatpump_optimizer/valve_store.py:355 RETURN_DEL: return q_emitted, dT_buf, refused, source_kw
    ADDED UNPINNED custom_components/heatpump_optimizer/valve_store.py:410 CLAMP_DROP: min(t, p.buffer_charge_max_c) for _, top, zone in circuits for t in (top
    ADDED UNPINNED custom_components/heatpump_optimizer/valve_store.py:423 RETURN_DEL: return _circuit_draw(circuits, model.params.buffer_charge_max_c)
    ADDED UNPINNED custom_components/heatpump_optimizer/valve_store.py:444 CLAMP_DROP*2: t_rad, t_floor = min(top_rad, p.buffer_charge_max_c), min(top_floor, p.b
MUTATION TABLE REFUSED -- 559 unpinned site(s) against 539 at the ratchet base 744e9a7735ba788ef6ce750e2d32f242361a0a5b, 22 of them added by this diff. A new guard, clamp, removable return, doubled constant or comparison bound left the tree without a recorded disposition; record it under killed_by or survivor_triage and the count falls back. `python3 tests/mutation_table.py --pin-killed --base main` records every one a driver kills.
    custom_components/heatpump_optimizer/__init__.py:155 GUARD_OFF: if payload is None or stamped_at is None:
    custom_components/heatpump_optimizer/__init__.py:164 CMP_BOUND: if age_min > interval_minutes:
    custom_components/heatpump_optimizer/accuracy.py:124 GUARD_OFF: if not raw:
    custom_components/heatpump_optimizer/accuracy.py:161 CONST: LEAD_SIGMA_ALPHA = 0.05
    custom_components/heatpump_optimizer/accuracy.py:253 GUARD_OFF: if not np.isfinite(predicted_temp):
    custom_components/heatpump_optimizer/accuracy.py:276 GUARD_OFF: if not np.isfinite(actual_temp):
    custom_components/heatpump_optimizer/accuracy.py:284 GUARD_OFF: if not np.isfinite(predicted):
    custom_components/heatpump_optimizer/accuracy.py:290 CMP_BOUND: if age_h <= window:
    custom_components/heatpump_optimizer/accuracy.py:344 CMP_BOUND: or distance < best[0] - 1e-12
    custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    custom_components/heatpump_optimizer/accuracy.py:386 CMP_BOUND: usable = pred > 0.05
    custom_components/heatpump_optimizer/accuracy.py:394 GUARD_OFF: if pred.size == 0:
    custom_components/heatpump_optimizer/accuracy.py:398 CMP_BOUND: if abs(total_act) < 1e-6:
    custom_components/heatpump_optimizer/accuracy.py:439 CMP_BOUND: if self.lead_counts.get(lead, 0) > 0
    custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    custom_components/heatpump_optimizer/away.py:40 GUARD_OFF: if TYPE_CHECKING:
    custom_components/heatpump_optimizer/away.py:61 CONST: RECOVERY_MARGIN_HOURS = 1.0
    custom_components/heatpump_optimizer/away.py:64 CONST: MAX_RECOVERY_HOURS = 24.0
--- stress
91:  FAIL no scenario exceeds its own recorded cost by the budget factor  [winter_extreme/2z/space at 221.3x its reference vs its own budget 190.2x (recorded 63.4x x 3); confirmed at median 198.0x over 3 re-solves (min 173.4x, max 201.9x); winter/tariff+cycle at 245.0x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 209.5x over 3 re-solves (min 196.3x, max 272.8x); winter/tariff+pv+cycle at 272.7x its reference vs its own budget 212.0x (recorded 70.7x x 3); confirmed at median 220.0x over 3 re-solves (min 210.5x, max 278.5x); light_new/winter at 95.9x its reference vs its own budget 55.0x (recorded 18.3x x 3); confirmed at median 63.6x over 3 re-solves (min 60.4x, max 74.8x)]
92-  ok   no scenario got dramatically cheaper without a re-record
93-  kernel doubt band: re-solved 3 scenario(s) 3x on both trees in 83.7 s (a worktree of origin/main); winter/1z/space/pin-off median 83 ms against 68 ms; winter/tariff median 3494 ms against 4819 ms; winter_extreme/2z/space median 5641 ms against 4898 ms
94-  ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
--
150:  FAIL the production-call check covers at least 15 of 20 families  [5 covered; re-planned: light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, winter/pv, winter/pv+cycle, winter/tariff+cycle, winter/tariff+pv+cycle]
151-  warm production calls: 5 of 20 family members judged; re-planned: ['light_new/shoulder', 'shoulder/cycle', 'summer/1z/dhw', 'summer/1z/dhw/fuse-cap', 'summer/1z/space', 'summer/1z/space/valve', 'summer/2z/dhw', 'summer/2z/dhw/pin-off', 'summer/2z/space', 'summer/2z/space/valve-direct-slab', 'summer/2z/space/wood-two-tank', 'winter/pv', 'winter/pv+cycle', 'winter/tariff+cycle', 'winter/tariff+pv+cycle']; new on this branch: []
152-  ok   the warm production-call meter counted every scenario on both trees
153-  ok   no warm scenario's production calls grew past what its work counts vouch for
154:  FAIL the warm production-call check covers at least 15 of 20 families  [5 covered; re-planned: light_new/shoulder, shoulder/cycle, summer/1z/dhw, summer/1z/dhw/fuse-cap, summer/1z/space, summer/1z/space/valve, summer/2z/dhw, summer/2z/dhw/pin-off, summer/2z/space, summer/2z/space/valve-direct-slab, summer/2z/space/wood-two-tank, winter/pv, winter/pv+cycle, winter/tariff+cycle, winter/tariff+pv+cycle]
155-  ok   no warm scenario's solver evaluations grew past SCENARIO_WORK_FACTOR
156-  ok   no warm scenario's simulate steps grew past SCENARIO_WORK_FACTOR
157:  FAIL the warm solver-work check covers at least 15 of 20 families  [5 covered; re-planned: light_new/shoulder (objective 2652.293391 here vs 1131.655897 at the baseline; 390 evaluations vs 366), shoulder/cycle (objective 14.53906881 here vs 14.69552916 at the baseline; 1382 evaluations vs 1528), summer/1z/dhw (objective 13957.03508 here vs 6437.293437 at the baseline; 74 evaluations vs 66), summer/1z/dhw/fuse-cap (objective 13957.10163 here vs 6437.359986 at the baseline; 72 evaluations vs 66), summer/1z/space (objective 13955.36181 here vs 6435.620174 at the baseline; 50 evaluations vs 48), summer/1z/space/valve (objective 19690.91763 here vs 9179.34775 at the baseline; 40 evaluations vs 42), summer/2z/dhw (objective 24033.13326 here vs 10599.64082 at the baseline; 46 evaluations vs 46), summer/2z/dhw/pin-off (objective 24033.13326 here vs 10599.64082 at the baseline; 46 evaluations vs 46), summer/2z/space (objective 24031.46 here vs 10597.96756 at the baseline; 46 evaluations vs 46), summer/2z/space/valve-direct-slab (objective 32600.40943 here vs 14579.90138 at the baseline; 110 evaluations vs 102), summer/2z/space/wood-two-tank (objective 49610.81424 here vs 22573.29223 at the baseline; 58 evaluations vs 50), winter/pv (objective 87.50311792 here vs 87.77636461 at the baseline; 1916 evaluations vs 1648), winter/pv+cycle (objective 92.2550607 here vs 91.20365716 at the baseline; 2164 evaluations vs 2322), winter/tariff+cycle (objective 155.1664943 here vs 155.2058754 at the baseline; 2466 evaluations vs 1884), winter/tariff+pv+cycle (objective 155.1664943 here vs 155.2058754 at the baseline; 2466 evaluations vs 1884)]
158:  FAIL the solver-work check still covers most of the sweep  [only 14 of 54 scenarios are judged, against a floor of 40: 40 were re-planned by this branch and 0 have no baseline solve (each printed above with both objectives). Those are properties of this diff, not of the runner -- the baseline solved the same scenarios on this same machine minutes ago -- so the golden drift gate is where a deliberate one is claimed, and this floor is the statement that so many of them leave the work check covering less than most of the sweep -- a statement about THIS DIFF, the same population tests/env_drift.py already makes a branch claim about. There is no environment variable that reaches this floor any more (#387 ruling, comment 5541519696): a branch that re-plans this much on purpose says so in its PR body -- how many plans moved and why -- the way a moved fixture is claimed, rather than reaching for a variable that no longer exists]
159-  ok   the solver-work floor is a literal, not an environment override
160-  ok   the room history at 32 rooms by 672 rows stores under 0.5 MB at indent 2 and holds under 8 MB
161-  ok   its report costs less than one reference solve
--
247:  FAIL shoulder: cheaper than holding the setpoint  [4.76 vs 3.96]
248-  ok   a flat price curve produces no fictitious saving
249-  ok   a flat price curve still respects comfort
250-  ok   a wider price spread yields a larger saving
log tail:
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 198.1 s of solver CPU against 2.6 s of reference CPU = 76.56x; same-host sweep CPU: 198.1 s vs baseline 143.6 s = 1.3799x over 54 scenario(s); factor is 1.414x (reference ratio 76.56x vs fallback 68.54x)
  ok   the sweep as a whole costs what it has always cost, relative to this machine
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.17x (352x x 1.1 wobble), sweep budget 0.90x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  FAIL shoulder: cheaper than holding the setpoint  [4.76 vs 3.96]
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

6 of 136 STRESS CHECKS FAILED
--- derive_closures
log tail:
  [14:37:16] done   tests/card_drift.mjs (exit 0)
  [14:37:16] record tests/class_ratchet.py 
  [14:39:28] done   tests/features_model.py (exit 0)
  [14:39:28] record tests/config_flow_steps.py 
  [14:39:40] done   tests/class_ratchet.py (exit 0)
  [14:39:40] record tests/backtest.py 
  [14:40:14] done   tests/config_flow_steps.py (exit 0)
  [14:40:14] record tests/features_inputs.py 
  [14:41:39] done   tests/backtest.py (exit 0)
  [14:41:39] record tests/validate.py 
  [14:41:42] done   tests/features_inputs.py (exit 0)
  [14:41:42] record tests/layout.py 
  [14:42:13] done   tests/layout.py (exit 0)
  [14:42:13] record tests/boost_duration.py 
  [14:42:15] done   tests/boost_duration.py (exit 0)
  [14:42:15] record tests/wood_advisor.py 
  [14:42:17] done   tests/wood_advisor.py (exit 0)
  [14:42:17] record tests/frontend.py 
  [14:42:17] done   tests/frontend.py (exit 0)
  [14:42:34] done   tests/validate.py (exit 0)
  [14:42:34] record tests/features_actuation.py 
  [14:42:44] done   tests/features_actuation.py (exit 0)
  [14:42:44] record tests/assistant.py 
  [14:42:49] done   tests/assistant.py (exit 0)
  [14:42:49] record tests/features_dhw.py 
  [14:42:51] done   tests/features_dhw.py (exit 0)
  [14:42:51] record tests/features_cycle.py 
  [14:42:54] done   tests/features_cycle.py (exit 0)
  [14:42:54] record tests/typing_ruler.py 
  [14:43:34] done   tests/typing_ruler.py (exit 0)
  [14:43:34] record tests/md_tables.mjs 
  [14:43:34] done   tests/md_tables.mjs (exit 0)

closure: these scripts failed while being recorded, so their
closure is only what they reached before stopping:
  tests/stress.py (exit 1) -- see the run output
Fix them, or record and merge in two steps if you have checked
that the run still exercised every import and every file read:
  ./tests/derive_closures.sh --record-only --out-dir D
  python3 tests/closure.py merge --in-dir D --partial --allow-failures
VERDICT: FAIL
