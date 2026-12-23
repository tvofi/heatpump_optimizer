"""Builds out/rows.tsv and out/VOTES.json from res_*.json (run from the seat directory)."""
import json, glob, collections, csv, os, re
O = os.path.dirname(os.path.abspath(__file__))
def load(tag):
    r = {}
    for p in glob.glob(f"{O}/res_*_{tag}.json"):
        for x in json.load(open(p)):
            r[(x["finding_id"], x["line"])] = x
    return r
B, M = load("base"), load("main")
F = lambda n: f"D5-s4-{n:02d}"
# sentences the executed check contradicts but that would not mislead a maintainer (my judgement)
HOLDS = {
 1: {1: "motivation paragraph of the module that replaced the hard-wiring; the next sentences say the valve breaks it"},
 3: {1: "the callers do restore through async_mode_change/async_cycle/async_unload; loose naming only"},
 4: {1813: "the memo means the same for the second caller", 2489: "loose use of 'LP'; the module docstring names L-BFGS-B", 3131: "past-tense sentence about the eighteen values once threaded; not a present field count",
     5006: "coordinator does rebuild the optimizer each solve, through record.optimizer()", 6206: "docstring summary; the body comment states the higher buffer and wood caps", 518: "batch scoring is the no-rescope case; _best_runs documents the other",
     3535: "9.9e-305 is zero for every consumer; nothing raises"},
 5: {840: "the keys are set only by the setup-time refresh; later publishes copy that payload's marker"},
 11: {399: "wrong direction word only ('above' for below)", 336: "history of why the constant has its own name; the schema is on the next lines"},
 12: {143: "'every optional role' is about the measured pump-loop rows that follow; space set-point is a write target"},
 13: {1: "approximate count in a motivation paragraph; the mechanism described is right"},
 14: {537: "a pointer to one term's function, not a full definition of the field"},
 15: {2034: "the four named readers are the deciding ones; the fifth only reports the gate", 4393: "the factor list is loose; the type annotation on the next line is right"},
 18: {6263: "'four' vs three of these keys; no behaviour hangs on the number", 6415: "one of the two constants is only used inside the drawing; harmless", 8081: "with a combi store the pump still heats the hot water, through the buffer",
      10498: "heat-price units are price units", 10548: "the start-up branch is a separate, visible case in the same function", 10724: "pruned chunks are outside the span the grid draws",
      12032: "'plot base' predates the three panels; the reader finds baseOf('power') beside it", 12621: "omits one row kind from a summary; the code is adjacent",
      15680: "the outcome (chrome scales with the dialog) holds; the token half is documented at scaleFont", 17554: "the point (a distinct class per slider readout) holds"},
}
UNCLEAR = {16: {1532: "'the learner' is ambiguous: 12 h is twice the DHW learner's 6 h maximum, but that lane is not replayed; priced lanes are 1.5 h and 3 h"},
           18: {12523: "history still changes only on change, but overlays() resamples onto the 15-minute grid; whether spacing is still uneven enough is not executed"}}
BOTH = {(7,251),(7,336),(9,115),(11,133),(11,382),(14,121),(4,4626),(4,5281),(16,795),(18,35),(18,7598),(18,7942),(18,11924),(18,12389),(18,15054),(18,18245),(18,19753),(18,21759)}
NOTBOTH_SAME_ROOT = {(7,336),(18,7942)}
TEXTONLY = {(1,1)}
rows = []; stats = collections.defaultdict(lambda: collections.Counter())
def clean(s): return " ".join(str(s).split())
for (fid, line), x in sorted(B.items()):
    n = int(fid[-2:]); m = M.get((fid, line))
    v = {"false": "false", "holds": "holds", "unclear": "unclear", "gone": "unclear"}[x["verdict"]]
    note = x.get("note", "")
    if v == "false" and line in HOLDS.get(n, {}): v, note = "holds", "pedantry: " + HOLDS[n][line]
    if v == "false" and line in UNCLEAR.get(n, {}): v, note = "unclear", UNCLEAR[n][line]
    main = "gone" if m is None or m["verdict"] == "gone" else "y" if m["verdict"] == "false" else "n"
    kind = "both" if v == "false" and (n, line) in BOTH else "text"
    if (n, line) in NOTBOTH_SAME_ROOT: note = (note + "; same root as the sibling behaviour candidate").strip("; ")
    rows.append([fid, x["file"], line, clean(x["quote"]), clean(x["check"]), clean(x["observed"]), v, main, kind, clean(note)])
    s = stats[n]; s["total"] += 1; s[v] += 1
    if v == "false" and main == "y": s["main"] += 1
