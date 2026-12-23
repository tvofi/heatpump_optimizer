# reviewer-built driver: runs the tree's own _PT block (tests/entities.py) up to the trigger behaviour checks
import re,sys,os,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,"tests")
src=Path("tests/entities.py").read_text()
L=src.splitlines()
end=next(i for i,l in enumerate(L) if l.startswith("_PT_SCRIPT = "))
start=next(i for i,l in enumerate(L) if l.startswith("import copy as _pt_copy"))
import yaml, copy, fnmatch
class R:
    bad=0
    @staticmethod
    def check(n,ok,d=""):
        print("ok  " if ok else "FAIL",n,"" if ok else "| "+d[:260]); R.bad+=(not ok)
g=dict(re=re,sys=sys,os=os,subprocess=subprocess,tempfile=tempfile,Path=Path,_yaml=yaml,R=R,_pt_copy=copy,_pt_fnmatch=fnmatch)
import layout; g["_layout_canon"]=layout.canon; m=None
print("block",start+1,end)
exec(compile("\n"*start+"\n".join(L[start:end]),"entities_pt","exec"),g)
print("RESULT failed=%d"%R.bad); sys.exit(bool(R.bad))
