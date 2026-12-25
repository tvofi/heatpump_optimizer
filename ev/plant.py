"""Reviewer's closed loop: a minute plant (not the product's model) under the real coordinator.
usage, from a worktree: PYTHONPATH=tests/hastub:tests python3 plant.py ROW PHASE HOURS [eps]"""
import sys, asyncio, json, os, time
from types import SimpleNamespace
from datetime import timedelta
sys.path[:0]=[os.getcwd()+"/tests", os.getcwd()+"/tests/hastub"]
row, phase, hours = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); eps=float(sys.argv[4]) if len(sys.argv)>4 else 0.
from homeassistant.util import dt as D
from plants import _R9F13_NOW as T0, _r9f13_make as make
from harness import FakeState
from heatpump_optimizer import const as K
TZ={K.CONF_TWO_ZONE_MODE:"on"}; DHW={K.CONF_DHW_ENABLED:True}; PR={**DHW,K.CONF_DHW_TEMP_ENTITY:"sensor.dhw"}
ROWS={ # config, plant flags
 "one":({},{}), "modulating":({},{"mod":1}), "constant":({},{"flat":1}), "nometer":({K.CONF_POWER_ENTITY:None},{}),
 "two":(TZ,{"two":1}), "two_lower":({**TZ,K.CONF_LOWER_FLOOR_TEMP_ENTITY:"sensor.low"},{"two":1}),
 "radiators":({K.CONF_SLAB_THERMAL_MASS:0.5,K.CONF_UPPER_EMITTER:"radiators"},{"slab":0.5}),
 "buffer":({K.CONF_BUFFER_TANK_VOLUME:300.0},{}), 
 "dhw_probe":(PR,{"dhw":1}), "dhw_noprobe":(DHW,{"dhw":1}), "two_dhw":({**TZ,**PR},{"two":1,"dhw":1}),
 "dhw_self":({},{"self":1}), # pump makes its own hot water, not told to the integration
 "element_space":({},{"el":1,"el_to":"slab"}), "element_dhw":(PR,{"dhw":1,"el":1,"el_to":"dhw"}),
 "element_dhw_noprobe":(DHW,{"dhw":1,"el":1,"el_to":"dhw"}),
 "heat_counter":({K.CONF_HEAT_ENERGY_ENTITY:"sensor.heat"},{}), "heat_kw":({K.CONF_THERMAL_POWER_ENTITY:"sensor.q"},{}),
 "floor_return":({K.CONF_FLOOR_RETURN_TEMP_ENTITY:"sensor.ret"},{}),
 "house_meter":({K.CONF_HOUSE_POWER_ENTITY:"sensor.house"},{}), "gaps":({},{"gap":1}),
 "groups":({K.CONF_ZONE_GROUPS:[{"group_id":"top","label":"Top","emitter_kind":"direct","emitter_share":.4,"ua_share":.5,"thermal_mass_kwh_per_k":3.0,"sensor_entity":"sensor.indoor","adjacency":[["ground",.3]]},
  {"group_id":"ground","label":"Ground","emitter_kind":"slab","emitter_share":.6,"ua_share":.5,"thermal_mass_kwh_per_k":8.0,"slab_mass_kwh_per_k":5.0,"slab_transfer_kw_per_k":.8,"sensor_entity":"sensor.low"}]},{"two":1}),
 "mild":({},{"out":8.0}), "warm":({},{"out":22.0}),
}
cfg,F=ROWS[row]
async def go():
    hass,_e,c=make(f"rv_{row}_{phase}",{K.CONF_POWER_ENTITY:"sensor.p",**cfg})
    out=F.get("out",-3.0)
    price=lambda h: round(0.6+0.5*(int(h)%12)/12.0,4)
    c._prices=[{"total":price(h),"starts_at":(T0+timedelta(hours=h)).isoformat(),"level":"NORMAL"} for h in range(-2,hours+40)]
    for w in c._weather_forecast: w["temperature"]=out
    c._weather_forecast=[{**c._weather_forecast[0],"datetime":(T0+timedelta(hours=h)).isoformat()} for h in range(hours+48)]
    Cs=F.get("slab",5.0); slab=23.0; room=21.0; low=21.0; tank=48.0
    UA=float(os.environ.get("RV_UA",".165")); COP=3.3*(1+.025*(out-7)); cop=max(1.5,COP); cd=max(1.3,cop*.8)
    st0=None; bill=kwh=heat=0.; comfort=0.; under=over=0.; starts=0; on=False; dmiss=0; held=object(); el_kwh=0.
    slaberr=[]; hass_l=lambda: list(getattr(hass,"state_listeners",()))
    acc=lambda T:0.
    for m in range(hours*60+1):
        now=T0+timedelta(minutes=m); D.freeze(now)
        r=c._optimization_result; k=(m%30)//15
        ps=float(r.power_schedule[k]) if r is not None and len(r.power_schedule)>k else 0.
        dl=getattr(r,"dhw_power_schedule",None) if r is not None else None
        pd=float(dl[k]) if dl is not None and len(dl)>k else 0.
        want=ps+pd; mm=(m+phase)
        # the pump: fixed speed 2.4 kW on a 20 minute rhythm unless modulating
        if want<.1: kw=.05
        elif F.get("mod") or want>=2.4: kw=want
        else: kw=2.4 if (mm%20)/20.<want/2.4 else .05
        run=kw>.3; self_dhw=F.get("self") and (mm%360)<25
        if self_dhw: kw=2.4; run=True
        if run and not on: starts+=1
        on=run
        el=6. if F.get("el") and (mm%180)<10 else 0.
        tot=kw+el; dt=1/60.
        comp=kw if run else 0.
        if self_dhw: qs=qd=0.
        else:
            sh=ps/want if want>0 else 0.; qs=comp*sh*cop; qd=comp*(1-sh)*cd
        if el and F["el_to"]=="slab": qs+=el
        if el and F["el_to"]=="dhw": qd+=el
        # meter
        shown=2.0 if F.get("flat") else round(tot,3)
        text=None if F.get("gap") and 7<=(mm%45)<19 else shown
        if cfg.get(K.CONF_POWER_ENTITY,1) is not None:
            if text!=held:
                held=text; hass.states.set("sensor.p",FakeState("unavailable" if text is None else str(text),unit="kW",last_updated=now))
                for ids,h in hass_l():
                    if "sensor.p" in ids: h(SimpleNamespace(data={"entity_id":"sensor.p","new_state":hass.states.get("sensor.p")}))
            hass.states.get("sensor.p").last_reported=now
        if m%30==0:
            S={"sensor.indoor":(f"{room+eps:.4f}",None),"sensor.outdoor":(str(out),None),"sensor.low":(f"{low:.2f}",None),"sensor.dhw":(f"{tank:.2f}","°C"),
               "sensor.heat":(f"{1000+heat:.3f}","kWh"),"sensor.q":(f"{qs+qd:.3f}","kW"),"sensor.ret":(f"{slab:.2f}",None),"sensor.house":(f"{tot+.4:.3f}","kW")}
            for e,(v,u) in S.items(): hass.states.set(e,FakeState(v,unit=u,last_updated=now))
            await c._async_update_data()
            if m: slaberr.append(c._ctx._current_state.slab_temperature-slab)
            if m==0: st0=(slab,room,low,tank)
        p=price(m/60.); bill+=tot*dt*p; kwh+=tot*dt; heat+=(qs+qd)*dt; el_kwh+=el*dt
        two=F.get("two")
        if two:
            fl=.8*(slab-low); q_up=.4*qs; x=.3*(low-room)
            slab+=(.6*qs-fl)*dt/Cs; low+=(fl-x-.5*UA*(low-out))*dt/8.; room+=(q_up+x-.5*UA*(room-out))*dt/3.
        else:
            fl=.8*(slab-room); slab+=(qs-fl)*dt/Cs; room+=(fl-UA*(room-out)+.1)*dt/10.
        if F.get("dhw"):
            use=1.8 if (m//60+6)%24 in (7,19) else .06
            tank+=(qd-use)*dt/.23; dmiss+=tank<40
        for T in ((room,low) if two else (room,)):
            day=7<=D.now().hour<22; tg,lo_=(21.,19.) if day else (19.5,18.5); u=max(0.,lo_-T); o=max(0.,T-23.); under+=u>0; over+=o>0
            comfort+=5*(10*u*u+10*o*o+2*u+2*o+.025*((T-tg)/max(tg-lo_,1.))**2)/15./(2 if two else 1)
    import numpy as np; mp=float(np.percentile([price(h) for h in range(24)],25))
    e=(slab-st0[0])*Cs+((low-st0[2])*8+(room-st0[1])*3 if two else (room-st0[1])*10)
    end=(e/cop+((tank-st0[3])*.23/cd if F.get("dhw") else 0))*mp
    a=[abs(x) for x in slaberr]
    print(json.dumps(dict(groups=len(getattr(c._ctx._thermal_params,'zone_groups',()) or ()),row=row,phase=phase,eps=eps,score=round(bill-end+comfort,3),bill=round(bill,3),end=round(end,3),comfort=round(comfort,3),kwh=round(kwh,2),starts=starts,
      under_h=round(under/60,2),over_h=round(over/60,2),dhw_h=round(dmiss/60,2),hour0=T0.astimezone(D.now().tzinfo).hour,end_kwh=round(e,3),slab_mae=round(sum(a)/len(a),3),slab_bias=round(sum(slaberr)/len(a),3),
      booked=round(c._energy_totals["total_energy_kwh"],2),ua=round(c._ctx._thermal_params.house_heat_loss_scale,4),room=round(room,2))))
asyncio.run(go())
