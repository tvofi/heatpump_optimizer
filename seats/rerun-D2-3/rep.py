import json
F=json.load(open("INPUT.json")); rows={r["id"]:r for r in json.load(open("rows.json"))}
got={"D2-s3-71":(4,4,0),"D2-s3-72":(-0.834305,-0.834305,0.233465),"D2-s3-73":(0.0,0.0,-0.626984),"D2-s3-74":(0.0,0.0,9.587131),"D2-s3-75":(50.746269,50.746269,1.0),"D2-s3-76":(0.4685,0.4685,0.0),"D2-s3-77":(0.25,0.25,0.1),"D2-s3-78":(15.0,15.0,0.15)}
out=[]
for x in F:
    i=x["id"]; r=rows[i]; c=x["judge_batch"]["run"]
    o={"id":i,"tolerance":x["evidence"]["tolerance"],"perturbation":"moved","load1":r["load1"],"thread_factor":r["thread_factor"],"command":c+" [--perturb]","how":"hand","reproduced":"yes"}
    if i=="D2-s3-01":
        o.update(expected=1.8731,got=1.8731,perturbed="max ratio 1.0273, min 0.9766, added breach max 0.000 K h, worst margin -0.000 K",null="holds",null_value="0.9993 mean cost ratio k0.1, top day dropped",leave_one_out="mean with top day dropped 1.2580 (16 days; min 1.0931)",note="The batch row picked its default metric from the header (coordinator_comfort_weight_SEK, 5 in every arm) and marks not-moved/void; these values are the finding's metric cost_ratio_k0.1_max, read from the run logs.")
    else:
        e,g,p=got[i]
        o.update(expected=e,got=g,perturbed=p,null="not stated",null_value="the finding states no null control",leave_one_out="a single value of one case, not an aggregate",note="tree is not a git worktree (batch flag 'tree unchecked').")
        if i=="D2-s3-71": o["leave_one_out"]="count of 4 dropped steps; dropping one = 3 (arithmetic)"
        if i=="D2-s3-72": o["leave_one_out"]="a minimum, not a sum, mean or count"
        if i=="D2-s3-73": o.update(null="holds",null_value="null_untrained_mean=-0.5",leave_one_out="a mean over steps 24..95 of a constant 0.0; the harness prints extended_min_price=0.0 as well")
        if i=="D2-s3-78": o.update(null="holds",null_value="null_c_kwh_price=0.15")
    out.append(o)
json.dump({"unit":"rerun-D2-3","rows":out},open("REPORT.json","w"),indent=1,ensure_ascii=False)
