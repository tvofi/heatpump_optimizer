"""Print rows.py as the note's table."""
from rows import ROWS, S
E = {"N:1": "**new 1**", "N:2": "**new 2**", "N:3": "**new 3**", "N:4": "**new 4**", "N:5": "**new 5**", "N:6": "**new 6**"}
def ref(x):
    if x in E: return E[x]
    k, r = x.split(":", 1)
    m, _, f = r.partition(".")
    return f"`{r}`" if k == "D" else f"`{m}.py:{f}`"
print("| symptoms | check (id) | reads | fine | look here | cannot tell | not in this house |\n|---|---|---|---|---|---|---|")
for i, s, n, r, *t in ROWS:
    t[0] = "*shown:* " + t[0][1:] if t[0].startswith("=") else t[0]
    print(f"| {s} | {n} (`{i}`) | {', '.join(map(ref, r))} | " + " | ".join(x or "–" for x in t) + " |")
