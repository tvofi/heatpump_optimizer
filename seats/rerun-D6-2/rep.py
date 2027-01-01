import json
F=json.load(open("INPUT.json")); R={r["id"]:r for r in json.load(open("rows.json"))}
base="batch left reproduced by-hand (header carries no expected RESULT); compared with evidence.value by hand"
extra={
"D6-s3-01":("27 (one of the 28 sentences dropped)",""),
"D6-s3-02":("0 (the one sentence dropped)",""),
"D6-s3-03":("0 (the one sentence dropped)",""),
"D6-s3-04":("1 (one of the 2 sentences dropped)",""),
"D6-s3-05":("4 (one of the 5 counted sentences dropped)","the harness counts 5 FALSE en.json sentences, the four the finding lists plus the one beginning 'In hard cold a tank that also heats the house'; perturbed 3 where the finding observed 2; same 5 in a copy without ._* files"),
"D6-s4-01":("74 (money_texts.mjs, 30, the largest of 8 probes, dropped)","per probe by hand: card_facts 18, health_texts 24, money_texts 30, why_texts 12, inbox_zones 6, history_note 0, control_names 2, cop_grade 12. history_note.mjs (header expects 6) printed chunks_loaded=0, rows_held=576, and the same in a copy without ._* files and with Date set to 2026-11-15, 2026-12-31 and 2027-01-15; cause not determined"),
"D6-s6-01":("4 (one of the 5 mechanisms dropped)",""),
"D6-s6-02":("4 (one of the 5 mechanisms dropped)",""),
}
null={
"D6-s6-01":("holds","controls by hand: due_after_shortfall_h=24.0, control_documented_fit_runs=1; --perturb gives 0"),
"D6-s6-02":("holds","controls by hand: english_title_contradicts=0, control_written_minus_recommended=0.0, switch_only_modulates=0 of 8 wirings; --perturb gives 0"),
}
out=[]
for f in F:
    i=f["id"]; r=R[i]; exp=f["evidence"]["value"]; got=int(float(r["got"])); loo,n=extra[i]
    J=f["judge_batch"]; nu,nv=null.get(i,("not stated","the finding states no null control"))
    out.append({"id":i,"reproduced":"yes" if got==exp else "no","expected":int(exp),"got":got,"tolerance":"exact","perturbation":r["perturbation"],"perturbed":int(float(r["perturbed"])),"null":nu,"null_value":nv,"leave_one_out":loo,"load1":float(r["load1"]),"thread_factor":float(r["thread_factor"]),"how":"batch","command":J["run"]+"  | perturb: "+J["perturb"],"note":base+("; "+n if n else "")})
for o in out: print(o["id"],o["reproduced"],o["got"],o["perturbation"],o["thread_factor"])
json.dump({"unit":"rerun-D6-2","rows":out},open("REPORT.json","w"),indent=1)
