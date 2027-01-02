import sys
sys.argv=["random_homes.py","0","0","/dev/null","real"]
import random_homes as rh
from real_house import RealHouse
log=[]
class H(RealHouse):
    def cycle(self,now,ask,drew,hot=False):
        super().cycle(now,ask,drew,hot)
        key=(self.cop.scale_response, getattr(getattr(self.cop,'echo',None),'echo',None) is not None, getattr(getattr(self.cop,'echo_hot',None),'echo',None) is not None)
        if not log or log[-1][1]!=key: log.append((now.strftime('%m-%d %H:%M'),key,round(self.scale,3)))
    def done(self): pass
plain=rh.draw_case
def dc(case):
    c=plain(case); c["seasons"][2]=("winter",120); return c
rh.draw_case=dc
class K(H):
    def __init__(self,*a,**k): super().__init__(*a,**k); K.last=self
r=rh.run(50123,K); print(r["err"],r["folds"],r["end"],r["path"]); print("changes (verdict of main's probe, finding, finding for hot water):",log[:14],len(log)); print(K.last.why); print(K.last.state()[:200])
