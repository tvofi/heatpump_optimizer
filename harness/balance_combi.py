"""balance_combi.py BALANCE2_DIR N SEED: the round 2 finder's balance2.run on N random combi houses (four store kinds, one and two zones, both circuits, direct slab, step length). LEAK as there."""
import sys,os,io,re,contextlib,collections
sys.path[:0]=[sys.argv[1],'tests/hastub','tests','custom_components']
import numpy as np, types
src=open(sys.argv[1]+'/balance2.py').read(); old="got['q']=a[1] if len(a)>1 else k['dhw_power_thermal'];"; assert src.count(old)==1
# simulate_dhw_step itself caps a charge at the pump's outlet: the books must take the capped heat, not the argument
b=types.ModuleType('balance2'); exec(src.replace(old,old+" got['q']=tm.outlet_bounded_kw(p,p.dhw_store,got['q'],a[0] if a else k['dhw_temp'],dt);"),b.__dict__)
KIND={'unasked':{'combi_store':'unasked'},'layered':{'combi_store':'layered'},'uniform':{'combi_store':'uniform'},'tank_in_tank':{'combi_store':'tank_in_tank'}}
TWO={'two_zone_enabled':True,'two_zone_mode':'on','lower_floor_temp_entity':'sensor.x'}; w=collections.defaultdict(lambda:[0,0.,0.,'']); err=collections.Counter()
for t in range(int(sys.argv[2])):
    r=np.random.default_rng([int(sys.argv[3]),t]); U=lambda a,c: float(r.uniform(a,c)); pick=lambda s:s[int(r.integers(len(s)))]
    kind=pick(list(KIND)); lay=pick(('one','two','direct')); cfg={**KIND[kind],'house_thermal_mass':U(4,14),'heat_loss_coefficient':U(.08,.25),'buffer_tank_volume':U(150,500),'dhw_tank_volume':U(120,400),'combi_dhw_effectiveness':U(.6,1.),'dhw_setpoint':U(45,55)}
    if kind=='uniform': cfg['combi_charge_below']=pick((.3,.5,.7))
    if r.random()<.4: cfg['buffer_max_temperature']=U(50,60)
    if r.random()<.3: cfg['heat_pump_max_outlet_temp']=U(50,60)
    if lay!='one': cfg.update(TWO)
    if lay=='direct': cfg.update(topology_layout='valve_upper_direct_slab',upper_floor_emitter='radiators',lower_floor_emitter='floor')
    dt=pick((.25,.5)); dw=pick((.3,.6,.9)); f=io.StringIO()
    try:
        assert b.tm.ThermalParameters.from_config({**b.B,**cfg}).one_store,'not a combi store'
        with contextlib.redirect_stdout(f): b.run('two floors' if lay!='one' else 'one',cfg,U(0,2.5),dw,n=int(24/dt),dt=dt,buf=U(28,45),out=U(-15,7))
        m=re.search(r'worst step +(\S+) day +(\S+)',f.getvalue()); v=w[f'{kind}, {lay}']; v[0]+=1
        if abs(float(m[2]))>v[1]: v[1:]=[abs(float(m[2])),float(m[1]),f'seed {t} dt {dt}']
    except Exception as e: err[f'{type(e).__name__} {str(e)[:90]}']+=1
for k in sorted(w): print(f'{k:24s} n {w[k][0]:3d} worst day {w[k][1]:.4f} kWh, its worst step {w[k][2]:.4f} {w[k][3]}')
print('houses',sum(v[0] for v in w.values()),dict(err))
