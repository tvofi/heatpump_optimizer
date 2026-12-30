"""max_class_loc of the coordinator, before and after the pull request, with and without the blank lines it deleted."""
import ast,subprocess
def src(c): return subprocess.run(["git","show",f"{c}:custom_components/heatpump_optimizer/coordinator.py"],capture_output=True,text=True).stdout
for lab,c in (("before 55c2b7f0",'55c2b7f008'),("merge 812c03f1",'812c03f1a3')):
    s=src(c); L=s.splitlines(); k=max((n for n in ast.parse(s).body if isinstance(n,ast.ClassDef)),key=lambda n:n.end_lineno-n.lineno)
    body=L[k.lineno-1:k.end_lineno]; print(lab,k.name,"lines",len(body),"blank",sum(not x.strip() for x in body),"non-blank",sum(bool(x.strip()) for x in body),"| module non-blank",sum(bool(x.strip()) for x in L),"of",len(L))
