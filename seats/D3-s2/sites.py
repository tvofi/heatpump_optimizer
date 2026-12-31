#!/usr/bin/env python3
"""Metric: mutation sites of seat D3-s2's 18 files, with the ledger's recorded killer.

Run:      PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/sites.py
Expected: RESULT sites=1383 (exact)
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.  Machine: 4-core cloud container.
"""
import collections
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / "tests"))
import mutation_table as mt  # noqa: E402

STEMS = ("sensor binary_sensor climate switch button entity store ledger snapshots payload "
         "inputs topology entry_config diagnostics accuracy services const __init__").split()
PRE = "custom_components/heatpump_optimizer/"


def load():
    """Every site of the seat, each with `key`, `recorded` (killer or None) and `triage`."""
    budgets = mt.load_budgets()
    want = {PRE + s + ".py" for s in STEMS}
    out = []
    for site in mt.inventory():
        if site["file"] not in want:
            continue
        key = mt.ledger_key(site)
        killed = budgets.get("killed_by", {}).get(key)
        tri = budgets.get("survivor_triage", {}).get(key)
        out.append(dict(site, key=key, recorded=(killed or {}).get("killed_by"), triage=tri))
    return out


if __name__ == "__main__":
    rows = load()
    print("RESULT sites=%d count" % len(rows))
    for who, n in collections.Counter(str(r["recorded"]) for r in rows).most_common():
        print("RESULT recorded[%s]=%d count" % (who, n))
    tri = collections.Counter((r["triage"] or {}).get("verdict") for r in rows)
    print("triage", dict(tri))
    for r in rows:
        if not r["recorded"]:
            print("UNKILLED", r["key"], "L%d" % r["line"], (r["triage"] or {}).get("verdict"))
