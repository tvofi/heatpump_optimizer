"""mutants.py <head checkout> <scratch>: each mutant of the heat repairs against the PR's own pins; prints which turn red."""
import sys,os,shutil,subprocess
R,S=sys.argv[1:3]; P="custom_components/heatpump_optimizer/"
V,E,C,T=P+"valve_store.py",P+"emitters.py",P+"coordinator.py",P+"thermal_learning.py"
M={"clean":None,
"stop check gone":(V,"    if not shift.loop_ready(loop_still or loop_stopped(reader), now_h):\n        return 0.0\n",""),
"loop_still ignored":(V,"loop_still or loop_stopped(reader)","loop_stopped(reader)"),
"flow meter not asked":(E,"    return bool(flow.ok and val is not None and val < LOOP_MIN_FLOW_KG_S)","    return False"),
"pump not asked":(E,"        if pump.ok and pump.flag is False:","        if False:"),
"no warm-up":(V,"VALVE_PROBE_WARMUP_H = 0.25","VALVE_PROBE_WARMUP_H = 0.0"),
"sticky again":(V,"        if not regulating and lb <= 0.0:","        if False:"),
"age always renewed":(V,"        if regulating or lb >= active:","        if True:"),
"wiring: loop_still False":(C,"loop_still=circulation.flow_of(self) is not None","loop_still=False"),
"wiring: learner drops loop_still":(T,"now_h, loop_still=loop_still)","now_h)"),
"substeps always 8":(V,"    return min(8, max(1, math.ceil((dt_hours / c_buf) * factor)))","    return 8"),
"substeps always 1":(V,"    return min(8, max(1, math.ceil((dt_hours / c_buf) * factor)))","    return 1"),
"factor 4 to 2.5":(V,"factor = 4.0 if","factor = 2.5 if"),
"shortcut ignores the end":(V,"(tank_c >= lift_c) & (t_end >= lift_c) & (t_end >= floor_c)","(tank_c >= lift_c)"),
"shortcut ignores the floor":(V,"(t_end >= lift_c) & (t_end >= floor_c)","(t_end >= lift_c)"),
"clip never":(V,"    if capped:\n","    if False:\n"),
"low part never":(V,"        if bool(np.any(f_lo > 0.0)):","        if False:")}
def job(i,n):
    d=f"{S}/m{i}"; os.makedirs(d); [shutil.copytree(f"{R}/{x}",f"{d}/{x}",symlinks=True,ignore=shutil.ignore_patterns("mutation_ledger","golden")) for x in ("custom_components","tests")]
    if M[n]:
        f,a,b=M[n]; t=open(f"{d}/{f}").read(); assert t.count(a)==1,(n,t.count(a)); open(f"{d}/{f}","w").write(t.replace(a,b))
    r=subprocess.run([sys.executable,"-c","import sys;sys.path[:0]=['tests/hastub','tests','custom_components']\nimport guard_pins as g\nfor k,v in g._r12_late_repairs_pins().items():\n  if not v: print('RED',k)\nprint('done')"],cwd=d,capture_output=True,text=True)
    o=r.stdout.strip().splitlines(); return n,[x for x in o if x!="done"] or (["SURVIVES"] if "done" in o else ["CRASH "+r.stderr[-200:]])
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex:
    for n,o in ex.map(lambda a:job(*a),enumerate(M)): print(n,"->",o,flush=True)
