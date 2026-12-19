"""V2 own harness, D2-k2-6.  From the worktree root:
  PYTHONPATH=tests/hastub:. python3 SCR/own/D2-k2-6.py [--derate D]   (default D=0.3)
Metric (own): over full optimize() plans (tests/golden.make; shoulder/winter_mild/winter_cold
weather with their price profiles; default and modulating compressor), on every step
duty_legs.plan_legs splits into two legs: booked heat = delivered_heat_kw(cop_space, s) +
dhw_charge_kw(model, tank, w, out) (each channel at its own step-average draw, the
simulation's rule) against leg heat = the same production functions evaluated at the
combined level L = s + w for each leg's share of the step (s/L and w/L of dt);
reported as sum(booked)/sum(leg) - 1 and the worst step."""
import os, sys
sys.path[:0] = ["tests/hastub", ".", "tests"]
import numpy as np
from custom_components.heatpump_optimizer import duty_legs, thermal_model as tm
import golden
D = float(sys.argv[sys.argv.index("--derate") + 1]) if "--derate" in sys.argv else 0.3
for mod in ("auto", "modulating"):
    book = leg = 0.0; worst = 0.0; nb = 0
    for clim, pr in (("shoulder", "shoulder"), ("winter_mild", "winter_typical"), ("winter_cold", "winter_typical")):
        b = golden.make(weather_profile=clim, price_profile=pr,
                        config_overrides={"heat_pump_cop_partload_derate": D, "compressor_modulation": mod})
        opt = b["optimizer"]; p = opt.model.params; m = opt.model
        assert abs(p.cop_partload_derate - D) < 1e-12
        r = opt.optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"],
            outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"],
            solar_radiation=b["solar"], start_time=golden.START))
        s_ = np.asarray(r.power_schedule, float); w_ = np.asarray(r.dhw_power_schedule, float)
        legs = duty_legs.plan_legs(s_, w_, getattr(r, "duty_floor_kw", None))
        tank = np.asarray(r.dhw_temp_trajectory, float)
        for k, lg in enumerate(legs):
            if len(lg) != 2: continue
            s, w, out = s_[k], w_[k], float(b["outdoor"][k]); L = s + w
            cs = m.compute_cop(out)
            hb = float(tm.delivered_heat_kw(p, cs, s)) + tm.dhw_charge_kw(m, float(tank[k]), w, out)
            hl = float(tm.delivered_heat_kw(p, cs, L)) * s / L + tm.dhw_charge_kw(m, float(tank[k]), L, out) * w / L
            book += hb; leg += hl; nb += 1; worst = max(worst, hb / hl - 1)
    print(f"RESULT {mod}_d{D} two_leg_steps={nb} booked_over_leg_heat_minus1={(book / leg - 1) if leg else 0:.4f} "
          f"worst_step={worst:.4f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
