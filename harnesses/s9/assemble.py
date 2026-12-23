import json, re, glob, csv
from pathlib import Path
out = Path(__file__).parent
units = json.load(open(out/"units.json"))
norm = lambda t: " ".join(re.sub(r"(?m)^\s*#:?\s?", "", t).split())
obs, src = {}, {}
for h in ("c00","c13","c30","c33","c61","c90","d","e","f","b"):
    for l in open(out/f"obs/base_{h}.txt"):
        m = re.match(r"### (b?)(\d+)[^:]*: (.*)", l.rstrip("\n"))
        if m and not m[3].startswith("ERROR "):
            i = int(m[2]); 
            if m[1] and i in obs: obs[i] += " || " + m[3]
            else: obs[i] = m[3]
            src.setdefault(i, []).append(f"h_{h}.py")
present = json.load(open(out/"obs/present.json"))
both = {1,17,19,28,38,39,49,59,66,69,84,109,115,127,128,133}
fid = {"tests/entities.py":"D5-s9-01","tests/nightly_ha.py":"D5-s9-02","tests/plants.py":"D5-s9-03"}
rows, bad = [], []
V = {}
for line in open(out/"verdicts.txt"):
    p = line.rstrip("\n").split("|")
    i, v, quote, check, note = int(p[0]), p[1], None, None, None
    quote, check, note = "|".join(p[2:-2]).replace("\\|","|"), p[-2], p[-1]
    V[i] = (v, quote, check, note)
assert sorted(V) == list(range(149))
for i, u in enumerate(units):
    v, quote, check, note = V[i]
    if " ".join(quote.split()) not in norm(u["text"]): bad.append((i, quote, norm(u["text"])[:200]))
    if i not in obs: bad.append((i, "NO OBS"))
    rows.append([fid[u["file"]], u["file"], u["line"], quote, f"{'+'.join(dict.fromkeys(src.get(i,[])))}: {check}", obs.get(i,"")[:600].replace("\t"," "), "false" if v=="F" else "holds",
                 "y" if present[str(i)] else "n", "both" if i in both else "text", note])
for b in bad: print(b)
with open(out/"rows.tsv","w") as f:
    f.write("\t".join("finding_id file line quote my_check my_observed verdict true_at_main_too kind note".split())+"\n")
    for r in rows: f.write("\t".join(str(x) for x in r)+"\n")
from collections import Counter
print(Counter((r[0], r[6]) for r in rows))
