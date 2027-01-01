import json,os
H=os.environ["HOME"]; F=json.load(open(H+"/FINDINGS.json"))
for f in F:
    i=f["id"]; cmd=f["evidence"]["command"]
    if i=="D5-s4-01": j={"run":cmd,"perturb":cmd+" --perturb zone_group_box_position_is_refused","metric":"zone_group_box_position_is_refused"}
    elif i=="D5-s4-02": j={"run":cmd,"perturb":cmd+" --perturb combi_target_written_under_the_need","metric":"combi_written_c"}
    elif i=="D5-s4-03":
        c=cmd.replace("<git checkout>","$HOME/work/gitbase"); j={"run":c,"perturb":c+" --perturb","null":f["null_control"]["command"]+" --repo $HOME/work/gitbase","metric":"header_commands_crashing"}
    else:
        base=cmd.split("--file ")[1].split()[0]
        m=("false_strings" if f["evidence"]["unit"]=="user-visible strings" else "c1_false_comments")+f"[{base}]"
        j={"run":cmd,"perturb":cmd+" --perturb comment","metric":m}
    f["judge_batch"]={**j,"tolerance":"exact"}
json.dump(F,open(H+"/rerun-D5-4/INPUT.json","w"),indent=1)
json.dump([f for f in F if f["id"]!="D5-s4-03"],open(H+"/work/in_main.json","w"))
json.dump([f for f in F if f["id"]=="D5-s4-03"],open(H+"/work/in_03.json","w"))
