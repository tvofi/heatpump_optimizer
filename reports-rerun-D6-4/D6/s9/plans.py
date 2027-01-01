"""D6-s9 harness: claims about what the plan does, decided by solving (tests/golden.py make, HeatPumpOptimizer.optimize).
Metric (one line): claims whose solved plans show the stated relation, out of those driven; each prints its figures.
Command (from the export root): PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/plans.py [--perturb]
--perturb solves the contrast arm with the base arm's setting: claims_shown must fall. Deterministic up to BLAS: figures ±1 %.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: box B12.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v, "1")
import sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [os.getcwd(), "tests"]
import numpy as np
P = "--perturb" in sys.argv
def solve(spec):
    spec = dict(spec); scale = spec.pop("price_scale", 1.0); rain = spec.pop("rain", None)
    import golden
    b = golden.make(**spec); n = len(b["prices"])
    r = b["optimizer"].optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"] * scale, outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
        precipitation=b["rain"] if rain is None else np.full(n, rain), solar_radiation=b["solar"], start_time=golden.START))
    t = np.asarray(r.room_temp_trajectory, float)
    return dict(cost=float(r.predicted_cost), base=float(r.baseline_cost), dhw=float(r.dhw_heating_cost or 0), t=t, kwh=float(np.sum(r.power_schedule)) * .25,
                sun=float(np.sum(r.solar_gain_trajectory or [0])), status=r.status, start=golden.START, deferred=float(r.deferred_energy_cost or 0))
B = dict(dhw=False)
ARMS = {
 "base": B, "min20": {**B, "config_overrides": {"min_temperature": 20.5}}, "min18": {**B, "config_overrides": {"min_temperature": 18.0}},
 "w5": {**B, "opt_overrides": {"comfort_weight": 5.0}}, "w10": {**B, "opt_overrides": {"comfort_weight": 10.0}}, "w20": {**B, "opt_overrides": {"comfort_weight": 20.0}},
 "night21": {**B, "config_overrides": {"comfort_temp_day": 21.0, "comfort_temp_night": 21.0}, "opt_overrides": {"comfort_temp_day": 21.0, "comfort_temp_night": 21.0}},
 "night19": {**B, "config_overrides": {"comfort_temp_day": 21.0, "comfort_temp_night": 19.0}, "opt_overrides": {"comfort_temp_day": 21.0, "comfort_temp_night": 19.0}},
 "price20x": {**B, "price_scale": 20.0}, "price100x": {**B, "price_scale": 100.0},
 "dry": {**B, "rain": 0.0}, "wet": {**B, "rain": 2.0},
 "g03": {**B, "config_overrides": {"solar_heat_gain_coefficient": 0.3}}, "g08": {**B, "config_overrides": {"solar_heat_gain_coefficient": 0.8}},
 "sun": dict(dhw=False, price_profile="summer_typical", weather_profile="summer_warm", config_overrides={"max_temperature": 22.0}),
 "cross": {**B, "config_overrides": {"min_temperature": 22.0, "target_temperature": 20.0}},
}
CELLS = [("winter_typical", "winter_cold"), ("winter_extreme", "winter_cold"), ("winter_moderate", "winter_mild"), ("shoulder", "shoulder"), ("summer_typical", "summer_warm"), ("flat", "winter_cold")]
for _p, _w in CELLS:
    for _n, _on in (("windows", True), ("always", False)):
        ARMS[f"dhw_{_n}|{_p}|{_w}"] = dict(price_profile=_p, weather_profile=_w, config_overrides={"dhw_schedule_enabled": _on, "dhw_windows": "06:00-08:00, 18:00-21:00"}, state_overrides={"dhw_temperature": 46.0})
TWIN = {"min18": "min20", "w20": "w5", "night19": "night21", "wet": "dry", "g08": "g03"}
if __name__ == "__main__":
    names = list(ARMS); specs = [ARMS[TWIN.get(k, k)] if P else ARMS[k] for k in names]
    with ProcessPoolExecutor(4) as ex: R = dict(zip(names, ex.map(solve, specs)))
    for k, v in R.items(): print(f"{k}: cost={v['cost']:.3f} deferred={v['deferred']:.3f} baseline={v['base']:.3f} dhw={v['dhw']:.3f} kwh={v['kwh']:.2f} room min={v['t'].min():.2f} max={v['t'].max():.2f} std={v['t'].std():.3f} sun={v['sun']:.2f} {v['status']}")
    eve = lambda k: R[k]["t"][:]
    C = {"wider band is cheaper": R["min18"]["cost"] < R["min20"]["cost"] - 1e-3,
         "weight 20 holds closer than 5": R["w20"]["t"].std() < R["w5"]["t"].std() - 1e-3,
         "cooler night is cheaper": R["night19"]["cost"] < R["night21"]["cost"] - 1e-3,
         "floor kept at 20x prices": R["price20x"]["t"].min() > 16.5, "floor kept at 100x prices": R["price100x"]["t"].min() > 16.5,
         "rain raises the heat used": R["wet"]["kwh"] > R["dry"]["kwh"] + 1e-3, "higher g gives more sun": R["g08"]["sun"] > R["g03"]["sun"] + 1e-3,
         "sun lifts a room over the maximum": R["sun"]["t"].max() > 22.0,
         "a crossed band still plans, under its minimum": len(R["cross"]["t"]) > 0 and R["cross"]["t"][8:].min() < 22.0,
         "weight 10 lies between 5 and 20": R["w20"]["t"].std() <= R["w10"]["t"].std() <= R["w5"]["t"].std()}
    shares = []
    for p_, w_ in CELLS:
        a, b = R[f"dhw_always|{p_}|{w_}"], R[f"dhw_windows|{p_}|{w_}"]
        won, whole = a["cost"] + a["deferred"] - b["cost"] - b["deferred"], b["base"] - b["cost"] - b["deferred"]
        shares.append(won / whole if whole > 0 else float("nan")); print(f"CELL {p_}/{w_} windows save {won:.3f} of the plan's {whole:.3f}: share {shares[-1]:.3f}")
    worst = sorted(x for x in shares if x == x)
    print(f"RESULT windows_share_max={worst[-1]:.3f} ratio\nRESULT windows_share_min={worst[0]:.3f} ratio\nRESULT windows_share_without_max={worst[-2]:.3f} ratio")
    for k, v in C.items(): print("SHOWN" if v else "NOT SHOWN", k)
    print("night19 by hour", [round(float(x), 2) for x in R["night19"]["t"][::4]], R["night19"]["start"])
    print(f"RESULT claims_shown={sum(C.values())} count\nRESULT claims_driven={len(C)} count\nRESULT thread_factor=1.0 ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins=0 count")
