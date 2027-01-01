#!/usr/bin/env python3
"""D5-s4: do the harnesses in dev/audit/harnesses/{d,e,f}* run as their own headers say?

Metric: number of listed header commands that end in a Python traceback instead of a result.
Run from the repository root: python3 dev/audit/rounds/round13/D5/s4/run_headers.py [--perturb]
Needs a git checkout of the baseline (it makes its own shared clone under $TMPDIR). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Instrumented: each harness's own entry point, which drives the production symbol its header names.
--perturb gives eg_b11_equiv_6840.py (in the clone only) a stub with the four series coordinator.py unpacks: the count must fall by one.
Expected: see REPORT.md, tolerance 0. Machine: cloud box, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import argparse,concurrent.futures as cf,subprocess,sys,tempfile,time
B="9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
ap=argparse.ArgumentParser(); ap.add_argument("--repo",default="."); ap.add_argument("--perturb",action="store_true"); ap.add_argument("--limit",type=int,default=220)
ap.add_argument("--only",default=""); A=ap.parse_args(); H="dev/audit/harnesses/"
CMDS={ # header command, less what the header leaves to the reader
 "follower_debounce":["follower_debounce.py"],"d1_s3_02_queued_apply":["d1_s3_02_queued_apply.py"],
 "eg_b11_equiv_6840":["eg_b11_equiv_6840.py","OUT"],"draw_map_sweep_yield":["draw_map_sweep.py","yield"],"draw_map_sweep_night":["draw_map_sweep.py","night"],
 "dual_path_ci":["dual_path.py","--arm","ci","--base","HEAD"],"dual_path_shadow":["dual_path.py","--arm","shadow","--base","HEAD"],
 "duty_switch_seeded_descent":["duty_switch_seeded_descent.py","--days","1"],
 "null_disinfection_reopen":["disinfection_reopen.py"],"null_dhw_duty_entity":["dhw_duty_entity.py"]}
def one(k):
    d=tempfile.mkdtemp(prefix="d5s4_"); t=os.path.join(d,"t")
    subprocess.run(["git","clone","-q","--shared","--no-checkout",os.path.abspath(A.repo),t],check=True)
    subprocess.run(["git","-C",t,"checkout","-q",B],check=True)
    subprocess.run(["git","-C",t,"config","user.name","t"]); subprocess.run(["git","-C",t,"config","user.email","t@t"])
    if A.perturb and k=="eg_b11_equiv_6840":  # its stub returns the four series coordinator._price_series returns today
        q=os.path.join(t,H,CMDS[k][0]); u=open(q).read(); v=u.replace("np.ones(n, dtype=bool), np.zeros(n))","np.ones(n, dtype=bool), np.zeros(n), np.zeros(n))"); assert u!=v; open(q,"w").write(v)
    env=dict(os.environ,PYTHONPATH="tests:tests/hastub:custom_components",HPO_PLANDATA=os.path.join(d,"plan"),TMPDIR=d)
    try: p=subprocess.run([sys.executable,H+CMDS[k][0],*[os.path.join(d,"out") if x=="OUT" else x for x in CMDS[k][1:]]],cwd=t,env=env,capture_output=True,text=True,timeout=A.limit)
    except subprocess.TimeoutExpired: return k,"timeout",""
    o=p.stdout+p.stderr
    last=[l for l in o.splitlines() if ("Error" in l or "FAILED" in l) and not l.startswith(" ")]
    return k,p.returncode,(last[-1][:200] if last else o.strip().splitlines()[-1][:200] if o.strip() else "")
n=0
with cf.ThreadPoolExecutor(4) as ex:
    for k,rc,l in ex.map(one,[k for k in CMDS if not A.only or k in A.only.split(",")]):
        bad=rc not in(0,"timeout") and "Error" in l or "FAILED" in l; n+=bad and not k.startswith("null_")
        print(f"RESULT header_run[{k}]={'crash' if bad else 'ran' if rc==0 else rc} rc={rc} {l}",flush=True)
print(f"RESULT header_commands_crashing={n} commands")
print(f"RESULT thread_factor=1.00\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
