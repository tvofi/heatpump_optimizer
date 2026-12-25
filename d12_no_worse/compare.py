"""compare.py DIR OUTDIR [ROWS.json PART/OF]: per row, is the head's plan worse for the house than main's, beyond the noise?

DIR holds <tree>.<k>.jsonl (the plans of solve.py run) and on-<tree>.jsonl (every plan walked through <tree>'s thermal
model and priced with <tree>'s own objective, solve.py play).

ONE number decides, the owner's rule: the plan's NUMBER in the common plant, main's. It is main's own objective for that
plan: bill and fuel, comfort at the weights the program itself prices it with, starts, and the end heat of house and store
at what it costs to make again; a separate hot-water tank's end heat is added at the middle price here, which the objective
leaves out. Heat a store ends with above the user's own limit earns no credit, on either tree and on both yardsticks.
Both plants deliver at most the pump's maximum in a step, hot water first where the step is booked as hot water, and
nobody pays for the rest. The head's plant and objective are the second yardstick. The day after (solve.py next) is on the
same yardstick (rule.py) and decides beside the first day: tally.py puts the two together, one word per row.

Money never buys the HARD POINTS of rule.py: hot water, cold rooms, the store over its limit.
Noise: each tree solved four variants whose prices differ by a millionth. A plan whose walk does not give the temperatures
it was published with is refused and never scored.
"""
import collections
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rule  # noqa: E402

DIR, OUT = sys.argv[1:3]
REFUSED = "REFUSED: THE PLAN'S WALK IS NOT THE PUBLISHED ONE"
FAILED = ("INCOMPLETE", REFUSED, "NOT PLAYED", "ONLY THE HEAD FAILS", "ONLY MAIN FAILS", "BOTH FAIL")
got = collections.defaultdict(lambda: {"main": {}, "head": {}})
if len(sys.argv) > 4:  # every row this part was given has a place, solved or not
    k, of = map(int, sys.argv[4].split("/"))
    for r in json.load(open(sys.argv[3]))[k::of]:
        got[(r[0], r[1])]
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


def figures(d, need, when, plant):
    px, walk = np.array(d["prices"]), d["on"][plant]
    out = rule.points(d, walk, need, when, (d["on"].get("head") or {}).get("flow"))
    drawn = np.array(walk["paid"]) if walk.get("paid") else np.array(d["space"]) + np.array(d["hot"])  # what the pump could give, and no more is paid
    bill = 0.25 * float((drawn * px).sum()) + d["fuel"]
    held, left = rule.held(d, walk)
    unit = rule.unit(px)
    if d.get("chain"):  # no one objective spans several days: bill and end heat here, comfort read beside it
        out["number"], out["full"] = bill - unit * sum(held.values()), bill - unit * sum(left.values())
    else:
        out["number"], out["full"] = walk["score"] - unit * held.get("dhw", 0.0), walk["raw"] - unit * left.get("dhw", 0.0)
    out |= {"money": bill, "stock": unit * sum(held.values()), "served": walk.get("served", 0.0), **{k: walk.get(k, 0.0) for k in ("tap_price", "kwh", "cop", "mean_price")}}
    out["idle"], out["store_kh"] = rule.idle(walk, need, (d["on"].get("head") or {}).get("emit")) if d.get("combi") else (0.0, 0.0)
    on = drawn > 0.05
    out |= {"bill": bill, "beyond": d.get("beyond", 0.0), "starts": float(on[0]) + float((on[1:] & ~on[:-1]).sum())}
    return out


def apart(d, plant):
    """How far a tree's own plant is from the temperatures it published for a plan, K. A temperature published at another length is no match."""
    far = [0.0]
    for k in ("room", "slab", "upper", "lower", "dhw", "buffer", "wood"):
        if d.get(k):
            w = d["on"][plant].get(k) or ()
            far.append(float(np.max(np.abs(np.array(w) - np.array(d[k])))) if len(w) == len(d[k]) else float("inf"))
    return max(far)


