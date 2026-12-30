"""Review harness: sequences of check runs through the note's rule (spike/replay.py door) and today's gate.gate().
   python3 attack.py <repository root> <spike dir>"""
import sys,re
ROOT,SP=sys.argv[1],sys.argv[2]; sys.argv=['x',ROOT]; sys.path.insert(0,SP)
import replay,gate,prelude
H=replay.D["heads"]["5030"]; F="tests / fast (3.14, %d/%d)"; BRG="budget-raise-gate / budget-raise-gate"
def door(ch,cc=True): return replay.door({**H,"reaches_cc":cc,"checks":ch},None)
REQ=[n for n in gate.REQUIRED["pr-cc"] if n!="tests / fast (3.14)"]
def allgreen(run,N,at): return [[run,n,"completed","success",at] for n in REQ+[F%(k,N) for k in range(1,N+1)]]
ctx={"event_name":"pull_request_review","pr_number":7,"base_ref":"main","action":"submitted","run_id":900,"sha":"H","head":"H","repo":"o/r","run_attempt":1}
def today(ch,titles=None,unfinished=()):
    runs={}
    for r,n,st,co,at in ch: runs.setdefault(int(r),{"jobs":{},"starts":{}}); runs[int(r)]["jobs"][n]=(st,co); runs[int(r)]["starts"][n]=at
    t=titles or {}
    rs=[{"id":i,"title":t.get(i) or gate.title("code","7","main","H"),"status":"in_progress" if i in unfinished else "completed",**v} for i,v in runs.items()]
    api={"prelude":{"status":"completed","conclusion":"success","kind":"review","pr":"7","workset":set()},"jobs":{},"starts":{},"runs_at_head":rs,
         "live_pr":{"head_sha":"H","base_ref":"main","state":"open","same_repo":True},"open_pr_heads":set(),"reaches_cc":True}
    ok,why=gate.gate(ctx,api); return "PASS" if ok else "REFUSE",why
def show(label,ch,**k):
    a,b=door(ch),today(ch,**k); print(f"{'SAME' if a[0]==b[0] else 'DIFFER'} {label}\n     note:  {a[0]} {a[1][:2]}\n     today: {b[0]} {b[1][:2]}")
g=allgreen(1,4,"t1")
show("0 null: one run, every name green",g)
show("0 null: one required name red",[[*c[:3],"failure" if c[1]=="tests / typing" else c[3],c[4]] for c in g])
show("1 a shard absent from the listing (2/4 never listed)",[c for c in g if c[1]!=F%(2,4)])
show("2 older run red in shard 2/3, newer run 4/4 shards all green",[[*c[:3],"failure" if c[1]==F%(2,3) else c[3],c[4]] for c in allgreen(1,3,"t1")]+allgreen(2,4,"t2"))
show("3 older green, newer attempt of one job timed out",g+[[2,n,"completed","timed_out" if n=="tests / mutation" else "success","t2"] for n in [c[1] for c in g]])
show("4 older green, newer run in progress in one job",g+[[2,"tests / typing","in_progress",None,"t2"]],unfinished=(2,))
show("5 older green budget-raise-gate, newer (review-event) one cancelled while waiting",g+[[2,BRG,"completed","cancelled","t2"]],titles={2:gate.title("review","7","main","H")})
show("6 every green came from a run that judged another base",g,titles={1:gate.title("code","7","batch/x","H")})
show("7 older green, newer whole run red except cancelled siblings",g+[[2,n,"completed","failure" if n=="tests / typing" else "cancelled","t2"] for n in [c[1] for c in g]])
sk=[c for c in g if c[1]!="tests / typing"]
show("8 one required job skipped, nothing else judged it",sk+[[1,"tests / typing","completed","skipped","t1"]])
show("9 one required job skipped in the newer run, green in the older",g+[[2,n,"completed","skipped" if n=="tests / typing" else "success","t2"] for n in [c[1] for c in g]])
# 10: the record run with its replaceable jobs stood down (success), and no readable record: "today's code path runs unchanged"
real=gate.workset
gate.workset=lambda k,p,labels=(): real("code",p) if k=="record" else real(k,p,labels)
t={3:gate.title("record","7","main","H")}
a=today(allgreen(3,4,"t3"),titles=t); print("10 only a `record` run at the head, its replaceable jobs stood down as success, record ref gone, workset(record) names their units:\n     today's path:",a[0],a[1][:2])
gate.workset=real; a=today(allgreen(3,4,"t3"),titles=t); print("     null, workset(record) left empty as today:",a[0],a[1][:2])
mix={}
for n,h in replay.D["heads"].items():
    s={re.search(r"/(\d+)\)",c[1])[1] for c in h["checks"] if c[1].startswith("tests / fast (3.14, ")}
    if len(s)>1: mix[n]=sorted(s)
print("real heads listing two shard counts:",mix)
