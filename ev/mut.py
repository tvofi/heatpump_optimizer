import sys, re
# usage: mut.py <topology.py> <lang|all> <keyprefix|all>
path, lang, key = sys.argv[1:4]
KEYS = ["Valve on the upper floor, lower floor fed direct", "Separate lower floor shunt",
        "Only the upper floor circuit sits behind", "A second shunt on the lower floor circuit",
        "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed lower floor)"]
lines = open(path, encoding="utf-8").read().split("\n")
starts = {}
cur = None
out, removed, skip = [], 0, False
for ln in lines:
    m = re.match(r"^_(FI|NB|DA|SV|DE)\b", ln)
    if m: cur = m.group(1).lower()
    elif ln.startswith("_") or ln.startswith("def "): cur = None if not m else cur
    if skip:
        skip = False; continue
    if cur in ("fi", "nb", "da") and (lang == "all" or lang == cur):
        s = ln.strip()
        if any(s.startswith('"' + k) for k in KEYS if key == "all" or k.startswith(key)):
            removed += 1
            if s.endswith(":"): skip = True
            continue
    out.append(ln)
open(path, "w", encoding="utf-8").write("\n".join(out))
print(f"removed {removed} entries ({lang}, {key[:30]})")
