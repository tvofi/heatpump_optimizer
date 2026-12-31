"""Markdown table of the RESULT lines of a run folder: table.py <out> [<cases module folder> <module>]; marks a house colder at the return, or with other rows"""
import glob, json, os, sys
o = sys.argv[1]; R = {}; W = {}
for f in sorted(glob.glob(o + "/*.txt")):
    t, c = os.path.basename(f)[:-4].split(".", 1); s = open(f).read().splitlines()
    r = [l for l in s if l.startswith("RESULT ")]
    if r: R[c, t] = json.loads(r[0][7:]); W[c, t] = [l for l in s if l.startswith("ROW")]
    else: print("NO RESULT", t, c, s[-1:] )
print("| Case | Needs | Tank at return: main / base / now | Room: main / base / now | Energy, kWh: main / base / now | Cost: main / base / now | Starts: main / base / now | Note |\n|---|---|---|---|---|---|---|---|")
for c in dict.fromkeys(k[0] for k in R):
    if not all((c, t) in R for t in ("main", "base", "fix")): continue
    a = [R[c, t] for t in ("main", "base", "fix")]; j = lambda k: " / ".join(str(x.get(k)) for x in a); n = []
    if a[2]["tank"] < a[0]["tank"]: n.append("colder than main")
    if a[2]["tank"] < a[1]["tank"]: n.append("colder than base")
    if a[2]["need"] and a[2]["tank"] < a[2]["need"]: n.append("under its need")
    if W[c, "main"] == W[c, "fix"]: n.append("every step as main")
    elif W[c, "base"] == W[c, "fix"]: n.append("every step as base")
    print(f"| {c} | {a[2]['need']} | {j('tank')} | {j('room')} | {j('kwh')} | {j('cost')} | {j('starts')} | {', '.join(n)} |")
