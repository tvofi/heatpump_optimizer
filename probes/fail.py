import sys; sys.argv=['m','judge','~/w/'+sys.argv[1],'x','0','1']
exec(open('~/p/mine.py').read().split('if __name__')[0])
real=tm.ThermalModel.simulate_trajectory_batch
for dhw in(False,True):
  for mode,when in(("every call raises",lambda c:True),("one in three raises",lambda c:c%3==0),("after 40 calls",lambda c:c>40)):
    opt,i,n,_=build(False,dhw,{},{}); c=[0]
    def f(self,*a,**k):
        c[0]+=1
        if when(c[0]): raise FloatingPointError("planted")
        return real(self,*a,**k)
    tm.ThermalModel.simulate_trajectory_batch=f
    try: r=opt.optimize(inputs=i); print('dhw' if dhw else 'space',mode,'->',r.status,round(r.objective_value,2))
    except Exception as e: print('dhw' if dhw else 'space',mode,'-> raises',type(e).__name__,e)
    finally: tm.ThermalModel.simulate_trajectory_batch=real
