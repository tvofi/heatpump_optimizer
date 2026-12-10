import sys
from types import SimpleNamespace as NS
from heatpump_optimizer import draw_range as dr, wear
from heatpump_optimizer.thermal_model import on_threshold_kw
# gate-held flow-set-point command: written at the gate, no DHW draw
cmd = NS(written_c=25.0, gate_c=25.0)
acc = dr.is_idle_reading(0.0, cmd, blocked=False)
print("is_idle_reading(gate-held, 1.5 kW running draw irrelevant to rule) ->", acc)
for mn in (0.0, 0.8):
    p = NS(min_electrical_power=mn, max_electrical_power=6.0)
    d = dr.DrawRange()
    for _ in range(dr.MIN_IDLE): d.observe_idle(1.5)
    thr = dr.meter_on_kw(d, p) if hasattr(dr, "meter_on_kw") else on_threshold_kw(p)
    print(f"min={mn} learned idle=1.5 kW -> threshold {thr:.3f}; a 1.5 kW run counts running: {wear.compressor_running(None, 1.5, thr, False)}; 2.0 kW: {wear.compressor_running(None, 2.0, thr, False)}")
