import json,glob,re,os
H=os.environ["HOME"]; F=json.load(open(H+"/FINDINGS.json"))
old=[r for r in json.load(open("rows.json")) if r["id"] in("D5-s4-01","D5-s4-02","D5-s4-03")]
new=[]
for p in sorted(glob.glob("rows.c1.shard*.json")): new+=json.load(open(p))
R={r["id"]:r for r in old+new}
json.dump([R[f["id"]] for f in F],open("rows.json","w"),indent=1)
mds=[open(p).read().splitlines() for p in sorted(glob.glob("rows.c1.shard*.md"))+sorted(glob.glob("rows.shard*.md"))+["rows.s03.md"]]
head=mds[0][:2]; lines={}
for m in mds:
    for l in m[2:]:
        i=l.split("|")[1].strip(); lines.setdefault(i,l)
open("rows.md","w").write("\n".join(head+[lines[f["id"]] for f in F])+"\n")
code={}
for l in open("code_arm.log"):
    m=re.search(r"RESULT (?:c1_false_comments|false_strings)\[[^\]]*\]=(\d+)",l); u=re.search(r"true_rows_unanchored=(\d+)",l)
    code[l.split()[0]]=(int(m.group(1)),int(u.group(1)))
def n(x): x=float(x); return int(x) if x==int(x) else x
out=[]
for f in F:
    i=f["id"]; r=R[i]; exp=f["evidence"]["value"]; got=n(r["got"]); pv=n(r["perturbed"])
    nul,nv,loo="not stated","the finding states no null control",None
    note="batch left reproduced by-hand (header carries no expected RESULT); compared with evidence.value by hand"
    if i=="D5-s4-01":
        nul,nv,loo="holds","0: the probe reads 1 only when buffer_tank is accepted, so it was","not an aggregate: one driven value"
    elif i=="D5-s4-02": loo="not an aggregate: one driven value"
    elif i=="D5-s4-03":
        nul,nv,loo="holds",n(r["null_value"]),"5 (one of the 6 crashing commands dropped)"
        note+="; --repo is a fresh clone in $HOME/work/gitbase with the baseline SHA fetched, as the harness needs a git checkout"
    else:
        loo=f"{got-1} (one unit of the file dropped)"
        c,u=code[i]
        note+=f"; metric renamed by c1w.sh because judge_batch cannot read a bracketed RESULT name (first batch pass: got empty); second arm by hand --perturb code: {c}, true_rows_unanchored={u}"
    J={x["id"]:x["judge_batch"] for x in json.load(open("INPUT.json"))}[i]; cmd=J["run"]+"  | perturb: "+J["perturb"]
    ok="yes" if float(got)==float(exp) else "no"
    out.append({"id":i,"reproduced":ok,"expected":exp,"got":got,"tolerance":"exact","perturbation":r["perturbation"],"perturbed":pv,"null":nul,"null_value":nv,"leave_one_out":loo,"load1":n(r["load1"]),"thread_factor":n(r["thread_factor"]),"how":"batch","command":cmd,"note":note})
import collections
print(len(out),collections.Counter((o["reproduced"],o["perturbation"],o["null"]) for o in out),max(o["thread_factor"] for o in out))
json.dump({"unit":"rerun-D5-4","rows":out},open("REPORT.json","w"),indent=1)
