"""start_gap_dropped against each feature script holding settlement checks; ignores the recorded_at check, which fails only for want of .git in the copy."""
import subprocess,sys,os,time
from concurrent.futures import ThreadPoolExecutor
d=os.environ['HOME']+'/mut/start_gap_dropped'
def go(s):
    t=time.time(); q=subprocess.Popen([sys.executable,'-u','tests/'+s],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,env={**os.environ,'PYTHONPATH':'tests/hastub'})
    for l in q.stdout:
        if l.strip().startswith('FAIL ') and 'recorded_at' not in l:
            q.kill(); q.wait(); return f'KILLED start_gap_dropped by {s} after {time.time()-t:.0f}s: {l.strip()[:300]}'
    return f'NO-KILL start_gap_dropped by {s} rc={q.wait()} {time.time()-t:.0f}s'
with ThreadPoolExecutor(3) as e:
    for f in [e.submit(go,s) for s in ('features.py','features_plan.py','guard_pins.py')]: f.add_done_callback(lambda f: print(f.result(),flush=True))
