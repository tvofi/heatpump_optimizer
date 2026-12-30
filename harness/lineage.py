"""lineage.py <dir>: from the merged tree's traces, per multi-start: what each raw start, by its rank on the raw objective, ends on (% over the lowest end), and the two kept eased ones."""
import glob, json, sys
from collections import Counter
raww, easew = Counter(), Counter(); rows = 0
for f in sorted(glob.glob(sys.argv[1] + "/merged--*.json")):
    for l, r in json.load(open(f)).items():
        for c in sorted({x["call"] for x in r["runs"]}):
            rs = [x for x in r["runs"] if x["call"] == c]
            mv = [x for x in rs if x["phase"] == "move"]
            if not mv: continue
            ends = {tuple(x["x"]) for x in mv}; kind = {tuple(x["x0"]): i for i, x in enumerate(mv)}
            out = []; rank = 0; pend = None
            for x in rs:
                if x["phase"] == "descent":
                    e = tuple(x["x0"]) in ends and tuple(x["x0"]) not in kind
                    if not e: rank += 1
                    out.append(["E" if e else "r%d" % rank, x["fun"], x["nfev"]])
                elif x["phase"] == "restart" and out: out[-1][1] = min(out[-1][1], x["fun"]); out[-1][2] += x["nfev"]
            b = min(o[1] for o in out); s = max(abs(b) if abs(b) < 1000 else r["objective"], 1); rows += 1
            win = [o[0] for o in out if o[1] - b <= 1e-5 * s]
            (easew if "E" in win else raww)[" ".join(win) if "E" not in win else ("E+raw" if len(win) > 1 and any(w != "E" for w in win) else "E only")] += 1
            if "winter" in l or "shoulder" in l or "flat" in l: print("%-26s #%d" % (l, c), " ".join("%s:%+.2f%%(%d)" % (o[0], 100 * (o[1] - b) / s, o[2]) for o in out))
print("multi-starts", rows, "won by raw starts alone:", dict(raww), "| an eased start among the winners:", dict(easew))
