import json,os
h=os.environ["HOME"]
F=json.load(open(h+"/FINDINGS.json"))
metric={"D1-s3-02":"warn[circulation.command]","D1-s3-03":"cleared_undelivered","D1-s3-71":"crash_count","D1-s3-72":"misclassified_count","D1-s3-73":"nonfinite_refused_count","D1-s3-74":"nonfinite_bundles","D1-s3-75":"admitted_implausible","D1-s3-76":"bool_matrices_accepted","D1-s3-77":"overflow_crashes","D1-s3-78":"silent_sub_failures","D1-s3-79":"unwarned_arm_failures","D1-s3-80":"pool_guard_gaps","D1-s3-81":"recurrence_warnings","D1-s3-82":"stale_success_returned","D1-s3-83":"uncaught_keyerror","D1-s3-84":"stop_returned_within_cap","D1-s3-85":"leaked_state_count","D1-s3-86":"overflow_crashes","D1-s3-87":"defect_count","D1-s3-88":"escaped_from_except"}
for x in F:
    i=x["id"]; c=x["evidence"]["command"]
    j={"run":c,"tolerance":x["evidence"].get("tolerance","exact")}
    if i in metric: j["metric"]=metric[i]
    if i=="D1-s3-02": j["perturb"]=c+" --latch"
    elif i=="D1-s3-03": j["perturb"]=c+" --guard"
    elif i=="D1-s3-01": pass
    else: j["perturb"]=c+" --perturb"
    n=(x.get("null_control") or {}).get("command")
    if n: j["null"]=n
    x["judge_batch"]=j
json.dump(F,open("INPUT.json","w"),indent=1,ensure_ascii=False)
json.dump(F[:10],open(h+"/work/in1.json","w")); json.dump(F[10:],open(h+"/work/in2.json","w"))
