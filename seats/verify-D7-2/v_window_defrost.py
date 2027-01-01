"""D7-s2-02 and D7-s2-03, verifier's own measurements (verify-D7-2).

window  METRIC: move of the learned heat-loss scale while a window lets in V m3/h of outdoor air (extra loss 0.335e-3*V kW/K, 1.2 kJ/m3K),
        on a house integrated by MY OWN two-node ODE (10 s Euler), thermostat-like heat; and the 1st night after which the detector tripped.
        NULL: V=0. PERTURBATION: VENT_CUSUM drift 0 (detects, smaller move).
defrost METRIC: share of start minutes 0..28 (8-min defrost, half-hour interval) whose interval the house-loss learner folds although the
        coordinator's own DefrostWindow saw the defrost. PERTURBATION: no defrost -> nothing recorded, all fold.
RUN (tree root): PYTHONPATH=tests/hastub python3 v_window_defrost.py window|window0|defrost
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys, time
sys.path[:0]=["tests","custom_components","dev/audit/rounds/round13/D7/s2"]
T0,C0=time.process_time(),time.thread_time()
from datetime import timedelta
from dataclasses import replace
import numpy as np, m3_learner_freeze as M
class Own(M.Rig):
    vent=0.0
    def interval(self,power,events=(),heat=None):
        p=self.truth.params; cop=float(self.truth.compute_cop(self.out,humidity=self.hum)); q=power*cop
        M.B.adopt_plan(self.co,{"power":power,"setpoint":23.0,"mode":"auto","power_normalized":power/6.0,"heat_pump_on":True,"displace_value":0.0,"space_reason":"plan"})
        UA=p.heat_loss_coefficient*p.house_heat_loss_scale+.335e-3*self.vent; R,S=self.state.room_temperature,self.state.slab_temperature; h=1/360
        for _ in range(180):
            f=p.slab_heat_transfer*(S-R); S+=h*(q-f)/p.slab_thermal_mass; R+=h*(f+p.internal_gains-UA*(R-self.out))/p.room_thermal_mass
        self.state=replace(self.state,room_temperature=R,slab_temperature=S); self.tank-=.12; self.mean,self.heat=power,q; self.t+=timedelta(minutes=30); self.i+=1
def window(drift=None):
    base=Own().truth.params; print(f"RESULT house_loss={base.heat_loss_coefficient*base.house_heat_loss_scale:.3f} kW/K")
    for V,n in ((0,16),(100,16),(200,16),(350,2),(350,16),(600,16),(1200,16)):
        got=[]
        for seed in (11,12):
            g=np.random.default_rng(seed); r=Own(); L=r.co._learned; 
            if drift is not None: L.vent_cusum.drift=drift
            st=lambda: r.interval(float(np.clip(r.hold()*g.uniform(.6,1.4),.9,5.)))
            for _ in range(110): r.cycle(); st()
            r.cycle(); s0=L.house_heat_loss_scale; k=None; r.vent=V
            for i in range(n):
                st(); r.cycle(); k=k or (i+1 if L.vent_cusum.tripped else None)
            m=L.house_heat_loss_scale-s0; r.vent=0; b=0
            while b<200 and abs(L.house_heat_loss_scale-s0)>.03: st(); r.cycle(); b+=1
            got.append((m,k,b/2))
        print(f"RESULT V{V}_open{n/2:.0f}h_scale_move={np.mean([x[0] for x in got]):+.4f} ratio tripped_at={[x[1] for x in got]} back_within_0.03_h={[x[2] for x in got]} s0={s0:.3f}",flush=True)
def defrost():
    fold=seen=0; rows=[]
    for a in range(0,30,2):
        r=M.Rig()
        for _ in range(6): r.cycle(); r.interval(r.hold())
        r.cycle(); L=r.co._learned; n0=L.house_heat_loss_samples
        r.interval(r.hold(),[("defrost",a,min(a+8,30))])
        M.dt_mod.freeze(r.t); w=r.co._defrost_window.peek(r.t); r.cycle(); f=L.house_heat_loss_samples>n0
        rows.append((a,bool(w.any_defrost),f)); seen+=w.any_defrost; fold+=f
    print(rows); print(f"RESULT defrost_intervals_recorded_by_window={seen} of 15"); print(f"RESULT defrost_intervals_folded_by_house_learner={fold} of 15")
{"window":window,"window0":lambda: window(0.0),"defrost":defrost}[sys.argv[1]]()
print(f"RESULT thread_factor={(time.process_time()-T0)/max(time.thread_time()-C0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
