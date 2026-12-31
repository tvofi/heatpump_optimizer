"""Attacks on the descendant kill: does the stopped run end at once, read as the whole run does, and leave nothing?"""
import sys,os,subprocess,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
W=Path.cwd(); sys.path.insert(0,str(W/'tests')); import mutation_table as m
D=Path(os.environ['HOME'])/'rv/p'
HEAD=(D/'slow.py').read_text().split("subprocess.Popen([")[0]
SL="'import time;time.sleep(25.%d)'"
END="R.check('x',False)\nsys.exit(R.close('P'))\n"
B={'child':f"subprocess.Popen([sys.executable,'-c',{SL}])\n",
'grandchild':f"subprocess.Popen([sys.executable,'-c','import subprocess,sys,time;subprocess.Popen([sys.executable,\"-c\",\"import time;time.sleep(25.%d)\"]);time.sleep(25.%d)'])\ntime.sleep(1.5)\n",
'own_session_child':f"subprocess.Popen([sys.executable,'-c',{SL}],start_new_session=True)\n",
'orphan':f"subprocess.run([sys.executable,'-c','import subprocess,sys;subprocess.Popen([sys.executable,\"-c\",\"import time;time.sleep(25.%d)\"])'])\n",
'patched_popen':"class F:\n    def __init__(s,*a,**k): raise RuntimeError('fake')\nsubprocess.Popen=F\n",
'patched_popen_swallowed':"subprocess.Popen=lambda *a,**k: None\ntry: R.check('y',False)\nexcept Exception: pass\n",
'no_ps':"os.environ['PATH']=''\n"}
g=m.ScriptRun(0,0,0.0)
def one(a):
    i,(k,b)=a; b=b.replace('%d',str(700+i)); (D/f'k_{k}.py').write_text(HEAD+b+END)
    r=m.run_script(f'k_{k}.py',D,60,stop=True)
    left=subprocess.run(['pgrep','-fc',f'^[^ ]*python[^ ]* -c import time;time.sleep.25.{700+i}'],capture_output=True,text=True).stdout.strip()
    return f"{k:24} stopped={r.stopped} rc={r.rc} timed_out={r.timed_out} killed={m.killed(k,r,g)} {r.seconds:.1f}s left={left}"
with ThreadPoolExecutor(4) as ex:
    for l in ex.map(one,enumerate(B.items())): print(l,flush=True)
