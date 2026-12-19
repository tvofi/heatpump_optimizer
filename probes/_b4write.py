import json, os
P = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(os.path.join(P, "batch4.json")))
EQ = os.path.join(P, "batch4_equiv_checks.py")
EQC = f"cd <wt> && OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 {EQ}"
TP = os.path.join(P, "tariff_1262_CMP_BOUND.py")
NA = "n/a (equivalent)"
def eqrow(reason, check=None, reading=None, sh="none possible (equivalent through every production ingress)"):
    return dict(verdict="equivalent", reason=reason, probe=EQ if check else None, probe_command=EQC if check else None,
                orig_reading=reading, mutant_reading=reading, null_reading=None,
                should_have_failed=sh, slow_script_coverage=NA, consequence="none", severity=None)
V = {}
V[(286, "            if not np.isfinite(value) or value <= POSITIVE_PARAM_FLOOR:")] = eqrow(
    "Differs only at value == POSITIVE_PARAM_FLOOR exactly (0.01, a float: const.py:848). The mutant then assigns POSITIVE_PARAM_FLOOR, which equals value; setattr writes the same float either way (thermal_model.py:286-288).",
    sh="none possible (equivalent)")
V[(2730, "    if e < 1e-9:")] = eqrow(
    "Differs only at e == 1e-9 exactly. e = rh*svp(room); the sole production caller (coordinator.py:8953) passes rh in (0,100] (gate at coordinator.py:8921) and a finite live room temperature, so e <= 1e-9 needs svp <= 1e-7, i.e. a room near -142 C. Even there the mutant returns the dew-point floor of 1.25e-9 hPa (about -137 C, so a floor below -100 C), which _mold_floor_series then min()s with the comfort target: no floor either way.")
V[(2949, "    if base_u < 1e-6 or capacity <= 1e-6:")] = eqrow(
    "Differs only at base_u == 1e-6 exactly. base_u is heat_loss_coefficient or upper_floor_heat_loss (fabric_learning.py:109-111) or lower_floor_heat_loss*house scale (coordinator.py:5880). Config ranges floor these at 0.01 / 0.001 kW/C (config_flow.py:621,639), the service at POSITIVE_PARAM_FLOOR 0.01 (services.py:385-386), and the scale is clipped to >= HOUSE_HEAT_LOSS_SCALE_MIN 0.3 (coordinator.py:5505), so base_u >= 3e-4. At the function interface the mutant would return a trust-region step instead of None.")
V[(2949, "    if base_u <= 1e-6 or capacity < 1e-6:")] = eqrow(
    "Differs only at capacity == 1e-6 exactly. capacity is room/upper/lower thermal mass (fabric_learning.py:110-111, coordinator.py:5881), floored at THERMAL_MASS_FLOOR 0.1 by ThermalParameters.clamp (thermal_model.py:259-271) on every construction and service write. Unreachable.")
V[(3535, "        if to_temp > from_temp:")] = eqrow(
    "Differs only at to_temp == from_temp. The mutant then reaches hot == cold: hot <= 0 returns 0.0; cold <= 0 cannot hold with hot > 0; ua <= 0 would return 168 but ua = clip(rate, 0.05, ...)*C/dT > 0 for every positive volume (thermal_model.py:800-808; volume >= 50 L in config_flow.py:1722, > 0.01 via services.py:598; the combi UA comes from bounded cooling-rate bounds); else (C/ua)*log(1) = 0.0 -> clip 0.0. Sole caller dhw_hold_hours passes top >= floor+1 (thermal_model.py:3517-3518) anyway. Spot-check over volumes 50-1500 L and rates 0-5 C/h on a 16x16 temperature grid: identical.",
    check=True, reading="RESULT 3535cmp EQUAL= True  3535guard EQUAL= True  3546 EQUAL= True  (ua>0 over vol 50-1500 L, rate 0-5; last ua 0.20879999999999999 )")
V[(3892, "            if dT_buf >= dT_cap:")] = eqrow(
    "Differs only at dT_buf == dT_cap. The mutant then writes _step_buffer_refused = (dT_buf - dT_cap)*C_buf = 0.0, the value thermal_model.py:3881 already set, and dT_buf = dT_cap, the value it already holds.",
    sh="none possible (equivalent)")
V[(2703, "    ln = math.log((vapor_pressure_hpa) / 6.112)")] = eqrow(
    "Sole caller is mold_safe_room_floor (thermal_model.py:2732), which has already returned for e <= 1e-9 (:2730) and passes e / max(surface_rh_limit, 0.05); the only production limit is MOLD_SURFACE_RH_LIMIT 0.8 (const.py:1323, coordinator.py:8954), so the argument is > 1.25e-9 and the max(., 1e-9) clamp never binds. NaN propagates identically (max(nan, 1e-9) is nan).")
V[(2779, "    if hp_temp >= flow_set:")] = eqrow(
    "Differs only at hp_temp == flow_set with wood_temp < flow_set. The mutant's region 2 gives f_w = 0/(hp - wood) = 0.0 -> 0.0; region 3 gives hotter = 0 (wood < hp) and hp_share_of_deficiency = 0/(0 + wood_def) = 0.0 -> 0.0. The law was made continuous at that point on purpose (thermal_model.py:2784-2787, #927). Spot-check of 2000 random points on the boundary: bitwise identical.",
    check=True, reading="RESULT 2779 wood_share(hp==flow) bitwise EQUAL= True", sh="none possible (equivalent)")
