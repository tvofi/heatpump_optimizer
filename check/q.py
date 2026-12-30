"""q.py -- questions put to the note's own closing_facts. SEAT=<derived-done tools/audit/seat>; run: python3 q.py <folder of facts.py>"""
import sys, collections, json, statistics as st
sys.path.insert(0, sys.argv[1]); import facts as F; R = F.R
ref="073e388475fb7fd4efaa07f278733f02c06f17fb"; path="dev/programme/rosters/wave-r12-groups.json"
def state(sha, path):
    r=R.show_roster(".",sha,path); L=R.read_legacy(".",path); t,f=F._state(r,L); G=R.groups_of(r); op={k for k,g in G.items() if R.is_open(g)}
    return r,L,G,t,f,R.post_closure_groups(G,op)
r,L,G,todo,fin,post=state(ref,path)
s="R12-STAMP-ROUND-MAJOR"; print("stamp: in list", s in todo, "| post", s in post, "| after", G[s].get("after"), "| next_step", (G[s]["resume"].get("next_step") or "")[:260])
print("closeout after the stamp?", "R12-CLOSEOUT-CLEANUP" in post)
un=lambda ks: sum(len(R.pending_carries(G[k],L)) for k in ks)
co={k for k,g in G.items() if g["resume"]["stage"]=="carries-open"}
print("carries-open batches",len(co),"in list",len(co&todo),"after the stamp",len(co&post),"discharged",len(co&fin)); print("their unmarked carries: in list",un(co&todo),"after the stamp",un(co&post))
print("open batches after the stamp",len(post-fin), "of them with no merge commit", sum(not G[k]["resume"].get("commit") for k in post-fin), sorted(k for k in post-fin if not G[k]["resume"].get("commit")))
now=int(R._git(".","log","-1","--format=%ct",ref).stdout)
log=[l.split() for l in R._git(".","log","--first-parent","--format=%ct %H",ref,"--",path).stdout.splitlines()]
old=next(x for t,x in log if int(t)<=now-72*3600); _,_,OG,ot,of,op=state(old,path)
mv=ot-todo-fin; print("moved",len(mv),"of them after the stamp now",len(mv&post),"with a commit now",sum(bool(G[k]["resume"].get("commit")) for k in mv if k in G),"stages",collections.Counter(G[k]["resume"]["stage"] if k in G else "GONE" for k in mv))
print("\nopen count at 00:00/12:00 UTC against hours to the tag")
import subprocess
g=lambda *a: subprocess.run(["git",*a],capture_output=True,text=True).stdout.strip()
print("tags", [ (t,g("log","-1","--format=%cI",t)) for t in ("v10.0.0","v11.0.0","v12.0.0")])
for n in (10,11,12):
    p=f"dev/programme/rosters/wave-r{n}-groups.json"; rf=f"refs/remotes/origin/handoff/audit-r{n}-roster"
    if n==12: rf=ref
    elif not g("rev-parse","-q","--verify",rf): rf="origin/main"
    lg=[l.split() for l in g("log","--first-parent","--format=%ct %H",rf,"--",p).splitlines()][::-1]
    end=g("log","-1","--format=%ct",f"v{n}.0.0"); end=int(end) if end else None
    rows=[];last=None
    for t,x in lg:
        t=int(t)
        if last and t-last<6*3600: continue
        if end and t>end: break
        try: _,_,_,a,b,c=state(x,p)
        except Exception as e: continue
        last=t; rows.append((t,len(a),len(b),len(c)))
    print("round",n,"ref",rf,"states read",len(rows))
    if end: print("  hours to tag : open", [(round((end-t)/3600),o) for t,o,_,_ in rows][-70:])
    if end:
        for cap in (0,5,10,14):
            h=[(end-t)/3600 for t,o,_,_ in rows if o<=cap]; print(f"  states with <= {cap} open: {len(h)}", f"hours to tag max {max(h):.0f} median {st.median(h):.0f} min {min(h):.0f}" if h else "")
