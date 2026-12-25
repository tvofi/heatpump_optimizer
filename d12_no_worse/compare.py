"""compare.py DIR OUTDIR: per row, is the head's plan worse for the house than main's, beyond the noise?

DIR holds <tree>.<k>.jsonl (the plans of solve.py run) and on-<tree>.jsonl (every plan walked through <tree>'s thermal
model and priced with <tree>'s own objective, solve.py play).

ONE number decides, the owner's rule: the plan's NUMBER in the common plant, main's. It is main's own objective for that
plan: bill and fuel, comfort at the weights the program itself prices it with, starts, and the end heat of house and store
at what it costs to make again; a separate hot-water tank's end heat is added at the middle price here, which the objective
leaves out. More comfort at a higher bill is therefore better when the program itself would have paid that much for it.
Heat a store ends with above the user's own limit earns no credit, on either tree and on both yardsticks: the user said he does not want it.
Where that changes the number, the number without this rule is printed beside it as "credited in full", with its own verdict.
Both plants deliver at most the pump's maximum in a step, hot water first where the step is booked as hot water, and nobody pays for the rest.
The head's plant and objective are the second yardstick: a row worse on it alone is listed apart, for a change of model.
Where the two price the end heat differently neither is the judge: `solve.py next` pays for it, and its list settles the row.

Three things money never buys, listed whatever the number says: hot water short of main's requirement, room under the
minimum, and over: kelvin the store is charged above the highest temperature the user lets it be charged to, summed over the
day (a combi store: the hot water's, or what the emitters that step or the tap minimum need, or the cycle's until a due cycle is met; another buffer: its own maximum). A store
above it that only cools adds nothing. No row of the sets has a fire burning. Beside the number stand, counted alike for both trees: cold and hot, K*h of room under the minimum and over the
maximum (the colder, the warmer floor); water, K*h under main's requirement; bill; starts.

Noise: each tree solved four variants whose prices differ by a millionth. WORSE: the head's best variant is past main's
worst by more than the tolerance. LEANS: only the medians are.
"""
import collections
import glob
import json
import os
import sys

import numpy as np

DIR, OUT = sys.argv[1:3]
TOL = {"cold": 0.05, "hot": 0.05, "water": 0.05, "over": 0.05, "starts": 0.5}
got = collections.defaultdict(lambda: {"main": {}, "head": {}})
for side in ("main", "head"):
    for p in glob.glob(f"{DIR}/{side}.*.jsonl"):
        for line in open(p):
            d = json.loads(line)
            d["on"] = {"main": d, "head": d} if d.get("chain") else {}  # days in a row are walked on the tree's own plant alone
            got[(d["set"], d["row"])][side][d["variant"]] = d
for plant in ("main", "head"):
    for line in open(f"{DIR}/on-{plant}.jsonl"):
        d = json.loads(line)
        if "error" not in d:
            got[(d["set"], d["row"])][d["plan"]][d["variant"]]["on"][plant] = d