bad, kinds, noise = collections.defaultdict(list), collections.Counter(), collections.defaultdict(list)
moved, priced, bare, flowless, over_user, colder, FIGS, hotter = [], [], [], 0, [], [], [], []
figs, raw = open(OUT + "/figures.jsonl", "w"), open(OUT + "/listed.jsonl", "w")
lone = []
for key, sides in sorted(got.items()):
    name = f"{key[0]} {key[1]}"
    m, h = sides["main"], sides["head"]
    vs = sorted(set(m) & set(h))
    if len(vs) < 4 or set(m) != set(h):
        bad["INCOMPLETE"].append(f"{name}: main {len(m)}, head {len(h)}")
        continue
    fail = {s: next((d.get("error") or d["status"] for d in x.values() if "error" in d or d["status"].startswith("failed")), None) for s, x in sides.items()}
    if fail["main"] or fail["head"]:
        bad["ONLY THE HEAD FAILS" if not fail["main"] else "ONLY MAIN FAILS" if not fail["head"] else "BOTH FAIL"].append(f"{name}: {fail['head'] or fail['main']}")
        continue
    refused = [f"{s} variant {v}: {x[v]['refused']}" for s, x in (("main", m), ("head", h)) for v in vs if x[v].get("refused")]
    if refused:
        bad[REFUSED].append(f"{name}: {'; '.join(refused)}")
        continue
    if any("main" not in x[v]["on"] or "head" not in x[v]["on"] for x in (m, h) for v in vs):
        bad["NOT PLAYED"].append(name)
        continue
    own = [f"{s} variant {v}: {apart(x[v], s):.3f} K" for s, x in (("main", m), ("head", h)) for v in vs if not x[v].get("beyond") and apart(x[v], s) > 0.02]
    if own:
        bad[REFUSED].append(f"{name}: walked again on its own plant: {'; '.join(own)}")
        continue
    if any(x[v].get("dhw") and not x[v].get("need") for x in (m, h) for v in vs):
        bare.append(name)
    flowless += sum(bool(x[v].get("combi")) and not (x[v]["on"]["head"].get("flow") or x[v].get("chain")) for x in (m, h) for v in vs)
    if not m[vs[0]].get("chain"):
        gap = max((abs(x[v]["on"][s]["raw"] - x[v]["obj"]) for s, x in (("main", m), ("head", h)) for v in vs if not x[v].get("beyond")), default=0.0)
        if gap > 0.01:
            priced.append((name, round(gap, 3)))
    other = max(float(np.max(np.abs(np.array(m[vs[0]]["on"]["main"][k]) - np.array(m[vs[0]]["on"]["head"][k])))) for k in ("room", "upper", "lower", "dhw", "slab") if m[vs[0]]["on"]["main"][k])
    if other > 0.02:
        moved.append((name, round(other, 2)))
    lay = {(s, plant): [figures(x[v], m[v]["need"], h[v], plant) for v in vs] for s, x in (("main", m), ("head", h)) for plant in ("main", "head")}
    med = lambda s, k, plant="main": float(np.median([f[k] for f in lay[(s, plant)]]))
    tol = max(0.02, 0.001 * abs(med("main", "bill")))
    said = {plant: rule.word(*([f["number"] for f in lay[(s, plant)]] for s in ("main", "head")), tol) for plant in ("main", "head")}
    worse, alone = rule.hard(lay[("main", "main")], lay[("head", "main")])
    if alone and len(vs) == 4:
        lone.append(list(key))
    for k in ("number", "cold", "hot", "water", "over", "starts"):
        noise[k].append(max(f[k] for f in lay[("main", "main")]) - min(f[k] for f in lay[("main", "main")]))
    pair = lay[("main", "main")], lay[("head", "main")]
    excused, tenth, price = rule.excused(*pair) and not rule.by_number(name), rule.tenth(*pair), rule.water_price(*pair)
    kept = rule.needless(*pair)
    if kept[3]:
        hotter.append(f"{name[:90]}: K*h above what anything asks, main {kept[0]}, head {kept[1]}; the head's store holds {kept[2]} K*h more in all")
    if med("head", "over_user") > med("main", "over_user") + 0.05:
        over_user.append((name, round(med("main", "over_user"), 2), round(med("head", "over_user"), 2)))
    if med("head", "cold") > med("main", "cold") + 0.005 or med("head", "low") < med("main", "low") - 0.1:
        colder.append(f"{name[:80]}: under the minimum {med('main', 'cold'):.2f} -> {med('head', 'cold'):.2f} K*h, coldest {med('main', 'low'):.2f} -> {med('head', 'low'):.2f} C, minimum {m[vs[0]]['min']}")
    title = ("HARD POINT WORSE" if worse else "A HARD POINT IN ONE PRICE ALONE" if alone and len(vs) == 4 else
             ("DEARER, BUT MAIN'S PLAN LEAVES HOT WATER SHORT" if tenth else "ROOMS WARMER BY MORE THAN A TENTH OF THE HOT WATER GAINED") if said["main"] == "WORSE" and excused else
             "WORSE" if said["main"] == "WORSE" else "WORSE ON THE HEAD'S YARDSTICK ALONE" if said["head"] == "WORSE" else "LEANS WORSE, WITHIN THE NOISE" if said["main"] == "LEANS" else None)
    text = f"number {med('head', 'number') - med('main', 'number'):+.3f} ({med('main', 'number'):.2f} -> {med('head', 'number'):.2f}; noise {noise['number'][-1]:.3f}), " + ", ".join(
        f"{k} {med('main', k):.2f} -> {med('head', k):.2f}" for k in ("bill", "hot", "cold", "water", "window", "opening", "over", "over_user", "starts", "beyond") if k in ("bill",) or max(med("main", k), med("head", k)) > 0.005)
    full = [np.median([f["full"] for f in lay[(s, "main")]]) for s in ("main", "head")]
    if abs((full[1] - full[0]) - (med("head", "number") - med("main", "number"))) > 0.005:
        text += f" | with heat above the limit credited {full[1] - full[0]:+.3f}"
    if excused:
        text += f" | THE WATER'S PRICE on the first day alone (judged over both days in the tally): {price[0]:.2f} more money for {price[1]:.1f} kWh more at the tap, which the pump makes for {price[2]:.2f}: {price[4]:.1f} times; all main's heat and that made at the head's store temperatures costs {price[5]:.2f} more: {price[6]:.1f} times"
    FIGS.append([max(f["beyond"] for f in lay[(s, "main")]) for s in ("main", "head")])
    print(json.dumps({"row": name, "class": title or said["main"], "hard": worse, "alone": alone, "variants": vs, "said": said, "excused": excused, "chain": bool(m[vs[0]].get("chain")), "tenth": tenth, "price": price, "needless": kept,
                      "main": lay[("main", "main")], "head": lay[("head", "main")], "main_by_head": lay[("main", "head")], "head_by_head": lay[("head", "head")],
                      "cpu": [m[vs[0]]["cpu"], h[vs[0]]["cpu"]], "plants_apart_k": other}), file=figs)
    if title:
        bad[title].append(f"{name}: {'; '.join(rule.SAYS[k] for k in worse or alone)}{': ' if worse or alone else ''}{said['main']}: {text}\n        by the head's own yardstick: {said['head']}: number {med('head', 'number', 'head') - med('main', 'number', 'head'):+.3f}")
        for side, x in (("main", m), ("head", h)):
            print(json.dumps({"side": side, **{k: v for k, v in x[vs[0]].items() if k not in ("on",)}}), file=raw)
    else:
        kinds[said["main"]] += 1
