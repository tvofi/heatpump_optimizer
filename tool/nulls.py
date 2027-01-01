"""null controls: one synthetic commit each on origin/main, built in a shared clone; parts fired per grain, user and dev"""
import sys,os,subprocess,tempfile,ast,collections,re
sys.path.insert(0,os.path.dirname(__file__)); import docmap as M
src=os.path.abspath(sys.argv[1]); d=tempfile.mkdtemp(); R=d+"/r"
def sh(*a): return subprocess.run(a,cwd=R if os.path.isdir(R) else None,capture_output=True,text=True,check=True).stdout.strip()
base=subprocess.run(["git","-C",src,"rev-parse","origin/main"],capture_output=True,text=True).stdout.strip()
sh("git","clone","-q","--shared","--no-checkout",src,R); sh("git","checkout","-q",base); sh("git","config","user.name","x"); sh("git","config","user.email","x@x")
P=R+"/"+M.PKG; M.REPO=R
def rd(f): return open(P+f).read()
def wr(f,t): ast.parse(t) if f.endswith(".py") else 0; open(P+f,"w").write(t)
def comment():
    for f in("optimizer.py","coordinator.py","const.py","config_flow.py"): t=rd(f); wr(f,re.sub(r"(?m)^(def |class |[A-Z_]+ = )",r"# a reworded comment\n\1",t))
def fmt():
    for f in("optimizer.py","coordinator.py","const.py","config_flow.py"): t=rd(f); wr(f,re.sub(r"(?m)^([A-Z_]+) = ([\d.]+)$",r"\1 = (\n    \2\n)",t).replace("\n\n\n","\n\n"))
def move():
    t=rd("optimizer.py"); m=[n for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)][:8]; L=t.splitlines(True); out=""
    for n in reversed(m):
        a=min([n.lineno]+[x.lineno for x in n.decorator_list])-1; out="".join(L[a:n.end_lineno])+"\n\n"+out; del L[a:n.end_lineno]
    wr("moved_out.py",out); wr("optimizer.py","".join(L)); print("moved",[n.name for n in m])
def tests():
    import glob
    for f in sorted(glob.glob(R+"/tests/*.py"))[:12]: open(f,"a").write("\n\ndef added_case_xyz():\n    return 1\n")
def behaviour():  # positive control: one default changes
    t=rd("const.py"); n=re.sub(r"(?m)^(DEFAULT_MIN_TEMP\w*(?:: Final)?\s*=\s*)([\d.]+)",r"\g<1>11.5",t,count=1); print("default changed",n!=t); wr("const.py",n)
for nm,f in(("comment only",comment),("formatting only",fmt),("pure move",move),("tests only",tests),("one default changed (positive)",behaviour)):
    sh("git","checkout","-q","-f",base); f(); sh("git","add","-A"); sh("git","commit","-qm",nm); c=sh("git","rev-parse","HEAD")
    r,nf,nc=M.fire(base,c); k=collections.Counter((x["aud"],g) for x in r for g in x["grain"])
    print(f"{nm}: files {nf}, facts {nc}",{a+" "+g:k[a,g] for a in("user","dev") for g in "FSNC"})
