"""v04_sample.py (D11-s3-04). METRIC: of a random sample of the listed unpinned refusals (seed 13, 40 drawn of the 645 whose own self-test takes
under 100 s), those that leave the program's own self-test exit status at its unedited value when emptied; beside each, whether the self-test
executed the statement (the emptied statement appends to a hit file). RUN: $HOME/venv-ci/bin/python3 v04_sample.py CLONES_DIR [--controlled]
NULL/positive arm --controlled: 12 refusals recorded red, drawn with the same seed: they must turn the self-test red."""
import json, queue, random, threading, time
from common import *
import inventory as inv, controls as ctl
HIT='/home/runner/work/heatpump_optimizer/heatpump_optimizer/.git/v04hit'
def rep(p,r):
    if p.endswith('.py'):
        w=f'open({HIT!r},"a").write("x")'
        return w if r=='pass' else r[:-1]+f'({w} and 0)' if r=='return 0' else f'sys.exit({w} and 0)' if r=='sys.exit(0)' else r
    if p.endswith('.sh') and r.strip()==':': return ': "$(echo x >> '+HIT+')"'+r[len(r.rstrip()):]  # the site is the word `die`; its arguments stay
    if p.endswith('.sh'): return '{ echo x >> '+HIT+'; '+r+'; }'
    w=f'process.getBuiltinModule("fs").appendFileSync({HIT!r},"x")'
    return f'return ({w}, 0)' if r=='return 0' else f'({w}, process.exit(0))' if r=='process.exit(0)' else r
H=os.path.expanduser('~/work/')
if '--controlled' in sys.argv:
    n={r['path']:r['sec'] for r in map(json.loads,open(F+'/results_null.jsonl'))}
    u=sorted(r['cell'] for r in map(json.loads,open(F+'/results_sites.jsonl')) if r['state']=='red' and n.get(r['path'],999)<40); cells=random.Random(13).sample(u,12)
elif '--cells' in sys.argv: cells=sys.argv[sys.argv.index('--cells')+1].split(',')
else: cells=[l.split(' ')[0] for l in open(H+'sample40.txt') if l.strip()]
T=ctl.table(); Q=queue.Queue(); out=[]; base={}; lock=threading.Lock(); [Q.put(c) for c in cells]
def unedited(c,p):
    with lock: k=base.get(p)
    if k is None:
        reset(c); k=sbx(c,900,*T[p]['own']).returncode
        with lock: base[p]=k
    return k
def w(c):
    while True:
        try: x=Q.get_nowait()
        except queue.Empty: return
        p,l,k=x.rsplit(':',2); b=unedited(c,p); reset(c); src=inv.read(p); s=next(s for s in inv.sites(p) if (s[0],s[1])==(int(l),int(k)))
        s2=(*s[:5],rep(p,s[5]),*s[6:]); m=inv.mutate(src,s2); open(f'{c}/{p}','wb').write(m if isinstance(m,bytes) else m.encode())
        h=c+'/.git/v04hit'; os.path.exists(h) and os.remove(h); t=time.time(); q=sbx(c,900,*T[p]['own']); hit=os.path.exists(h); hit and os.remove(h)
        out.append((q.returncode==b,hit)); print('SURVIVES' if q.returncode==b else 'NOTICED ','executed' if hit else 'never-executed',f'rc {b}->{q.returncode}',f'{time.time()-t:.0f}s',x,src.split(chr(10))[int(l)-1].strip()[:110],flush=True)
d=sys.argv[1]; Ws=[threading.Thread(target=w,args=(d+'/'+n,)) for n in sorted(os.listdir(d))]; [t.start() for t in Ws]; [t.join() for t in Ws]
print(f'RESULT sampled={len(out)} count'); print(f'RESULT survive={sum(a for a,_ in out)} count'); print(f'RESULT never_executed={sum(not b for _,b in out)} count'); tail()
