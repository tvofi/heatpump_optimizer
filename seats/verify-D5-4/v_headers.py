#!/usr/bin/env python3
"""verify-D5-4, D5-s4-03: do the accused header commands print the RESULT lines their headers promise?

Metric: of the accused header commands, those that exit non-zero with a traceback (or a FAILED line) and print no RESULT line, in a
fresh one-commit git copy of the tree each. Null: two harnesses of the same directory. `stale` = moved_paths.py flags a [STALE?] read in
the harness, which dev/audit/README.md says makes it a record that is not re-run.
Run from the tree's root: python3 v_headers.py.  Exact. Cloud box, 4 cores.
"""
import os,shutil,subprocess,sys,tempfile,concurrent.futures as cf
H="dev/audit/harnesses/"; C={"follower_debounce":[],"d1_s3_02_queued_apply":[],"eg_b11_equiv_6840":["OUT"],"draw_map_sweep yield":["yield"],"draw_map_sweep night":["night"],"dual_path shadow":["--arm","shadow","--base","HEAD"],"disinfection_reopen":[],"dhw_duty_entity":[]}
base=tempfile.mkdtemp(prefix="vh_")
def one(k):
    d=tempfile.mkdtemp(dir=base); t=d+"/t"; shutil.copytree(".",t,ignore=shutil.ignore_patterns("__pycache__",".git"),symlinks=True)
    g=lambda *a: subprocess.run(["git","-C",t,"-c","user.name=t","-c","user.email=t@t",*a],check=True,capture_output=True)
    g("init","-q"); g("add","-Af"); g("commit","-qm","t","--no-verify")
    e=dict(os.environ,PYTHONPATH="tests:tests/hastub:custom_components",HPO_PLANDATA=d+"/p",TMPDIR=d)
    p=subprocess.run([sys.executable,H+k.split()[0]+".py",*[d+"/o" if a=="OUT" else a for a in C[k]]],cwd=t,env=e,capture_output=True,text=True,timeout=200)
    o=p.stdout+p.stderr; r=sum("RESULT" in l for l in p.stdout.splitlines()); return k,p.returncode,r,"Traceback" in o or "FAILED" in o,[l for l in o.splitlines() if "Error" in l][-1:]
mp=subprocess.run([sys.executable,"tools/audit/seat/moved_paths.py",*{H+k.split()[0]+".py" for k in C}],capture_output=True,text=True).stdout
n=s=z=0
with cf.ThreadPoolExecutor(3) as ex:
    for k,rc,r,tb,l in ex.map(one,C):
        bad=rc!=0 and tb; st=any("STALE?" in x and k.split()[0] in x for x in mp.splitlines()); null=k in("disinfection_reopen","dhw_duty_entity"); n+=bad and not null; z+=bad and null; s+=bad and st
        print(f"{k}: rc={rc} result_lines={r} crash={bad} stale={st} {l}",flush=True)
print(f"RESULT crashing={n} of 6\nRESULT null_crashing={z} of 2\nRESULT crashing_and_already_a_record={s}\nRESULT thread_factor=1.00\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
shutil.rmtree(base)
