import sys,os; os.environ["STEP"]="15"; day=sys.argv[1]; sys.argv=['m','judge','~/w/sr','x','0','1']
exec(open('~/p/mine15.py').read().split('if __name__')[0])
rows=[0]; real=om.HeatPumpOptimizer._cost_terms_batch
def cnt(self,traj,*a,**k):
    r=real(self,traj,*a,**k); rows[0]+=len(r); return r
om.HeatPumpOptimizer._cost_terms_batch=cnt
init=om._Descents.__init__
def nolift(self,o,l,f,*a,**k): init(self,o,l,None,*a,**k)
def solve(two,giv,again):
    opt,i,n,_=build(two,False,{},giv)
    if again: opt.optimize(inputs=i)
    rows[0]=0; r=opt.optimize(inputs=i); return rows[0],r
for two in(False,True):
  for outlet in(55.0,35.0):
    g={"day":day,"house":{"heat_pump_max_outlet_temp":outlet}}
    om._Descents.__init__=init; a,r=solve(two,g,True); om._Descents.__init__=nolift; b,q=solve(two,g,True)
    print(day,two,outlet,'rows',a,'without',b,'x%.2f'%(b/max(a,1)),'plan diff %.2g'%np.abs(np.array(r.power_schedule)-np.array(q.power_schedule)).max(), 'obj %.4f %.4f'%(r.objective_value,q.objective_value),flush=True)
