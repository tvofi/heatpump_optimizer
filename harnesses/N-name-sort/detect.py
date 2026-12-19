"""D14 detector, class N-name-sort: an entity family whose display names do not
sort as one contiguous run in a shipped language.

Command:  PYTHONPATH=tests/hastub python3 harnesses/N-name-sort/detect.py --repo .
Property: for every shipped language L and every entity family F (>= 2 members),
          F's members form ONE contiguous run when every translated entity name of
          the integration is sorted the way Home Assistant's frontend sorts names:
          Intl.Collator(L, {sensitivity: "accent"}) (node's ICU; falls back to a
          casefold sort with the Nordic tail letters if node is absent).
Families: (a) declared -- a translation key's lead token, else
          const.ENTITY_FAMILY_OVERRIDES (read by AST); (b) undeclared -- every set of
          >= 2 entities whose English name leads with the same word (casefold,
          split on whitespace; "Heat-Curve" is one word) that is not already one declared family.
Key:      the name string in translations/<L>.json "entity" (what the frontend shows),
          never the translation key.
Seams:    (language, family) pairs; instance = a pair sorting as > 1 run.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import ast
import json
import os
import re
import shutil
import subprocess
import sys

argv = sys.argv[1:]
REPO = os.path.abspath(argv[argv.index("--repo") + 1] if "--repo" in argv else os.getcwd())
PKG = os.path.join(REPO, "custom_components", "heatpump_optimizer")
TR = os.path.join(PKG, "translations")


def overrides():
    p = os.path.join(PKG, "const.py")
    if not os.path.exists(p):
        return {}
    for n in ast.walk(ast.parse(open(p, encoding="utf-8").read())):
        tgt = n.target if isinstance(n, ast.AnnAssign) else (n.targets[0] if isinstance(n, ast.Assign) else None)
        if isinstance(tgt, ast.Name) and tgt.id == "ENTITY_FAMILY_OVERRIDES" and n.value is not None:
            return ast.literal_eval(n.value)
    return {}


def icu_order(lang, names):
    node = shutil.which("node")
    if node:
        js = ("const [l, a] = JSON.parse(require('fs').readFileSync(0, 'utf8'));"
              "const c = new Intl.Collator(l, {sensitivity: 'accent'});"
              "const ix = a.map((_, i) => i).sort((x, y) => c.compare(a[x], a[y]) || x - y);"
              "process.stdout.write(JSON.stringify(ix));")
        out = subprocess.run([node, "-e", js], input=json.dumps([lang, names]),
                             capture_output=True, text=True, check=True).stdout
        return json.loads(out), "icu"
    tail = {"sv": "åäö", "fi": "åäö", "nb": "æøå", "da": "æøå"}.get(lang, "")
    tr = str.maketrans({ch: "z" + chr(1 + i) for i, ch in enumerate(tail)})
    return sorted(range(len(names)), key=lambda i: names[i].casefold().translate(tr)), "fallback"


def runs(order_keys, members):
    pos = [i for i, k in enumerate(order_keys) if k in members]
    if len(pos) < 2:
        return 0
    return 1 + sum(1 for a, b in zip(pos, pos[1:]) if b != a + 1)


def main():
    langs = sorted(f[:-5] for f in os.listdir(TR) if f.endswith(".json"))
    tr = {l: json.load(open(os.path.join(TR, f"{l}.json"), encoding="utf-8")).get("entity", {}) for l in langs}
    rows = [(p, k) for p, ents in tr["en"].items() for k in ents]
    ov = overrides()
    fams = {}
    for p, k in rows:
        fams.setdefault(("declared", ov.get(k, k.split("_")[0])), set()).add((p, k))
    lead = {}
    for p, k in rows:
        w = re.split(r"\s+", tr["en"][p][k]["name"].strip().casefold())[0]
        lead.setdefault(w, set()).add((p, k))
    declared_sets = [m for m in fams.values()]
    for w, m in lead.items():
        if len(m) >= 2 and not any(m <= d for d in declared_sets):
            fams[("en-lead", w)] = m
    fams = {f: m for f, m in fams.items() if len(m) >= 2}
    seams = []
    for l in langs:
        names = [tr[l].get(p, {}).get(k, {}).get("name", f"~{k}") for p, k in rows]
        ix, how = icu_order(l, names)
        order = [rows[i] for i in ix]
        for (kind, tok), m in sorted(fams.items()):
            r = runs(order, m)
            detail = ""
            if r > 1:
                detail = " ".join(f"[{names[i]}]" for i in ix if rows[i] in m)
            seams.append((f"translations/{l}.json:{kind}:{tok} ({len(m)} members, {r} run(s), {how}) {detail}".rstrip(), r > 1))
    inst = 0
    for s, bad in seams:
        inst += bad
        print(f"{s} {'instance' if bad else 'guarded'}")
    print(f"RESULT entities={len(rows)} languages={len(langs)} families={len(fams)}")
    print(f"RESULT seams={len(seams)} instances={inst}")


if __name__ == "__main__":
    main()