def figures(d, need, plant):
    dt, px, walk = 0.25, np.array(d["prices"]), d["on"][plant]
    space, hot = np.array(d["space"]), np.array(d["hot"])
    air = [np.array(walk[k])[1:] for k in ("upper", "lower") if d[k]] or [np.array(walk["room"])[1:]]
    out = {"cold": dt * float(np.maximum(d["min"] - np.min(air, axis=0), 0).sum()), "hot": dt * float(np.maximum(np.max(air, axis=0) - d["max"], 0).sum())}
    tank = np.array(walk["dhw"])[1:]
    m = min(len(tank), len(need or ()))
    out["water"] = dt * float(np.maximum(np.array(need)[:m] - tank[:m], 0).sum()) if m else 0.0
    out["over"] = 0.0
    if d.get("buffer") and walk.get("buffer"):
        store = np.array(walk["buffer"])
        limit = np.full(len(store) - 1, d["top"])
        flow = (d["on"].get("head") or {}).get("flow") or []
        if d.get("combi") and len(flow) == len(limit):
            limit = np.maximum(limit, np.array(flow) + 0.05)
        if d.get("cycle"):  # met where the store stood within half a kelvin of it for twenty minutes
            met = np.flatnonzero((store[1:-1] >= d["cycle"] - 0.5) & (store[2:] >= d["cycle"] - 0.5))
            limit[:met[0] + 2 if len(met) else None] = np.maximum(limit[:met[0] + 2 if len(met) else None], d["cycle"])
        out["over"] = float(np.maximum(store[1:] - np.maximum(store[:-1], limit), 0).sum())
    drawn = np.array(walk["paid"]) if walk.get("paid") else space + hot  # what the pump could give, and no more is paid
    bill = dt * float((drawn * px).sum()) + d["fuel"]
    unit = (float(np.percentile(px, 25)) / 4.0 + float(px.mean()) / 3.0) / 2.0
    left = {k: mass * walk[k][-1] for k, mass in d["mass"].items() if mass and walk.get(k)}
    held = {k: min(v, d["mass"][k] * {"buffer": d["top"], "dhw": d.get("hot_top") or 1e9}.get(k, 1e9)) for k, v in left.items()}
    if d.get("chain"):  # no one objective spans several days: bill and end heat here, comfort read beside it
        out["number"], out["full"] = bill - unit * sum(held.values()), bill - unit * sum(left.values())
    else:
        out["number"], out["full"] = walk["score"] - unit * held.get("dhw", 0.0), walk["raw"] - unit * left.get("dhw", 0.0)
    out["bill"] = bill
    on = drawn > 0.05
    out["beyond"] = d.get("beyond", 0.0)
    out["starts"] = float(on[0]) + float((on[1:] & ~on[:-1]).sum())
    return out


def apart(d, plant):
    """How far the plant's walk of a plan is from the temperatures its own tree published, K."""
    return max((float(np.max(np.abs(np.array(d["on"][plant][k]) - np.array(d[k])))) for k in ("room", "slab", "upper", "lower", "dhw", "buffer")
                if d.get(k) and len(d["on"][plant].get(k) or ()) == len(d[k])), default=0.0)


def judge(m, h, plant):
    """The verdict on the number, what money never buys that got worse, the text, and the figures."""
    fm, fh = ([figures(x[v], m[v]["need"], plant) for v in range(4)] for x in (m, h))
    med = lambda f, k: float(np.median([x[k] for x in f]))
    a, b = [f["number"] for f in fm], [f["number"] for f in fh]
    tol = max(0.02, 0.001 * abs(med(fm, "bill")))
    say = lambda a, b: "WORSE" if min(b) > max(a) + tol else "LEANS" if np.median(b) > np.median(a) + tol else "better" if max(b) < min(a) - tol else "equal"
    word = say(a, b)
    ra, rb = [f["full"] for f in fm], [f["full"] for f in fh]
    changed = max(abs(x - y) for x, y in zip(a + b, ra + rb)) > 0.005
    short = [k for k in ("water", "cold", "over") if min(f[k] for f in fh) > max(f[k] for f in fm) + TOL[k]]
    if plant == "main":
        for k in ("number", "cold", "hot", "water", "over", "starts"):
            noise[k].append(max(f[k] for f in fm) - min(f[k] for f in fm))
    text = f"number {np.median(b) - np.median(a):+.3f} ({np.median(a):.2f} -> {np.median(b):.2f}; noise {max(a) - min(a):.3f}, {max(b) - min(b):.3f}), " + ", ".join(
        f"{k} {med(fm, k):.2f} -> {med(fh, k):.2f}" for k in ("bill", "cold", "hot", "water", "over", "starts") if k == "bill" or abs(med(fm, k) - med(fh, k)) > TOL[k])
    text = f"planned over the pump's maximum and not delivered, kWh: main {med(fm, 'beyond'):.2f}, head {med(fh, 'beyond'):.2f}; " + text
    if changed:
        text += f" | credited in full above the limit: {say(ra, rb)}, number {np.median(rb) - np.median(ra):+.3f} ({np.median(ra):.2f} -> {np.median(rb):.2f})"
        if plant == "main":
            CHANGED.append((say(ra, rb), word))
    return word, short, text, fm, fh


