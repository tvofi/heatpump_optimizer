"""Can a plan be made with an old value? argv: tree part. Every answer of a long-lived model is held against a fresh model on a deep copy of its parameters.
parts: walk (random edits), hidden (an object that has a hash and can be edited inside), opcodes (an edit at every bytecode of the build), threads (real ones)"""
import sys; from rc import *; load(sys.argv[1]); part=sys.argv[2]
import threading,time
from heatpump_optimizer import zone_physics as zp, defrost
from heatpump_optimizer.thermal_model import ThermalModel as M, ThermalParameters as P, ThermalState as S
def ok(m,s,seed=5,n=2):
    a=walk(m,s,seed,n); f=M(copy.deepcopy(m.params)); f._emitter_factor=m._emitter_factor; return a==walk(f,s,seed,n)
SC=("buffer_tank_volume","slab_heat_transfer","heat_loss_coefficient","room_thermal_mass","slab_thermal_mass","tank_room_temp","max_electrical_power","buffer_max_temp","internal_gains","wind_sensitivity")
if part=="walk":
    n=st=0; seen={}
    for h in range(int(sys.argv[3]),int(sys.argv[4])):
        rnd=random.Random(h); p=random_params(rnd); m=M(p); s=states(p,rnd); ok(m,s)
        for e in range(14):
            p=m.params; k=rnd.choice(("scalar","list","slice","append","table","counts","rows","replace","copycopy","deep","back","delete_cache","zones","list_obj","swap_model_param"))
            if k=="scalar": f=rnd.choice(SC); setattr(p,f,getattr(p,f)*rnd.choice((.6,1.4)))
            elif k=="list" and p.internal_gains_profile: p.internal_gains_profile[rnd.randrange(24)]+=.5
            elif k=="slice" and p.internal_gains_profile: p.internal_gains_profile[:]=[rnd.random()]*24
            elif k=="append": p.dhw_hourly_draw_pattern[7]=p.dhw_hourly_draw_pattern[7]*3+.1 if len(p.dhw_hourly_draw_pattern)>7 else None
            elif k=="table" and p.defrost_derate: p.defrost_derate.factors[rnd.randrange(3)][0]=rnd.uniform(.6,1); p.defrost_derate._factor_memo.clear()
            elif k=="counts" and p.defrost_derate: p.defrost_derate.counts[0][0]+=20; p.defrost_derate._factor_memo.clear()
            elif k=="rows" and p.defrost_derate: p.defrost_derate.duty[1]=[.2]*len(p.defrost_derate.duty[1]); p.defrost_derate.duty_counts[1]=[99]*len(p.defrost_derate.duty_counts[1]); p.defrost_derate._factor_memo.clear()
            elif k=="replace": m.params=dataclasses.replace(p,slab_heat_transfer=p.slab_heat_transfer*1.3)
            elif k=="copycopy": m.params=copy.copy(p); p.room_thermal_mass*=5; m.params.buffer_tank_volume*=1.1
            elif k=="deep": m.params=copy.deepcopy(p); m.params.heat_loss_coefficient*=1.2
            elif k=="back": f=rnd.choice(SC); o=getattr(p,f); setattr(p,f,o*2); ok(m,s); setattr(p,f,o)
            elif k=="delete_cache": p._dhw_pattern_cache=None; p._buffer_ua_cache=None
            elif k=="zones" and p.zone_groups: p.zone_groups=tuple(dataclasses.replace(z,ua_share=z.ua_share*1.2) for z in p.zone_groups)
            elif k=="list_obj": p.internal_gains_profile=[rnd.random() for _ in range(24)]
            elif k=="swap_model_param": q=dataclasses.replace(p); q.room_thermal_mass*=1.5; m.params=q
            else: k="(nothing)"
            good=ok(m,s,rnd.randrange(999)); n+=1; seen[k]=seen.get(k,0)+1
            if not good: st+=1; print("STALE",h,e,k)
    print("walk compared",n,"stale",st,seen)
