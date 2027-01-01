"""D2.M5 draw-range-censored: the top of the band a solve books, learned from ceiling experiments held at the pump's minimum.

Metric: solve_band().max_kw / the pump's true top after 12 ceiling-commanded experiment intervals (1.0 = not narrowed).
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/draw_censored.py
Expected: exact (seeded). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64.
Hooks: draw_range.fold / at_running_floor / solve_band (at_running_floor is what coordinator._ceiling_frozen reads).
Perturbation: --tol 0.6 raises AGREE_TOLERANCE's floor test only (at_running_floor patched); censored cells must rise to 1.
"""
import _pin
from _pin import result, close
import sys
from types import SimpleNamespace as NS
import numpy as np
from heatpump_optimizer import draw_range as dr, thermal_model as tm
TOL = float(sys.argv[sys.argv.index("--tol") + 1]) if "--tol" in sys.argv else None
CFG_MIN, TOP = 1.0, 5.0
CAP = tm.probe_install({"heat_pump_power_entity": "sensor.p", "space_setpoint_entity": "number.s"})
P = tm.ThermalParameters(min_electrical_power=CFG_MIN, max_electrical_power=TOP)
def held(d, kw):
    return kw <= (1 + TOL) * CFG_MIN if TOL else dr.at_running_floor(d, kw, CFG_MIN)
def cell(draw_kw, ordinary, true_floor):
    """ordinary: running intervals asked at the configured floor before the experiments."""
    d, rng, t = dr.DrawRange(), np.random.default_rng(3), 1.8e9
    cmd = NS(written_c=45.0, ceiling_c=45.0, gate_c=20.0); low = NS(written_c=30.0, ceiling_c=45.0, gate_c=20.0)
    def fold(kw, ask, c, exp):
        nonlocal t
        dr.fold(d, kw, (ask, 0.0), P, frozen=False, distorted=False, defrost=False, command=c,
                ceiling_frozen=held(d, kw), span=dr.Span(t, t + 1800, False, exp, False)); t += 1800
    for _ in range(ordinary): fold(true_floor * rng.uniform(.98, 1.02), CFG_MIN, low, False)
    for _ in range(12): fold(draw_kw * rng.uniform(.98, 1.02), TOP, cmd, True)
    b = dr.solve_band(d, P, CAP, t)
    return b.max_kw / TOP, len(d.ceiling), b
print("  install writes", CAP.writes, "plan_writes_power", CAP.plan_writes_power())
r, n, b = cell(TOP, 0, 1.0); result("uncensored.top_ratio", round(r, 3), f"samples={n}")
r, n, b = cell(3.0, 0, 1.0); result("control.pump_top_3kW.top_ratio", round(r, 3), f"samples={n} (a true 3 kW top is learned)")
bad = []
for tf in (0.8, 1.0, 1.1, 1.2, 1.3, 1.5):
    for o in (0, 24, 60, 336):
        r, n, b = cell(tf, o, tf); bad.append((tf, o, round(r, 3)))
        print(f"  true running floor {tf} kW (configured {CFG_MIN}), ordinary samples {o}: top ratio {r:.3f} ceiling samples {n} source {b}")
result("censored.cells_narrowed", f"{sum(x[2] < .85 for x in bad)}/{len(bad)}")
result("censored.cells_narrowed_configured_floor_true", f"{sum(x[2] < .85 for x in bad if x[0] <= 1.15)}/{sum(x[0] <= 1.15 for x in bad)}")
result("censored.min_top_ratio", min(x[2] for x in bad)); close()
