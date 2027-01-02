exec(open('~/p/lift2.py').read().split("init=om._Descents")[0].replace("'dhw' not in c['label']","'dhw' in c['label'] and 'fuse' not in c['label']"))
init=om._Descents.__init__
def nolift(self,o,l,f,*a,**q): init(self,o,l,None,*a,**q)
def warm(c):
    r=stress.build_case(**c); o=om.HeatPumpOptimizer(stress.ThermalModel(r['params']) if hasattr(stress,'ThermalModel') else r['opt'].model,r['config']); return r
t0=time.time()
for c in cs[k::of]:
    if time.time()-t0>60: print('stopped at',c['label']); break
    s={a:b for a,b in c.items() if a!='label'}
    om._Descents.__init__=init; a=stress.build_case(**s); om._Descents.__init__=nolift; b=stress.build_case(**s)
    print(c['label'],'x%.2f'%(int(b['solver_evals'])/max(int(a['solver_evals']),1)),'obj %.4f %.4f'%(a['result'].objective_value,b['result'].objective_value),flush=True)
