import subprocess,sys,os,signal,time
from concurrent.futures import ThreadPoolExecutor
def desc(root):
    P={}
    for l in subprocess.run(['ps','-eo','pid=,ppid='],capture_output=True,text=True).stdout.splitlines():
        a,b=map(int,l.split()); P.setdefault(b,[]).append(a)
    o=[];t=[root]
    while t:
        for c in P.get(t.pop(),[]): o.append(c);t.append(c)
    return o
def alive(p):
    try: return open(f'/proc/{p}/stat').read().rsplit(')',1)[1].split()[0]!='Z'
    except OSError: return False
def one(a):
    arm,sig,n=a
    p=subprocess.Popen([sys.executable,os.environ['HOME']+'/rv/sess.py',arm],start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    time.sleep(9); kids=desc(p.pid); t=time.time()
    for _ in range(n):
        os.killpg(p.pid,getattr(signal,'SIG'+sig)); time.sleep(1.5)
        if p.poll() is not None: break
    try: p.wait(5); w='parent ended'
    except subprocess.TimeoutExpired: w='parent still waits after %.0fs'%(time.time()-t)
    left=[k for k in kids if alive(k)]
    for k in left: os.kill(k,9)
    if p.poll() is None: p.kill()
    return f'{arm:5} SIG{sig} x{n}: {w}; drivers started {len(kids)}, still alive {len(left)}'
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,[(a,s,n) for a in('whole','stop') for s,n in(('INT',1),('INT',3),('TERM',1))]): print(r)
