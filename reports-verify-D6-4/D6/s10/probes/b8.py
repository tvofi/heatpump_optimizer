"""Every field whose Finnish help opens with "Valinnainen." (Optional.) is not required by its page's registry row."""
import json
from probelib import check
from text_ledger import units_of
from custom_components.heatpump_optimizer import config_flow as cf

P = "custom_components/heatpump_optimizer/translations/fi.json"
RAW = open(P, encoding="utf-8").read()
REQ = {(r.step, r.key): bool(r.required) for r in (*cf._OPTION_FIELDS, *cf._SETUP_FIELDS)}
ids = [u[0] for u in units_of(P, RAW, "D6")]


def walk(d, p=()):
    for k, v in d.items():
        if isinstance(v, dict): yield from walk(v, p + (k,))
        elif isinstance(v, str): yield p + (k,), v


from text_ledger import sentences
n = 0
for path, v in walk(json.loads(RAW)):
    for s in sentences(v):
        uid = ids[n].replace("custom_components/heatpump_optimizer/", ""); n += 1
        if s.strip() == "Valinnainen." and "data_description" in path and path[1] == "step":
            step, key = path[2], path[-1]
            rows = [REQ[k] for k in REQ if k[1] == key]
            if rows: check(uid, f"{step}.{key} is optional", lambda rows=rows: not any(rows), kind="value")
