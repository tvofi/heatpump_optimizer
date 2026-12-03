import subprocess,pathlib
RE="tools/audit/seat/roster_edit.py"; CD="tools/audit/seat/cloud_dispatch.py"
muts=[
 ("M3-finished-any-role",CD,'    if role == "fixer" and stage in roster_lib.FINISHED_STAGES:','    if stage in roster_lib.FINISHED_STAGES:',["cloud_dispatch"]),
 ("M11-check_op-triage",RE,"            return (triage_refusal(added_texts(before, roster), ruling_reader(wt, checkout))\n                    or privacy_refusal","            return (None\n                    or privacy_refusal",["roster_edit","roster_queue"]),
 ("M12-check_op-privacy",RE,"                    or privacy_refusal(added_texts(before, roster) + added_resume(before, roster)))","                    or None)",["roster_edit","roster_queue"]),
 ("M6-move-finding-self",RE,"    if dest == group:\n        raise Refuse(f\"move-finding: {group} is both source and destination\")\n","",["roster_edit"]),
]
for name,f,old,new,tests in muts:
    p=pathlib.Path(f); src=p.read_text()
    if src.count(old)!=1: print(name,"ANCHOR",src.count(old)); continue
    p.write_text(src.replace(old,new))
    try:
        res=[]
        for t in tests:
            r=subprocess.run(["python3","-I",f"tools/audit/seat/{t}.py","--self-test"],capture_output=True,text=True,timeout=220)
            fails=[l.strip()[:140] for l in (r.stdout+r.stderr).splitlines() if "FAIL" in l][:2]
            res.append(f"{t} rc={r.returncode} {fails}")
        print(name, "KILLED" if any(" rc=0 " not in x for x in res) else "SURVIVED", res, flush=True)
    finally:
        p.write_text(src)
