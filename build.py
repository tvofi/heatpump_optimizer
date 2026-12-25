"""build.py <home>: joins census, mechanism facts and verdicts into table.tsv, one row per census item, and prints the counts."""
import collections, os, re, sys
H = sys.argv[1]; S = "py1 py2 py3 py4 js1 js2 js3 js4 js5".split()
rd = lambda f: [l.rstrip("\n").split("\t") for l in open(f) if l.strip()]
C = rd(f"{H}/out/census.tsv")[1:]; item = {}; M = {}
for s in S:
    for r in rd(f"{H}/mech/{s}.items.tsv"): assert r[0] not in item; item[r[0]] = r[1]
    h, *b = rd(f"{H}/mech/{s}.mech.tsv")
    for r in b: M[r[0]] = dict(zip(h, r))
V = {r[0]: r + [""] * (7 - len(r)) for r in (l.rstrip("\n").split("|") for l in open(f"{H}/out/verdicts.txt") if re.match(r"(py|js)\d-", l))}
assert set(V) == set(M) and set(item) == {c[0] for c in C}, "examined is not the census"
BAR = {"A": "safety: wrong actuation or missed hot water", "D": "lost data or a lost answer", "C": "crash or a refused action", "H": "Home Assistant's contract", "W": "a wrong or missing figure or text is shown",
       "M": "measured", "G": "one owner in place of copies, or a rule for all rows", "T": "typing only", "-": "not met"}
clean = lambda t: t.replace(H, "").replace("\t", " ")
with open(f"{H}/out/table.tsv", "w") as f:
    f.write("\t".join("id kind state file line symbol item mechanism name serves verdict reason bar term effect without_it lines_branches_of_the_mechanism general_rule pins commit".split()) + "\n")
    for c in C:
        m, v = M[item[c[0]]], V[item[c[0]]]
        gen = v[6] or ("" if m["general"] == "-" or v[1] == "KEEP" else m["general"])
        f.write("\t".join(map(clean, [*c[:6], c[6][:160], m["mech"], m["name"], m["serves"], v[1], {"none": "none found", "one row": "one failing row", "budget": "measured budget", "HA contract": "Home Assistant's contract", "safety": "actuator or data safety"}.get(v[2], v[2]),
                 BAR[v[3]], v[4], v[5], m["without"], m["lines"], gen, m["tests"], c[7]])) + "\n")
with open(f"{H}/out/mechanisms.tsv", "w") as f:
    f.write("mechanism\tverdict\treason\tbar\tterm\twhere\tname\tserves\tbefore\tlines_branches\teffect\tgeneral_rule\n")
    for k, v in V.items():
        m = M[k]; f.write("\t".join(map(clean, [k, v[1], v[2], BAR[v[3]], v[4], m["where"], m["name"], m["serves"], m["before"], m["lines"], v[5], v[6]])) + "\n")
print("census", len(C), "examined", len(item), "mechanisms", len(M))
print("items ", dict(collections.Counter(V[item[c[0]]][1] for c in C))); print("mechs ", dict(collections.Counter(v[1] for v in V.values())))
def lb(k):
    p = (M[k]["lines"].split("/") + ["0"])[:2]; return [int((re.findall(r"\d+", x) or ["0"])[0]) for x in p]
for a in ("REMOVE", "MERGE", "UNPROVEN", "KEEP"):
    ks = [k for k in V if V[k][1] == a]; print(a, "lines", sum(lb(k)[0] for k in ks), "branches", sum(lb(k)[1] for k in ks))
print("KEEP by bar", dict(collections.Counter(V[k][3] for k in V if V[k][1] == "KEEP")))
print("reasons", dict(collections.Counter(v[2] for v in V.values())))
for part in ("py", "js"): print(part, dict(collections.Counter(v[1] for k, v in V.items() if k.startswith(part))))
for k in V:
    if V[k][1] == "REMOVE": print(k, M[k]["where"].split("/")[-1], M[k]["name"], M[k]["lines"])
