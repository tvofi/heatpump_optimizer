import json,os
F=json.load(open("INPUT.json"))
rows={r["id"]:r for k in (1,2) for r in json.load(open(f"rows{k}.json"))}
special={
"D1-s3-01":(17.01,17.01,"fix=1 arm (same run): 0.00 K","holds","plan[healthy] 26.30 SEK stale None; plan[temp none] fix=1 26.30 SEK stale 0.0 (fix=0: 8.46)","a maximum, not a sum, mean or count","moved"),
"D1-s3-02":(12,12,"--latch: circulation.command 0 records; log_latch.log_held 4 (was 1), so 2 from circulation and 1 from grid_fee","holds","--healthy: no circulation.command record (0)","count over 2 pumps x 6 cycles; dropping one pump = 6 (arithmetic)","moved"),
"D1-s3-03":(2,2,0,"holds","healthy delivered 1 cleared 1; write_raises cleared 0","2 states; dropping one = 1 (arithmetic)","moved"),
}
counts={"D1-s3-71":7,"D1-s3-72":3,"D1-s3-73":2,"D1-s3-74":2,"D1-s3-77":14,"D1-s3-79":2,"D1-s3-80":3,"D1-s3-85":3,"D1-s3-86":7,"D1-s3-87":4}
out=[]
for x in F:
    i=x["id"]; r=rows[i]; c=x["judge_batch"]["run"]; note="tree is not a git worktree (batch flag 'tree unchecked')."
    if i in special:
        e,g,p,nul,nv,loo,mv=special[i]; how="hand"; tol=x["evidence"].get("tolerance")
    else:
        e,g,p=r["expected"],r["got"],r["perturbed"]; e=x["evidence"]["value"] if e is None else e
        mv=r["perturbation"]; nul="not stated"; nv="the finding states no null control"; how="batch"; tol=x["evidence"].get("tolerance")
        loo=f"count over cells; dropping one counted cell = {counts[i]-1} (arithmetic)" if i in counts else "a single yes/no or count of one case, not an aggregate"
    tf=r["thread_factor"]
    if i=="D1-s3-84":
        how="hand"; tf="1.853; re-takes 2.577, 2.339, 2.181"; note+=" thread_factor stays over 1.05 on 3 re-takes (the harness drives a second thread); value 0 each time, STOP_ELAPSED_S=0.50."
    cmd=c+(" [--latch]" if i=="D1-s3-02" else " [--guard]" if i=="D1-s3-03" else " [--plan]" if i=="D1-s3-01" else " [--perturb]")
    out.append({"id":i,"reproduced":"yes" if str(float(g))==str(float(e)) else "no","expected":e,"got":g,"tolerance":tol,"perturbation":mv,"perturbed":p,"null":nul,"null_value":nv,"leave_one_out":loo,"load1":r["load1"],"thread_factor":tf,"how":how,"command":cmd,"note":note})
json.dump({"unit":"rerun-D1-3","rows":out},open("REPORT.json","w"),indent=1,ensure_ascii=False)
cat=[open(f"rows{k}.md").read() for k in (1,2)]; open("rows.md","w").write("\n".join(cat))
json.dump([rows[x["id"]] for x in F],open("rows.json","w"),indent=1)
from collections import Counter
print(Counter(o["reproduced"] for o in out), [o["id"] for o in out if o["perturbation"]!="moved"])
