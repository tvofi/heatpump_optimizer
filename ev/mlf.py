import re
import heatpump_optimizer.slot_drivers as d
src = open(d.__file__).read()
def ok(ns):
    f, W = ns["mark_later_floor"], ns["RunWhy"]
    try: return f(["scheduled"] * 4, W(range(1, 3), {}, None)) == ["scheduled"] * 4 and f(["scheduled"] * 4, None) == ["scheduled"] * 4
    except Exception as e: return f"{type(e).__name__}: {e}"
print("unmutated", ok(d.__dict__))
body = src[src.index("def mark_later_floor"):]
g = re.search(r"\n    if (.+):\n", body).group(1)
print("guard:", g)
for m in ("False", g.replace(" or ", " and ")):
    ns = dict(d.__dict__); exec(compile(src.replace(f"    if {g}:", f"    if {m}:", 1), d.__file__, "exec"), ns); print("mutant", m, "->", ok(ns))
