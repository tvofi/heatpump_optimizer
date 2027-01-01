import json, os
H = os.environ["HOME"]
d = json.load(open(H + "/FINDINGS.json"))
d = d if isinstance(d, list) else d.get("findings", d)
W = H + "/rerun-D14-3/relabel.py"
def lab(old, new, cmd): return f"python3 {W} {old} {new} -- '{cmd}'"
M = {"01":"planted_accepted","02":"misread_as_class","03":"missed_by_gate","04":"dead_commands","05":"planted_accepted",
     "71":"torn_alive","72":"leaked_attrs","73":"class_count","74":"drift","75":"stale_plants"}
INNER = {"01":("perturbed_accepted",None),"02":("perturbed_with_pause_record","null_bot"),"03":("perturbed_missed",None),
         "04":("perturbed_dead","null_dead"),"05":("perturbed_accepted","null_accepted")}
out = []
for f in d:
    k = f["id"].split("-")[-1]; cmd = f["evidence"]["command"]; m = M[k]
    jb = {"run": cmd, "metric": m, "tolerance": f["evidence"]["tolerance"]}
    if k in INNER:
        p, n = INNER[k]; jb["perturb"] = lab(p, m, cmd)
        if n: jb["null"] = lab(n, m, cmd)
    else:
        jb["perturb"] = cmd + " --perturb"
        if k != "74": jb["null"] = cmd + (" --null-head" if k == "73" else " --null")
    out.append({**f, "judge_batch": jb})
json.dump(out, open(H + "/rerun-D14-3/INPUT.json", "w"), indent=1)
json.dump([x for x in out if not x["id"].endswith("75")], open(H + "/work/d14_a.json", "w"), indent=1)
json.dump([x for x in out if x["id"].endswith("75")], open(H + "/work/d14_b.json", "w"), indent=1)
