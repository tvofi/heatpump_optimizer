"""R11-D12-clamped-floor: the clamped install's floor in the cap sources, measured on one tree.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d12_clamped_floor.py block|dhw|flatcap

Synthetic throughout; no private data. Nothing here asserts; tests/features_plan.py's
"R11-D12-clamped-caps" and "R11-D12-clamped-floor" spans do.

  block    runs those two spans of tests/features_plan.py alone (the script's header, then the
           spans), about 75 s where the whole script takes about 6 min: the mutation proofs' command.

  dhw      runs the golden house (p_min 3.0 or 1.2, p_max 3.5), uncapped and with step 50 capped at 0.0, on
           a clamped and a modulating pump. It prints the hot-water plan's energy (kWh), its lowest running
           level, its steps under p_min and its tank-floor breach. Before the per-step cap, one step at
           0.0 moved the clamped plan 12.0 -> 65.25 kWh and the modulating one 8.6 -> 2.2.

  flatcap  dev/audit/rounds/round11/D12-survey-p3/clamped_caps_matrix.py's envelope rows (on_off and
           auto at p_min 3.0) with the envelope replaced by a flat cap at the floor, 3.0 kW: the steps
           over the cap with and without hot water. Its prices follow the wall clock, so compare two
           trees only from runs started together.
"""
import os
import sys

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
sys.path[:0] = ["tests/hastub", "custom_components", "tests"]


def block() -> int:
    src = open("tests/features_plan.py", encoding="utf-8").read()
    start = src.rindex("\n", 0, src.index("# --- R11-D12-clamped-caps: a per-step cap under p_min")) + 1
    end = src.index('R.section("R11-MUTPIN-battery', start)
    ns = {"__file__": os.path.abspath("tests/features_plan.py"), "__name__": "clamped_floor_block"}
    exec(compile(src[: src.index("R = Results(")], "tests/features_plan.py", "exec"), ns)
    exec(compile('R = Results("clamped caps and floor spans")', "block", "exec"), ns)
    exec(compile("\n" * src[:start].count("\n") + src[start:end], "tests/features_plan.py", "exec"), ns)
    return ns["R"].close("CLAMPED SPANS")


def dhw() -> int:
    import numpy as np
    import golden
    from profiles import solve_inputs

    for clamp, p_min in ((True, 3.0), (True, 1.2), (False, 1.2), (False, 3.0)):
        for zero in (None, 50):
            sc = golden.make(dhw=True, weather_profile="winter_cold", config_overrides={"buffer_tank_volume": 0.0},
                             opt_overrides={"clamp_planned_levels": clamp},
                             param_overrides={"min_electrical_power": p_min, "max_electrical_power": 3.5})
            n = len(sc["prices"])
            caps = None if zero is None else np.where(np.arange(n) == zero, 0.0, 3.5)
            res = sc["optimizer"].optimize(inputs=solve_inputs(
                initial_state=sc["state"], prices=sc["prices"], outdoor_temps=sc["outdoor"], wind_speeds=sc["wind"],
                precipitation=sc["rain"], solar_radiation=sc["solar"], start_time=golden.START, power_caps_extra=caps))
            d = np.asarray(res.dhw_power_schedule, float)
            run = d[d > 1e-6]
            print(f"DHW clamp={clamp} p_min={p_min} zero_step={zero}\tdhw_kwh={float(d.sum()) * 0.25:.2f}"
                  f"\tmin_level={float(run.min()) if run.size else None}"
                  f"\tsub_floor={int(np.sum((d > 1e-6) & (d < p_min - 1e-3)))}"
                  f"\tdhw_floor_breach={res.predictive_info.get('dhw_floor_breach_c')}")
    return 0


def flatcap() -> int:
    import numpy as np

    sys.argv = sys.argv[:1]
    src = open("dev/audit/rounds/round11/D12-survey-p3/clamped_caps_matrix.py").read().split("for mod in (")[0]
    ns = {"__name__": "flatcap"}
    exec(compile(src, "clamped_caps_matrix.py", "exec"), ns)
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

    HeatPumpOptimizerCoordinator._capacity_caps = lambda self, temps, *a, **k: np.full(len(temps), 3.0)
    for mod in ("on_off", "auto"):
        for with_dhw in (False, True):
            clamped, min_cap, over, n, max_kw, sub, breach = ns["run"](mod, 3.0, "envelope", with_dhw)
            print(f"FLAT mod={mod} dhw={with_dhw}\tmin_cap={min_cap}\tover={over}/{n}\tmax_kw={max_kw}\tsub_floor={sub}")
    return 0


if __name__ == "__main__":
    arms = {"block": block, "dhw": dhw, "flatcap": flatcap}
    if sys.argv[1:2] not in ([a] for a in arms):
        print(__doc__)
        sys.exit(2)
    sys.exit(arms[sys.argv[1]]())
