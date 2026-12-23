"""Reviewer-built: delta mutants of the P845 verdict at the head, killed or not by the PR's own lifted checks."""
import subprocess,shutil,os,sys
from concurrent.futures import ThreadPoolExecutor
H=os.path.expanduser("~"); SRC=H+"/head"; ST="tests/stress.py"
os.environ["PYTHONPATH"]="tests/hastub"
V="        ok = not solve_cpu_over_verdict(ratio)"
M=[("control",None,None),
("factor_1.05",V,"        ok = ratio <= 1.05"),
("factor_1.45",V,"        ok = ratio <= 1.45"),
("factor_1.00",V,"        ok = ratio <= 1.0"),
("never_fails",V,"        ok = True"),
("always_fallback","    if base_total > 0.0:\n        ratio","    if False:\n        ratio"),
("fallback_open","    ok = sweep_ratio <= SWEEP_BUDGET_RATIO","    ok = True"),
("fallback_closed","    ok = sweep_ratio <= SWEEP_BUDGET_RATIO","    ok = False"),
("inverted_ratio","ratio = head_total / base_total","ratio = base_total / head_total"),
("sum_to_median","ratio = head_total / base_total","ratio = float(np.median([observed_cpu_ms[l] / baseline_work[l]['solve_cpu_ms'] for l in observed_cpu_ms if l in baseline_work]))"),
("verdict_never_over","    return ratio > SWEEP_SOLVE_CPU_FACTOR","    return False"),
("shared_factor_2x","SWEEP_SOLVE_CPU_FACTOR = DETECTION_TARGET ** 0.5","SWEEP_SOLVE_CPU_FACTOR = DETECTION_TARGET"),
("call_site_true","        _sweep_ok,\n        _sweep_detail,","        True,\n        _sweep_detail,")]
def go(m):
    n,a,b=m; d=f"{H}/mutants/{n}"; os.makedirs(d)
    subprocess.run(f"git -C {SRC} archive HEAD | tar -x -C {d}",shell=True,check=True)
    if a:
        t=open(f"{d}/{ST}").read()
        if t.count(a)!=1: return n,f"BAD-MUTANT count={t.count(a)}",""
        open(f"{d}/{ST}","w").write(t.replace(a,b))
    r=subprocess.run([sys.executable,H+"/ev/tools/mutdrive.py",d,"stress"],capture_output=True,text=True,timeout=200)
    shutil.rmtree(d,ignore_errors=True)
    o=(r.stdout[-1800:]+r.stderr[-700:]).replace(H,"~")
    crash="RESULT" not in r.stdout
    return n,"CRASH" if crash else (("SURVIVED" if r.returncode==0 else "KILLED") if a else ("GREEN" if r.returncode==0 else "RED")),o
with ThreadPoolExecutor(4) as ex: rs=list(ex.map(go,M))
with open(H+"/ev/mutants.txt","w") as fh:
    fh.write(open(H+"/ev/HEAD.txt").read())
    for n,s,o in rs: fh.write(f"== {n}: {s}\n{o}\n")
for n,s,o in rs: print(n,s,o if n=="control" or s in("CRASH","RED") else "")
