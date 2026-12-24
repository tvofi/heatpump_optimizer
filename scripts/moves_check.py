"""Planned moves under one scorer. mv.py CLONE SCORER_TREE S3_DIR"""
import sys,json,tempfile
from pathlib import Path
from multiprocessing import get_context
R,SC,S3=sys.argv[1],sys.argv[2],sys.argv[3]; sys.argv=['m',R,SC,S3+'/moves',S3+'/data/open_prs.txt','x']; sys.path.insert(0,S3+'/scripts'); import moves as M
def one(k):
    sys.path.insert(0,SC+'/tools/audit'); from archscore import vector
    with tempfile.TemporaryDirectory() as d: M.build(k,d); return k,vector.measure(Path(d),{'footprint','structure'})
if __name__=='__main__':
    old=json.load(open(S3+'/data/moves.json')); P=[p for p in old['pairs'] if p[0] in('M2 P1','M2 all parts','M3 together','#4915','#4809')]
    with get_context('fork').Pool(2) as p: V=dict(p.imap_unordered(one,sorted({k for _,a,b in P for k in(a,b)})))
    sys.path.insert(0,SC+'/tools/audit'); from archscore import score
    for n,a,b in P:
        o=old['vectors']; d=score.delta({**o[a],**V[a]},{**o[b],**V[b]}); print(f"{n:14} dS {d['dS']:+.4f} {d['verdict']} rises {d['rises']} footprint {V[a]['coord_footprint']}->{V[b]['coord_footprint']} copies {V[a]['duplication_copies']}->{V[b]['duplication_copies']}")
