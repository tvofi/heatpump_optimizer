"""D9-s3 M2 harness: does the stress gate's sweep judgement see a 2x slowdown confined to one scenario family?
Run from the baseline root:
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 inj.py MODE [ROUNDS]
MODE: none (null), seam2x (positive control: every kernel-seam call 2x CPU, stress's own per_call_cost shape),
      family2x:<key>=<val> (the whole optimize() 2x CPU, only in sweep scenarios whose spec has key==val, e.g. family2x:tariff=True),
      nonseam2x (the whole solve's CPU outside the kernel seams 2x, every scenario).
Instrumented symbol: heatpump_optimizer.optimizer.HeatPumpOptimizer.optimize (wrapped with stress.cpu_scaler) and
ThermalModel seams via stress.SolverWork class attributes. Every sweep scenario (stress.sweep_combinations) is solved
plain and injected, ROUNDS interleaved (median); then stress's own verdict functions are applied:
work_over_verdict (both count channels, factor 1.80), kernel_cost_over_verdict (1.80), solve_cpu_median vs
SWEEP_SOLVE_CPU_FACTOR (sqrt 2), and the per-scenario CPU budget (3.0x its recorded ratio: judged as injected/plain
solve CPU > 3.0, i.e. assuming the plain run sits at its record). Key: the verdict functions' booleans, counted.
RESULT lines: checks_fired (number of the gate's checks that would go red), and the per-channel extremes.
CPU readings are provisional (load1 printed); counts exact.
"""
import os, sys, time, statistics
root=os.getcwd()
for p in ("custom_components","tests/hastub","tests"): sys.path.insert(0,os.path.join(root,p))
mode=sys.argv[1]; rounds=int(sys.argv[2]) if len(sys.argv)>2 else 3
sys.argv=[sys.argv[0]]
import stress
from stress import SolverWork, ThermalModel
from heatpump_optimizer import optimizer as om
print("load1", os.getloadavg()[0], "threads", os.environ.get("OPENBLAS_NUM_THREADS"))
combos=stress.sweep_combinations()
scale=stress.cpu_scaler(2.0)
orig_opt=om.HeatPumpOptimizer.optimize
def solve(spec, inject):
    sb, ss, sd = SolverWork._batch_wrapped, SolverWork._step_wrapped, SolverWork._dhw_step_wrapped
    try:
        if inject=="seam2x":
            SolverWork._batch_wrapped=scale(sb); SolverWork._step_wrapped=scale(ss); SolverWork._dhw_step_wrapped=scale(sd)
        elif inject=="nonseam2x":
            # burn (solve CPU - kernel CPU) again after the solve: outside-kernel cost doubled
            def opt(self,*a,**k):
                t0=time.process_time(); r=orig_opt(self,*a,**k); return r
            pass
        elif inject.startswith("family2x"):
            om.HeatPumpOptimizer.optimize=scale(orig_opt)
        return stress.build_case(**spec)
    finally:
        SolverWork._batch_wrapped, SolverWork._step_wrapped, SolverWork._dhw_step_wrapped = sb, ss, sd
        ThermalModel.simulate_trajectory_batch=sb; ThermalModel.simulate_step=ss; ThermalModel.simulate_dhw_step=sd
        om.HeatPumpOptimizer.optimize=orig_opt
fam=None
if mode.startswith("family2x:"):
    k,v=mode.split(":",1)[1].split("="); fam=(k, eval(v))
rows=[]
for c in combos:
    label=c["label"]; spec={k:v for k,v in c.items() if k!="label"}
    inj = mode if (fam is None or spec.get(fam[0], None)==fam[1]) else "none"
    P=[];I=[]
    for _ in range(rounds):
        p=solve(spec,"none"); i=solve(spec,inj)
        if mode=="nonseam2x":
            extra=(i["solve_cpu_ms"]-i["solver_kernel_ms"])/1000.0
            t=time.process_time()+extra
            while time.process_time()<t: pass
            i=dict(i); i["solve_cpu_ms"]+=extra*1000.0
        P.append(p);I.append(i)
    med=lambda L,key: statistics.median(float(x[key]) for x in L)
    pe,ie=P[0]["solver_evals"],I[0]["solver_evals"]; ps,is_=P[0]["solver_simulate_steps"],I[0]["solver_simulate_steps"]
    vouched=max(ie/pe, is_/ps if ps else 1.0)
    pk,ik=med(P,"solver_kernel_ms"),med(I,"solver_kernel_ms"); pc,ic=med(P,"solve_cpu_ms"),med(I,"solve_cpu_ms")
    same=stress.same_basin(I[0]["result"].objective_value, P[0]["result"].objective_value)
    rows.append(dict(label=label, injected=inj!="none", same=same, evals=ie/pe, sim=(is_/ps if ps else 1.0),
        work_red=stress.work_over_verdict(ie,pe) or stress.work_over_verdict(is_,ps),
        kernel=ik/(pk*vouched) if pk else 1.0, kernel_red=stress.kernel_cost_over_verdict(ik,pk,vouched),
        cpu=ic/(pc*vouched), cpu_budget_red=(ic/pc) > stress.SCENARIO_BUDGET_FACTOR,
        base_ms=pc, obs_ms=ic, ev=ie, base_ev=pe, simn=is_, base_sim=ps))
    r=rows[-1]
    print(f"{label:34s} inj={int(r['injected'])} evals={r['evals']:.4f} sim={r['sim']:.4f} kernel={r['kernel']:.3f} cpu={r['cpu']:.3f}", flush=True)
covered=[r["label"] for r in rows if r["same"]]
med_cpu,nj=stress.solve_cpu_median({r["label"]:r["obs_ms"] for r in rows},{r["label"]:r["ev"] for r in rows},
    {r["label"]:r["simn"] for r in rows},{r["label"]:{"solve_cpu_ms":r["base_ms"],"evals":r["base_ev"],"simulate":r["base_sim"]} for r in rows},covered)
fired={"work":sum(r["work_red"] for r in rows),"kernel":sum(r["kernel_red"] for r in rows),
       "scenario_cpu_budget":sum(r["cpu_budget_red"] for r in rows),"sweep_solve_cpu_median":int(stress.solve_cpu_over_verdict(med_cpu))}
inj=[r for r in rows if r["injected"]]
print("RESULT mode", mode, "rounds", rounds)
print("RESULT scenarios", len(rows), "injected", len(inj), "covered_same_basin", len(covered))
if inj: print("RESULT injected_cpu_ratio min/median/max %.3f/%.3f/%.3f" % (min(r["cpu"] for r in inj), statistics.median(r["cpu"] for r in inj), max(r["cpu"] for r in inj)))
print("RESULT max_kernel_ratio %.3f (factor %.2f)" % (max(r["kernel"] for r in rows), stress.SCENARIO_KERNEL_FACTOR))
print("RESULT sweep_solve_cpu_median %.3f (factor %.3f) judged %d" % (med_cpu, stress.SWEEP_SOLVE_CPU_FACTOR, nj))
print("RESULT checks_fired", sum(fired.values()), fired)
print("load1_end", os.getloadavg()[0])
