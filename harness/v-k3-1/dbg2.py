import sys, runpy, os
os.chdir("/home/user/wt-v-k3-1"); sys.path.insert(0,"tests"); sys.path.insert(0,"custom_components")
from heatpump_optimizer import coordinator as cm
o = cm._replay_step
def rs(model, state, power, outdoor, weather, dt_h, hod, mh, *a, **k):
    r = o(model, state, power, outdoor, weather, dt_h, hod, mh, *a, **k)
    print(f"REPLAY dt={dt_h:.2f} power={power:.2f} heat_kw={mh} room0={state.room_temperature:.3f} room1={r.room_temperature:.4f} slab1={getattr(r,'slab_temperature',None)} sun={state.solar_radiation}")
    return r
cm._replay_step = rs
sys.argv = ["x"]
runpy.run_path("dev/audit/rounds/round12/D12/k3_C_unseen_charge.py", run_name="__main__")
