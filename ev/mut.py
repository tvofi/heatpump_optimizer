"""Mutants of the hand-resolved class_ratchet.json entries. usage: mut.py <name> <worktree>"""
import json,sys,re
n,w=sys.argv[1:]; p=w+"/dev/audit/config/class_ratchet.json"; t=open(p).read(); d=json.loads(t); c=d["classes"]
if n=="null": t2=t.replace('"measured_at": "114a0cb4cb"','"measured_at": "114a0cb4cc"')
else:
    if n=="P7-reads-absent": del c["P7"]["reads"]
    if n=="P1-count-74": c["P1"]["count"]=74
    if n=="registry-reads-short": c["N-registry-leak"]["reads"]=["pkg_py_r"]
    t2=json.dumps(d,indent=1,ensure_ascii=False)+"\n"
assert t2!=t; open(p,"w").write(t2)
