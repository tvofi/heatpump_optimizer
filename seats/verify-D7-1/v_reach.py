"""D7-s1-01, -71. Metric: private first members CoordinatorDiagnostics.of fetches from a recording stand-in (not a coordinator), by read count and distinct.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-1/v_reach.py
Perturbation: drop one LEARNERS entry: reads -1. Null: a public-only class reads 0. Independent of tests/structure.py."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); import vlib as V
import collections, re
from heatpump_optimizer import coordinator as C
seen=collections.Counter()
class Node:
    def __getattr__(s,n): return Node()
    def __call__(s): return {}
class Rec:
    def __getattribute__(s,n):
        if not n.startswith("__"): seen[n]+=1
        return Node()
D=C.CoordinatorDiagnostics
def run():
    seen.clear(); D.of(Rec()); return {k:v for k,v in seen.items() if k[0]=="_"}
a=run(); print(" ",a); V.R("private_reads",sum(a.values())); V.R("distinct_private_members",len(a))
t=V.src()[V.P/"coordinator.py"]; body=t[t.index("class CoordinatorDiagnostics"):t.index("def _ctx_of")]
vis=set(re.findall(r'(?:getattr|hasattr)\(coord, "(_\w+)"',body))|set(re.findall(r"coord\.(_\w+)",body))
V.R("members_by_direct_spelling",len(vis)); V.R("members_by_dotted_string_only",len(set(a)-vis))
old=D.LEARNERS; D.LEARNERS={k:v for k,v in old.items() if k!="accuracy"}; b=run(); D.LEARNERS=old
V.R("private_reads_one_learner_less",sum(b.values()))
V.R("weighted_reach_with_two_context_writes",sum(a.values())+2*3)
V.tail()
