"""stress_cmp.py <before> <after>: the ROW lines of two stress_rows runs."""
import json, sys
a, b = ({(r := json.loads(l[4:]))["name"]: r for l in open(f) if l.startswith("ROW ")} for f in sys.argv[1:3])
print("| scenario | evaluations before | after | CPU ms before | after | objective before | after | hot water missed, price before | after | plan |\n|---|---|---|---|---|---|---|---|---|---|")
for n in a:
    x, y = a[n], b[n]
    same = x["space"] == y["space"] and x["dhw"] == y["dhw"]
    print(f"| {n} | {x['evals']} | {y['evals']} | {x['cpu_ms']:.0f} | {y['cpu_ms']:.0f} | {x['objective']:.4f} | {y['objective']:.4f} | {x['breach']:.1f} | {y['breach']:.1f} | {'same' if same else 'moved'} |")
t = lambda d, k: sum(r[k] for r in d.values())
print(f"\n{len(a)} scenarios. Evaluations {t(a,'evals')} -> {t(b,'evals')}; solver calls {t(a,'calls')} -> {t(b,'calls')}; simulated steps {t(a,'simulate')} -> {t(b,'simulate')}; CPU {t(a,'cpu_ms')/1e3:.1f} -> {t(b,'cpu_ms')/1e3:.1f} s; scenarios with a miss {sum(r['breach']>0 for r in a.values())} -> {sum(r['breach']>0 for r in b.values())}; moved {sum(a[n]['space']!=b[n]['space'] or a[n]['dhw']!=b[n]['dhw'] for n in a)}; moved without a miss before {sum((a[n]['space']!=b[n]['space'] or a[n]['dhw']!=b[n]['dhw']) and a[n]['breach']==0 for n in a)}; higher objective plus miss after {sum(b[n]['objective']+b[n]['breach'] > a[n]['objective']+a[n]['breach']+1e-6 for n in a)}")
