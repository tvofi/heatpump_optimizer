"""Reviewer's harness: a boost at, just before and just after its end; the clamp edge; a restart in the middle."""
import os,sys
sys.path[:0]=[os.path.join(os.getcwd(),"tests"),os.path.join(os.getcwd(),"tests/hastub")]
import harness
from datetime import datetime,timedelta,timezone
from heatpump_optimizer import boost as B
T=datetime(2026,3,29,0,30,tzinfo=timezone.utc); H=timedelta(hours=1)
for block in (False,True):
  for name,off in (("1 s before end",-1),("at the end",0),("1 s after end",1)):
    s=B.BoostState(); d=s.blocked if block else s.until; d["space"]=T+H
    s.expire(T+H+timedelta(seconds=off)); print("block" if block else "boost",name,"-> still on" if "space" in d else "-> expired")
  s=B.BoostState(); d=s.blocked if block else s.until; L=s.length_of("space",block=block) if block else s.length_of("space")
  for name,x in (("exactly one length ahead",0),("1 s more",1)):
    s=B.BoostState(); d=s.blocked if block else s.until; d["space"]=T+L+timedelta(seconds=x); s.expire(T); print("  clamp",name,"held_to_length",s.held_to_length,"left",d["space"]-T)
for name,at in (("restart mid-window",.5),("restart at the end",1)):
  s=B.BoostState(); s.restore_boost("space",T+H,H,T+at*H); print(name,s.until)
