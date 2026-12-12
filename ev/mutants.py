import sys
from pathlib import Path
wt = Path(sys.argv[1]); sys.path.insert(0, str(wt/"tools/audit/seat")); sys.path.insert(0, str(wt/"tests"))
import merge_train as m
src = (wt/"tools/audit/seat/merge_train.py").read_text()
MUT = [
 ("blast-key: dependents sign flipped", "-int(prs[n].get(\"dependents\") or 0))", "int(prs[n].get(\"dependents\") or 0))"),
 ("blast-key: ready/near term dropped", "return (sum(1 for b in hard if prs[b].get(\"state\") in (\"ready\", \"near\")),  # mut:blast-key", "return (0,  # mut:blast-key"),
 ("blast-key: soft term dropped", "len(hard), len(inter[n][\"soft\"]),", "len(hard), 0,"),
 ("blast-key: constant", "    hard = inter[n][\"hard\"]\n    return (", "    hard = inter[n][\"hard\"]\n    return ((),) or ("),
 ("blast_world: conflicting-with-main candidate kept", "and oracle.onto(main, heads[n])[0] is not None]", "]"),
 ("blast_world: record_pr filter dropped", "if n in prs and not record_pr(prs[n][\"files\"])", "if n in prs"),
 ("blast_world: non-cand keys () not inf", "keys.update({n: (float(\"inf\"),)", "keys.update({n: ()"),
 ("_near: always near", "        if not vtip:\n            return \"open\"", "        return \"near\"\n        if not vtip:\n            return \"open\""),
 ("blast_sets: clean[b] dropped", "if tip and clean[b] and onto(", "if tip and onto("),
 ("drain_batches: len>1 guard to >0", "w = self.blast_last if len(order) > 1 else None", "w = self.blast_last if len(order) > 0 else None"),
 ("drain_batches: left out appended into first", "return [b for b in ([e for e in order if int(e[\"pr\"]) not in left],", "return [b for b in ([e for e in order],"),
]
base = m._blast_cases(m)
print("BASE", base)
for name, a, b in MUT:
    n = src.count(a)
    if n != 1:
        print(f"SKIP {name}: anchor count {n}"); continue
    mod = type(sys)("mt_mut"); mod.__file__ = str(wt/"tools/audit/seat/merge_train.py")
    exec(compile(src.replace(a, b), mod.__file__, "exec"), mod.__dict__)
    got = mod._blast_cases(mod)
    red = sorted(k for k, v in got.items() if not v and base.get(k))
    print(("KILLED " if red else "SURVIVED ") + name + (f" by {red}" if red else ""))
