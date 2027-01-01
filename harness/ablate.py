"""The head's nine bad cases of variants.py by arm. usage: ablate.py <tree>. as is; no bar = the day after a stop is not kept; no start = the 3 minutes' rounding up after a start is dropped."""
import rev_loop as R; from datetime import timedelta
PA=R.PA; import sys; M=sys.modules[PA.ArbiterState.__module__]
for st in(.5,1.,2.):
  k=dict(step=1.,sensor=.1,stop_k=.5,loss=.06,start_k=st); o=[]
  for arm in("as is","no bar","no start","read 0.5"):
    d,s=M.LOW_STOP_FOR,PA.FEEDBACK_START_RUN
    if arm=="no bar": M.LOW_STOP_FOR=timedelta(0)
    if arm=="no start": PA.FEEDBACK_START_RUN=timedelta(0)
    I=R.P._FbCoord.__init__
    if arm=="read 0.5":
        def init(c,*x,**y): I(c,*x,**y); c._current_state.space_start_hysteresis_k=st
        R.P._FbCoord.__init__=init
    r=R.loop(**k); o.append((arm,r["kwh"],r["starts"],r["set_max"])); M.LOW_STOP_FOR,PA.FEEDBACK_START_RUN,R.P._FbCoord.__init__=d,s,I
  print("start_k",st,*o)
