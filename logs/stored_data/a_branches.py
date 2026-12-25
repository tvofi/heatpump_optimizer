import sys,ast,json,logging
sys.path.insert(0,'tests'); sys.path.insert(0,'<box>/w48')
from datetime import timedelta,timezone
from types import SimpleNamespace as NS
from a_cases import CASES,NOW,T
import custom_components.heatpump_optimizer.manual_plan as mp
SRC=open(mp.__file__).read()
def points(cls):
    out=[]
    for fn in cls.body:
        if not isinstance(fn,ast.FunctionDef): continue
        for n in ast.walk(fn):
            slots=[]
            if isinstance(n,(ast.If,ast.IfExp,ast.While)): slots=[(n,'test',None)]
            elif isinstance(n,ast.comprehension): slots=[(n,'ifs',i) for i in range(len(n.ifs))]
            elif isinstance(n,ast.BoolOp): slots=[(n,'values',i) for i in range(len(n.values))]
            out+=[(fn.name,)+s for s in slots]
    return out
def get(o,f,i): return getattr(o,f) if i is None else getattr(o,f)[i]
def outcome(M):
    out={}
    def rec(k,f):
        try: out[k]=repr(f())
        except Exception as e: out[k]="RAISE "+type(e).__name__+" "+str(getattr(e,'reason',''))
    steps=[NOW+timedelta(minutes=15*i) for i in range(48)]
    naive=[s.replace(tzinfo=None) for s in steps]
    objs={}
    hourly=[NOW+timedelta(hours=i+0.5) for i in range(6)]
    for n,p in CASES.items():
        try:
            d=json.loads(p) if isinstance(p,str) and p.startswith('{') else p
            objs[n]=M.ManualOverride.from_dict(d); out[n]=repr(objs[n])
        except Exception as e: out[n]="RAISE "+type(e).__name__+" "+str(getattr(e,'reason',''))
    try: objs['built_clamped']=M.build_override(dhw_slots=None,space_slots=[{"start":T(2),"end":T(3)}],expires_at=NOW+timedelta(hours=999),now=NOW)
    except Exception as e: out['built']=repr(e)
    try: objs['dhw_on']=M.ManualOverride.from_dict(dict(CASES['null_valid'],dhw_slots=CASES['null_valid']['space_slots']))
    except Exception as e: out['dhw_on']='RAISE '+type(e).__name__
    for n,o in objs.items():
        for c in ("space","dhw"):
            rec((n,c,'hourly'),lambda:o.channel_pins(c,hourly))
            rec((n,c,'given_wide'),lambda:o.channel_pins(c,[NOW+timedelta(hours=1.5)],timedelta(hours=1)))
            for label,st in (("aw",steps),("nv",naive),("one",steps[9:10]),("late",[NOW+timedelta(hours=30)])):
                rec((n,c,label),lambda:o.channel_pins(c,st))
            rec((n,c,'given'),lambda:o.channel_pins(c,steps[:3],timedelta(hours=1)))
            rec((n,c,'cnt'),lambda:o.pinned_step_count(c,steps))
            rec((n,c,'slots'),lambda:o.slots_for(c))
        for h in (0,2.5,50):
            for mode in ("off","auto"):
                rec((n,h,mode),lambda:o.state_at(NOW+timedelta(hours=h),mode))
        rec((n,'dict'),o.to_dict); rec((n,'reply'),o.expiry_reply)
        for h in (0,2.25):
            for zones in ([],[15.0],[25.0]):
                for low in (None,True,False):
                    def j():
                        r=o.judge_now(NOW+timedelta(hours=h),0.25,20.0,zones,low)
                        return (r,o.released_space,o.released_dhw)
                    rec((n,h,str(zones),low),j)
        def solve():
            res=NS(manual_released_space=[1],manual_released_dhw=[],power_schedule=[0.0]*48,dhw_power_schedule=None,timestamps=steps)
            o.record_solve(res); a=(o.not_run_space,o.not_run_dhw,o.released_space)
            res.power_schedule=[3.0]*48; res.dhw_power_schedule=[1.0]*48; o.record_solve(res); return (a,o.not_run_space,o.not_run_dhw)
        rec((n,'solve'),solve)
    return out
def load(tree):
    ns=dict(mp.__dict__); ns['__name__']=mp.__name__
    exec(compile(ast.fix_missing_locations(tree),mp.__file__,'exec'),ns)
    return NS(**ns)
base=outcome(load(ast.parse(SRC)))
assert base==outcome(load(ast.parse(SRC)))
tree=ast.parse(SRC); cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='ManualOverride')
N=len(points(cls)); silent=[]; half=[]
for k in range(N):
    res=[]
    for val in (True,False):
        t=ast.parse(SRC); c=next(n for n in t.body if isinstance(n,ast.ClassDef) and n.name=='ManualOverride')
        fn,o,f,i=points(c)[k]; node=get(o,f,i); text=ast.unparse(node); line=node.lineno
        if i is None: setattr(o,f,ast.Constant(val))
        else: getattr(o,f)[i]=ast.Constant(val)
        got=outcome(load(t))
        res.append(sum(1 for key in set(got)|set(base) if got.get(key)!=base.get(key)))
    row=f"L{line} {fn}: {text}  [forced True: {res[0]} diff, False: {res[1]} diff]"
    if res==[0,0]: silent.append(row)
    elif 0 in res: half.append(row)
print("decision points",N,"outcomes per arm",len(base))
print("never change (both forcings):",len(silent)); print("\n".join(silent))
print("change in only one forcing:",len(half)); print("\n".join(half))
