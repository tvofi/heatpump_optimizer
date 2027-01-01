import json,glob
F=json.load(open("INPUT.json"))
def load(p): 
    r=[]
    for f in sorted(glob.glob(p)): r+=json.load(open(f))
    return {x["id"]:x for x in r}
t1=load("rows.shard*.json"); t2=load("rows.take2.shard*.json")
json.dump([t2[f["id"]] for f in F],open("rows.json","w"),indent=1)
L={}; head=None
for p in sorted(glob.glob("rows.take2.shard*.md")):
    m=open(p).read().splitlines(); head=m[:2]
    for l in m[2:]: L[l.split("|")[1].strip()]=l
open("rows.md","w").write("\n".join(head+[L[f["id"]] for f in F])+"\n")
out=[]
for f in F:
    i=f["id"]; r=t2[i]; a=t1[i]; exp=f["evidence"]["value"]; got=int(r["got"]); pv=int(r["perturbed"])
    tf=float(r["thread_factor"])
    note="batch left reproduced by-hand (header carries no expected RESULT); compared with evidence.value by hand. Take 1: got %s, thread_factor %s; this row is take 2"%(a["got"],a["thread_factor"])
    if tf>1.05: note+="; thread_factor stayed over 1.05 on the re-take (the harness runs its checks as child processes); a count, not a timing"
    if i!="D6-s7-15":
        note+="; RESULT contradicted[<file>] renamed by cw.sh because judge_batch cannot read a bracketed name; CLAIM_ROOT is a copy without the 5 ._* files; --repo is a fresh full clone at the baseline SHA"
    if i=="D6-s7-14": note+="; take 1 was run with no tags in my clone (rc=1, 'unknown revision'), take 2 after fetching tags and setting origin/main to the baseline SHA"
    else: note+="; tags and origin/main=baseline added to the clone before take 2" if i!="D6-s7-15" else ""
    loo=("%d (one of the 3 crashing commands dropped)" if i=="D6-s7-15" else "%d (one contradicted unit dropped)")%(got-1)
    J=f["judge_batch"]
    out.append({"id":i,"reproduced":"yes" if got==exp else "no","expected":exp,"got":got,"tolerance":"exact","perturbation":r["perturbation"],"perturbed":pv,"null":"not stated","null_value":"the finding states no null control","leave_one_out":loo,"load1":float(r["load1"]),"thread_factor":tf,"how":"batch","command":J["run"]+"  | perturb: "+J["perturb"],"note":note})
for o in out: print(o["id"],o["reproduced"],o["expected"],o["got"],o["perturbed"],o["perturbation"],o["thread_factor"],t2[o["id"]]["rc"])
json.dump({"unit":"rerun-D6-3","rows":out},open("REPORT.json","w"),indent=1)
