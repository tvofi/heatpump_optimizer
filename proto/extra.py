"""extra.py <root> <out.pkl> <k/n>: ab.py over the installs the goldens leave out (cmp.py compares)."""
import sys,dataclasses
root=sys.argv[1]; src=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/ab.py').read()
head,body=src.split("logs=[]\n",1); exec(head)
import numpy as np, importlib
pk=O.__name__.rsplit('.',1)[0]; Z=importlib.import_module(pk+'.zone_groups'); V=importlib.import_module(pk+'.valve_store')
import harness
smart=dict(mixing_valve_mode="smart_write",valve_write_configured=True,buffer_tank_volume=504.0)
combi=dict(smart,dhw_enabled=True,dhw_tank_volume=200.0,dhw_combi_tank_enabled=True,combi_dhw_effectiveness=.85,combi_potable_volume_l=40.0)
gs=lambda n:tuple(Z.ZoneGroupSpec(f"g{i}",f"g{i}",thermal_mass_kwh_per_k=3.0,comfort_day_c=21.0-i,comfort_night_c=20.0-i,comfort_min_c=18.0-i,emitter_kind="slab",slab_mass_kwh_per_k=4.0,slab_transfer_kw_per_k=.4) for i in range(n))
zg=lambda n:dict(zone_groups=gs(n))
def zc(n):
    c=O.OptimizationConfig.from_mapping({"zone_groups":Z.serialize_zone_groups(gs(n))}); return dict(zones=c.zones,zone_bands=c.zone_bands)
duty=dict(duty_switch_stop_probability=(0.6,0.6),cycling_cost=0.5); clamp=dict(clamp_planned_levels=True)
FUEL={"wood":0.4}
S={}
for z in(False,True):
    for d in(False,True):
        t=f"{'two' if z else 'one'}_{'dhw' if d else 'space'}"; b=dict(two_zone=z,dhw=d,hours=24)
        S["source_"+t]=dict(b); S["clamp_"+t]=dict(b,opt_overrides=clamp); S["duty_"+t]=dict(b,opt_overrides=dict(duty,**clamp))
        S["fail_"+t]=dict(b)
for z in(False,True):
    S[f"combi_{z}"]=dict(two_zone=z,dhw=True,param_overrides=combi)
    S[f"combi_source_{z}"]=dict(two_zone=z,dhw=True,param_overrides=combi)
for gn in(1,3):
    for d in(False,True): S[f"groups{gn}_{d}"]=dict(dhw=d,config_overrides=dict(zone_groups=Z.serialize_zone_groups(gs(gn))),opt_overrides=zc(gn),hours=6)
for z in(False,True):
    S[f"coldwin_{z}"]=dict(two_zone=z,dhw=True,hours=7,state_overrides=dict(dhw_temperature=15.0))
    S[f"fuel_{z}"]=dict(two_zone=z,dhw=z)
    S[f"combi_groups_{z}"]=dict(dhw=True,param_overrides=combi,config_overrides=dict(zone_groups=Z.serialize_zone_groups(gs(3 if z else 1))),opt_overrides=zc(3 if z else 1),hours=6)
now=[""]; rs=golden.solve_inputs
def si(**kw):
    i=rs(**kw); n=len(kw["prices"])
    if "source" in now[0]: i=dataclasses.replace(i,forecast=dataclasses.replace(i.forecast,second_source=V.SecondSource(capacity_kw=np.full(n,2.0),design_spread_k=5.0),source_cost=np.full(n,0.9)))
    if "coldwin" in now[0]: i=dataclasses.replace(i,limits=dataclasses.replace(i.limits,dhw_blocked=True))
    if "fuel" in now[0]: i=dataclasses.replace(i,forecast=dataclasses.replace(i.forecast,second_source=V.SecondSource(capacity_kw=np.full(n,2.0),design_spread_k=5.0),source_cost=np.full(n,0.02),external_heat_kw=np.full(n,1.0),fuel_sek_per_kwh=FUEL))
    return i
golden.solve_inputs=si
rc=golden.capture; rm=O._multi_start_minimize
def cap2(name,spec):
    now[0]=name
    def boom(*a,**k): raise RuntimeError("planted solver failure")
    O._multi_start_minimize=boom if name.startswith("fail") else rm
    try: return rc(name,spec)
    finally: O._multi_start_minimize=rm
def soft(n,p,q):
    try: hard(n,p,q)
    except BaseException as e: print("INV",n,type(e).__name__)
hard=golden.assert_invariants; golden.assert_invariants=soft
golden.capture=cap2; golden.SCENARIOS=S
exec("logs=[]\n"+body)