CHANGED = []
CLASSES = ("INCOMPLETE", "REFUSED: THE PLAN'S WALK IS NOT THE PUBLISHED ONE", "NOT PLAYED", "ONLY THE HEAD FAILS", "HOT WATER SHORTER, ROOM COLDER OR STORE HOTTER THAN ITS LIMIT", "WORSE", "DEARER, BUT MAIN'S PLAN LEAVES HOT WATER SHORT", "ROOMS WARMER BY MORE THAN A TENTH OF THE HOT WATER GAINED", "WORSE ON THE HEAD'S YARDSTICK ALONE", "LEANS WORSE, WITHIN THE NOISE",
           "ONLY MAIN FAILS", "BOTH FAIL")
figs, raw = open(OUT + "/figures.jsonl", "w"), open(OUT + "/listed.jsonl", "w")
bad, kinds, noise = collections.defaultdict(list), collections.Counter(), collections.defaultdict(list)
moved, off, priced, FIGS = [], [], [], []
for key, sides in sorted(got.items()):
    name = f"{key[0]} {key[1]}"
    m, h = sides["main"], sides["head"]
    if len(m) < 4 or len(h) < 4:
        bad["INCOMPLETE"].append(f"{name}: main {len(m)}, head {len(h)}")
        continue
    fail = {s: next((d.get("error") or d["status"] for d in x.values() if "error" in d or d["status"].startswith("failed")), None) for s, x in sides.items()}
    if fail["main"] or fail["head"]:
        bad["ONLY THE HEAD FAILS" if not fail["main"] else "ONLY MAIN FAILS" if not fail["head"] else "BOTH FAIL"].append(f"{name}: {fail['head'] or fail['main']}")
        continue
    refused = [f"{s} variant {v}: {x[v]['refused']}" for s, x in (("main", m), ("head", h)) for v in range(4) if x[v].get("refused")]
    if refused:
        bad[CLASSES[1]].append(f"{name}: {'; '.join(refused)}")
        continue
    if any("main" not in x[v]["on"] or "head" not in x[v]["on"] for x in (m, h) for v in range(4)):
        bad["NOT PLAYED"].append(name)
        continue
    own = max(apart(m[v], "main") for v in range(4)), max(apart(h[v], "head") for v in range(4))
    if max(own) > 0.02 and not any(x[v].get("beyond") for x in (m, h) for v in range(4)):
        off.append((name, [round(x, 3) for x in own]))
        bad[CLASSES[1]].append(f"{name}: walked again on its own plant it is {own[0]:.3f} K (main), {own[1]:.3f} K (head) from the published temperatures")
        continue
    if not m[0].get("chain"):
        gap = [abs(x[0]["on"][s]["score"] - x[0]["obj"]) for s, x in (("main", m), ("head", h))]
        if max(gap) > 0.01 and not (m[0].get("beyond") or h[0].get("beyond")):
            priced.append((name, [round(g, 3) for g in gap]))
    other = max(float(np.max(np.abs(np.array(m[0]["on"]["main"][k]) - np.array(m[0]["on"]["head"][k])))) for k in ("room", "upper", "lower", "dhw", "slab") if m[0]["on"]["main"][k])
    if other > 0.02:
        moved.append((name, round(other, 2)))
    word, short, text, fm, fh = judge(m, h, "main")
    word2, short2, text2, fm2, fh2 = judge(m, h, "head")
    FIGS.append(json.dumps({"main": fm, "head_by_head": fh2}))
    print(json.dumps({"row": name, "main": fm, "head": fh, "main_by_head": fm2, "head_by_head": fh2, "cpu": [m[0]["cpu"], h[0]["cpu"]], "plants_apart_k": other}), file=figs)
    title = ("HOT WATER SHORTER, ROOM COLDER OR STORE HOTTER THAN ITS LIMIT" if short else "WORSE" if word in ("WORSE",) else
             "WORSE ON THE HEAD'S YARDSTICK ALONE" if word2 in ("WORSE",) or short2 else "LEANS WORSE, WITHIN THE NOISE" if word in ("LEANS",) else None)
    if title == "WORSE" and min(f["water"] for f in fm) > max(f["water"] for f in fh) + TOL["water"]:
        lack = [f["water"] for f in fm]
        if min(lack) - max(f["water"] for f in fh) > max(0.5, max(lack) - min(lack)):  # a tenth of a K*h, or main's own null, excuses nothing
            gained, warmer = min(lack) - max(f["water"] for f in fh), float(np.median([f["hot"] for f in fh]) - np.median([f["hot"] for f in fm]))
            title = "ROOMS WARMER BY MORE THAN A TENTH OF THE HOT WATER GAINED" if warmer > 0.1 * gained else "DEARER, BUT MAIN'S PLAN LEAVES HOT WATER SHORT"
            text = f"hot water gained {gained:.1f} K*h, rooms over their maximum {warmer:+.1f} K*h; " + text
    if title:
        bad[title].append(f"{name}: {', '.join(short + [''])}{word}: {text}\n        by the head's own yardstick: {word2}: {text2}")
        for side, x in (("main", m), ("head", h)):
            print(json.dumps({"side": side, **{k: v for k, v in x[0].items() if k not in ("on",)}}), file=raw)
    else:
        kinds[word] += 1
