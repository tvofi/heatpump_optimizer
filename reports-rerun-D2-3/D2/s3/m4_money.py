"""D2.M4 money-scale invariance and signed prices: the same day in another currency, and a day priced below zero.

Metrics: breach_kh = sum(max(0, min_temp - room)) * dt over the published room trajectory (K h), at every money
input (price, start price, peak price, export) times k; cost_ratio = predicted_cost(k) / k / predicted_cost(1);
neg_T = the objective's end_heat term where the refill price is below zero (currency; a cold end must not be paid).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3/m4_money.py [--scale|--signed|--clamped] [--perturb]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, linux x86-64. Key: delivered temperatures and cost.
--perturb scales comfort_weight by k as well (--scale: breach and cost return to the k=1 plan), or floors
_refill_price at 0 (--signed: neg_T goes to zero), or scales CLAMPED_DEFAULT_START_PRICE by k (--clamped).
k: 0.1 is about EUR, 20 JPY/ISK, 50 HUF, by production's own currency.money_scale and SEK prices.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from dataclasses import replace
from heatpump_optimizer.currency import money_scale
PERT = "--perturb" in sys.argv
CLAMP0 = O.CLAMPED_DEFAULT_START_PRICE
SHAPES = ["flat", "shoulder", "summer_negative", "summer_typical", "winter_extreme", "winter_moderate", "winter_narrow", "winter_typical"]


def inputs(b, prices):
    return G.solve_inputs(initial_state=b["state"], prices=prices, outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
                          precipitation=b["rain"], solar_radiation=b["solar"], start_time=G.START)


def run(shape, wx, two, k, clamp=False):
    b = G.make(two_zone=two, price_profile=shape, weather_profile=wx)
    o = b["optimizer"]
    o.config = replace(o.config, cycling_cost=o.config.cycling_cost * k)
    if PERT:
        o.config = replace(o.config, comfort_weight=o.config.comfort_weight * k)
    if clamp:  # the clamped install's own default start price, comfort and cycling already scaled out
        o.config = replace(o.config, clamp_planned_levels=True, cycling_cost=0.0, comfort_weight=5.0 * k)
        if PERT:
            O.CLAMPED_DEFAULT_START_PRICE = CLAMP0 * k
    r = o.optimize(inputs=inputs(b, b["prices"] * k))
    air = [np.array(r.upper_temp_trajectory), np.array(r.lower_temp_trajectory)] if two else [np.array(r.room_temp_trajectory)]
    lo = o._build_comfort_bounds(*(lambda c: (c[1], len(b["prices"]), None, None, c[0]))(O._step_clock(G.START, len(b["prices"]), 0.25)))[1]
    n = len(b["prices"])
    breach = max(float(np.sum(np.maximum(0, lo - a[1:n + 1])) * 0.25) for a in air)
    return r, breach, min(float((a[1:n + 1] - lo).min()) for a in air), np.mean(air[0])


if "--clamped" in sys.argv:
    print("CLAMPED_DEFAULT_START_PRICE", CLAMP0, "DEFAULT_CYCLING_COST", O.DEFAULT_CYCLING_COST)
    rat = {0.1: [], 20.0: []}
    for shape in SHAPES:
        base = None
        for k in (1.0, 0.1, 20.0):
            r, br, _, mean = run(shape, "winter_mild", False, k, True)
            st = r.compressor_starts
            c = r.predicted_cost / k
            base = base or (st, c)
            print(f"CELL clamped {shape} k={k:g} starts={st} cost/k={c:.3f} ratio={c / base[1]:.4f} mean={mean:.2f}", flush=True)
            if k in rat:
                rat[k].append((st - base[0], c / base[1]))
    for k, v in rat.items():
        print(f"RESULT clamped_starts_delta_k{k:g}={sum(x[0] for x in v)} starts over {len(v)} days\nRESULT clamped_cost_ratio_k{k:g}=[{min(x[1] for x in v):.4f},{max(x[1] for x in v):.4f}] ratio")
    footer(); sys.exit(0)
if "--signed" not in sys.argv:
    print("money_scale", {c: money_scale(c) for c in ("SEK", "EUR", "JPY", "ISK", "HUF", "KRW")})
    from harness import FakeHass, FakeEntry
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    import profiles
    for cur in ("SEK", "EUR", "JPY"):
        hass = FakeHass(); hass.config.currency = cur
        c = HeatPumpOptimizerCoordinator(hass, FakeEntry(data={**profiles.house(), "tibber_token": "x", "weather_entity": "weather.home"}))
        print(f"RESULT coordinator_comfort_weight_{cur}={c._comfort_weight():g} weight (solver config {c._opt_config.comfort_weight:g})")
    big, small = [], []
    for shape in SHAPES:
        for two in (False, True):
            base = None
            for k in (1.0, 0.1, 20.0, 50.0):
                r, br, marg, mean = run(shape, "winter_cold", two, k)
                c = r.predicted_cost / k
                if base is None:
                    base = (c, br, mean)
                print(f"CELL {shape} two={int(two)} k={k:g} cost/k={c:.3f} ratio={c / base[0]:.4f} breach_kh={br:.3f} margin={marg:.2f} mean={mean:.2f} saving%={r.savings_percentage if r.savings_percentage is None else round(r.savings_percentage,1)}", flush=True)
                if k == 20.0:
                    big.append((br - base[1], marg))
                if k == 0.1:
                    small.append(c / base[0])
    b = sorted(x[0] for x in big)
    print(f"RESULT added_breach_kh_k20_max={b[-1]:.3f} K*h")
    print(f"RESULT added_breach_kh_k20_min={b[0]:.3f} K*h")
    print(f"RESULT added_breach_kh_k20_mean_drop_top={np.mean(b[:-1]):.3f} K*h")
    print(f"RESULT worst_margin_k20={min(x[1] for x in big):.3f} K")
    s = sorted(small)
    print(f"RESULT cost_ratio_k0.1_min={s[0]:.4f} ratio\nRESULT cost_ratio_k0.1_max={s[-1]:.4f} ratio\nRESULT cost_ratio_k0.1_mean_drop_top={np.mean(s[:-1]):.4f} ratio")
if "--scale" not in sys.argv:
    if PERT:
        _r = O._refill_price
        O._refill_price = lambda p: max(0.0, _r(p))
    paid = []
    for wx in ("shoulder", "winter_mild", "summer_cool"):
        for two in (False, True):
            for hours in (0, 4, 8, 10):
                b = G.make(two_zone=two, price_profile="shoulder", weather_profile=wx)
                h = np.arange(96) / 4 + G.START.hour + G.START.minute / 60
                p = np.array(b["prices"])
                p[(h % 24 >= 8) & (h % 24 < 8 + hours)] = -0.12
                rec = solve(b["optimizer"], inputs(b, p))
                _, hh, objs, end, _ = adopted(rec)
                sc = []
                r = rec.result
                objs[1](np.array(r.power_schedule), np.array(r.dhw_power_schedule), None, None, sc)
                T = sc[0].terms[("end_heat", "")]
                print(f"CELL {wx} two={int(two)} neg_h={hours} refill={O._refill_price(p):.3f} T={T:.3f} end_room={end.room_temperature:.2f} "
                      f"end_slab={end.slab_temperature:.2f} cost={r.predicted_cost:.3f} base={r.baseline_cost:.3f} def={r.deferred_energy_cost:.3f} sav={r.predicted_savings:.3f}", flush=True)
                paid.append(min(T, 0.0))
    # all-zero and all-negative days: the bill identity and no crash
    for nm, v in (("zero", 0.0), ("allneg", -0.2)):
        b = G.make(weather_profile="shoulder")
        r = b["optimizer"].optimize(inputs=inputs(b, np.full(96, v)))
        tot = np.array(r.power_schedule) + np.array(r.dhw_power_schedule)
        print(f"CELL {nm} status={r.status} kwh={tot.sum() * .25:.2f} residual={abs(r.predicted_cost - v * tot.sum() * .25):.2e} maxroom={max(r.room_temp_trajectory):.2f} pct={r.savings_percentage}")
    print(f"RESULT neg_T_min={min(paid):.3f} currency\nRESULT neg_T_cells={sum(x < -1e-6 for x in paid)} of {len(paid)}")
footer()
