import sys,itertools,json,multiprocessing,hashlib,logging
ROOT=sys.argv[1]; sys.path[:0]=[ROOT+'/tests/hastub',ROOT+'/tests',ROOT+'/custom_components',ROOT+'/dev/audit/harnesses']
import plan_breach_matrix as h
SKIP={'solve_time_ms','optimization_seconds'}
def norm(o):
    if isinstance(o,dict): return {str(k):norm(v) for k,v in sorted(o.items(),key=lambda kv:str(kv[0])) if not any(s in str(k) for s in SKIP)}
    if isinstance(o,(list,tuple)): return [norm(v) for v in o]
    return repr(o)
def cell(names):
    logging.disable(logging.CRITICAL); h.NOW=h.datetime(2026,2,3,5,0,tzinfo=h.timezone.utc)
    cfg={}; [cfg.update(h.AXES[a][n]) for a,n in zip(h.AXES,names)]
    c=h.build(cfg); out=[]
    for k in range(2):
        out.append(norm(h.cycle(c))); h.NOW+=h.timedelta(minutes=30)
    return ' '.join(names),out
if __name__=='__main__':
    cells=[c for c in itertools.product(*h.AXES.values()) if c[4] in('none','fuse')]
    with multiprocessing.Pool(2) as p: rows=p.map(cell,cells,chunksize=2)
    json.dump(dict(rows),open(sys.argv[2],'w'))
    print(len(rows))
