"""tally.py OUTDIR ROWS.json PART/OF: one word for every row of a box from both days, and a line that sums to the rows it was given.

Reads compare.py's figures.jsonl, failed.json and listed.json and the day after by each tree, days-main.jsonl and days-head.jsonl. MAIN'S yardstick gives
the word; a row that was due a day after and has no line of main's own, or none of the head's, is REFUSED. In this order:
  a hard point worse on the first day, or in the day after, is WORSE; one price alone on the first day must have been played with two more;
  over both days WORSE by main is WORSE, but a row worse only on its first day whose day after pays for the end heat on both yardsticks is not;
  main short of hot water on the first day, D not: what the water cost that day is not held against D; passes if the rooms pay at most a tenth and the DAY AFTER ALONE is not
  worse than main's, else OPEN: is it needed for the water?
Exit code: 0 every row has a word and none is worse; 2 a row is worse, open or without a word; 1 the box is not whole.
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rule  # noqa: E402

out, rows_in, part = sys.argv[1:4]
k, of = map(int, part.split("/"))
given = [f"{r[0]} {r[1]}" for r in json.load(open(rows_in))[k::of]]
read = lambda n: [json.loads(x) for x in open(f"{out}/{n}")] if os.path.exists(f"{out}/{n}") else []
days = {by: {d["row"]: d for d in read(f"days-{by}.jsonl")} for by in ("main", "head")}
due = {" ".join(x) for x in json.load(open(out + "/listed.json"))}
failed = {n: title for title, names in json.load(open(out + "/failed.json")).items() for n in names}
figs = {r["row"]: r for r in read("figures.jsonl")}


def say(name):
    if name in failed:
        return ("WORSE: " if failed[name] == "ONLY THE HEAD FAILS" else "NO WORD: ") + failed[name].lower()
    if name not in figs:
        return "NO WORD: not in the box"
    r = figs[name]
    if r["hard"]:
        return "WORSE: hard point: " + ", ".join(r["hard"])
    if r["alone"] and len(r["variants"]) < 6:
        return "NO WORD: a hard point in one price alone, not played with two more"
    a, b = days["main"].get(name), days["head"].get(name)
    if name in due:
        for by, d in (("main", a), ("head", b)):
            if d is None or not d.get("word"):
                return f"NO WORD: no day after by {by}'s own line" + (f" ({d['refused'][0][:90]})" if d and d.get("refused") else "")
        own = rule.hard(*([{"over": v} for v in d["over"]] for d in (a, b)), second=True, only=("over",))
        if a["hard"] or own[0]:
            return "WORSE: hard point in the day after: " + ", ".join(a["hard"] + own[0])
        if own[1]:
            return "NO WORD: the store over its limit in one price alone, the day after"
    first, both = r["said"]["main"], a["word"] if a else None
    if r["chain"]:  # days in a row: each day after is in the row itself, so its own number is the word
        return {"WORSE": "WORSE: on the number, days in a row", "LEANS": "equal: days in a row, within the noise"}.get(first, first)
    if first == "WORSE" and r["excused"]:
        if r["needless"][3]:
            return "OPEN: main short of hot water; over half of the head's extra store heat is asked for by nobody"
        if not r["tenth"]:
            return "WORSE: extra warmth over a tenth of the hot water gained"
        if a["price"][3] > 2.0:
            return "OPEN: main short of hot water; over both days D pays more than twice what main's heat and that water cost at D's store temperatures"
        if a["excused_after"] and not rule.by_number(name):  # main leaves the day after short too: the same rule, not the money
            return "passes: main short of hot water on both days" if a["tenth_after"] else "WORSE: extra warmth over a tenth of the hot water gained, the day after"
        if a["word_after"] == "WORSE":
            return "OPEN: main short of hot water; D serves it, and its day after alone is worse than main's: is that needed for the hot water?"
        return "passes: main short of hot water, and the day after alone is not worse"
    if both == "WORSE":
        return "WORSE: over both days" if first == "WORSE" else f"WORSE: the day after is dearer (first day {first})"
    if first == "WORSE":
        return "equal or better: the day after pays for the end heat" if b["word"] != "WORSE" else "WORSE: on the first day, and over both by the head's yardstick"
    if first == "LEANS":
        return {"better": "better: over both days", "equal": "equal: over both days", "LEANS": "equal: the days overlap"}[both]
    if r["said"]["head"] == "WORSE" and b and b["word"] == "WORSE":
        return "WORSE: on the head's own yardstick, both days"
    return "better" if first == "better" else "equal"


words = {g: say(g) for g in given}
count = collections.Counter(words.values())
short = lambda x: " ".join(x.split()[:3 if x.startswith(("table", "matrix")) else 2])
print("EVERY ROW, ONE WORD:")
for v, n in count.most_common():
    print(f"  {n:4d}  {v}" + ("" if v.startswith(("equal", "better", "passes")) else ": " + ", ".join(short(g) for g in given if words[g] == v)))
cleared = [short(g) for g in given if g in figs and figs[g]["alone"] and len(figs[g]["variants"]) >= 6] + [f"{short(g)} (day after: {', '.join(days['main'][g]['alone'])})" for g in given if (days["main"].get(g) or {}).get("alone")]
if cleared:
    print("  A HARD POINT IN ONE PRICE OF SIX, no more:", ", ".join(cleared))
print("  NO PASS IS A CLEAN ROW: what each costs over BOTH days (plan and day after, end heat of the second in it) and the hot water it gains, K*h")
for g in given:
    if words[g].startswith("passes"):
        d = days["main"][g]
        print(f"    {short(g)}: {d['gap']:+.2f} (spread {d['spread']:.2f}), gains " + " and ".join(f"{d['made_of'][x]['water'][0] - d['made_of'][x]['water'][1]:.1f}" for x in ("first", "after")))
print("  THE PRICE OF THE HOT WATER MAIN LEAVES SHORT, over both days, end heat counted once: more money for kWh more at the tap; judged by one store kept at the head's\n"
      "  temperatures (over twice is held back); beside it what the tap heat alone would cost, which judges nothing")
for g in given:
    x = (days["main"].get(g) or {}).get("price")
    if x and g in figs and figs[g]["excused"]:
        print(f"    {short(g)}: {x[0]:.2f} for {x[1]:.1f} kWh; the store {x[5]:.2f}: {x[6]:.1f} times{'  <-- OVER TWICE' if x[3] > 2 else ''}; the tap alone {x[2]:.2f}: {x[4]:.1f} times")
print("  THE DAY AFTER by main's yardstick, rows not plainly equal or better:")
for g in given:
    d = days["main"].get(g)
    if d and d.get("word") and d["made_of"]["after"]["low"][1] < d["made_of"]["after"]["low"][0] - 0.1:
        x = d["made_of"]["after"]
        print(f"    {short(g)}: ROOMS COLDER in the day after: coldest {x['low'][0]:.2f} -> {x['low'][1]:.2f} C, under the minimum {x['cold'][0]:.2f} -> {x['cold'][1]:.2f} K*h")
    if d and d.get("word") and (d["word"] not in ("equal", "better") or d["hard"] or max(d["made_of"]["after"]["water"]) > 0.02):
        x = d["made_of"]["after"]
        print(f"    {short(g)}: {d['word']} {d['gap']:+.3f} (spread {d['spread']:.3f}); the day after: hot water missing {x['water'][0]:.2f} -> {x['water'][1]:.2f} K*h, money {x['money'][0]:.2f} -> {x['money'][1]:.2f}, comfort {x['comfort'][0]:.2f} -> {x['comfort'][1]:.2f}")
extra = [r for r in figs if r not in words]
print(f"  SUM {sum(count.values())} of {len(given)} rows given" + (f"  -- ROWS NOT OF THIS PART: {extra[:5]}" if extra else ""))
json.dump(words, open(out + "/words.json", "w"), indent=0)
none = [g for g, w in words.items() if w.startswith("NO WORD")]
sys.exit(1 if extra or any("not in the box" in words[g] or "incomplete" in words[g] for g in none) else 2 if none or any(w.startswith(("WORSE", "OPEN")) for w in words.values()) else 0)