if part=="hidden":
    # an object with a hash whose inside can be edited, standing in a parameter field that the plant itself keeps
    # a field added later that holds an object with a hash and an editable inside; the plant's zone masses are made from it
    from heatpump_optimizer.zone_groups import ZoneGroupSpec as Z
    class ByValue:
        def __init__(self,x): self.x=x
        def __eq__(self,o): return self.x==o.x
        __hash__=object.__hash__
    class ById:
        def __init__(self,x): self.x=x
    class NoHash(ByValue): __hash__=None
    @dataclasses.dataclass
    class Later(P):
        rule: object=None
        __setattr__=P.__setattr__
        @property
        def zones(self): return tuple(dataclasses.replace(z,thermal_mass_kwh_per_k=self.rule.x) for z in self.zone_groups)
    zg=tuple(Z(f"z{i}",f"R{i}",ua_share=1.+i) for i in range(3)); s=S(room_temperature=20.,slab_temperature=24.,outdoor_temperature=-9.,zone_temperatures=(20.,21.,19.),zone_slab_temperatures=(20.,21.,19.))
    for cls in (NoHash,ByValue,ById):
        for then in ("nothing","the same object assigned again","another field assigned to its own value","another field assigned a new value"):
            p=Later(zone_groups=zg,zone_loss_ratios=(1.,1.,1.),rule=cls(2.)); m=M(p); m.simulate_step(s,1.,0.)
            p.rule.x=.6
            if then.startswith("the same"): p.rule=p.rule
            if then.endswith("own value"): p.room_thermal_mass=float(p.room_thermal_mass)
            if then.endswith("new value"): p.room_thermal_mass*=1.1
            q=copy.deepcopy(p); q.__dict__.pop("_stamp",None)
            print(f"{cls.__name__:8} edited inside, then {then:42}:", "right" if walk(m,s,5,2,False)==walk(M(q),s,5,2,False) else "STALE")
    # which objects of a parameters object built from every matrix setup have a hash and a writable inside?
    import json; found={}; editable={}
    def inside(v):
        if isinstance(v,(tuple,frozenset)): return any(map(inside,v))
        return not isinstance(v,(int,float,str,bytes,type(None))) and not (dataclasses.is_dataclass(v) and v.__dataclass_params__.frozen and not any(inside(getattr(v,f.name)) for f in dataclasses.fields(v)))
    for k,n,c in json.load(open(sys.argv[3])):
        p=P.from_config(c); M(p).simulate_step(S(room_temperature=20.,slab_temperature=24.,outdoor_temperature=0.),1.,0.)
        for f,v in vars(p).items():
            if f=="_stamp": continue
            if zp._editable(v): editable[f]=editable.get(f,0)+1
            elif inside(v): found[f]=type(v).__name__
    print("fields with a hash and an editable inside, over all matrix setups:",found); print("editable fields met:",editable)
