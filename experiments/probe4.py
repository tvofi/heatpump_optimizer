import sys, signal, collections
sys.setrecursionlimit(10000)
tool, tree, secs = sys.argv[1], sys.argv[2], int(sys.argv[3])
sys.path.insert(0, tool + "/tools/audit/archscore")
import vector
from archscore.metrics import common as C
def name(e, q):
    return q if not isinstance(q, int) else "def %s in %s" % (getattr(e.defs[q][0], "name", "lambda%d" % e.defs[q][0].lineno), e.defs[q][1].qual)
def dump(*_):
    e = [v for k, v in C._ENGINES.items() if k[2]][0]
    byq = collections.defaultdict(list)
    for k in e._returns_memo: byq[k[0]].append(k)
    print("total", len(e._returns_memo), "funcs", len(byq))
    for q, ks in sorted(byq.items(), key=lambda kv: -len(kv[1]))[:14]:
        var = collections.defaultdict(set)
        for k in ks:
            if isinstance(q, int):
                for n, v in k[1]: var["^" + n].add(v)
                for n, v in k[2]: var[n].add(v)
            else:
                var["selfroles"].add(k[1])
                for n, v in k[2]: var[n].add(v)
        print(len(ks), name(e, q), "results", len({e._returns_memo[k] for k in ks}), dict(sorted(((n, len(v)) for n, v in var.items() if len(v) > 1), key=lambda x: -x[1])[:6]))
    sys.exit(0)
signal.signal(signal.SIGALRM, dump)
signal.alarm(secs)
print(vector.measure(tree, only={"hub_solve_writes"}))