print("RULE", rule.VERSION, "| HOT WATER, the same bar for both trees: short when it misses more than the other by over main's null and more than 0.5 K*h in the day; whatever the size,\n"
      "a miss inside a use window beyond main's null, or over 2 K under what a window asks for as it opens. Per price, paired: worse when the mean is or two prices alone are; one alone is played twice more.\n"
      "A dearer row where MAIN is short is not worse on the first day unless the rooms' extra warmth is over a tenth of the hot water gained; the day after has its say in tally.py.")
print("ROWS", len(got), "| not worse on the first day:", dict(kinds))
print("NOISE on main, spread over the variants (median, 95th percentile, most):", {k: [round(float(q), 3) for q in (np.median(v), np.percentile(v, 95), max(v))] for k, v in noise.items() if v})
print("PLANNED OVER THE PUMP'S MAXIMUM, not delivered and not paid for: rows over 0.05 kWh on main and on the head:", [sum(x[i] > 0.05 for x in FIGS) for i in (0, 1)], "| most, kWh:", [round(max((x[i] for x in FIGS), default=0.0), 2) for i in (0, 1)])
print("STORE OVER THE USER'S LIMIT ALONE, more on the head than on main (the head's own stop for emitters and tap allows it above that):", len(over_user), over_user[:20])
print("ROOMS COLDER THAN MAIN'S, any K*h more under the minimum or 0.1 K lower at the coldest:", len(colder), *("   " + x for x in colder), sep="\n")
print("STORE KEPT HOT FOR NOTHING, over half of the head's extra store heat above what taps (windows and run-up) or emitters ask in the step:", len(hotter), *("   " + x for x in hotter), sep="\n")
print("COMBI PLANS WITHOUT A STOP TEMPERATURE PER STEP (judged by the user's limit alone):", flowless)
print("HOT WATER WITH NO PUBLISHED REQUIREMENT (reads as never short):", len(bare), bare[:20])
print("SECONDS", {s: round(sum(x["cpu"] for t in got.values() for x in t[s].values() if "cpu" in x)) for s in ("main", "head")})
print(f"PLANTS APART by more than 0.02 K for main's own plan: {len(moved)}", moved[:40])
print(f"A PLAN'S OWN TREE DOES NOT GIVE BACK ITS PUBLISHED OBJECTIVE (0.01), any variant: {len(priced)}", priced[:40])
for k in (*FAILED, "HARD POINT WORSE", "A HARD POINT IN ONE PRICE ALONE", "WORSE", "ROOMS WARMER BY MORE THAN A TENTH OF THE HOT WATER GAINED", "DEARER, BUT MAIN'S PLAN LEAVES HOT WATER SHORT", "WORSE ON THE HEAD'S YARDSTICK ALONE", "LEANS WORSE, WITHIN THE NOISE"):
    print(f"\n{k}: {len(bad[k])}")
    for line in bad[k]:
        print("  ", line)
json.dump({k: [x.split(": ")[0] for x in bad[k]] for k in FAILED}, open(OUT + "/failed.json", "w"))
json.dump(lone, open(OUT + "/alone.json", "w"))
scored = [list(k) for k in sorted(got) if not any(" ".join(k) == n.split(": ")[0] for c in FAILED for n in bad[c])]
figs.close()
raw.close()
fine = {r["row"] for r in map(json.loads, open(OUT + "/figures.jsonl")) if r["class"] in ("equal", "better") and max(np.median([f["water"] for f in r["head"]]) - np.median([f["water"] for f in r["main"]]), 0) <= 0.02}
chains = {" ".join(k) for k, s in got.items() if any(d.get("chain") for d in s["main"].values())}
json.dump([k for k in scored if " ".join(k) not in chains and (os.environ.get("NEXT") == "all" or " ".join(k) not in fine)], open(OUT + "/listed.json", "w"))
sys.exit(1 if any(bad[k] for k in FAILED[:3]) else 0)