if part=="opcodes":
    codes={zp._PreparedPlant.__init__.__code__}|({zp._own_copy.__code__} if hasattr(zp,"_own_copy") else set())|{zp._stamp.__code__,zp._editable.__code__}
    s=S(room_temperature=20.3,slab_temperature=24.,outdoor_temperature=-3.,upper_floor_temperature=21.,lower_floor_temperature=19.,buffer_tank_temperature=41.)
    KINDS={"1z":dict(buffer_tank_volume=300.,mixing_valve_mode="manual"),"2z":dict(two_zone_enabled=True,buffer_tank_volume=300.,mixing_valve_mode="manual")}
    def assign(f,x): return lambda p:setattr(p,f,getattr(p,f)*x)
    def gains(p): p.internal_gains_profile[:]=[1.9]*24
    def table(p): p.defrost_derate.factors[2][1]=.55; p.defrost_derate.counts[2][1]=99
    E={"assign buffer":assign("buffer_tank_volume",.3),"assign slab":assign("slab_heat_transfer",2.),"assign loss":assign("heat_loss_coefficient",1.7),"gains in place":gains,"table in place":table}
    for late in ((False,True) if sys.argv[3:4]!=['asbuilt'] else (False,)):
        tot=bad=0; per={}
        for hk,kw in KINDS.items():
            for en,ed in E.items():
                k=int(sys.argv[4]) if len(sys.argv)>4 else 0
                while True:
                    p=P(internal_gains_profile=[.1]*24,defrost_derate=defrost.DefrostDerate(),**kw); m=M(p); c=[0]; hit=[]
                    def loc(fr,ev,a):
                        fr.f_trace_opcodes=True
                        if ev=="opcode":
                            if c[0]==k: hit.append(1); sys.settrace(None); ed(p)
                            c[0]+=1
                        return loc
                    def tr(fr,ev,a):
                        if fr.f_code in codes and not hit: fr.f_trace_opcodes=True; return loc
                    sys.settrace(tr)
                    try: m.simulate_step(s,1.,0.)
                    finally: sys.settrace(None)
                    if not hit: break
                    if late: m._prepared_plant.stamp=zp._stamp(p); m._prepared_plant.seen=m._prepared_plant.watch(p)
                    tot+=1; g=ok(m,s,7,1); bad+=not g; per[en]=per.get(en,0)+(not g); k+=max(1+2*late,int(sys.argv[5]) if len(sys.argv)>5 else 1)
        print("CONTROL stamp and seen taken last" if late else "as built","edits placed",tot,"stale at the next step",bad,per)
if part=="aba":
    # A field moved away and back by another thread while the plant is made: equal parameters, plant made of the value in between
    o=zp.zone_arrays
    p=P(); m=M(p); s=S(room_temperature=20.,slab_temperature=24.,outdoor_temperature=0.); v=p.slab_heat_transfer
    def mid(z): p.slab_heat_transfer=v*3; r=o(p.zones); p.slab_heat_transfer=v; return r
    zp.zone_arrays=mid
    try: m.simulate_step(s,1.,0.)
    finally: zp.zone_arrays=o
    print("moved away and back during the build: later steps equal to fresh:",ok(m,s))
if part=="threads":
    sys.setswitchinterval(1e-6); end=time.time()+float(sys.argv[3]); rounds=st=exc=0; n=[0]
    while time.time()<end:
        rnd=random.Random(rounds); p=P(internal_gains_profile=[.1]*24,defrost_derate=defrost.DefrostDerate(),two_zone_enabled=rounds%2==1,buffer_tank_volume=300.,mixing_valve_mode="manual")
        m=M(p); s=S(room_temperature=20.3,slab_temperature=24.,outdoor_temperature=-3.,upper_floor_temperature=21.,lower_floor_temperature=19.,buffer_tank_temperature=41.); stop=[0]; errs=[]
        def w():
            try:
                for i in range(60):
                    f=rnd.choice(SC); x=getattr(p,f); setattr(p,f,x*(1.3 if i%2 else .8)); p.internal_gains_profile[i%24]=i*.05; p.defrost_derate.factors[i%3][i%2]=.6+.005*i; p.defrost_derate.counts[i%3][i%2]=50
            except Exception as e: errs.append(repr(e))
        def r():
            try:
                while not stop[0]: m.simulate_step(s,1.,0.); n[0]+=1
            except Exception as e: errs.append(repr(e))
        T=[threading.Thread(target=r) for _ in range(2)]; W=threading.Thread(target=w); [t.start() for t in T]; W.start(); W.join(); stop[0]=1; [t.join() for t in T]
        p.defrost_derate._factor_memo.clear(); rounds+=1; g=ok(m,s); st+=not g; exc+=len(errs)
        if errs and exc<4: print(errs[:2])
    print("threads rounds",rounds,"steps under edits",n[0],"stale at rest",st,"exceptions",exc)