V[(3535, "        if False:")] = eqrow(
    "With the guard gone, to_temp >= from_temp falls through: hot <= 0 -> 0.0; cold > hot > 0 gives (C/ua)*log(hot/cold) <= 0 -> clip 0.0; the only arm that would differ is ua <= 0 -> 168, and ua > 0 on every reachable store (see the :3535 CMP_BOUND row: rate clipped >= 0.05 C/h, volume > 0). Sole caller passes top >= floor + 1 (thermal_model.py:3517-3518). Spot-check over the 16x16 grid including to >= from: identical.",
    check=True, reading="RESULT 3535cmp EQUAL= True  3535guard EQUAL= True  3546 EQUAL= True  (ua>0 over vol 50-1500 L, rate 0-5; last ua 0.20879999999999999 )")
V[(4002, "            if False:")] = eqrow(
    "With n_sub == 1 the loop (thermal_model.py:4009-4023) makes the same single _simulate_step_two_zone call with dt_hours/1 (exact) and the same arguments, then writes the three step ledgers as refused/1, wood_refused/1 and source_kw/1, the values the call itself set. One call either way, so stress.py's per-step call count is unchanged too. Spot-check on a two-zone step at three powers: identical state and ledgers.",
    check=True, reading="RESULT 4002 simulate_step two-zone n_sub==1 EQUAL= True (20.963003645833332, 22.9935)", sh="none possible (equivalent)")
V[(2379, "        if drawn > delivered >= 0.0:")] = eqrow(
    "Differs only at delivered == 0 with drawn > 0. The mutant multiplies q_rad_from_buf and q_floor_from_buf by 0/drawn = 0.0; both are emitter_delivery()*emitter_factor >= 0 and finite (thermal_model.py:2321-2336), so they become 0.0, exactly what the original's elif (:2383-2385) assigns. delivered = wood_draw + hp_draw is >= 0 by construction (:2373-2378). Different text from batch3's :2379 mutant (that one was `drawn >= delivered > 0.0`), same verdict.",
    sh="none possible (equivalent)")
V[(2728, "    rh = (max(indoor_rh_percent, 0.0)) / 100.0")] = eqrow(
    "Differs only for indoor_rh_percent > 100. The sole production caller passes _indoor_humidity_value(), which returns None unless 0 < value <= 100 (coordinator.py:8921), and None skips the call (:8947-8948). At the function interface the mutant gives rh > 1 and a higher floor.")
V[(2828, "    m = (margin)")] = eqrow(
    "The sole caller _valve_two_zone_batch (thermal_model.py:2434) passes no margin, so margin is always WOOD_TANK_MIN_MARGIN = 2.0 (const.py:391) and max(2.0, 1e-6) == 2.0. The scalar twin wood_share keeps its own clamp (:2788).")
V[(2956, "    if False:")] = eqrow(
    "target is non-finite only if an input is non-finite or the divisions overflow. Both callers gate first: residual finite (coordinator.py:5743, :5872) and |residual| <= HOUSE_LOSS_MAX_RESIDUAL (:1727), delta_t >= HOUSE_LOSS_MIN_DELTA 6.0 (:5725, :5866), dt_h in [0.15 h, max] (:5673), base_u >= 3e-4 and capacity >= 0.1 (see the :2949 rows), current clipped to the scale/ratio bounds (:5505, :5511). With those, target is finite. At the function interface a NaN residual returns (nan, nan) instead of None.")
V[(2728, "    rh = min((indoor_rh_percent), 100.0) / 100.0")] = eqrow(
    "Differs only for indoor_rh_percent < 0, where the mutant's rh < 0 gives e < 0 <= 1e-9 and the same -100.0 the original's rh = 0 -> e = 0 returns (thermal_model.py:2729-2731). -inf and NaN also agree (NaN passes both min/max forms unchanged). Equivalent at the function interface too.",
    sh="none possible (equivalent)")
V[(2874, "    if False:")] = eqrow(
    "Differs only for draw_kw < 0 (at 0.0 the formula gives (0.0, 0.0), the same pair). Both callers pass draws built as dhw_draw_power * pattern[h] (thermal_model.py:3486-3496, dhw_planner.py:879, thermal_model.py:4680-4689): dhw_draw_power is >= 0 (max(delta_t, 0), consumption >= 50 L/day: thermal_model.py:858-866, config_flow.py:1723) and the pattern is clipped to [DHW_PROFILE_MIN_INTENSITY, MAX] (dhw_learning.py:451-454) or window-masked to 0. Never negative.")
