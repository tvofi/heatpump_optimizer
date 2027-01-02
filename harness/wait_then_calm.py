"""A windy night that waits, then calm nights, through the delivered step(): does the press still teach, and the right loss?
Also counts the settle hours a waiting night spends, and what the plan sees. Builder: this review."""
import sys, os
sys.path[:0]=[os.environ["HOME"]+"/h","tests","custom_components"]
import numpy as np, m2_head as M
from datetime import timedelta
S=M.S; TM=M.ThermalModel; P=dict(M.presets())
def go(p,wind,step_min=30,hours=60,out=0.):
    ident=S.SystemIdentification(S.SysIdConfig()); now=M.datetime(2026,1,10,20,tzinfo=M.timezone.utc); t0=now
    assert ident.arm(now,plant=p); m=TM(p); cop=float(m.compute_cop(out)); cheap=np.linspace(.5,2.,96)
    w=wind(0.); st,hold=S._held_equilibrium(m,21.,out,(w,0.)); house,st=M.opened_house(p,st); settles=0; said=set(); maxn=0; peak=0
    while (now-t0).total_seconds()<hours*3600:
        h=(now-t0).total_seconds()/3600; w=wind(h); hp=S.HousePlant.of_params(p,(w,0.))
        _,hold=S._held_equilibrium(m,21.,out,(w,0.)); plan=hp.power_for_heat(cop,max(hold,0.))
        dt=S.experiment_interval(step_min,ident.phase)
        room=float(st.upper_floor_temperature if p.two_zone_enabled else st.room_temperature); before=ident.phase
        cmd=ident.step(now=now,room_temp=room,outdoor_temp=out,price=.5,price_horizon=cheap,learner_samples=0,max_power_kw=p.max_electrical_power,cop=cop,plan_power_kw=plan,house=hp)
        settles+=before==S.PHASE_ARMED and ident.phase==S.PHASE_SETTLING; maxn=max(maxn,len(ident.samples)); said.add((ident.phase,ident.result.reason[:60]))
        if not ident.active: break
        q=hp.delivered_heat(cop,plan if cmd is None else cmd)
        for _ in range(int(dt)): st=m.simulate_step(st,0.,out,wind_speed=w,precipitation=0.,dt_hours=1/60,external_heat_kw=q,house=house)
        now+=timedelta(minutes=dt)
    r=ident.result; d=S.adoption_decision(r,p)
    return dict(phase=ident.phase,hours=round((now-t0).total_seconds()/3600,1),settles=settles,samples=len(ident.samples),bias=None if not r.completed else round(r.heat_loss_kw_per_c/S.HousePlant.of_params(p).ua-1,4),admit=d.admit,weight=round(d.weight,3),reason=r.reason[:110])
if __name__=="__main__":
    for n in ("timber_crawlspace/pre_1960/none/1z/floor","timber_slab/1960_1980/heated_basement/1z/radiators","timber_crawlspace/1980_2005/crawlspace/2z/floor+floor"):
        p=M.params_of(P[n]); print(n)
        for lab,wf in (("calm all along",lambda h:0.),("8 m/s first night, then calm",lambda h:8. if h<20 else 0.),("calm at the start, 8 m/s from 2 h into the night",lambda h:0. if h<5 else 8.),("always 5 m/s",lambda h:5.)):
            for iv in (30,60) if "first" in lab or "always" in lab else (30,): print("  ",lab,iv,go(p,wf,iv),flush=True)
