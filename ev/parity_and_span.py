import sys; sys.path[:0]=["tests","custom_components"]
import numpy as np, physics_metamorphic as pm
from heatpump_optimizer import heat_price as hp
rng=np.random.default_rng(3); bad=0; n=0; q=0.
for out in (-15.,0.,7.,14.):
    for two in (False,True):
        opt,inp=pm._flat_case(two,"smart_read",out,1.5,carnot=True); m=opt.model
        c,cb=opt._terminal_cost(inp.forecast.prices,inp.forecast.outdoor_temps)
        T={k:rng.uniform(lo,hi,(40,3)) for k,lo,hi in (("room",15,24),("slab",15,40),("upper",15,24),("lower",15,24),("buffer",2,80))}
        b=cb(T)
        for i in range(40):
            s=c(T["room"][i],T["slab"][i],T["upper"][i],T["lower"][i],T["buffer"][i]); n+=1; bad+=s!=b[i]
        f=lambda t: m.marginal_cop(out,"buffer",store_temp=t,humidity=None)
        for a,z in ((26.6,48.2),(30,70),(55,31),(20,20.4)):
            g=np.linspace(a,z,20001); mid=.5*(g[1:]+g[:-1]); ref=(z-a)*np.mean([1/f(float(x)) for x in mid[::20]])
            q=max(q,abs(hp.tank_span_per_cop(f,a,z)-ref)/max(abs(ref),1e-9))
print("scalar != batch:",bad,"of",n,"| span against a 1000-point quadrature, worst relative error",q)
for v in ("none","smart_read"):
    opt,inp=pm._flat_case(False,v,0.,1.5,carnot=False); p=opt.model.params; print(v,"carnot off, buffer_per_cop none:",opt.model.marginal_cop(0.,"buffer",store_temp=opt._settlement_caps(inp.forecast.outdoor_temps).get("buffer",60.))==opt.model.compute_cop(0.))
