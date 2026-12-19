"""V3 own harness: tail floor margin with/without _terminal_cost on narrow-band / morning-rise / low-weight cells.
Metric: min over last 8 steps of (room - floor) [K] per arm, and whole-plan degree-steps below floor; floor = get_temp_bounds(hour)[0]."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import sys
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/r12pre/D0/k3"))
import numpy as np
from datetime import timedelta
from unittest import mock
import d0s3_lib as L
from golden import START
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.comfort_learning import COMFORT_WEIGHT_MIN
orig = HeatPumpOptimizer._terminal_cost
def zero_tc(self,*a,**k):
    orig(self,*a,**k)
    return (lambda *x,**y: 0.0),(lambda t: np.zeros(t["room"].shape[0]))
VAR = {
 "default": ({}, None),
 "house_cw01": ({}, 0.1),
 "shipped_cw01": ({"min_temperature":19.0}, 0.1),
 "narrow": ({"min_temperature":20.5,"comfort_temp_night":21.0,"comfort_temp_day":21.0}, None),
 "narrow_wmin": ({"min_temperature":20.5,"comfort_temp_night":21.0,"comfort_temp_day":21.0}, COMFORT_WEIGHT_MIN),
 "shipped": ({"min_temperature":19.0}, None),
 "shipped_wmin": ({"min_temperature":19.0}, COMFORT_WEIGHT_MIN),
 "narrow1": ({"min_temperature":20.0,"comfort_temp_night":21.0,"comfort_temp_day":21.0}, None),
 "narrow1_wmin": ({"min_temperature":20.0,"comfort_temp_night":21.0,"comfort_temp_day":21.0}, COMFORT_WEIGHT_MIN),
 "rise05": ({"min_temperature":20.5,"comfort_temp_night":20.5,"comfort_temp_day":21.0,"day_start_hour":4}, None),
 "rise05_wmin": ({"min_temperature":20.5,"comfort_temp_night":20.5,"comfort_temp_day":21.0,"day_start_hour":4}, COMFORT_WEIGHT_MIN),
}
def run(cell, var, credit):
    cfg, w = VAR[var]
    OPTK = ("comfort_temp_night","comfort_temp_day","day_start_hour")
    b = L.build(cell, extra_cfg={k:v for k,v in cfg.items() if k not in OPTK}); opt = b["optimizer"]
    for k in OPTK:
        if k in cfg: setattr(opt.config, k, cfg[k])
    if w is not None: opt.config.comfort_weight = w
    if credit: r = opt.optimize(inputs=L.inputs_of(b))
    else:
        with mock.patch.object(HeatPumpOptimizer,"_terminal_cost",zero_tc): r = opt.optimize(inputs=L.inputs_of(b))
    n = len(r.power_schedule)
    hrs = [((START+timedelta(hours=0.25*(i+1))).hour+(START+timedelta(hours=0.25*(i+1))).minute/60) for i in range(n)]
    fl = np.array([opt.config.get_temp_bounds(h)[0] for h in hrs])
    room = np.asarray(r.room_temp_trajectory,float)[1:n+1]
    m = room-fl
    return float(m[-8:].min()), float(np.maximum(0,-m).sum()), float(np.maximum(0,-m[-8:]).sum()), float(np.sum(r.power_schedule[-8:])*0.25), (opt.config.min_temp, opt.config.comfort_temp_night, opt.config.comfort_temp_day), opt.config.day_start_hour
cells = sys.argv[1].split(",")
vars_ = sys.argv[2].split(",")
for c in cells:
    for v in vars_:
        a = run(c,v,True); z = run(c,v,False)
        print(f"{c} {v} floorcfg={a[4]} ds={a[5]} tailmin_margin {a[0]:+.3f}->{z[0]:+.3f} tail_breach {a[2]:.4f}->{z[2]:.4f} plan_breach {a[1]:.4f}->{z[1]:.4f} tail_kwh {a[3]:.3f}->{z[3]:.3f}", flush=True)
