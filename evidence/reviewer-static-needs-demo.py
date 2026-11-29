import shutil,subprocess,sys,tempfile,os
WT=os.path.expanduser("~/wt")
snip='''
import sys
sys.path.insert(0, ".")
R = None
def sec(n): pass
R_section = sec
'''
code=r'''
import sys; sys.path.insert(0,"tests")
import case_select as C
src = ("R.section('a')\nX = 1\nK = 2\n"
       "R.section('lam')\nf = lambda v=K: v\n"
       "R.section('calls lam')\nprint(f())\n"
       "R.section('loopdef')\nfor _i in range(1):\n    def gg():\n        global X\n        return X\n"
       "R.section('calls loopdef')\nprint(gg())\n"
       "R.section('uses global')\ndef g():\n    global X\n    X = X + 1\n    return X\nprint(g())\n"
       "R.section('uses default')\ndef h(v=K):\n    return v\nprint(h())\n")
h,_,ss,_=C.split(src)
print({k:sorted(v) for k,v in C.static_needs(ss,h,{}).items()})
'''
M={"orig":None,
 "S1":("    return out - glob\n","    return out\n"),
 "S3":("        for e in getattr(node, \"decorator_list\", []) + a.defaults + [d for d in a.kw_defaults if d]:\n","        for e in getattr(node, \"decorator_list\", []):\n")}
for name,m in M.items():
    d=tempfile.mkdtemp(); shutil.copytree(WT+"/tests",d+"/tests",symlinks=True,ignore=shutil.ignore_patterns("__pycache__","golden","mutation_ledger"))
    if m:
        p=d+"/tests/case_select.py"; s=open(p).read(); assert s.count(m[0])==1; open(p,"w").write(s.replace(*m))
    r=subprocess.run([sys.executable,"-c",code],cwd=d,capture_output=True,text=True,env=dict(os.environ,PYTHONPATH="tests/hastub"))
    print(name, r.stdout.strip(), r.stderr[-300:])
    shutil.rmtree(d)
