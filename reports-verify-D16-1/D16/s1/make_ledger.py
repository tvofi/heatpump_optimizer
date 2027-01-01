"""Derives operation.tsv: runs ledger.py once under product_reads' own recorders and proposes, per printed cell, the first
passing check after an event at that site in that state. A proposal is no verdict: product_reads.py grades each row.
Run: python3 dev/audit/rounds/round13/D16/s1/make_ledger.py"""
import sys
sys.path.insert(0, "tools/audit")
import product_reads as PR
S, OUT = "dev/audit/rounds/round13/D16/s1/ledger.py", "dev/audit/rounds/round13/D16/s1/operation.tsv"
rec = PR.run_script(".", S, PR.defaults_of("."))
print("error", rec["error"], "checks", len(rec["by_check"]), "failed", [k for k, v in rec["by_check"].items() if not v["ok"]][:20])
cells = PR.universe(".", "d16-writes", cells=True)
rows = []
for cell in cells:
    head, tok = [x.strip() for x in cell.split("|")]
    kind, site = head.split(" ")[:2]
    hit = None
    for e in (rec["writes"] if kind == "write" else rec["holds"]):
        ps = rec["passes"][e["pass"]]["state"] if e["pass"] is not None else None
        if e["site"] == site and PR.token_holds(tok, ps, e if kind == "write" else None):
            after = sorted((v["seq"], k) for k, v in rec["by_check"].items() if v["seq"] > e["seq"])
            nxt = next((k for s, k in after if rec["by_check"][k]["ok"] and (kind == "hold" or not k.startswith("refused"))), None)
            if nxt:
                hit = nxt
                break
    if hit:
        rows.append(f"{cell}\t{S}::{hit}")
# Two cells whose first check has nothing in its payload to move: cite a check that has.
rows = [r.replace("::indoor/modbus restart", "::indoor/tuya restart") if "1497 _write" in r else r for r in rows]
rows = [r.split("\t")[0] + "\ttests/guard_pins.py::#1913 GCHV writes" if "1497 _write" in r and "| idle" in r else r for r in rows]
# Cells only a suite script reaches in a pass (survey.py).
import json, os
if os.path.exists(os.path.dirname(OUT) + "/survey.json"):
    have = {r.split("\t")[0] for r in rows}
    for script, found in json.load(open(os.path.dirname(OUT) + "/survey.json")).items():
        for cell, chk in found.items():
            if cell not in have:
                have.add(cell); rows.append(f"{cell}\t{script}::{chk}"); print("from", script, cell)
open(OUT, "w").write("\n".join(rows) + "\n")
print("rows", len(rows), "of", len(cells), "unwitnessable states:", sorted({c.split("| ")[1] for c in cells} - {r.split("| ")[1].split("\t")[0] for r in rows}))
out = {}
for e in rec["writes"] + rec["holds"]:
    if e["pass"] is None:
        out[e["site"]] = out.get(e["site"], 0) + 1
print("outside passes", out)
