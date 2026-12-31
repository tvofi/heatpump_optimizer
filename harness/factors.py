"""factors.py OUT WHOLE.json DRAW:LOGS...: per script, what each arm costs as a share of the whole script; pins killed by each arm."""
import collections, json, os, sys
W = json.load(open(sys.argv[2])); A = collections.defaultdict(list); B = collections.defaultdict(list); k = [0, 0, 0, 0]
print(f"{'script':<20}{'mutated line':<30}{'reached blocks: clean, mutant, to first FAIL':>46}{'undivided, to first FAIL':>26}{'whole':>7}")
for a in sys.argv[3:]:
    d, l = a.split(":"); T = json.load(open(d))
    for i, t in enumerate(T):
        s = t["script"]; b = f"{l}/{i}.json"; w = f"{l}/{i}.wstop.json"; c = u = ""
        if os.path.exists(b):
            r = json.load(open(b)); ok = r["clean"][0] == 0 and r["mut"][0] != 0; k[0] += 1; k[1] += ok; A[s].append((r["clean"][2], r["mut"][2], r["stop"][2])); c = f"{r['clean'][2]:.0f}, {r['mut'][2]:.0f}, {r['stop'][2]:.0f} s in {r['blocks']} of {r['of']}{'' if ok else ' NOT KILLED'}"
        if os.path.exists(w): x = json.load(open(w)); k[2] += 1; k[3] += x[0] != 0; B[s].append(x[2]); u = f"{x[2]:.0f} s{'' if x[0] else ' NOT KILLED'}"
        print(f"{s:<20}{os.path.basename(t['file'])+':'+str(t['line']):<30}{c:>46}{u:>26}{W[s]:>7}")
F = {}
for s in W:
    m = lambda v: round(sum(v) / len(v) / W[s], 3) if v else None
    F[f"tests/{s}.py"] = dict(whole=W[s], clean=m([x[0] for x in A[s]]), mutant=m([x[1] for x in A[s]]), stop=m([x[2] for x in A[s]]), wstop=m(B[s])); print(s, F[f"tests/{s}.py"])
print(f"reached blocks: {k[1]} of {k[0]} killed; undivided, stopped at the first FAIL: {k[3]} of {k[2]} killed"); json.dump(F, open(sys.argv[1], "w"), indent=1)
