"""Cost of a wrong value. usage: sens.py HOUSE_NO [KEY ...]  -> JSON lines on stdout. Synthetic houses only."""
import sys,json; from simrun import *; from houses import H,CLIM; from concurrent.futures import ProcessPoolExecutor; import os
X=lambda a,b:("x",a,b); A=lambda a,b:("+",a,b); V=lambda *v:("=",)+v
S={"house_heat_loss_coefficient":X(.65,1.5),"house_thermal_mass":X(.5,2),"slab_thermal_mass":X(.5,2),"slab_heat_transfer":X(.5,2),
"upper_floor_heat_loss":X(.65,1.5),"lower_floor_heat_loss":X(.65,1.5),"upper_floor_thermal_mass":X(.5,2),"lower_floor_thermal_mass":X(.5,2),
"inter_zone_heat_transfer":X(.5,2),"radiator_power_fraction":A(-.2,.2),"upper_floor_area_ratio":A(-.2,.2),"solar_orientation_factor":A(-.3,.3),
"window_area":X(.5,2),"solar_heat_gain_coefficient":A(-.2,.2),"wind_sensitivity_factor":X(.3,3),"rain_heat_loss_multiplier":V(1.0,1.4),
"heat_pump_max_power":X(.67,1.5),"heat_pump_min_power":X(.5,2),"heat_pump_cop_nominal":X(.75,1.33),"heat_pump_cop_partload_derate":V(0.2),"flow_heat_c":A(-15,10),
"dhw_tank_volume":X(.5,2),"dhw_daily_consumption":X(.5,2),"dhw_cooling_rate":X(.4,2.5),"dhw_inlet_temp":A(-5,5),"dhw_setpoint":A(-5,5),"dhw_min_temperature":A(-5,5),"dhw_windows":V("00:00-24:00","17:00-22:00"),
"buffer_tank_volume":X(.5,2),"buffer_max_temperature":A(-15,15),"tank_room_temperature":A(-10,10),"combi_dhw_effectiveness":A(-.2,.14),"combi_potable_volume_l":X(.5,3),
"price_weight":X(.3,3),"comfort_weight":X(.3,3),"flow_curve_cop_enabled":V(True),
"two_zone_mode":("flip",),"mixing_valve_mode":("valve",),"dhw_combi_tank_enabled":("flip2",)}
ATTR={"house_heat_loss_coefficient":"heat_loss_coefficient","house_thermal_mass":"room_thermal_mass","inter_zone_heat_transfer":"inter_zone_transfer","wind_sensitivity_factor":"wind_sensitivity","heat_pump_max_power":"max_electrical_power","heat_pump_min_power":"min_electrical_power","heat_pump_cop_nominal":"cop_nominal","dhw_min_temperature":"dhw_min_temp","buffer_max_temperature":"buffer_max_temp","tank_room_temperature":"tank_room_temp"}
def variants(cfg):
    p,o=mk(cfg); b=(repr(p),repr(o))
    for k,s in S.items():
        cur=cfg.get(k,getattr(p,ATTR.get(k,k),getattr(o,k,None)))
        if s[0]=="x": vs=[cur*f for f in s[1:]]
        elif s[0]=="+": vs=[cur+f for f in s[1:]]
        elif s[0]=="=": vs=list(s[1:])
        elif s[0]=="flip": vs=["off" if p.two_zone_enabled else "on"]
        elif s[0]=="flip2": vs=[not cfg.get(k,False)]
        else: vs=["none" if p.mixing_valve_mode!="none" else "manual"]
        for v in vs:
            c2={**cfg,k:v}
            if k=="dhw_combi_tank_enabled" and v: c2["dhw_combi_tank_type"]="internal_coil"
            q=mk(c2)
            if q[0].two_zone_enabled!=p.two_zone_enabled and k!="two_zone_mode": continue
            if (repr(q[0]),repr(q[1]))!=b: yield k,v,cur,c2
def one(a):
    no,k,v,cur,c2,cfg,jit=a
    try: r=loop(c2,cfg,clim=CLIM[no],jit=jit)
    except Exception as e: r={"error":repr(e)[:200]}
    return {"house":no,"key":k,"value":v,"right":cur,"jit":jit,**r}
if __name__=="__main__":
    no=sys.argv[1]; cfg=next(v for h,v in H.items() if h.split()[0]==no); keys=sys.argv[2:]
    jobs=[(no,"_null",None,None,cfg,cfg,j) for j in (0,.05,-.05,.1,-.1,.15,-.15)]+[(no,k,v,cur,c2,cfg,0.) for k,v,cur,c2 in variants(cfg) if not keys or k in keys]
    if "--count" in keys: print(no,len([1 for _ in variants(cfg)])+7); sys.exit()
    with ProcessPoolExecutor(int(os.environ.get("JOBS","1"))) as ex:
        for r in ex.map(one,jobs): print(json.dumps(r),flush=True)
