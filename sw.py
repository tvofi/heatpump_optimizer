import sys,os,collections
root='ROOT/wt-l'
for p in ('custom_components','tests/hastub','tests'): sys.path.insert(0,os.path.join(root,p))
os.chdir(root); import stress
from heatpump_optimizer import lockstep as k
N=collections.Counter(); pr=k._Lane.proceed; ini=k._Lane.__init__; ev=k._evaluate
def a(self): N['handovers']+=2; return pr(self)
def b(self,*x): N['threads']+=1; return ini(self,*x)
def c(l): N['shared batches']+=1; N['batches asked']+=len(l); return ev(l)
k._Lane.proceed,k._Lane.__init__,k._evaluate=a,b,c
S={c['label']:c for c in stress.sweep_combinations()}
for L in ('winter/tariff+cycle','winter/tariff+pv+cycle','light_new/winter','winter/1z/space'):
    x=dict(S[L]); x.pop('label'); N.clear(); w=stress.build_case(**x); print('SW',L,'evals',w['solver_evals'],dict(N))
