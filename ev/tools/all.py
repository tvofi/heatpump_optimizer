"""Reviewer's: every mutant of rounds 1 and 2 and the D- set at the tree given, through r12_counter_self_check()."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import mut
R1=list(mut.M)
import mut2; R2=list(mut.M)
import mut3; R3=list(mut.M)
from concurrent.futures import ProcessPoolExecutor
A='"asynccontextmanager", "cache", "callback", "contextmanager", "lru_cache",\n    "singledispatch"'
D=[(f"D-{d} not marking",A,A.replace(f'"{d}"',f'"zz_{d}"')) for d in ("asynccontextmanager","cache","contextmanager","singledispatch")]
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex:
        for n,v,r in ex.map(mut.one,[("null","","")]+R1+R2+R3+D): print(f"{v:16} {n} :: {'; '.join(x[:90] for x in r[:3])}",flush=True)
