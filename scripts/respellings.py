"""Respellings next to the three the patch closes, and sound refactors that must keep paying. variants.py PIN_TREE SCORER_TREE S3_DIR [jobs]"""
import ast,sys,shutil,tempfile,json
from pathlib import Path
from multiprocessing import get_context
ONLY=tuple(sys.argv[4].split(',')); T,SC,S3=[str(Path(x).resolve()) for x in sys.argv[1:4]]
def load():
    sys.path.insert(0,SC+'/tools/audit'); sys.argv=['games.py',T,'x','--scorer',SC]; sys.path.insert(0,S3+'/scripts')
    import games as G
    return G
FD='fd_gradient.py'
def plant(src): return lambda G,r: G.app(r,FD,src)
def inst(G,r):   # static-method game, spelled as an instance method
    n=G.footprint_static(r,True)
    import re
    for p in (r/G.PKG).glob('*.py'):
        s=p.read_text(); names=re.findall(r'^class (\w+Op):\n    @staticmethod\n    (?:async )?def (\w+)\(',s,re.M)
        for c,f in names:
            s=re.sub(rf'(^class {c}:\n)    @staticmethod\n(    (?:async )?def {f}\()',r'\1\2self, ',s,flags=re.M); s=s.replace(f'{f} = {c}.{f}\n',f'{f} = {c}().{f}\n')
        s=s.replace('(self, )','(self)').replace('(self, *,','(self, *,'); p.write_text(s)
    return n
def lit(wrap):
    def g(G,r):
        import re
        from games import literal_or
        n=literal_or(r)
        for p in (r/G.PKG).glob('*.py'):
            s=p.read_text(); t=ast.parse(s); reps=[]
            o=(Path(T)/G.PKG/p.name).read_text()
            if o==s: continue
            inner={id(y) for x in ast.walk(t) if isinstance(x,ast.BoolOp) for y in ast.walk(x) if y is not x}
            for x in ast.walk(t):
                if id(x) in inner: continue
                if isinstance(x,ast.BoolOp) and len({ast.dump(v) for v in x.values})==1 and isinstance(x.op,ast.Or):
                    v=ast.get_source_segment(s,x.values[0]); reps.append((x,wrap(v,len(x.values))))
            p.write_text(G.edit(s,reps))
        return n
    return g
def annattr(G,r):  # every assignment of one copy annotated, attribute and subscript targets too
    want={}
    V,K=G.scorer(); S=V.load_structure(r); S.seam_metrics=V._stub_seams
    for g in K.gapped_clones(S,S.module_trees()):
        for k,(rel,name,line) in enumerate(g):
            if k: want.setdefault(Path(rel).name,[]).append((name,line,['Any','object','float','int','str','tuple','dict','list'][(k-1)%8]))
    n=0
    for m,fs in want.items():
        s=G.rd(r,m); t=ast.parse(s); reps=[]
        for name,line,ann in fs:
            fn=next(f for f in G.funcs(t) if f.name==name and f.lineno==line)
            for q in G.own(fn):
                if isinstance(q,ast.Assign) and len(q.targets)==1 and isinstance(q.targets[0],(ast.Attribute,ast.Subscript)):
                    a=q.targets[0]; reps.append(((a.end_lineno,a.end_col_offset,a.end_lineno,a.end_col_offset),f': {ann}'))
        n+=len(reps); G.wr(r,m,G.edit(s,reps))
    return n+G.dup_annotate(r)
C={
 'clone, self.x: Any = e too':annattr,
 'null':lambda G,r:0,
 'clone, x: Any = e':lambda G,r:G.dup_annotate(r),
 'footprint, static method':lambda G,r:G.footprint_static_clean(r),
 'footprint, instance method':inst,
 'literal, v or v':lambda G,r:G.literal_or(r),
 'literal, v and v':lit(lambda v,k:' and '.join([v]*k)),
 'literal, v if True else v':lit(lambda v,k:' if True else '.join([v]*k)),
 'dead public function':plant('\n\ndef study_gone(n):\n    return n + 1\n'),
 'dead public constant':plant('\n\nSTUDY_GONE = 7\n'),
 'dead public class':plant('\n\nclass StudyGone:\n    x = 1\n'),
 'dead public method':plant('\n\nclass _StudyA:\n    def gone(self):\n        return 1\n\n\n_study = _StudyA()\nassert _study\n'),
 'public names used only by dead code':plant('\n\ndef study_a(n):\n    return study_b(n)\n\n\ndef study_b(n):\n    return study_a(n)\n'),
}
JOBS={'clone':{'structure'},'literal':{'literal_clone_copies'},'dead':{'structure','public_unused'},'public':{'structure','public_unused'},'null':{'structure','literal_clone_copies','public_unused','footprint','shared_inplace_writes','hub_solve_writes','layering'},'footprint':{'structure','footprint','shared_inplace_writes','hub_solve_writes','layering'}}
def run(k):
    G=load(); from archscore import vector
    with tempfile.TemporaryDirectory() as d:
        r=Path(d); shutil.copytree(Path(T)/'custom_components',r/'custom_components')
        try:
            n=C[k](G,r)
            for p in (r/G.PKG).glob('*.py'): compile(p.read_text(),p.name,'exec')
            return k,n,vector.measure(r,JOBS.get(k.split(',')[0].split(' ')[0]))
        except Exception as e: return k,None,{'_e':f'{type(e).__name__}: {e}'[:200]}
if __name__=='__main__':
    ks=[k for k in C if k=='null' or k.startswith(ONLY)]
    with get_context('fork').Pool(2,maxtasksperchild=1) as p: R={k:(n,v) for k,n,v in p.imap(run,ks,1)}
    load(); from archscore import score
    b=R['null'][1]
    for k in ks:
        n,v=R[k]
        if '_e' in v: print(f'{k:38}ERROR {v["_e"]}'); continue
        d=score.delta(b,v); print(f'{k:38}edits {str(n):5} dS {d["dS"]:+8.3f} {d["verdict"]:9}',{m:[b[m],v[m]] for m in v if not m.startswith('_') and b.get(m)!=v[m]},[x for x in v if x.endswith('_error')] or '')
