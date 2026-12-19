#!/usr/bin/env python3
"""Apply one exact single-occurrence replacement to a tracked file, run a self-test, restore.
usage: G3_perturb.py <tree> <label> <file> <old> <new> <timeout> -- <cmd...>
  old/new are python string literals (escapes allowed); '--null' as old applies nothing.
Prints: RESULT <label> applied=<0|1> rc=<rc> fails=<n of lines starting FAIL / ' FAIL'>"""
import sys,subprocess,ast,os,re
tree,label,f,old,new,to=sys.argv[1:7]; cmd=sys.argv[sys.argv.index('--')+1:]
p=os.path.join(tree,f); orig=open(p).read()
applied=0
try:
    if old!='--null':
        o=ast.literal_eval(old); n=ast.literal_eval(new)
        if orig.count(o)!=1: print(f"RESULT {label} applied=0 count={orig.count(o)} rc=NA fails=NA"); sys.exit(2)
        open(p,'w').write(orig.replace(o,n)); applied=1
    try:
        r=subprocess.run(cmd,cwd=tree,capture_output=True,text=True,timeout=int(to),stdin=subprocess.DEVNULL)
        out=r.stdout+r.stderr; rc=r.returncode
    except subprocess.TimeoutExpired as e:
        out=(e.stdout or b'').decode(errors='replace') if isinstance(e.stdout,bytes) else (e.stdout or ''); rc='TIMEOUT'
    fails=len(re.findall(r'^\s*(FAIL|not ok)\b',out,re.M))
    tail=[l for l in out.splitlines() if re.search(r'self-test|checks|failed|FAIL',l)][-3:]
    print(f"RESULT {label} applied={applied} rc={rc} fails={fails} :: "+' | '.join(t.strip()[:140] for t in tail))
finally:
    open(p,'w').write(orig)
