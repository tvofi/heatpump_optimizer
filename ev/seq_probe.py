"""Reviewer's: every ordered sequence of up to 3 reviews, driver vs an oracle written here (not budget_raise_gate.approval)."""
import datetime, importlib.util, itertools, json, sys
from pathlib import Path
T=Path(sys.argv[1]).resolve()
s=importlib.util.spec_from_file_location("a",T/"tools/audit/seat/agy_cloud_admin_merge.py");a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
H,OLD="a"*40,"e"*40
allow=a.approver_allowlist(T)
own={"login":"tvofi","id":70032254,"type":"User"}; app={"login":allow[0] if isinstance(allow[0],str) else sorted(allow[0])[0],"id":allow[1],"type":"Bot"}; ext={"login":"x","id":5,"type":"User"}
now=datetime.datetime.now(datetime.timezone.utc); at=lambda m:(now+datetime.timedelta(minutes=m)).strftime("%Y-%m-%dT%H:%M:%SZ")
G=lambda c,u:{"id":c,"user":own,"issue_url":"https://api.github.com/repos/tvofi/heatpump_optimizer/issues/3394","created_at":at(-600),"updated_at":at(-600),"body":f"MANDATE: agents may approve as tvofi, scope all, from {at(-600)} until {at(u)}"}
M={9000001:G(9000001,600),9000002:G(9000002,-5)}
K={"own_ok":(own,"APPROVED",H,""),"own_old":(own,"APPROVED",OLD,""),"own_no":(own,"CHANGES_REQUESTED",H,"fix"),"own_dis":(own,"DISMISSED",H,""),"own_cmt":(own,"COMMENTED",H,"hm"),
"ag_live":(own,"APPROVED",H,"Approved by a seat under mandate 9000001."),"ag_old":(own,"APPROVED",OLD,"Approved by a seat under mandate 9000001."),"ag_exp":(own,"APPROVED",H,"Approved by a seat under mandate 9000002."),"ag_no":(own,"CHANGES_REQUESTED",H,"By a seat."),"ag_dis":(own,"DISMISSED",H,"Approved by a seat under mandate 9000001."),
"app_ok":(app,"APPROVED",H,""),"app_no":(app,"CHANGES_REQUESTED",H,""),"ext_ok":(ext,"APPROVED",H,""),"ext_no":(ext,"CHANGES_REQUESTED",H,"")}
D={"APPROVED","CHANGES_REQUESTED","DISMISSED"}
def owed(seq,owned):
    o=[k for k in seq if k in("own_ok","own_old","own_no","own_dis")]
    if o and o[-1]=="own_no": return False
    for p in("app_","ext_"):
        q=[k for k in seq if k.startswith(p)]
        if q and q[-1].endswith("no"): return False
    since=seq[max([i for i,k in enumerate(seq) if k in("own_ok","own_old","own_dis","own_no")],default=-1)+1:]
    g=[k for k in since if k.startswith("ag_")]
    if g and g[-1]=="ag_no": return False
    v=[k for k in seq if k in("own_ok","own_old","own_no","own_dis","ag_live","ag_old")]
    ok=bool(v) and v[-1] in("own_ok","ag_live")
    q=[k for k in seq if k.startswith("app_")]
    return ok or (not owned and bool(q) and q[-1]=="app_ok")
n=0;bad={"unowed":[],"overrefused":[]}
for r in(1,2,3):
  for seq in itertools.product(K,repeat=r):
    rs=[{"id":i,"user":K[k][0],"state":K[k][1],"commit_id":K[k][2],"body":K[k][3],"submitted_at":at(-60+i)} for i,k in enumerate(seq)]
    for path,owned in(("CLAUDE.md",True),("docs/x.md",False)):
        def run(argv,cwd=None,stdin=None):
            c=" ".join(argv)
            if"/reviews"in c:return 0,json.dumps(rs),""
            if"/files"in c:return 0,json.dumps([{"filename":path}]),""
            if"/issues/comments/"in c:return 0,json.dumps(M[int(c.rsplit("/",1)[1])]),""
            if"/comments"in c:return 0,"[]",""
            return 0,"/CLAUDE.md @tvofi\n",""
        try:a.check_reviews("tvofi/heatpump_optimizer",1,H,T,run_fn=run);g=True
        except SystemExit:g=False
        n+=1;w=owed(seq,owned)
        if g and not w:bad["unowed"].append((seq,path))
        if w and not g:bad["overrefused"].append((seq,path))
print("cases",n,{k:len(v) for k,v in bad.items()});[print(k,v[:6]) for k,v in bad.items() if v]
