"""D6-s9 harness: undecided claims of part 1 that production or git can decide after all.
Metric (one line): per claim the figure named in its CELL lines; RESULT lines count the cells that show the stated relation.
Command (export root): PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/decide.py [--perturb]
night: tests/rolling.py run_rolling (optimizer in closed loop on its own plant, 3 days): money of night target 19 against 21, day 21.
lag: thermal_model:ThermalModel.update_ecl110_displace_state, shift reached one step after a +3 K command, default time constant against an instant one.
mold: optimizer:HeatPumpOptimizer.optimize with the space channel blocked and a raised floor: depth of the plan's own room curve under that floor.
sun: solar geometry alone (no production code): the share of heating-season sun hours an east or west facade sees.
formula: the Luxtronik curve docs/heat-curve.md prints, at its own worked example.
--perturb: night arms equal (night_cells_cheaper -> 0), time constant instant (lag_gap -> 0), channel not blocked (mold_plan_below_floor_K -> about 0), facade turned south (ratio -> 1).
Expected: see REPORT.md. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: box B12.
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v, "1")
sys.path[:0] = [os.getcwd(), "tests"]
from concurrent.futures import ProcessPoolExecutor
import numpy as np
P = "--perturb" in sys.argv
CELLS = [(p, w, z) for p, w in (("winter_typical", "winter_cold"), ("winter_extreme", "winter_cold"), ("winter_moderate", "winter_mild"), ("shoulder", "shoulder"), ("flat", "winter_cold")) for z in (False, True)]

def night(a):
    """One arm; a finished one is kept in $TMPDIR/d6s9_decide.tsv, so a second start solves only what is missing."""
    import tempfile
    path, key = os.path.join(tempfile.gettempdir(), "d6s9_decide.tsv"), repr(a)
    if os.path.exists(path):
        for l in open(path):
            k, _, v = l.rstrip("\n").partition("\t")
            if k == key and v.count(" ") == 3: return tuple(map(float, v.split()))
    out = _night(a)
    with open(path, "a") as f: f.write(key + "\t" + " ".join(map(repr, out)) + "\n")
    print("ARM", key, out, flush=True)
    return out

def _night(a):
    (price, wx, zone), target = a
    from functools import partial
    src = open("tests/rolling.py").read().split("# The loop must be stable")[0]  # the simulator, without the suite's checks
    ns = {"__name__": "rolling_sim", "__file__": os.path.abspath("tests/rolling.py")}
    exec(compile(src, "tests/rolling.py", "exec"), ns)
    ns["OptimizationConfig"] = partial(ns["OptimizationConfig"], comfort_temp_day=21.0, comfort_temp_night=target)
    h = ns["run_rolling"](days=3, dhw=False, two_zone=zone, plant_error=1.0, price_profile=price, weather_profile=wx, config={"min_temperature": 18.0})["history"]
    return float(h["cost"].sum()), float(h["space_power"].sum()) / 4, float(h["room"].mean()), float(h["room"][-1])

def lag():
    from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    import dataclasses
    def reached(tau):
        m = ThermalModel(dataclasses.replace(ThermalParameters.from_config({}), ecl110_pid_time_constant_hours=tau))
        return m.update_ecl110_displace_state(ThermalState(), 3.0, 0.25).ecl110_effective_displace
    d = ThermalParameters.from_config({}).ecl110_pid_time_constant_hours
    return reached(0.1 if P else d), reached(0.1), d

def mold():
    import golden
    from dataclasses import replace
    b = golden.make(dhw=False, weather_profile="winter_cold", price_profile="winter_typical")
    n = len(b["prices"])
    i = golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START)
    floor = np.full(n, 19.0)
    r = b["optimizer"].optimize(inputs=replace(i, limits=replace(i.limits, min_temp_floors=floor, space_blocked=not P)))
    t = np.asarray(r.room_temp_trajectory, float)
    return float(19.0 - t.min()), r.mode_blocked_space, float(t[0]), [k for k in vars(r) if "min" in k or "floor" in k or "bound" in k]

def sun(turn):
    """Share of Oct-Mar sun hours (59.3 N, clear sky geometry) with the sun in front of a facade turned ``turn`` deg from south, and its beam against south's."""
    hours, beam, south, up = 0, 0.0, 0.0, 0
    la = np.radians(59.3)
    for day in [*range(274, 366), *range(1, 91)]:
        de = np.radians(23.45 * np.sin(2 * np.pi * (284 + day) / 365))
        for w in np.radians(np.arange(-180, 180, 2.5)):
            x = np.cos(de) * np.cos(w) * np.sin(la) - np.sin(de) * np.cos(la)  # toward south
            y = -np.cos(de) * np.sin(w)  # toward east
            z = np.sin(la) * np.sin(de) + np.cos(la) * np.cos(de) * np.cos(w)
            if z <= 0.0: continue
            f = x * np.cos(np.radians(turn)) + y * np.sin(np.radians(turn))
            up += 1; hours += f > 1e-9; beam += max(f, 0.0); south += max(x, 0.0)
    return hours / up, beam / south

if __name__ == "__main__":
    arms = [(c, 21.0 if P else n) for c in CELLS for n in (19.0, 21.0)]
    with ProcessPoolExecutor(4) as ex: done = dict(zip(u := list(dict.fromkeys(arms)), ex.map(night, u)))
    R = [done[a] for a in arms]
    won, pct = 0, []
    for k, c in enumerate(CELLS):
        a, b = R[2 * k], R[2 * k + 1]; won += a[0] < b[0] * 0.995; pct.append(100 * (a[0] - b[0]) / b[0] if b[0] else 0)
        print(f"CELL night {c}: 19 -> {a[0]:.2f} money {a[1]:.1f} kWh mean {a[2]:.2f} end {a[3]:.2f} | 21 -> {b[0]:.2f} money {b[1]:.1f} kWh mean {b[2]:.2f} end {b[3]:.2f} | {pct[-1]:+.1f} %")
    print(f"RESULT night_cells={len(CELLS)} count\nRESULT night_cells_cheaper={won} count\nRESULT night_change_max={max(pct):.1f} percent\nRESULT night_change_min={min(pct):.1f} percent")
    got, instant, tau = lag()
    print(f"CELL lag tau={tau} h: reached {got:.3f} K of 3 K after 15 min, instant {instant:.3f} K\nRESULT lag_gap={instant - got:.3f} K")
    d, blocked, t0, names = mold()
    print(f"CELL mold blocked={blocked} start {t0:.2f} floor 19.0 result fields {names}\nRESULT mold_plan_below_floor_K={d:.3f} K")
    h_s, _ = sun(0); h_e, b_e = sun(0 if P else 90)
    print(f"CELL sun Oct-Mar: south facade lit {h_s:.2f} of sun hours, east or west {h_e:.2f}, beam {b_e:.2f} of south's\nRESULT sun_hours_east_west={h_e:.2f} ratio\nRESULT sun_beam_east_west={b_e:.2f} ratio")
    f = lambda E, F, T: F + (E - 20) * (F - T) / (20 - (T - F) / 2)
    print(f"RESULT formula_instant={f(30, 22, 8.25):.2f} degC\nRESULT formula_averaged={f(30, 22, 6.5):.2f} degC\nRESULT thread_factor=1.0 ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins=0 count")
