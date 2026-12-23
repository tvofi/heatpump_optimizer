#!/usr/bin/env python3
"""D11.M3 duplication: cross-file near-duplicate units over the whole policy set.

Metric: pairs of text_ledger.py D6 sentence units of >= 8 words in two different files whose TF-IDF cosine
(word 1- and 2-grams) >= --min; .claude/rules/X vs dev/governance/rules/X (held by rules_sync.mjs --check) dropped.
Hooks tools/audit/text_ledger.py:units (imported). Perturbation: --plant copies one unit into another file: pairs go up.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/dup_units.py --corpus FILE [--min 0.45] [--plant]
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; count metric, contention-immune.
"""
import envtail  # thread pin and the contract's tail lines
import argparse, collections, math, re, subprocess, sys, pathlib
def units(files):
    o = subprocess.run([sys.executable, "tools/audit/text_ledger.py", "units", "--dim", "D6", *files], capture_output=True, text=True, check=True).stdout
    return [l.split("\t") for l in o.splitlines()]
def main():
    p = argparse.ArgumentParser(); p.add_argument("--corpus", required=True); p.add_argument("--min", type=float, default=.45); p.add_argument("--plant", action="store_true"); p.add_argument("--print", action="store_true", dest="show")
    a = p.parse_args(); files = [f for f in pathlib.Path(a.corpus).read_text().split() if not f.startswith(".claude/rules/")]
    U = [(u[0].split("#")[0], int(u[1]), u[3]) for u in units(files) if u[2] == "sentence"]
    print(f"RESULT units_total={len(U)} units"); print(f"RESULT files={len(files)} files")
    if a.plant:
        s = max((u for u in U if u[0].endswith("orchestrator.md")), key=lambda u: len(u[2])); U.append(("dev/governance/roles/judge.md", 1, s[2]))
    U = [u for u in U if len(re.findall(r"[a-z0-9_]+", u[2].lower())) >= 8]
    toks = []
    for _, _, t in U:
        w = re.findall(r"[a-z0-9_]+", t.lower()); toks.append(collections.Counter(w + [x + " " + y for x, y in zip(w, w[1:])]))
    df = collections.Counter(k for t in toks for k in t); N = len(U); inv = collections.defaultdict(list); vec = []
    for i, t in enumerate(toks):
        v = {k: (1 + math.log(c)) * math.log(N / df[k]) for k, c in t.items()}; n = math.sqrt(sum(x * x for x in v.values())) or 1
        v = {k: x / n for k, x in v.items()}; vec.append(v)
        for k, x in v.items(): inv[k].append((i, x))
    pairs = []
    for i, v in enumerate(vec):
        sc = collections.Counter()
        for k, x in v.items():
            if df[k] < 400:
                for j, y in inv[k]:
                    if j > i and U[j][0] != U[i][0]: sc[j] += x * y
        pairs += [(s, i, j) for j, s in sc.items() if s >= a.min]
    pairs.sort(reverse=True)
    print(f"RESULT units_compared={N} units"); print(f"RESULT near_duplicate_pairs={len(pairs)} pairs")
    if a.show:
        for s, i, j in pairs: print(f"{s:.2f}\n  A {U[i][0]}:{U[i][1]} {U[i][2]}\n  B {U[j][0]}:{U[j][1]} {U[j][2]}")
main()
