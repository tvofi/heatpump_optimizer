"""Every option field of fi.json against the row production builds it from: unit, on/off default, optional marker.

Metric: contradictions between fi.json's text at options.step.<page>...<key> and config_flow._OPTION_FIELDS' row for <key>.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s10/fields.py
Hooks custom_components.heatpump_optimizer.config_flow:_OPTION_FIELDS (selector units, defaults).
"""
import os
for _k in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"): os.environ.setdefault(f"{_k}_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import re, sys
sys.path[:0] = [".", "dev/audit/rounds/round12/D6/s10"]
import pairs
from custom_components.heatpump_optimizer import config_flow as cf

def table():
    out = {}
    for r in cf._OPTION_FIELDS:
        sel = r.widget if hasattr(r, "widget") else r[3]
        out[(r[0], r[1])] = (r[2], sel)
    return out

def unit_of(sel):
    c = getattr(sel, "config", None)
    try: return (c or {}).get("unit_of_measurement")
    except AttributeError: return None

UNIT = re.compile(r"\(((?:°C|K|kWh?|W|h|d|L|l|min|vrk|tuntia|litraa|minuuttia|päivää|%|m²|m³|A|Hz)[^(), ]*)\)\s*$")
NORM = {"tuntia": "h", "vrk": "d", "l": "L", "litraa": "L", "minuuttia": "min", "päivää": "days"}

def contradictions(fi=None):
    t, bad, n, tops = table(), [], 0, set()
    for uid, p, en, f in pairs.rows(fi):
        if p[0] != "options" or p[1] != "step": continue
        row = t.get((p[2], p[-1]))
        if row is None:
            if p[-2] in ("data", "data_description"): tops.add((p[2], p[-1]))
            continue
        default, sel = row
        if p[-2] == "data":
            n += 1
            m, u = UNIT.search(f), unit_of(sel)
            if m and u and NORM.get(m[1], m[1]) != NORM.get(u, u): bad.append((uid, ".".join(p), f, f"selector unit {u}"))
        if p[-2] == "data_description":
            n += 1
            if re.match(r"(Oletuksena (pois|ei käytössä))", f) and isinstance(default, bool) and default: bad.append((uid, ".".join(p), f, "default True"))
            if re.match(r"(Oletuksena (päällä|käytössä))", f) and isinstance(default, bool) and not default: bad.append((uid, ".".join(p), f, "default False"))
    return bad, n, tops

if __name__ == "__main__":
    bad, n, tops = contradictions()
    print(f"RESULT field_text_contradictions={len(bad)} units"); print(f"RESULT field_units={n} units")
    for b in bad: print("  ", *b, sep="\t")
    if "-v" in sys.argv: print(sorted(tops))
