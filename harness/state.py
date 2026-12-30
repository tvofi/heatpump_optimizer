"""land() against a small stateful GitHub, over several runs. usage: state.py <tree>"""
import importlib.util,sys
from pathlib import Path
T=Path(sys.argv[1]); s=importlib.util.spec_from_file_location("h",T/"tools/ci/ha_typing_bump.py"); h=importlib.util.module_from_spec(s); s.loader.exec_module(h)
class GH:
    def __init__(s): s.head="1"*40; s.rev=[]; s.gate={}; s.merged=None; s.push_at=None
    def call(s,m,p,hd,body=None,**k):
        t=p.split("repos/o/r/")[1].split("?")[0]
        if s.push_at and (m,t)==s.push_at: s.head="2"*40; s.push_at=None
        if m=="GET":
            if t.endswith("reviews"): return 200,[dict(r) for r in s.rev]
            if t.endswith("check-runs"):
                return 200,{"check_runs":s.gate.get(t.split("/")[1],[])}
            if t.endswith("files") or t.endswith("commits"): return 200,[{"sha":s.head}]
            return 200,{"head":{"sha":s.head}}
        if t.endswith("/reviews"): s.rev.append({"id":len(s.rev)+1,"state":"APPROVED","commit_id":body["commit_id"],"user":{"login":h.APPROVER}}); return 200,{}
        if "dismissals" in t: s.rev[int(t.split("/")[3])-1]["state"]="DISMISSED"; return 200,{}
        if t.endswith("/merge"):
            if body.get("sha")!=s.head: return 409,None
            ok=s.gate.get(s.head) and s.gate[s.head][-1]["conclusion"]=="success" and any(r["state"]=="APPROVED" for r in s.rev)
            if ok: s.merged=s.head
            return (200,{}) if ok else (405,None)
    def green(s,sha,c="success"): s.gate.setdefault(sha,[]).append({"id":len(s.gate.get(sha,[]))+1,"name":"gate","head_sha":sha,"app":{"slug":"github-actions"},"status":"completed","conclusion":c})
    def standing(s): return [r["commit_id"][:1] for r in s.rev if r["state"]=="APPROVED"]
def run(g,head="1"*40,why=()):
    return h.land(9,head,"o/r",{"author":"A","approver":"B","checks":"C"},lambda pr,f,c:list(why)+([] if pr["head"]["sha"]==head else ["head"]),call=g.call)
def p(n,g,o): print(f"{n}: {o} merged={g.merged and g.merged[:1]} approvals standing at heads {g.standing()} live head {g.head[:1]}")
g=GH(); p("S1 first run, gate pending",g,run(g)); g.head="2"*40; g.green(g.head); print("   then another writer pushes head 2 and gate goes green there: the ruleset's own test (one approval, gate green) =",bool(g.standing()) and True)
p("S1 next run that reaches land",g,run(g))
g=GH(); g.green("1"*40); g.push_at=("PUT","pulls/9/merge"); p("S2 push between approval and merge",g,run(g))
g=GH(); g.green("1"*40); g.green("1"*40,"failure"); p("S3 gate rerun red after green",g,run(g))
g=GH(); g.green("1"*40); p("S4 all good",g,run(g))
g=GH(); run(g); p("S5 switch off, a run reaches land",g,run(g,why=["switch off"]))
