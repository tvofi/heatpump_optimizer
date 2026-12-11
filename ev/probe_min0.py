# Reviewer's probe (builder: reviewer-rev-4226): gate-held flow-set-point install whose pump runs on
# its own at 2.0 kW while the arbiter holds the gate (the body's alternative (b) scenario), at a
# configured minimum of 0 (allowed by config_flow's _number(0, 10, ...)) and of 0.8 kW.
from types import SimpleNamespace as NS
from heatpump_optimizer import draw_range as dr, wear
from heatpump_optimizer.thermal_model import on_threshold_kw
cmd = NS(written_c=25.0, gate_c=25.0, ceiling_c=55.0)
for cfg_min in (0.0, 0.8):
    p = NS(min_electrical_power=cfg_min, max_electrical_power=6.0)
    d = dr.DrawRange()
    for _ in range(dr.MIN_IDLE):
        dr.fold(d, 2.0, (0.0, 0.0), p, frozen=False, distorted=False, defrost=False, command=cmd)
    idle = d.idle_kw()
    thr = dr.meter_on_kw(d, p) if hasattr(dr, "meter_on_kw") else on_threshold_kw(p)
    print(f"min={cfg_min} learned_idle={idle} threshold={thr:.3f} 2.0kW-run-counted={wear.compressor_running(None, 2.0, thr, False)}")
