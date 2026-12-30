import json, os
B = os.path.expanduser("~/brc")
def load(pre, n, i):
    return json.loads(next(l for l in open(f"{B}/{pre}-{n}-{i}.log") if l.startswith("JSON "))[5:])["scen"]
def loads(f):
    d = {}
    for l in open(f"{B}/{f}"):
        p = l.split(); d[(int(p[1]), p[2])] = p[4][5:]
    return d
for pre, lf in (("run", "drive.log"), ("extra", "drive-extra.log")):
    ld = loads(lf)
    for s in load(pre, "head", 1):
        row = {}
        for n in ("head", "head2", "before", "old", "main"):
            row[n] = [(load(pre, n, i)[s], ld[(i, n)]) for i in range(1, 12)]
        lim = row["head"][0][0]["limit"]; med = sorted(x["ratio"] for x, _ in row["head"])[5]
        print(f"## {s}: limit {lim:.2f}, recorded {row['head'][0][0]['recorded']}, head median {med:.2f} -> {'OVER' if med > lim else 'WITHIN'}")
        for n in ("head", "head2"):
            print(f"  {n} sorted: " + " ".join(f"{x['ratio']:.2f}" for x, _ in sorted(row[n], key=lambda t: t[0]['ratio'])))
            print(f"  {n} load after each (same order): " + " ".join(l for _, l in sorted(row[n], key=lambda t: t[0]['ratio'])))
        hi = max(x["ratio"] for x, _ in row["head"])
        print(f"  head highest {hi:.2f}; /3 = {hi/3:.2f}; over limit: head {sum(x['ratio']>lim for x,_ in row['head'])}/11, head2 {sum(x['ratio']>lim for x,_ in row['head2'])}/11, before {sum(x['ratio']>lim for x,_ in row['before'])}/11, old {sum(x['ratio']>lim for x,_ in row['old'])}/11, main {sum(x['ratio']>lim for x,_ in row['main'])}/11")
        if pre == "extra":
            for n, r in row.items():
                v = sorted(x["ratio"] for x, _ in r); c = sorted(x["cpu_ms"] for x, _ in r)
                print(f"  {n}: ratio median {v[5]:.2f} ({v[0]:.2f}-{v[-1]:.2f}) CPU ms {c[5]:.1f} ({c[0]:.1f}-{c[-1]:.1f}) evals {sorted({x['evals'] for x,_ in r})} steps {sorted({x['steps'] for x,_ in r})} objective {r[0][0]['objective']:.6f}")
