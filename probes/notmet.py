import sys; sys.argv=['mine.py','judge','~/w/sr','x','0','1']
exec(open('~/p/mine.py').read().split('if __name__')[0])
from heatpump_optimizer import dhw_charges as dc
from dataclasses import fields
rows=[0]; real=om.HeatPumpOptimizer._cost_terms_batch
def cnt(self,traj,*a,**k):
    r=real(self,traj,*a,**k); rows[0]+=len(r); return r
om.HeatPumpOptimizer._cost_terms_batch=cnt
init=om._Descents.__init__
def nolift(self,o,l,f,*a,**k): init(self,o,l,None,*a,**k)
def solve(two,dhw,cfg,giv,warm=None):
    opt,i,n,_=build(two,dhw,cfg,giv)
    if warm is not None: i=replace(i,**{W:[warm]})
    rows[0]=0; r=opt.optimize(inputs=i); return rows[0],r
W=next((f.name for f in fields(om.SolveInputs) if 'start' in f.name and f.name!='start_time'),None); print('warm field',W,[f.name for f in fields(om.SolveInputs)])
for two in(False,True):
  for day in('winter_mild','shoulder'):
    g={"day":day}; a,r=solve(two,False,{},g); w=np.array(r.power_schedule)*.95
    wa=solve(two,False,{},g,w)[0] if W else None
    om._Descents.__init__=nolift; b,r2=solve(two,False,{},g); wb=solve(two,False,{},g,w)[0] if W else None; om._Descents.__init__=init
    print('lift:',two,day,'cold rows',a,'without',b,'x%.2f'%(b/a),'warm',wa,wb,'max plan diff %.2g'%np.abs(np.array(r.power_schedule)-np.array(r2.power_schedule)).max())
col=dc._cop_column
def fresh(pl,ctx,t): dc._COP_COLUMNS.pop(pl,None); return col(pl,ctx,t)
def calls(f):
    c=[0]
    def prof(fr,ev,arg):
        if ev=='call' and 'heatpump_optimizer/' in fr.f_code.co_filename and 'custom_components' in fr.f_code.co_filename: c[0]+=1
    sys.setprofile(prof)
    try: r=f()
    finally: sys.setprofile(None)
    return c[0],r
cfg=dict(cycling_cost=0.5,duty_switch_stop_probability=(.3,.3),duty_switch_off_seconds=(600.,600.))
for two in(False,True):
    a,r=calls(lambda:solve(two,True,cfg,{})); dc._cop_column=fresh; b,r2=calls(lambda:solve(two,True,cfg,{})); dc._cop_column=col
    print('cop store:',two,'calls',a,'without',b,'x%.3f'%(b/a),'same plan',r[1].power_schedule==r2[1].power_schedule)
