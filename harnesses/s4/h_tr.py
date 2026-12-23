"""Translated sentences against the options page of that language. Run from the tree root."""
import json, re, glob
base = "custom_components/heatpump_optimizer/translations/"
def flat(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items(): yield from flat(v, p + "." + k if p else k)
    else: yield p, o
T = {l: dict(flat(json.load(open(base + l + ".json")))) for l in ("en", "sv", "de", "fi", "nb", "da")}
def grep(pattern, limit=4):
    ks = [k for k, v in T["en"].items() if re.search(pattern, str(v), re.I)]
    print("== EN /%s/: %d keys" % (pattern, len(ks)))
    for k in sorted(ks, key=lambda k: len(T["en"][k]))[:limit]:
        print(" ", k, "| " + " | ".join(f"{l}: {T[l].get(k)}" for l in T))
grep(r"second heat source", 4)
grep(r"external heat", 3)
grep(r"heat (energy )?meter", 3)
grep(r"(power|supply) switch|heat pump switch", 4)
grep(r"(room|floor).{0,15}lift|lift.{0,20}(floor|room)", 5)
grep(r"minimum temperature|temperature floor|comfort floor", 3)
for l in T:
    print(l, "heat-meter words:", sorted(set(re.findall(r"\w*(?:lämpö|värme|wärme|varme)\w*(?:mittar|mätar|zähler|måler)\w*", " ".join(map(str, T[l].values())), re.I)))[:12])
