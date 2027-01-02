import sys,os
k,of=int(sys.argv[1]),int(sys.argv[2]); t='~/w/sr'; os.chdir(t); sys.argv=['stress']
for n in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[n]="1"
sys.path[:0]=[t+'/custom_components',t+'/tests/hastub',t+'/tests']
import logging; logging.disable(50)
import stress, time
from heatpump_optimizer import optimizer as om
cs=[c for c in stress.sweep_combinations() if c['label'].split('/')[0] in('summer','summer_negative','shoulder','mild','winter_mild') and 'dhw' not in c['label']]
if k==0: print(len(cs),[c['label'] for c in cs][:40],flush=True)
init=om._Descents.__init__
def nolift(self,o,l,f,*a,**q): init(self,o,l,None,*a,**q)
t0=time.time()
for c in cs[k::of]:
    if time.time()-t0>75: print('stopped at',c['label']); break
    s={a:b for a,b in c.items() if a!='label'}
    om._Descents.__init__=init; a=stress.build_case(**s); om._Descents.__init__=nolift; b=stress.build_case(**s)
    A=(int(a['solver_evals']),int(a.get('solver_simulate_steps') or 0)); B=(int(b['solver_evals']),int(b.get('solver_simulate_steps') or 0))
    print(c['label'],A,B,'x%.2f x%.2f'%(B[0]/max(A[0],1),B[1]/max(A[1],1)),'obj %.4f %.4f'%(a['result'].objective_value,b['result'].objective_value),flush=True)