# 19: C2 rows
P = "custom_components/heatpump_optimizer/"
def defs(root, name):
    import ast
    for d, _, fs in os.walk(os.path.join(root, P)):
        for f in fs:
            if f.endswith(".py"):
                for node in ast.walk(ast.parse(open(os.path.join(d, f)).read())):
                    if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
                        return True
    return False
C2 = [("payload.py",592,"_ecl110_legacy_payload","_ecl110_legacy_payload","payload.py"),
      ("payload.py",876,"DisinfectView.view","DisinfectView","payload.py"),
      ("store.py",619,"DhwLegionella.async_load","DhwLegionella","store.py"),
      ("heatpump-optimizer-card.js",5704,"DESIGN.md section 4, archived on the round-9","DESIGN.md",None),
      ("heatpump-optimizer-card.js",5730,"DESIGN.md section 3","DESIGN.md",None),
      ("heatpump-optimizer-card.js",5880,"DESIGN.md section 4","DESIGN.md",None),
      ("heatpump-optimizer-card.js",5983,"DESIGN.md section 4, archived on the round-9","DESIGN.md",None),
      ("heatpump-optimizer-card.js",8335,"DESIGN.md section 3, archived on the","DESIGN.md",None)]
base, mainroot = "base", "main"
for f, line, quote, name, pyf in C2:
    path = P + ("www/" + f if f.endswith(".js") else f)
    out = []
    for root in (base, mainroot):
        t = open(os.path.join(root, path)).read()
        present = name in t
        exists = defs(root, name) if pyf else any(name in fs for _, _, fs in os.walk(root))
        out.append((present, exists))
    archived = "archived" in quote
    v = "holds" if archived else "false" if not out[0][1] else "holds"
    mm = "gone" if not out[1][0] else "y" if not out[1][1] else "n"
    note = "the unit says the document is archived on a tag, so a reader can find it" if archived else ""
    rows.append([F(19), f, line, quote, "ast def search / file search for the named symbol or document", f"named in unit; exists in tree: {out[0][1]}", v, mm, "text", note])
    s = stats[19]; s["total"] += 1; s[v] += 1
    if v == "false" and mm == "y": s["main"] += 1
# 20: C5 rows, one per unit with an over-long sentence
ART = {("optimizer.py",2722): "trailing field comments joined; no single sentence", ("thermal_model.py",452): "trailing field comments joined; no single sentence",
       ("thermal_model.py",304): "finder joined a sentence to the next field comments; longest real one is 33 words", ("thermal_model.py",528): "finder joined separate field comments; longest real one is 27 words",
       ("heatpump-optimizer-card.js",7728): "finder counted the section rule's title; 39 words", ("heatpump-optimizer-card.js",8179): "two sentences (second starts '-1'); 38 and 22 words"}
CB, CM = json.load(open(f"{O}/c5_base.json")), json.load(open(f"{O}/c5_main.json"))
s = stats[20]
for f, v_ in CB.items():
    for line, n in v_:
        if (f, line) in ART: continue
        same = "y" if any(x[1] == n for x in CM.get(f, [])) else "gone"
        rows.append([F(20), f, line, "(unit's longest sentence)", "own splitter word count > 40", f"{n} words", "false", same, "text", ""])
        s["total"] += 1; s["false"] += 1; s["main"] += same == "y"
for (f, line), why in ART.items():
    rows.append([F(20), f, line, "(unit the finder counted)", "read the joined text; recount per real sentence", why, "holds", "y", "text", why]); s["total"] += 1; s["holds"] += 1
with open(f"{O}/rows.tsv", "w") as o:
    o.write("\t".join("finding_id file line quote my_check my_observed verdict true_at_main_too kind note".split()) + "\n")
    for r in rows: o.write("\t".join(str(c).replace("\t", " ") for c in r) + "\n")
json.dump({str(k): v for k, v in stats.items()}, open(f"{O}/stats.json", "w"))
for k in sorted(stats): print(k, dict(stats[k]))
json.dump([r for r in rows], open(f"{O}/rows.json", "w"))
