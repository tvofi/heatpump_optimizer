import subprocess,json,time,os,sys
from pathlib import Path
W=Path('$PINS/u1')
def run(code,name,tree,only=None,ablate='',patch='',timeout=900,out=None):
    out=W/'vec'/f'{out or code+"__"+name}.json'
    if out.exists(): return
    src=str(W/'code'/code/'tools/audit')
    prog=f'''import sys,json; sys.path.insert(0,{src!r})
from pathlib import Path
from archscore import vector as V
from archscore.metrics import common as C
{patch}
print(json.dumps(V.measure(Path({str(tree)!r}),{only!r}),sort_keys=True))'''
    t=time.time()
    try:
        r=subprocess.run(['python3','-B','-c',prog],capture_output=True,text=True,timeout=timeout,env=dict(os.environ,OMP_NUM_THREADS='1',ARCHSCORE_ABLATE=ablate))
    except subprocess.TimeoutExpired:
        out.write_text(json.dumps({'_timeout':timeout})); print(out.stem,'TIMEOUT',timeout,flush=True); return
    if r.returncode: print('FAIL',out.stem,r.stderr[-600:],flush=True); return
    v=json.loads(r.stdout.splitlines()[-1]); v['_seconds']=round(time.time()-t,1); out.write_text(json.dumps(v)); print(out.stem,v['_seconds'],flush=True)
N='9b111749ab'
for r in ('6e5753a4ac','0b4624cfcd'): run(N,r,W/'tree'/r)
run(N,'plant_copy',W/'plant_copy')
run(N,'rt45_noC23',W/'case/rt_45_shape_private_copy',ablate='C23',out='abl__rt45_C23')
for r in ('94bec976b3','94bec976b3_p1'): run(N,r,W/'tree'/r,only={'hub_solve_writes'},out='hub__'+r)
for r in ('f20b8ecc22','f20b8ecc22_p'): run(N,r,W/'tree'/r,only={'literal_clone_copies'},out='lit__'+r)
run('c5dbc83da8','9061',W/'tree/9061fbd3d',only={'literal_clone_copies'},out='lit__round2_9061')
for c in ('corpus_tree','corpus_tree2'): run('fea8c79dcf','corpus',W/c,only={'structure','hub_solve_writes','untyped_payload_keys'},out='base_on_'+c)
# hub census: the annotated-number filter off, and package objects' methods followed
H={'hub_solve_writes'}
run(N,'cur',W/'tree/base',only=H,out='hub__cur')
run(N,'cur',W/'tree/base',only=H,out='hub__cur_nofilter',timeout=1500,patch='C.Engine._fits=lambda self,node,param,roles: roles')
run(N,'cur',W/'tree/base',only=H,out='hub__cur_methods',timeout=900,patch='''
_old=C.Engine._called
def _c(self,roles):
    out=_old(self,roles)
    import sys
    if sys._getframe(1).f_code.co_name=='_handed':
        for r in list(roles):
            if r[0] in ('self','inst'):
                for k in self.pkg.mro(r[1]):
                    for q,f in self.pkg.funcs.items():
                        if f.cls==k and f.kind in ('method','function'):
                            x=(('fn',q,r),0,())
                            if x not in out: out.append(x)
    return out
C.Engine._called=_c''')
# the forwarder: the parent of the per-callable reading, on the tree its commit names
run('7b93bf2fde','d2',W/'tree/0b8e18b7',only=H,out='fwd__after')
run('7b93bf2fde_p','d2',W/'tree/0b8e18b7',only=H,out='fwd__before',timeout=600)
print('DONE2')
run(N,'current',W/'tree/base',out='9b111749ab__current')
