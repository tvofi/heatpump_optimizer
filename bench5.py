#!/usr/bin/env python3
"""bench5.py <out.tsv> <arm,arm..|all> <rows: all|serving|name,..> [jitters]: each (row, arm, price jitter) solved by the
production optimizer at the audited head; an arm takes one item out by replacing its function. `base` and `null` are the same code.
Run from the root of a tree at the head: OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:. python3 bench5.py ..."""
import sys, os, time, math, hashlib
sys.path[:0]=["tests","tests/hastub","."]
import numpy as np, multiprocessing as mp
import golden
import importlib
PK=golden.HeatPumpOptimizer.__module__.rsplit(".",1)[0]   # the package copy the test builders use, not a second one
O,D,L,F,TF,V=(importlib.import_module(PK+"."+m) for m in ("optimizer","dhw_planner","duty_legs","fd_gradient","tariff","valve_store"))
import golden as G
S=dict(G.SCENARIOS)
def var(n,b,**k):
    d={x:(dict(v) if isinstance(v,dict) else v) for x,v in S[b].items()}
    for a,v in k.items(): d[a]={**(d.get(a) or {}),**v} if isinstance(v,dict) else v
    S[n]=d
STORE={"mixing_valve_mode":"manual","buffer_tank_volume":750.0,"buffer_max_temperature":70.0}
TAR={"peak_price_per_kw":60.0,"peak_threshold_kw":2.0,"peak_window_minutes":60,"baseline_load_kw":1.0}
for b in ("winter_two_zone_dhw","winter_single_dhw","shoulder_two_zone","extreme_prices"):
    var(b+"+tariff",b,opt_overrides=TAR); var(b+"+tariff_cycle",b,opt_overrides={**TAR,"cycling_cost":1.0})
var("wood_coil_cool","wood_coil",state_overrides={"wood_tank_temperature":42.0}); var("wood_coil_small","wood_coil",config_overrides={"wood_tank_volume":100.0})
import datetime as _dt
for b in ("winter_two_zone_dhw","winter_single_dhw","shoulder_two_zone","extreme_prices"):
    var(b+"+today",b,opt_overrides={**TAR,"peak_threshold_kw":3.0,"peak_today":(G.START.toordinal(),5.0)})
EXTRA=[]
for b in ("winter_two_zone_no_dhw","winter_single_no_dhw","shoulder_two_zone","valve_storage_low_target","cycling_cost","extreme_prices"):
    for c in (35.0,45.0,55.0): var(f"{b}+out{int(c)}",b,param_overrides={"pump_max_outlet_c":c}); EXTRA.append(f"{b}+out{int(c)}")
WOOD=[]
for t in (25.0,30.0,35.0):
    for v in (100.0,300.0): var(f"wood_coil+{int(t)}c{int(v)}l","wood_coil",state_overrides={"wood_tank_temperature":t,"dhw_temperature":46.0},config_overrides={"wood_tank_volume":v}); WOOD.append(f"wood_coil+{int(t)}c{int(v)}l")
LEGS={"serves_duty_legs":True,"clamp_planned_levels":True}
for b in ("winter_single_dhw","winter_two_zone_dhw","shoulder_two_zone","extreme_prices"):
    var(b+"+legs",b,opt_overrides=LEGS)
    var(b+"+legs_min",b,opt_overrides={**LEGS,"mode_leg_heat_min_minutes":10.0,"mode_leg_dhw_min_minutes":10.0})
    var(b+"+part3",b,param_overrides={"cop_partload_derate":0.3})
    var(b+"+part3legs",b,param_overrides={"cop_partload_derate":0.3},opt_overrides=LEGS)
    var(b+"+clamp",b,opt_overrides={"clamp_planned_levels":True})
for b in ("winter_two_zone_dhw","winter_two_zone_no_dhw","valve_storage","wood_two_tank","winter_single_dhw","everything_on"):
    for c in (40.0,50.0): var(f"{b}+out{int(c)}",b,param_overrides={"pump_max_outlet_c":c})
for b in ("winter_two_zone_dhw","shoulder_two_zone","extreme_prices"):
    var(b+"+combi",b,two_zone=True,config_overrides=STORE,param_overrides={"dhw_combi_tank_enabled":True},state_overrides={"dhw_temperature":50.0,"buffer_tank_temperature":50.0})
    var(b+"+combi_cold",b,two_zone=True,config_overrides=STORE,param_overrides={"dhw_combi_tank_enabled":True},state_overrides={"dhw_temperature":38.0,"buffer_tank_temperature":38.0})
