"""Footprint alone, old counter against new, over the live cases and the corpus trees: does any case's change differ in sign? fp.py CLONE PIN_TREE SCORER_TREE live|corpus"""
import sys,tempfile,csv,json,subprocess,math
from pathlib import Path
from multiprocessing import get_context
R,OLD,NEW,W=sys.argv[1:5]
def fp(tree,sc):
    for k in [k for k in sys.modules if k.startswith('archscore')]: del sys.modules[k]
    sys.path[:]=[p for p in sys.path if not p.endswith('tools/audit')]; sys.path.insert(0,sc+'/tools/audit')
    from archscore import counters as K; from archscore.metrics import footprint
    with tempfile.TemporaryDirectory() as f: K.flatten(Path(tree),Path(f),inline=True); return footprint.measure(Path(f))['coord_footprint']
def live(i):
    sys.path.insert(0,OLD+'/tools/audit/archscore/planted'); import cases
    with tempfile.TemporaryDirectory() as t:
        pin=cases.extract_pin(Path(t)); tr=pin if i==cases.BASE else cases.build(next(c for c in cases.cases() if c['id']==i),pin,Path(t)/'x')
        return i,fp(tr,OLD),fp(tr,NEW)
def hist(s):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['tar','-x','-C',t],input=subprocess.run(['git','-C',R,'archive',s,'custom_components'],capture_output=True,check=True).stdout,check=True); return s,fp(t,OLD),fp(t,NEW)
if __name__=='__main__':
    sg=lambda x:(x>0)-(x<0)
    if W=='live':
        sys.path.insert(0,OLD+'/tools/audit/archscore/planted'); import cases
        cs=cases.cases(); P=[(c['id'],c['base'],c['id'],c['label']) for c in cs]; f=live
    else:
        P=[(r['sha'][:9],r['parent'],r['sha'],r['label']) for r in csv.DictReader(open(OLD+'/tools/audit/archscore/calibration/corpus.tsv'),delimiter='\t')]; f=hist
    with get_context('fork').Pool(2) as p: V={k:(o,n) for k,o,n in p.imap_unordered(f,sorted({x for _,a,b,_ in P for x in(a,b)}))}
    d=[(i,l,V[a],V[b]) for i,a,b,l in P]; m=[x for x in d if sg(x[3][0]-x[2][0])!=sg(x[3][1]-x[2][1])]
    print(W,len(d),'cases; footprint changes sign or starts to move in',len(m)); [print(' ',i,l,'old',a[0],'->',b[0],'new',a[1],'->',b[1]) for i,l,a,b in m]
