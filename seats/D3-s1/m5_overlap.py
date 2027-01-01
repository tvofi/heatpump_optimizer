#!/usr/bin/env python3
"""D3-s1 round 13, step M5: which scripts of its closure notice each mutant, no stop at the first kill.

METRIC  killers(m) = scripts with a kill of mutant m, each script driven on its own; sole_kills(s) = mutants
        whose only recorded killer, among the scripts driven for them, is s.
RUN     python3 dev/audit/rounds/round13/D3/s1/m5_overlap.py            (reads m5_matrix.json)
        python3 ... m5_overlap.py --build RESULTS_DIR                   (folds the drivers' *.jsonl into it)
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux. Exact counts over the cells the matrix holds.
HOOKS   the rows are suffix_drive.py's, fork_drive.py's, whole_drive.py's and disk_confirm.py's.
PERTURB --drop SCRIPT leaves one script out: mutants_without_killer rises by exactly that script's sole kills.

A cell: k = killed; l = the whole script ran green; p = green in the sections driven, others that reach the
mutant not run (min seconds named in `cap`); u = no section reaches it; d = not drivable in memory; t = hung.
"""
import collections as C, glob, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); M = H + "/m5_matrix.json"


def rows(f):
    for l in open(f):
        try: yield json.loads(l)
        except ValueError: pass


def build(d):
    sys.path.insert(0, H); import fork_drive as fd
    inv = json.load(open(H + "/inventory.json")); mu = fd.Mutator(); P = "custom_components/heatpump_optimizer/"
    need = [{f"{s['file'][len(P):]}:{l}" for l in mu.stmt_lines(s["file"], s["line"])} | mu.users(s["file"], s["line"]) for s in inv]
    out = {}
    for f in sorted(glob.glob(d + "/m5s/*.jsonl") + glob.glob(d + "/m5w/*.jsonl") + glob.glob(d + "/disk/*.jsonl")):
        q = list(rows(f)); bad = {r["k"] for r in q if r["v"] == "nullbad"}
        for r in q:
            i = r["i"]
            if i is None or i < 0 or r.get("k") in bad or r["v"] in ("crash", "baseline"): continue
            sc = os.path.basename(r["u"])[:-3]; c = {"lives": "l", "survives": "l", "killed": "k", "unreached": "u", "disk": "d", "timeout": "t"}[r["v"]]
            o = out.setdefault(sc, {}); o[i] = c if o.get(i) in (None, "d", "u") or "/disk/" in f else o[i]
    for sc in sorted({os.path.basename(f).split(".")[0] for f in glob.glob(d + "/m5f/*.jsonl")}):
        units = [u for u in json.load(open(f"{d}/reach/{sc}.json"))["units"] if u[0] != "<header>"]
        bad, kill, live, odd = set(), {}, C.defaultdict(set), {}
        # fork_drive.py's rows, and suffix_drive.py --section's from their own file (they alone carry a fork point k)
        q = [r for t, sec in ((".jsonl", 0), (".sec.jsonl", 1)) if os.path.exists(g := f"{d}/m5f/{sc}{t}") for r in rows(g) if r["i"] is not None and ("k" in r) == bool(sec)]
        for r in q:
            if r["i"] < 0 and r["v"] != "lives": bad.add(r["u"].split("::", 1)[1])
        for r in q:
            u = r["u"].split("::", 1)[1]
            if r["i"] < 0 or u in bad: continue
            if r["v"] == "killed": kill[r["i"]] = u
            elif r["v"] == "lives": live[r["i"]].add(u)
            elif r["v"] in ("disk", "timeout"): odd[r["i"]] = r["v"][0]
        sets = [(u[0], set(u[2])) for u in units]; o = out.setdefault(sc, {})
        for i in range(len(inv)):
            hit = {u for u, l in sets if need[i] & l}
            c = "k" if i in kill else "u" if not hit else odd.get(i) or ("l" if hit <= live[i] else "p" if live[i] else None)
            if c and o.get(i) not in ("k", "l"): o[i] = c
    for v in json.load(open(H + "/verdicts.json")):  # part 1's first kill, one script per mutant
        sc = re.match(r"tests/(\w+)\.py", v.get("by") or "")
        if sc and v["verdict"] == "killed": out.setdefault(sc[1], {})[v["i"]] = "k"
    json.dump({s: {str(i): c for i, c in sorted(o.items())} for s, o in sorted(out.items())}, open(M, "w"), separators=(",", ":"))


def main():
    if "--build" in sys.argv: build(sys.argv[sys.argv.index("--build") + 1])
    m = json.load(open(M)); drop = sys.argv[sys.argv.index("--drop") + 1] if "--drop" in sys.argv else None
    m.pop(drop, None); ks = C.defaultdict(set)
    for s, o in m.items():
        for i, c in o.items():
            if c == "k": ks[i].add(s)
    allm = set().union(*(set(o) for o in m.values())); h = C.Counter(len(ks[i]) for i in allm)
    print(f"RESULT scripts={len(m)}"); print(f"RESULT mutants={len(allm)}")
    print(f"RESULT mutants_without_killer={h[0]}"); print("RESULT killers_per_mutant=" + json.dumps({k: h[k] for k in sorted(h)}))
    for s, o in sorted(m.items()):
        c = C.Counter(o.values()); k = [i for i, x in o.items() if x == "k"]
        print(f"RESULT {s}: killed={c['k']} green={c['l']} part={c['p']} unreached={c['u']} disk={c['d']} hung={c['t']} no_cell={len(allm) - len(o)} sole_kills={sum(ks[i] == {s} for i in k)}")


main()
