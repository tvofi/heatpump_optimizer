"""Which existing feature script kills each mutant that survives the oracles; stops its own child at the first FAIL line."""
import subprocess,sys,os,time
from concurrent.futures import ThreadPoolExecutor
M=os.environ['HOME']+'/mut'
def go(n):
    t=time.time(); 
    q=subprocess.Popen([sys.executable,'-u','tests/features.py'],cwd=f'{M}/{n}',stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,env={**os.environ,'PYTHONPATH':'tests/hastub'})
    for l in q.stdout:
        if l.strip().startswith('FAIL '):
            q.kill(); q.wait(); return f'KILLED {n} by features.py after {time.time()-t:.0f}s: {l.strip()[:300]}'
    return f'NO-FAIL {n} rc={q.wait()} {time.time()-t:.0f}s'
with ThreadPoolExecutor(4) as e:
    for f in [e.submit(go,n) for n in sys.argv[1:]]: f.add_done_callback(lambda f: print(f.result(),flush=True))
