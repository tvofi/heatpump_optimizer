"""One short row per sensor slot from a table JSON of p_table.py: readers, limits, what each failure says, what stands in."""
import json
import sys

t = json.load(open(sys.argv[1]))
only = sys.argv[2:]
who = {}
for r in t["live"]["reads"]:
    who.setdefault(r[0], set()).add(r[1])
slots = []
for k in t:
    s = k.split("|")[0]
    if k != "live" and s not in slots:
        slots.append(s)


def said(cell):
    """value used / problem / limit, one per distinct answer; '!' when it is named as an input problem."""
    if cell is None:
        return "-"
    if "raised" in cell:
        return "RAISED"
    got = sorted({(r[1] if r[2] is None else r[2], r[4]) for r in cell["reads"]}, key=str)
    return "/".join(f"{a}@{'-' if lim is None else int(float(lim))}" for a, lim in got) + ("!" if cell["problems"] else "")


for s in slots:
    if only and s not in only:
        continue
    cells = {h: t.get(f"{s}|{h}") for h in ("missing", "late45", "late", "polled", "stuck", "high", "low")}
    gone = cells["missing"]
    moved = {**{f"in {k}": v for k, v in gone.get("given", {}).items()}, **{f"st {k}": v for k, v in gone.get("state", {}).items()}}
    print(s, "|", ", ".join(sorted(who.get(s, ["(not read)"]))))
    print("   ", "; ".join(f"{h}: {said(c)}" for h, c in cells.items()))
    print("    gone:", "; ".join(f"{k} {str(v[0])[:30]} -> {str(v[1])[:30]}" for k, v in list(moved.items())[:6]) or "nothing handed to the solve moves",
          "| published:", ", ".join(k for k in gone.get("data", {}) if not k.startswith(("input_", "problem_", "stale_")))[:230])
    print("    frozen:", {h: c["frozen"] for h, c in cells.items() if c and c.get("frozen")})