def _drop(kw):
    def f(orig):
        def g(*a,**k): k.pop(kw,None); return orig(*a,**k)
        return g
    return f
import inspect,textwrap
def _src(mod,cls,name,*reps):
    """the item taken out of the function's own text, compiled in its module"""
    def f(orig):
        t=textwrap.dedent(inspect.getsource(orig))
        for a,b in reps:
            assert t.count(a)==1,(name,a,t.count(a)); t=t.replace(a,b)
        ns={}; exec("from __future__ import annotations\n"+t,mod.__dict__,ns); return ns[name]
    return (cls or mod,name,f)
ARMS={
 "lp_unmapped":[_src(D,D.DhwPlanner,"_plan_dhw_min_cost",("b_parts.append(g(headroom))","b_parts.append(headroom)"),("-eye * slope","-eye"),("prices * (p_dhw_max / g(p_dhw_max)) / cop","prices / cop"))],
 "rank_at_walk":[_src(O,O.HeatPumpOptimizer,"_optimize_with_dhw",("if self.model.params.cop_partload_derate else walk[4]","if False else walk[4]"))],
 "no_shared_replan":[_src(O,O.HeatPumpOptimizer,"_co_optimize",("shared = self.model.params.cop_partload_derate and np.any(","shared = False and np.any("))],
 "no_midway_cop":[_src(O,O.HeatPumpOptimizer,"_deferred_energy_cost",('if "buffer" in caps else None','if False else None'))],
 "derate_gates_off":[(D,"beside_series",lambda o:lambda d,*a:o(max(d or 0.0,1e-9),*a)),
   _src(O,O.HeatPumpOptimizer,"_optimize_with_dhw",("if self.model.params.cop_partload_derate else walk[4]","if True else walk[4]")),
   _src(O,None,"_combi_flux_exchange",("if model.params.cop_partload_derate else None","if True else None"))],
 "exact_score":[(TF,"_tie_blend",lambda o:lambda gap,*a:np.zeros(np.shape(gap)) if np.ndim(gap) else 0.0)],
 "no_today_floor":[(TF,"_window_thresholds",lambda o:lambda bill,n:bill.threshold_kw)],
 "planted_branch":[_src(O,None,"_with_continuation",("opt._floor_l1_scale = 0.5","maxiter = maxiter + 1 if opt.model.params.wood_tank_configured else maxiter\n    opt._floor_l1_scale = 0.5"))],
 "base":[],"null":[],
 "no_free_batch":[(O,"_multi_start_minimize",_drop("free_batch"))],
 "no_continuation":[(O,"_with_continuation",lambda o:lambda opt,first,pair,b,c,m:c)],
 "winner_only":[(O,"_committed_ends",lambda o:lambda opt,res:np.asarray(res.x,dtype=float))],
 "no_descent_memo":[(O,"_run_once",lambda o:lambda m,b,fun,x0,**s:m(fun,x0,**s))],
 "no_serve_solved":[(L,"serve_solved",lambda o:lambda s,b,d,f,r,a:(s,b))],
 "serve_clear_only":[(L,"serve_solved",lambda o:lambda s,b,d,f,r,a:(L.served_heating(s,d,f,r),b))],
 "serve_one_round":[(L,"_SERVED_ROUNDS",lambda o:1)],
 "no_beside":[(D.DhwPlanner,"beside",lambda o:lambda self,b:self),(D,"beside_series",lambda o:lambda *a,**k:None)],
 "hard_tie_switch":[(TF,"_tie_blend",lambda o:lambda gap,*a:(np.asarray(gap)<0.5*TF._PEAK_TIE_BAND).astype(float) if np.ndim(gap) else float(gap<0.5*TF._PEAK_TIE_BAND))],
 "descent_plateau":[(TF,"_descent_topk_sum",lambda o:TF._plateau_aware_topk_sum),(TF,"_descent_topk_sum_batch",lambda o:TF._plateau_aware_topk_sum_batch)],
 "no_coil_debit":[(D,"dhw_coil_debit",lambda o:lambda *a,**k:(0.0,0.0))],
 "no_leg_tolerance":[(L,"LEG_TOLERANCE_MINUTES",lambda o:0.0)],
}
def serving(name):
    d=S[name];o=d.get("opt_overrides") or {};p=d.get("param_overrides") or {}
    r=["no_descent_memo"]
    if p.get("pump_max_outlet_c"): r.append("no_free_batch")
    if d.get("two_zone"): r.append("no_continuation")
    if o.get("cycling_cost") or o.get("clamp_planned_levels"): r.append("winner_only")
    if o.get("serves_duty_legs"): r+=["no_serve_solved","serve_clear_only","serve_one_round","no_leg_tolerance"]
    if o.get("peak_price_per_kw"): r+=["exact_score","hard_tie_switch","descent_plateau"]
    if (d.get("config_overrides") or {}).get("dhw_wood_coil_enabled"): r.append("no_coil_debit")
    if p.get("cop_partload_derate"): r+=["no_beside","lp_unmapped","rank_at_walk","no_shared_replan"]
    if d.get("two_zone"): r.append("no_midway_cop")
    if (d.get("config_overrides") or {}).get("wood_tank_top_entity"): r.append("planted_branch")
    return r
