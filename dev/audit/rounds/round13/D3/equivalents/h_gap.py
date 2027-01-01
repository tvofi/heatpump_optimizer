"""The accuracy tests' own promise/replay inputs, and the boundary ones; prints what each gives."""
from datetime import datetime,timedelta,timezone
from custom_components.heatpump_optimizer.accuracy import AccuracyTracker as T, AccuracySample as A, plan_promise as pp
mid=datetime(2026,3,15,0,5,tzinfo=timezone.utc); N=96
room=[21-.01*i for i in range(N+1)]; sp=[1.]*N; dh=[.5 if i<4 else 0. for i in range(N)]; pr=[2.]*N
t=T(); t.note_promise(mid,.25,room,sp,dh,pr); print("TEST ux6 promise",len(t.promises))
for i in range(1,N+1): t.record(A(when=mid+timedelta(minutes=15*i),actual_temp=20.5,actual_cost=.6))
t.record(A(when=mid+timedelta(hours=30),actual_temp=1.,actual_cost=99.))
r=t.replay(mid+timedelta(days=1,hours=8)); print("TEST ux6 replay", r and (len(r["measured"]["t"]),r["measured"]["t"][-1]))
s=pp(mid,.25,[21.]*96,[1.]*95,[.5]*95,[2.]*95); print("TEST a3 short",s and len(s["room"]))
print("EDGE one step",pp(mid,1.,[21.,20.9],[1.],[],[2.]))
print("EDGE no step",pp(mid,1.,[21.],[1.],[],[2.]))
print("EDGE dhw one value",pp(mid,1.,[21.,20.,20.],[1.,1.],[3.],[2.,2.]))
t=T(); t.note_promise(mid,.25,[21.,float("nan")],[1.],[],[2.]); t.note_promise(mid+timedelta(minutes=15),.25,room,sp,[],pr); print("EDGE bad then good",{k:v is not None for k,v in t.promises.items()})
t=T(); t.note_promise(mid,.25,room,sp,[],pr); t.record(A(when=mid,actual_temp=20.,actual_cost=5.)); print("EDGE sample at start",t.replay(mid+timedelta(days=1))["measured"]["t"])
t=T.from_dict({"promises":{"2026-03-15":{"start":mid.isoformat(),"step_minutes":60,"room":[1,2],"cost":[0,1]}}}); print("EDGE two-point store",len(t.promises))
