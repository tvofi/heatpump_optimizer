"""Shared by this seat's harnesses: thread pin, the package's trees without macOS sidecars, RESULT tail."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import ast, resource, sys, time
from pathlib import Path
sys.path[:0]=["tests","tests/hastub","custom_components"]
P=Path("custom_components/heatpump_optimizer")
T0=(time.process_time(),time.thread_time())
def files(): return sorted(p for p in P.rglob("*.py") if not p.name.startswith("._"))
def src(): return {p:p.read_text(encoding="utf-8") for p in files()}
def R(n,v,u="count"): print(f"RESULT {n}={v} {u}")
def st_trees(S,over=None):
    """Trees keyed by the instrument's own absolute paths; over = {file name: new source}."""
    over=over or {}
    return [(p,ast.parse(over.get(p.name) or p.read_text(encoding="utf-8"),filename=str(p))) for p in sorted(S.PACKAGE_DIR.rglob("*.py")) if not p.name.startswith("._")]
def tail():
    R("thread_factor",f"{(time.process_time()-T0[0])/max(time.thread_time()-T0[1],1e-9):.3f}","ratio"); R("load1",f"{os.getloadavg()[0]:.2f}","load"); R("swapins",resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
