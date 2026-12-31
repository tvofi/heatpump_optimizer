"""bound3.py SCRIPT [N]: statement level. A statement slower than 0.05 s that leaves something outside changed at the end of its section must be in every
lane; cheaper ones are taken to leave nothing. Not counted at all: a change its own section puts back; new names.
generous also ignores weak per-owner tables, loggers, functions, function caches, objects that vanish.
by hand also ignores the test store (one of the known real leaks), the reads in flight and two solver memos, named one by one. Links between statements are ignored: a bound."""
import json, sys, os, collections
sys.path.insert(0, "tools/ci"); import blocks as B
W = os.path.expanduser("work/"); soft = json.load(open(W + "types.json")); s = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 4
sec = json.load(open(W + f"t-{s}.json"))["seconds"]; S = B.Script(f"tests/{s}.py")
import glob
parts = sorted(glob.glob(W + "p4-[1-4].jsonl")) if s == "features_plan" else [W + f"p3-{s}.jsonl"]   # the plan script was probed as four lanes
L = sorted((json.loads(x) for p in parts for x in open(p) if x.endswith("\n")), key=lambda x: x[0])
done = all(os.path.exists(p[:-1]) for p in parts); upto = len(sec) if done or len(parts) > 1 else L[-1][0] + 1; T = sum(sec[:upto])
first, final = {}, {}
for i, b, _, ch, _, _ in L:
    for k, a, z in ch: first.setdefault((b, k), a); final[b, k] = z
head = sum(sec[i] for i in range(upto) if S.block[i] is None)
if len(parts) > 1 and not done:   # only the time looked at so far
    seen = {x[0] for x in L}; sec = [v if i in seen or v < 0.05 or S.block[i] is None else 0.0 for i, v in enumerate(sec)]; T = sum(sec)
print(f"{'' if done else 'PARTIAL '}{s}: {'whole' if done else f'first {upto} of {len(S.nodes)} statements'}, {T/60:.2f} min, {len(L)} statements over 0.05 s hold {sum(sec[x[0]] for x in L)/T:.1%}")
HAND = ("heatpump_optimizer.store|_READS", "homeassistant.helpers.storage|", "heatpump_optimizer.emitters|_HOUSE_CACHE", "heatpump_optimizer.zone_solver|_ZONE_TABLE_MEMO")
for name in ("strict", "generous", "by hand"):
    def bad(b, k, a, z): return a != "-" and first[b, k] != final[b, k] and (name == "strict" or z != "-" and k not in soft and (name == "generous" or not k.startswith(HAND)))
    lv = [x for x in L if x[1] and any(bad(x[1], *c) for c in x[3])]
    base = head + sum(sec[x[0]] for x in lv); ids = {x[0] for x in lv}; per = collections.Counter()
    for i in range(upto):
        if S.block[i] and i not in ids: per[S.block[i]] += sec[i]
    rest = sum(per.values()); longest = base + max(rest / N, max(per.values(), default=0))
    print(f"  {name:8} {len(lv)} of {len([x for x in L if x[1]])} leave something, in {len({x[1] for x in lv})} sections; in every lane {base/T:.0%} of the time; longest of {N} lanes at least {longest/T:.0%}; to win at most {(T-longest)/60:.2f} min")
    print("     ", collections.Counter(c[0] for x in lv for c in x[3] if bad(x[1], *c)).most_common(9))
