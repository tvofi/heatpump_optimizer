"""usage: blas_mutants.py <tree>  Break the real binding path; do the pull request's own checks notice? (tree is a scratch worktree, restored)"""
import subprocess,sys,os
T=sys.argv[1]; F=T+"/custom_components/heatpump_optimizer/fd_gradient.py"; src=open(F).read()
M={"null":("","") ,
"symbol table: the wheels' two pairs dropped":('    ("scipy_openblas_get_num_threads", "scipy_openblas_set_num_threads"),\n    ("scipy_openblas_get_num_threads64_", "scipy_openblas_set_num_threads64_"),\n',""),
"_bind_handle never binds":("        return _ThreadHandle(\n","        return None and _ThreadHandle(\n"),
"control: clamp dropped":("cap = max(1, limits)","cap = limits")}
RUN='''
import sys; sys.path[:0]=["tests"]
import guard_pins as g
print("PINS", sum(not v for v in g._blas_threads_pins().values()))
'''
FEAT='''
import sys,ast; sys.path[:0]=["tests",".","custom_components"]
import numpy as np
src=open("tests/features.py").read(); t=ast.parse(src)
fn=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=="_blas_pin_shared_controller"][0]
from heatpump_optimizer import optimizer as _grad_optmod
class R:
    bad=0
    @staticmethod
    def check(n,ok,d=""): R.bad+= (not ok); 0 if ok else print("   ",n[:90],d)
exec(compile(ast.Module([fn],[]),"f","exec")); _blas_pin_shared_controller(); print("FEAT",R.bad)
from heatpump_optimizer import optimizer as o; print("HANDLES",len(o._blas_threads._handles))
'''
env=dict(os.environ,PYTHONPATH="tests/hastub:custom_components:"+os.environ.get("TPC",""))
try:
    for k,(a,b) in M.items():
        assert not a or src.count(a)==1,(k,src.count(a)); open(F,"w").write(src.replace(a,b) if a else src)
        out=[]
        for c in (RUN,FEAT):
            p=subprocess.run([sys.executable,"-c",c],cwd=T,env=env,capture_output=True,text=True); out+=[l for l in p.stdout.splitlines() if l.strip()] or [p.stderr[-300:]]
        print(k,"->",out)
finally: open(F,"w").write(src)