print("HOW A DEARER ROW IS READ: main's hot water counts as short when it misses more than the head in every variant by over 0.5 K*h and over main's own null.\n"
      "Then the row is not worse, unless the rooms' extra warmth over their maximum is more than a tenth of the hot water gained: such a row is judged on its number.")
print("ROWS", len(got), "| not worse:", dict(kinds))
print("NOISE on main, spread over the four variants (median, 95th percentile, most):", {k: [round(float(q), 3) for q in (np.median(v), np.percentile(v, 95), max(v))] for k, v in noise.items() if v})
print("STORE OVER ITS LIMIT, rows on main and on the head:", [sum(min(json.loads(x)[s][v]["over"] for v in range(4)) > 0.05 for x in FIGS) for s in ("main", "head_by_head")])
print("HEAT ABOVE THE USER'S LIMIT NOT CREDITED: the number moves in", len(CHANGED), "rows; verdict in full -> under the rule:", dict(collections.Counter(f"{a} -> {b}" for a, b in CHANGED)))
BEYOND = [[max(f["beyond"] for f in json.loads(x)[s]) for s in ("main", "head_by_head")] for x in FIGS]
print("PLANNED OVER THE PUMP'S MAXIMUM (not delivered and not paid for, one rule for both trees; per row in figures.jsonl, `beyond`): rows over 0.05 kWh on main and on the head:",
      [sum(x[i] > 0.05 for x in BEYOND) for i in (0, 1)], "| most, kWh:", [round(max((x[i] for x in BEYOND), default=0.0), 2) for i in (0, 1)])
print("SECONDS", {s: round(sum(x["cpu"] for t in got.values() for x in t[s].values() if "cpu" in x)) for s in ("main", "head")})
print(f"PLANTS APART by more than 0.02 K for main's own plan: {len(moved)}", moved[:40])
print(f"A PLAN'S OWN PLANT DOES NOT GIVE BACK ITS PUBLISHED TEMPERATURES (0.02 K): {len(off)}", off[:40])
print(f"A PLAN'S OWN TREE DOES NOT GIVE BACK ITS PUBLISHED OBJECTIVE (0.01): {len(priced)}", priced[:40])
for k in CLASSES:
    print(f"\n{k}: {len(bad[k])}")
    for line in bad[k]:
        print("  ", line)
every = [list(k) for k, s in sorted(got.items()) if not any(" ".join(k) in n for c in (*CLASSES[:4], *CLASSES[-2:]) for n in bad[c])]
json.dump(every if os.environ.get("NEXT") == "all" else [n.split(": ")[0].split(" ", 1) for k in CLASSES[5:10] for n in bad[k]], open(OUT + "/listed.json", "w"))
sys.exit(1 if bad["INCOMPLETE"] or bad[CLASSES[1]] else 0)
