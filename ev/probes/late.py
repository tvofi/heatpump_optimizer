import sys,os,collections; i=int(sys.argv[1]); sys.argv=["x"]; sys.path.insert(0,os.path.expanduser("~"))
import probe_live as L
from heatpump_optimizer import optimizer as om
real=om.HeatPumpOptimizer.optimize; fail=[True]
def opt(self,**k):
    if fail[0]: raise ValueError("operands could not be broadcast together with shapes (4,) (2,) ")
    return real(self,**k)
om.HeatPumpOptimizer.optimize=opt
pr=L.p.run
def run(cfg,names,**k):
    def tick(hass,n):
        if n>=6: fail[0]=False
    k["steps"]=7; return pr(cfg,names,tick=tick,**k)
L.p.run=run
F,R,G="floor","radiators","fan_convectors"
o=L.go(*((((G,R),(F,R)),((R,),(F,)))[i]),"smart_write","auto",steps=7)
c=o["coord"]
for k,v in sorted(vars(c).items()):
    if any(w in k for w in ("learn","sysid","shift","bias","_drop","residual","estimator")): print("  ",k,str(getattr(v,"__dict__",v))[:260])
