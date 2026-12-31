"""compare.py Q PROGRAM fault|edit|cov SCRIPT: a whole run against its four lanes, from the run folders Q/<kind>-<script>-<w|r|1..4>

fault, edit  the same checks by name; the same ones red (fault: production with ten planted faults; edit: another version of the script)
cov          per production file, the lines that ran: the whole recording against the lanes joined, and lanes with every check of the recording
"""
import collections, glob, importlib.util, json, os, re, sys
Q, prog, kind, f = sys.argv[1:5]
spec = importlib.util.spec_from_file_location("blocks", prog); b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)
lanes = [json.load(open(f"{Q}/{kind}-{f}-{k}/r.json")) for k in (1, 2, 3, 4)]
mine = collections.Counter(); red = {}
for q in lanes:
    for x in q["blocks"]:
        if x["name"] == b.HEADER and q["lane"] > 1: continue
        n = b.check_names(x["lines"]); mine += n
        for l in n:
            if l.startswith("FAIL"): red.setdefault(l[4:].strip(), set()).add(q["lane"])
bare = lambda c: collections.Counter(re.sub(r"^(ok|FAIL|SKIP) ", "", k) for k in c.elements())
print(f, kind, "lanes rc", [q["rc"] for q in lanes], "seconds", [round(sum(x["s"] for x in q["blocks"])) for q in lanes], "blocks", [len(q["blocks"]) - 1 for q in lanes], "touched blocks", len(lanes[0]["touched"]), "input differences", [len(q["inputs"]) for q in lanes])
bad = 0
if kind in ("fault", "edit"):
    whole = b.check_names([l.strip() for l in open(f"{Q}/{kind}-{f}-w/out.txt", errors="replace") if b.CHECK_LINE.match(l)])
    wr = {l[4:].strip() for l in whole if l.startswith("FAIL")}
    a, c = bare(whole), bare(mine)
    print("  checks whole", sum(a.values()), "lanes", sum(c.values()), "only whole", list((a - c).elements())[:6], "only lanes", list((c - a).elements())[:6])
    print("  red whole", len(wr), "red lanes", len(red), "only whole", sorted(wr - set(red))[:6], "only lanes", sorted(set(red) - wr)[:6], "red per lane", [sum(k in v for v in red.values()) for k in (1, 2, 3, 4)])
    bad = (a != c) or wr != set(red)
else:
    import coverage
    def lines(ks):
        out = collections.defaultdict(set)
        for k in ks:
            for p in glob.glob(f"{Q}/{kind}-{f}-{k}/.coverage*"):
                d = coverage.CoverageData(p); d.read()
                for m in d.measured_files(): out[m[m.find("custom_components"):]] |= set(d.lines(m) or ())
        return out
    w, j = lines("r"), lines("1234"); rec = json.load(open(f"{Q}/final-{f}.json"))
    diff = {m: (sorted(w[m] - j[m]), sorted(j[m] - w[m])) for m in w.keys() | j.keys() if w[m] != j[m]}
    print("  lines whole", sum(map(len, w.values())), "in", len(w), "files; joined", sum(map(len, j.values())), "; files that differ", len(diff))
    for m, (x, y) in sorted(diff.items()): print("   ", m, "only whole", x[:12], "only joined", y[:12])
    faults = b.join_faults(b.Script(f"tests/{f}.py"), rec, lanes); print("  join:", len(faults), "refusals", *faults[:12], sep="\n    ")
    bad = bool(diff or faults)
sys.exit(bool(bad))
