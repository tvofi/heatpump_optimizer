#!/usr/bin/env python3
"""ab.py <site id> <script.py> [--new '<mutated line text>']
Runs script.py twice, in an unmutated export of the baseline and in the same export with the one line of the
site (SITES_IN.tsv) replaced by its mutant, and prints both outputs and `RESULT differs=<0|1>`.
--new gives another operand's mutant of the same line. Env: HPO_TREE (a checkout of the baseline)."""
import csv,os,shutil,subprocess,sys,tempfile
here=os.path.dirname(os.path.abspath(__file__)); tree=os.environ.get("HPO_TREE") or os.getcwd()
a=sys.argv[1:]; new=None
if "--new" in a: i=a.index("--new"); new=a[i+1]; del a[i:i+2]
rows={r["id"]:r for r in csv.DictReader(open(os.path.join(here,"SITES_IN.tsv")),delimiter="\t",quoting=csv.QUOTE_NONE)}
r=rows[a[0]]; script=os.path.abspath(a[1]); out=[]
with tempfile.TemporaryDirectory() as d:
    for arm in ("base","mutant"):
        root=os.path.join(d,arm); os.makedirs(root)
        shutil.copytree(os.path.join(tree,"custom_components"),os.path.join(root,"custom_components"),ignore=shutil.ignore_patterns("__pycache__"))
        os.symlink(os.path.join(tree,"tests"),os.path.join(root,"tests"))
        if arm=="mutant":
            p=os.path.join(root,r["file"]); L=open(p).read().split("\n"); k=int(r["line"])-1; old=L[k]
            o=r["original"].split(" # ")[0].strip(); assert o in old,(o,old)
            n=(new or r["mutant"]).split(" # ")[0].strip(); L[k]=old.replace(o,n,1); assert L[k]!=old
            open(p,"w").write("\n".join(L)); print("LINE",r["file"]+":"+r["line"],"\n -",old.strip(),"\n +",L[k].strip())
        env=dict(os.environ,PYTHONPATH=os.pathsep.join((root,os.path.join(root,"tests/hastub"),os.path.join(root,"tests"))),OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
        q=subprocess.run([sys.executable,script],cwd=root,env=env,capture_output=True,text=True,timeout=200)
        t=(q.stdout+("\n[stderr tail] "+"\n".join(q.stderr.strip().split("\n")[-3:]) if q.returncode else "")+f"\nrc={q.returncode}").replace(root,"<tree>"); out.append(t); print("==",arm); print(t.strip())
print("RESULT differs=%d"%(out[0]!=out[1]))
