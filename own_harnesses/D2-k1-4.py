"""V2 own harness for D2-k1-4 (direct plant: no supply-temperature ceiling on slab delivery).

Metric (own): heat_above_ceiling_kWh = sum over steps whose start slab temperature is at or
above the flow ceiling of the thermal power the step puts into the slab,
slab_thermal_mass * (T_slab[i+1]-T_slab[i]) + slab_heat_transfer*(T_slab[i]-T_room[i])*dt
(the slab's own energy balance read from the production trajectory, i.e. emitter input),
i.e. heat delivered by water that would have to be hotter than the ceiling. Also the
first hour the slab passes the ceiling, and the peak slab.
Drive: ThermalModel.simulate_trajectory directly, constant space power = max_electrical_power,
48 h at dt 0.25 h from the golden builder's state and outdoor series (calm), ceilings
{55 C default, 35 C (config min is 30 C)}.
Plants: golden winter_single_dhw (1z direct), winter_two_zone_dhw (2z direct);
null: valve_storage (valved).
Arms: base; derate (finder's perturbation re-implemented: electrical power scaled by
clip((ceiling - T_slab)/emitter_design_delta_t_floored, 0, 1) on unvalved plants).
Run from WT: PYTHONPATH=tests/hastub python3 SCR/own/D2-k1-4.py
"""
import os
import sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402
import golden  # noqa: E402
from heatpump_optimizer import mixing_valve  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402

S1, S2 = tm.ThermalModel._simulate_step_single, tm.ThermalModel._simulate_step_two_zone
CEIL = [55.0]


def fac(self, st):
    p = self.params
    if (p.mixing_valve_mode or mixing_valve.MODE_NONE) in mixing_valve.THROTTLING_MODES:
        return 1.0
    return min(1.0, max(0.0, (CEIL[0] - st.slab_temperature) / p.emitter_design_delta_t_floored))


def d1(self, st, P, *a, **k):
    return S1(self, st, P * fac(self, st), *a, **k)


def d2(self, st, P, *a, **k):
    return S2(self, st, P * fac(self, st), *a, **k)


def run(name, ceiling, arm):
    spec = golden.SCENARIOS[name]
    b = golden.make(**dict(spec, hours=48))
    m = b["optimizer"].model
    p = m.params
    n = 192
    w = tm.WeatherSeries(outdoor_temps=np.asarray(b["outdoor"])[:n])
    CEIL[0] = ceiling
    if arm == "derate":
        tm.ThermalModel._simulate_step_single, tm.ThermalModel._simulate_step_two_zone = d1, d2
    try:
        tr = m.simulate_trajectory(b["state"], np.full(n, float(p.max_electrical_power)), w, dt_hours=0.25)
    finally:
        tm.ThermalModel._simulate_step_single, tm.ThermalModel._simulate_step_two_zone = S1, S2
    room = np.asarray(tr[0] if not p.two_zone_enabled else tr[3], float)  # slab couples to room / lower floor
    slab = np.asarray(tr[1], float)
    q_in = p.slab_thermal_mass * np.diff(slab) + p.slab_heat_transfer * (slab[:-1] - room[:-1]) * 0.25
    above = slab[:-1] >= ceiling
    first = np.argmax(slab > ceiling) * 0.25 if np.any(slab > ceiling) else None
    return float(np.sum(q_in[above])), int(np.sum(slab > ceiling + 1e-9)), float(slab.max()), first


for name in ("winter_single_dhw", "winter_two_zone_dhw", "valve_storage"):
    for ceiling in (55.0, 35.0):
        for arm in ("base", "derate"):
            kwh, cnt, peak, first = run(name, ceiling, arm)
            print(f"RESULT own[{name},ceil={ceiling:g},{arm}] heat_above_ceiling={kwh:.3f}kWh "
                  f"steps_slab_over={cnt} peak_slab={peak:.3f}C first_over_h={first}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
