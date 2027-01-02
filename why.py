"""why.py [brief] [tree]: each seeded house where <tree> (default new) has more wrong minutes than v12, with what stood in them.

stand: the pump runs one duty, the step books only the other, and the entity holds the value of the step's draw (20 Hz per kW).
lack: the pump runs the step's duty at another value than the step's draw.
foreign: the pump runs one duty and the value standing was last written for the other duty, whatever the step books now: a write is for the step's
duty where it is the value of the step's draw, else for the duty the pump was in:
the same question without the coincidence of two equal values. Written before the day began counts as no duty."""
import glob, json, sys
S = {"Heating": "space", "DHW (Hot Water)": "dhw"}
books = lambda s, w: "space" if s > 0.5 and not w > 0.5 else "dhw" if w > 0.5 and not s > 0.5 else None
brief = "brief" in sys.argv
N = [a for a in sys.argv[1:] if a != "brief"][0] if [a for a in sys.argv[1:] if a != "brief"] else "new"
TREES = ("v12", "base", "old38", N)
tot = {}


def read(h):
    r = h["rows"]
    if h["house"]["duty"] != "control" or h["house"]["freq"] != "control":
        return None
    hz = lambda x: min(max(20.0 * (x[3] + x[4]), 20), 120)
    sent, k, last = [], 0, None
    for x in r:
        while k < len(h["freqs"]) and h["freqs"][k][0] <= x[0]:
            f = h["freqs"][k]
            b0 = books(*r[f[0]][3:5])
            last = (f[0], f[1], b0 if b0 is None or abs(f[1] - hz(r[f[0]])) < 1 else S.get(f[2]), S.get(f[2]))
            k += 1
        sent.append(last)
    st, la, fo = [], [], []
    for x, l in zip(r, sent):
        b, p = books(*x[3:5]), S.get(x[1])
        if b and p and p != b and abs(x[2] - hz(x)) < 1:
            st.append(x[0])
        if b and p == b and abs(x[2] - hz(x)) >= 1:
            la.append(x[0])
        if p and l and l[2] and l[2] != p:
            fo.append(x[0])
    w = [f for f in h["freqs"] if books(*r[f[0]][3:5]) and S.get(f[2]) and books(*r[f[0]][3:5]) != S[f[2]] and abs(f[1] - hz(r[f[0]])) < 1]
    return {"w": w, "stand": st, "lack": la, "foreign": fo, "sent": sent}


for tag in ("takes", "deaf"):
    D = {t: {h["seed"]: h for f in sorted(glob.glob(f"out/mix/{t}-{tag}-*.json")) for h in json.load(open(f))} for t in TREES}
    for s in sorted(D["v12"]):
        R = {t: read(D[t][s]) for t in D}
        if R["v12"] is None:
            continue
        for t in D:
            c = tot.setdefault((tag, t), [0] * 6)
            for i, k in enumerate(("w", "stand", "lack", "foreign")):
                c[i] += len(R[t][k])
            c[4] += any(len(R[t][k]) > len(R["v12"][k]) for k in ("w", "stand", "lack"))
            c[5] += len(R[t]["foreign"]) > len(R["v12"]["foreign"])
        a, b = R["v12"], R[N]
        if not any(len(b[k]) > len(a[k]) for k in ("w", "stand", "lack", "foreign")):
            continue
        h = D[N][s]["house"]
        n = lambda q: "/".join(str(len(q[k])) for k in ("w", "stand", "lack", "foreign"))
        print(f"{s} {tag} {h['pump']}{h['late'] if h['pump'] == 'late' else ''} writes/stand/lack/foreign v12 {n(a)} 38e8 {n(R['old38'])} {N} {n(b)}"
              f"{'' if any(len(b[k]) > len(a[k]) for k in ('w', 'stand', 'lack')) else '  (foreign only)'}")
        if brief:
            continue
        prev = None
        for m in sorted(set(b["stand"] + b["lack"] + b["foreign"]) - set(a["stand"] + a["lack"] + a["foreign"])):
            x, y = D[N][s]["rows"][m], D["v12"][s]["rows"][m]
            sig = (x[1][:3], x[3], x[4], x[2], b["sent"][m], y[1][:3], y[2], a["sent"][m])
            if sig != prev:
                print(f"    from {m}: pump {x[1][:3]} books {books(*x[3:5])} holds {x[2]:.0f} written (min, Hz, step's duty, pump) {b['sent'][m]} | v12 pump {y[1][:3]} holds {y[2]:.0f} written {a['sent'][m]}")
            prev = sig
print("tag tree: writes, stand, lack, foreign, houses over v12 in the first three, houses over v12 in foreign")
for k, v in tot.items():
    print("  ", *k, v)
