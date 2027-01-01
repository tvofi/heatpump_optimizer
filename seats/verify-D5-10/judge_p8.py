"""judge_p8.py: own checks on disputed policy_lint.mjs / audit-find.js units. Run from the baseline root."""
import json,re,os
B=json.load(open("dev/governance/config/policy_budgets.json")); caps=list(B["files"]); s=open("tools/policy/policy_lint.mjs").read(); L=s.splitlines()
print("caps",len(caps),[c for c in caps if "README" in c]); 
for c in caps:
    if os.path.exists(c) and re.search(r"0013-verdicts-post",open(c).read()): print("capped file citing 0013 path:",c)
for p in("dev/audit/README.md","tools/audit/README.md","tests/README.md"): print(p,os.path.exists(p),"cites 0013" if os.path.exists(p) and "0013-verdicts" in open(p).read() else "")
def near(rx,a=0,b=6):
    for i,l in enumerate(L):
        if re.search(rx,l) and not l.strip().startswith("//"): print("\n".join(f"{j+1}: {L[j][:170]}" for j in range(max(0,i-a),min(len(L),i+b)))); print("--"); 
near(r"README\.md'",0,1); near(r"const VERDICT_RE\b|VERDICT_RE =",3,12); near(r"aliases\[",6,8); near(r"const VERDICT_ALIASES|VERDICT_ALIASES =",0,8); near(r"blockClasses = |const blockClasses|function blockClasses",1,8)
F=open(".claude/workflows/audit-find.js").read().splitlines()
for i,l in enumerate(F[185:214],186): print(i,l[:200])
print([ (i+1,l[:260]) for i,l in enumerate(F) if re.search(r"\bage\b",l)])
