"""v_seams.py: do the finder's seam rules enumerate? Run from a throwaway copy of the baseline tree (it appends one false comment to tests/guard_pins.py there).
(a) claims.py --file tests/guard_pins.py before and after a planted false citation; (b) R.check after return/raise over every tests/*.py; (c) files with a PR-merge call under tools/ and .claude/workflows."""
import subprocess,sys,re,ast,glob,os,json
def n(): return re.search(r"contradicted_units=(\d+)",subprocess.run([sys.executable,"dev/audit/rounds/round13/D5/s10/claims.py","--file","tests/guard_pins.py"],capture_output=True,text=True).stdout)[1]
a=n(); s=open("tests/guard_pins.py").read(); open("tests/guard_pins.py","w").write(s+"\n# dhw_learning.py:99999 no_such_function_zz clamps the draw\n"); b=n(); open("tests/guard_pins.py","w").write(s)
print(f"RESULT seam_claims_before={a} after_planted_false_unit={b} units")
t=0
for f in sorted(glob.glob("tests/*.py")):
    try: tree=ast.parse(open(f).read())
    except SyntaxError: continue
    for x in ast.walk(tree):
        for blk in ("body","orelse","finalbody"):
            B=getattr(x,blk,None)
            if not isinstance(B,list): continue
            for i,st in enumerate(B):
                if isinstance(st,(ast.Return,ast.Raise)):
                    for c in (y for r in B[i+1:] for y in ast.walk(r)):
                        if isinstance(c,ast.Call) and ast.unparse(c.func).endswith(".check"): t+=1; print("dead check",f,c.lineno)
                    break
print(f"RESULT dead_checks_all_tests={t} checks")
fs=[p for r in("tools",".claude/workflows") for d,_,x in os.walk(r) for p in (os.path.join(d,y) for y in x) if p.endswith((".py",".sh",".js",".mjs"))]
hit=sorted(p for p in fs if re.search(r"pr['\", ]+merge|pulls/[^\s'\"]*/merge|merge_pull_request|mergePullRequest",open(p,errors="replace").read()) and "/fixtures/" not in p)
print(f"RESULT files_with_merge_call={len(hit)} files",[os.path.basename(h) for h in hit][:14])
d=json.load(open("dev/audit/config/bugclasses.json")); d=d.get("classes",d)
for k in (d if isinstance(d,list) else [dict(id=k,**v) for k,v in d.items() if isinstance(v,dict)]):
    if k.get("id") in("I1","I2","I3","I4","I5","N-dead-input","N-duplicated-rule","N-comment-style"): print(k["id"],str(k.get("name") or k.get("title") or k.get("property") or k)[:230])