def solve(t):
    name,arm,j=t; saved=[]
    try:
        for m,a,f in ARMS[arm]:
            old=m.__dict__[a] if isinstance(m,type) else getattr(m,a); saved.append((m,a,old)); setattr(m,a,f(old))
        real=G.make
        if j:
            def mk(**k):
                b=real(**k); b["prices"]=b["prices"]*(1+1e-3*np.random.default_rng(j).standard_normal(len(b["prices"]))); return b
            G.make=mk
        keep={}
        oo=O.HeatPumpOptimizer.optimize
        def cap(self,*a,**k): keep["r"]=oo(self,*a,**k); keep["o"]=self; return keep["r"]
        O.HeatPumpOptimizer.optimize=cap; t0=time.process_time()
        try: G.capture(name,S[name])
        except SystemExit: pass   # golden's own invariant refusal, after the solve: the row is kept
        finally: O.HeatPumpOptimizer.optimize=oo; G.make=real
        cpu=time.process_time()-t0; r=keep["r"]; c=keep["o"].config
        lo=c.min_temp; room=np.asarray(r.room_temp_trajectory,float)
        cold=float(np.clip(lo-room,0,None).sum()*.25)
        un=float((np.asarray(r.power_schedule)*L.unserved_heating(r.power_schedule,r.dhw_power_schedule,O._duty_floor(keep["o"]),O._leg_rule(keep["o"]))).sum()*.25) if len(r.dhw_power_schedule) else 0.
        dh=np.asarray(r.dhw_temp_trajectory,float); 
        return (name,arm,j,f"{r.objective_value:.6f}",f"{r.predicted_cost:.6f}",f"{r.deferred_energy_cost:.6f}",f"{r.dhw_breach_cost:.6f}",f"{cold:.4f}",f"{un:.4f}",f"{dh.min() if dh.size else math.nan:.3f}",f"{cpu:.3f}",r.status,hashlib.sha1(np.round(np.r_[r.power_schedule,r.dhw_power_schedule],6).tobytes()).hexdigest()[:8])
    except Exception as e: return (name,arm,j,"ERR",repr(e)[:200])
    finally:
        for m,a,old in reversed(saved): setattr(m,a,old)
if __name__=="__main__":
    out,arms,rows=sys.argv[1:4]; J=int(sys.argv[4]) if len(sys.argv)>4 else 1
    names=EXTRA if rows=="extra" else WOOD if rows=="wood" else list(S) if rows in("all","serving") else rows.split(",")
    ts=[]
    for n in names:
        al=["base","null"]+(serving(n) if arms=="all" else [a for a in arms.split(",") if rows!="serving" or a in serving(n)])
        if len(al)==2: continue
        ts+=[(n,a,j) for j in range(J) for a in al]
    ts.sort(key=lambda t:t[2])
    with mp.get_context("fork").Pool(4,maxtasksperchild=8) as p, open(out,"w") as f:
        f.write("row\tarm\tjitter\tobjective\tcost\tdeferred\tdhw_breach\tcold_Kh\tunserved_kWh\tdhw_min\tcpu_s\tstatus\tplan\n")
        for x in p.imap_unordered(solve,ts): f.write("\t".join(map(str,x))+"\n"); f.flush()
    print("DONE",len(ts))
