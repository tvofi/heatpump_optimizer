"""Which d16 cells the suite's own scripts reach inside an arbiter pass, by product_reads' recorders. Writes survey.json.
Run: python3 dev/audit/rounds/round13/D16/s1/survey.py"""
import concurrent.futures as cf, json, sys
sys.path.insert(0, "tools/audit")
import product_reads as PR
SCRIPTS = ["dev/audit/rounds/round13/D16/s1/ledger.py"] + [f"tests/{s}.py" for s in (
    "guard_pins", "features_actuation", "features_dhw", "features_plan", "features_model", "features_cycle", "features_surface", "features_inputs",
    "block_duty", "boost_duration", "finite_boundary", "setup_outcomes", "dst_checks", "features")]
cells, D = PR.universe(".", "d16-writes", cells=True), PR.defaults_of(".")


def one(s):
    rec = PR.run_script(".", s, D)
    evs, out = {}, {}
    for kind, key in (("write", "writes"), ("hold", "holds")):
        for e in rec[key]:
            if e["pass"] is not None:
                evs.setdefault((kind, e["site"]), []).append(e)
    checks = sorted((v["seq"], k) for k, v in rec["by_check"].items() if v["ok"] and "\t" not in k and "\n" not in k)
    for c in cells:
        head, tok = [x.strip() for x in c.split("|")]
        kind, site = head.split(" ")[:2]
        for e in evs.get((kind, site), ()):
            if PR.token_holds(tok, rec["passes"][e["pass"]]["state"], e if kind == "write" else None):
                nxt = next((k for q, k in checks if q > e["seq"]), None)
                if nxt:
                    out[c] = nxt
                    break
    return s, rec["error"], len(rec["by_check"]), out


res = {}
with cf.ThreadPoolExecutor(3) as ex:
    for s, err, n, out in ex.map(one, SCRIPTS):
        new = [c for c in out if not any(c in res[o] for o in res)]
        res[s] = out
        print(s, "error", err, "checks", n, "cells", len(out), "new", len(new), flush=True)
json.dump(res, open("dev/audit/rounds/round13/D16/s1/survey.json", "w"), indent=0)