V[(3284, "        if not flow_temp >= ref:")] = eqrow(
    "Differs only at flow_temp == ref. carnot_ratio (cop_law.py:180-185) then computes carnot_flow and carnot_ref from identical expressions on identical values, so the ratio is exactly 1.0 and max(CARNOT_RATIO_FLOOR 0.25, 1.0) = 1.0, the original's return. Spot-check at 51 outdoor temperatures: both 1.0.",
    check=True, reading="RESULT 3284 flow_lift_factor(flow==ref) EQUAL(both 1.0)= True", sh="none possible (equivalent)")
V[(3546, "        if cold <= 0.0 or ua < 0.0:")] = eqrow(
    "Differs only at ua == 0 exactly, which no reachable store has: the DHW UA is clip(rate, 0.05, max)*volume*c/dT (thermal_model.py:800-808) with volume >= 50 L (config_flow.py:1722) or > 0.01 L (services.py:598), and the combi UA comes from buffer_cooling_rate_bounds. (A directly built ThermalParameters(dhw_tank_volume=0) would make the mutant raise ZeroDivisionError, but no ingress produces one.) Spot-check over 50-1500 L and rates 0-5 C/h: identical.",
    check=True, reading="RESULT 3535cmp EQUAL= True  3535guard EQUAL= True  3546 EQUAL= True  (ua>0 over vol 50-1500 L, rate 0-5; last ua 0.20879999999999999 )")
V[(1262, "    above = np.flatnonzero(np.any(excess >= 0, axis=1))")] = dict(
    verdict="distinguishable",
    reason="Under the hard hinge (hinge_kw None) excess = max(0, w - threshold) is >= 0 everywhere, so the mutant sends every row to the top-k arm. On an all-zero row that still yields 0.0 (the smooth batch returns 0 for rows with nothing positive, tariff.py:840-842). On a row with a NaN window and nothing above the threshold, the original returns 0.0, the scalar twin's answer (_peak_excess returns None, tariff.py:971-972, so peak_cost_smooth is 0.0). The mutant returns NaN, because np.max of the row is NaN. That breaks the batch==scalar parity the docstring states (tariff.py:1240-1248). Production reach: the only caller is optimizer.py:4475 (capacity_batch). Its baseline is max(0.0, house - hp), never NaN (coordinator.py:9514), and the solver's candidate matrices are finite, so no live solve is known to feed a NaN window. The difference is interface-level. The extra top-k rows for under-threshold plans are also an internal CPU cost only (rows entering the top-k: 2 -> 6 in the probe).",
    probe=TP,
    probe_command=f"cd <wt> && OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 {TP}",
    orig_reading="RESULT orig.batch_A=np.float64(0.0) scalar_A=0.0 parity_A=True; RESULT orig.batch_B=np.float64(0.0) batch_C=np.float64(nan) topk_rows_entered=2",
    mutant_reading="RESULT mutant.batch_A=np.float64(nan) scalar_A=0.0 parity_A=False; RESULT mutant.batch_B=np.float64(0.0) batch_C=np.float64(nan) topk_rows_entered=6",
    null_reading="RESULT null.batch_A=np.float64(0.0) scalar_A=0.0 parity_A=True; RESULT null.batch_B=np.float64(0.0) batch_C=np.float64(nan) topk_rows_entered=2",
    should_have_failed="tests/features.py:18981 ('a plan with nothing above the threshold is charged exactly 0.0, even with a non-finite window in it, on both rules') pins only peak_cost and peak_cost_smooth on _bo_nan. Adding peak_cost_batch(_bo_nan[None, :], ...) to that list would kill the mutant: it reads [nan] where 0.0 is pinned. The parity grid at features.py:74363 says its NaN row is a detector 'for ... the guard', but that row (_f25_nanrow, uniform(1,4)+1.5 base against a 3 kW threshold, :74249-74256) is chargeable, so both arms give NaN there.",
    slow_script_coverage="Plausibly NOT killed. features.py:8031 (#948 grid) has no NaN row. features.py:19008 (day labels) uses finite rows. features.py:74363 (R9-F2.5 parity) has a NaN row, but it is chargeable, so batch and scalar are NaN in both arms. features_plan.py:3444 (_hz_rows) has no NaN. features.py:18981 covers the exact case but not the batch twin. Its all-zero and never-above rows give 0.0 in both arms (probe row B).",
    consequence="Interface-level only: peak_cost_batch returns NaN instead of 0.0 for a plan below the threshold that carries a non-finite window, so the batch objective would disagree with peak_cost_smooth on that row. No current production path is known to feed such a row (finite candidates, sanitised baseline). If one ever did, the solver's batched objective for that candidate would be NaN instead of 0.",
    severity="low")
rows = []
KEYS = ["anchor", "line", "new", "verdict", "reason", "probe", "probe_command", "orig_reading", "mutant_reading",
        "null_reading", "should_have_failed", "slow_script_coverage", "consequence", "severity"]
for m in src:
    v = V[(m["line"], m["new"])]
    r = dict(anchor=m["anchor"], line=m["line"], new=m["new"], **v)
    rows.append({k: r.get(k) for k in KEYS})
with open(os.path.join(P, "batch4_verdicts.jsonl"), "w") as fh:
    for r in rows:
        fh.write(json.dumps(r) + "\n")
print(len(rows), "rows;", sum(r["verdict"] == "distinguishable" for r in rows), "distinguishable")
