# only.py <tree> <secs> list | <tree> <secs> not q1,q2..: split every function but these; prints value, or contexts per function
import sys,time,signal,tempfile,collections; sys.path.insert(0,"tools/audit"); from pathlib import Path
from archscore import counters as K; from archscore.metrics import hub_solve_writes as H, common as C
import inspect,textwrap
src=textwrap.dedent(inspect.getsource(C.Engine._propagate)); a="self._handed_callables(bound)\n"; assert src.count(a)==1
SKIP=set(sys.argv[4].split(",")) if len(sys.argv)>4 else set(); SEEN=collections.defaultdict(set)
def KEY(self,cq,bound):
    k=EMPTY if cq.split(":")[1] in SKIP else self._handed_callables(bound); SEEN[cq.split(":")[1]].add(k); return k
EMPTY=frozenset(); C.__dict__["KEY"]=KEY; exec(src.replace(a,"KEY(self, cq, bound)\n"),C.__dict__); C.Engine._propagate=C.__dict__["_propagate"]
class T(Exception): pass
def al(*x): raise T()
signal.signal(signal.SIGALRM,al); signal.alarm(int(sys.argv[2])); t0=time.time(); t=tempfile.mkdtemp(); K.flatten(Path(sys.argv[1]),Path(t),inline=True)
try: v=H.measure(Path(t))["value"]
except T: v="CUT"
print(sys.argv[1].split("/")[-1],"unsplit",sorted(SKIP),"value",v,f"{time.time()-t0:.0f}s",flush=True)
if sys.argv[3]=="list": print([(q,len(k)) for q,k in sorted(SEEN.items(),key=lambda x:-len(x[1])) if len(k)>2])
