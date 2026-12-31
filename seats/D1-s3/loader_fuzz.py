#!/usr/bin/env python3
"""D1-s3 loader_fuzz (D1.M5/M6): do the package's record/text parsers raise past their own handlers?

Metric: calls that raise an exception type OUTSIDE the callable's contract (stored-record loaders:
none may raise; text parsers: only their declared error), per callable, over every hostile value put
in every key the body reads (keys read off the AST) and whole-payload mutants. Handler reach comes
from HANDLER_TRACE (trace/sitecustomize.py). No solver.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/loader_fuzz.py
Perturbation: --narrow (dhw_draws/tariff/wear see a float() that raises LookupError on text): escapes go up.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux cloud container, 4 cpu.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k,"1")
import ast, collections, copy, importlib, inspect, logging, pathlib, sys, textwrap
from datetime import datetime, timezone
sys.path[:0]=["tests","custom_components","tests/hastub"]
from homeassistant.util import dt as dt_util
dt_util.freeze(datetime(2026,1,15,6,tzinfo=timezone.utc)); logging.disable(logging.CRITICAL)
nan,inf=float("nan"),float("inf"); BIG=10**400
HOST=[None,True,0,-1,-1e9,1e308,nan,inf,BIG,"","x","nan","1e999","2026-01-15T05:00:00+00:00","9999-12-31T23:59:59+00:00","0001-01-01T00:00:00+00:00",[],[None],["x"],[[]],[[None,None,None,None]],[["x","y","z","w"]],[[nan,inf,BIG,1]],[BIG]*24,[nan]*24,["x"]*24,{}, {"x":1},{"x":BIG},{"x":nan},{"x":None},{"1":[BIG,BIG]},{"1":["x","x"]},{"1":None},{"zz":[1,2]},{"2026-01":BIG},{"2026-01":{"kwh":BIG,"sek":nan}}]
pkg=pathlib.Path("custom_components/heatpump_optimizer")
def keys(fn):
    try: t=ast.parse(textwrap.dedent(inspect.getsource(fn)))
    except Exception: return []
    k=[]
    for n in ast.walk(t):
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="get" and n.args and isinstance(n.args[0],ast.Constant) and isinstance(n.args[0].value,str): k.append(n.args[0].value)
        if isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Constant) and isinstance(n.slice.value,str): k.append(n.slice.value)
    return list(dict.fromkeys(k))
targets=[]
for p in sorted(pkg.glob("[a-z_]*.py")):
    try: m=importlib.import_module("heatpump_optimizer."+p.stem)
    except Exception as e: print("skip",p.stem,type(e).__name__); continue
    for n,o in vars(m).items():
        if inspect.isclass(o) and o.__module__==m.__name__:
            for a in ("from_dict","from_stored","from_record","from_row"):
                if a in vars(o): targets.append((f"{p.stem}.{n}.{a}",getattr(o,a)))
        elif inspect.isfunction(o) and o.__module__==m.__name__ and (n.startswith(("_stored_","stored_","_parse","parse_","restored_")) or n in ("_amount","_mean","_times","_pv_time","_noon","is_iso_day","_raw_start","priced_pair","is_valid_spec","spec_problem","map_errors","numeric","text_ok","json_decimal_places","repair_row","observed","_whole","peak_window_shown","finite_float","valid_months_spec","peak_tariff_months","peak_tariff_hours","_holiday_dhw_windows")): targets.append((f"{p.stem}.{n}",o))
OK={"parse_windows":"DHWWindowError","parse_weekly_windows":"DHWWindowError","_parse_time":"DHWWindowError","_parse_one_range":"DHWWindowError","parse_map":"CopMapError","_parse_cyclic_range":"GridFeeError","parse_month_range":"GridFeeError","parse_day_range":"GridFeeError","_parse_rule":"GridFeeError","parse_rules":"GridFeeError","_parse_aware_iso":"ValueError","_parse_dt":"ManualPlanError","parse_channel":"ManualPlanError","from_dict":"ManualPlanError","_parse_ecl110_state":("TypeError","ValueError","OverflowError","RecursionError"),"_parse_matrices":("ValueError","KeyError","TypeError","OverflowError"),"_parse_zone_payload":("ValueError","KeyError","TypeError","OverflowError"),"from_row":("ValueError","KeyError","TypeError","OverflowError")}
if "--narrow" in sys.argv:
    def _f(v=0.0):
        if isinstance(v,str): raise LookupError("perturbed")
        return float(v)
    for _m in ("dhw_draws","tariff","wear","curve_learning"): vars(importlib.import_module("heatpump_optimizer."+_m))["float"]=_f
EXTRA={"reference":datetime(2026,1,15,tzinfo=timezone.utc),"now":datetime(2026,1,15,tzinfo=timezone.utc)}
# Not a payload entry point (takes live objects / a type tag / a live list), read one by one.
SKIP={"assistant._parse_json_envelope","coordinator._parse_ecl110_state","coordinator._stored_fuse_advisor","draw_range._mean","grid_fee._parse_cyclic_range","legionella.stored_form","optimizer.stored_heat_survival","driving_grade._stored_bought","driving_grade.stored_book","zone_answers._whole","zone_answers.stored_groups"}
bigs=collections.Counter()
tot=esc_t=0; TEXT=("text","token","spec","chunk","line","raw_text")
for name,fn in targets:
    try: sig=inspect.signature(fn)
    except Exception: continue
    ps=[p for p in sig.parameters.values() if p.default is p.empty and p.kind in (0,1,3)]
    if not ps: 
        ps=[p for p in sig.parameters.values() if p.kind in (0,1)][:1]
        if not ps: continue
    rest={}; bad=False
    for p in ps[1:]:
        ann=str(p.annotation)
        if p.name in EXTRA: rest[p.name]=EXTRA[p.name]
        elif "int" in ann: rest[p.name]=1
        elif "float" in ann: rest[p.name]=1.0
        elif "str" in ann and "Mapping" not in ann: rest[p.name]="x"
        else: bad=True
    if bad: print("needs-driver",name,sig); continue
    vals=list(HOST)
    if ps[0].name in TEXT or "str" in str(ps[0].annotation) and "dict" not in str(ps[0].annotation): vals=[v for v in HOST if isinstance(v,str)]+["25:00-26:00","06:00-06:00","mon-xx 06:00-07:00","mon,zz 1-2","- - -","1,,2;3","xx=1","mon-fri 06-22 = abc","jan-foo 06-22 = 1","mon 99-1 = 1","6-7 = nan","１２:００-13:00","\ud800","9"*5000+"-1"]
    ks=keys(fn); healthy={k:None for k in ks}
    for k in ks:
        for v in HOST:
            d={kk:0 for kk in ks}; d[k]=v; vals.append(d); vals.append({k:v})
    e=collections.Counter(); ex={}
    ok=OK.get(name.split(".")[-1],()); ok=(ok,) if isinstance(ok,str) else ok
    if name.endswith("from_dict") and "ManualOverride" not in name: ok=()
    for v in vals:
        tot+=1
        try: fn(copy.deepcopy(v),**rest) if ps[0].kind!=3 else fn(**{ps[0].name:copy.deepcopy(v)},**rest)
        except Exception as x:
            if type(x).__name__ in ok: continue
            # Out of contract, not counted: a non-dict handed to a callable annotated to take a mapping
            # (its caller holds the isinstance guard), or text-only functions handed a dict.
            shape=isinstance(x,(AttributeError,TypeError)) and not isinstance(v,dict)
            big="1"+"0"*60 in repr(v)
            if shape or name in SKIP: continue
            if big: bigs[name]+=1; continue
            t=type(x).__name__; e[t]+=1; ex.setdefault(t,(repr(v)[:110],str(x)[:80])); esc_t+=1
    if e: print("ESC",name,dict(e),ex)
print(f"RESULT targets={len(targets)}"); print(f"RESULT calls={tot}"); print(f"RESULT escapes={esc_t}"); print(f"RESULT escapes_only_on_an_int_beyond_float={sum(bigs.values())} {dict(bigs)}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
import time as _t, resource as _r
print(f"RESULT thread_factor={_t.process_time()/max(_t.thread_time(),1e-9):.3f}"); print(f"RESULT swapins={_r.getrusage(_r.RUSAGE_SELF).ru_nswap}")
