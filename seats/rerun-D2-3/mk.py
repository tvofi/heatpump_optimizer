import json,os
h=os.environ["HOME"]
F=json.load(open(h+"/FINDINGS.json"))
metric={"D2-s3-71":"dropped_steps_hourly","D2-s3-72":"min_sigma","D2-s3-73":"extended_mean_price","D2-s3-74":"fd_down_tied_runnerup","D2-s3-75":"scale_ratio_001_vs_100","D2-s3-76":"end_slab_diff_k","D2-s3-77":"grid_fee_sek","D2-s3-78":"normalized_price"}
for x in F:
    c=x["evidence"]["command"]
    j={"run":c,"perturb":c+" --perturb","tolerance":x["evidence"].get("tolerance")}
    if x["id"] in metric: j["metric"]=metric[x["id"]]
    n=(x.get("null_control") or {}).get("command")
    if n: j["null"]=n
    x["judge_batch"]=j
json.dump(F,open("INPUT.json","w"),indent=1,ensure_ascii=False)
