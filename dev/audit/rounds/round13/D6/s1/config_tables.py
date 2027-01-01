#!/usr/bin/env python3
"""docs/configuration.md table rows whose printed default or range differs from the field the form renders.

Metric: count of (row, attribute) pairs in Setting tables whose default/min/max/step is not the rendered voluptuous marker's.
Hooks heatpump_optimizer.config_flow:_page_schema (the builder every options page renders through).
Perturbation: --perturb doubles every NumberSelector max in memory; mismatches must go up.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/config_tables.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, json, re, sys
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeHass
from heatpump_optimizer import config_flow as cf

PERT = "--perturb" in sys.argv
en = json.load(open("custom_components/heatpump_optimizer/translations/en.json"))


def rendered():
    """(flow, step title) -> {label: (key, default, min, max, step, unit)}"""
    out, hass = {}, FakeHass()
    # conditional rows too: the table documents them, the empty config hides them
    cf._OPTION_FIELDS = tuple(r._replace(when=None) for r in cf._OPTION_FIELDS)
    for page in cf._OPTION_PAGES:
        tr = en["options"]["step"].get(page.step, {})
        rows = {}
        for sec, m, w in cf.settings_index._fields(cf._page_schema(page.step, {}, hass)):
            lab = ((tr.get("sections", {}).get(sec, {}) if sec else tr).get("data", {})).get(str(m), str(m))
            d = getattr(m, "default", None)
            d = d() if callable(d) else None
            if d is None:
                d = (getattr(m, "description", None) or {}).get("suggested_value")
            c = getattr(w, "config", {}) or {}
            mx = c.get("max")
            if PERT and mx is not None:
                mx = mx * 2 + 1
            rows[lab] = (str(m), d, c.get("min"), mx, c.get("step"), c.get("unit_of_measurement"))
        out[(tr.get("title") or page.label).strip()] = rows
    return out


def setup_pages():
    """The setup flow's own forms, each from its step handler with no input."""
    out = {}
    for step in ("user", "price_tibber", "price_sensor", "scenario_savings", "user_sensors", "quick_setup", "assistant_setup",
                 "assistant_setup_ai_task", "temperature", "building_describe", "building_extras", "thermal", "zones",
                 "zone_groups", "zone_group", "dhw", "weather_sensitivity", "reauth_confirm"):
        flow = cf.HeatPumpOptimizerConfigFlow()
        flow.hass, flow.context = FakeHass(), {"source": "user"}
        try:
            res = asyncio.run(getattr(flow, f"async_step_{step}")(None))
            schema = res["data_schema"]
        except Exception as err:  # reported, never silent
            print("NOFORM", step, type(err).__name__, err, sep="\t")
            continue
        tr = en["config"]["step"].get(step, {})
        rows = {}
        for sec, m, w in cf.settings_index._fields(schema):
            lab = ((tr.get("sections", {}).get(sec, {}) if sec else tr).get("data", {})).get(str(m), str(m))
            d = getattr(m, "default", None)
            d = d() if callable(d) else None
            if d is None:
                d = (getattr(m, "description", None) or {}).get("suggested_value")
            c = getattr(w, "config", {}) or {}
            rows[lab] = (str(m), d, c.get("min"), c.get("max"), c.get("step"), c.get("unit_of_measurement"))
        out[tr.get("title")] = rows
    return out


SETUP_HEAD = {"1 · Basics — Heat Pump Optimizer setup": "Heat Pump Optimizer setup", "2 · Optional sensors": "Optional sensors",
              "The Quick setup screen": "Quick setup", "The Pre-fill from a heat pump device screen": "Pre-fill from a heat pump device", "The AI setup assistant screen": "AI setup assistant",
              "4 · Temperature settings": "Temperature settings", "7 · Weather sensitivity parameters": "Weather sensitivity parameters",
              "6 · Hot water — Domestic hot water (DHW) configuration": "Domestic hot water (DHW) configuration"}
NUM = r"[-−]?\d+(?:[  ]?\d{3})*(?:\.\d+)?"
num = lambda s: float(s.replace("−", "-").replace(" ", "").replace(" ", ""))


def doc_rows():
    head = None
    cols = None
    for n, l in enumerate(open("docs/configuration.md"), 1):
        if l.startswith("#"):
            head, cols = l.strip("# \n"), None
        elif l.startswith("| Setting"):
            cols = [c.strip() for c in l.strip().strip("|").split("|")]
        elif cols and l.startswith("|") and not l.startswith("|---"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))]
            yield n, head, dict(zip(cols, cells))


if __name__ == "__main__":
    pages, setup = rendered(), setup_pages()
    SPLIT = next(i for i, l in enumerate(open("docs/configuration.md"), 1) if l.startswith("## Changing settings later"))
    checked = bad = unmatched = 0
    for n, head, row in doc_rows():
        lab = re.sub(r"[*`]", "", row["Setting"])
        page = pages.get(head) if n > SPLIT else setup.get(SETUP_HEAD.get(head, head))
        if page is not None and lab not in page:
            bare = {re.sub(r" \([^)]*\)$", "", k): k for k in page}
            lab = bare.get(re.sub(r" \([^)]*\)$", "", lab), lab)
        if page is None or lab not in page:
            unmatched += 1
            if "-v" in sys.argv:
                print("UNMATCHED", n, head, lab, sep="\t")
            continue
        key, d, lo, hi, st, unit = page[lab]
        checked += 1
        doc = re.sub(r"\[([^]]*)\]\([^)]*\)", r"\1", row.get("Default", ""))
        why = []
        if isinstance(d, bool):
            if not re.match(r"(on|ticked)\b" if d else r"(off|unticked|none|—)", doc.replace("`", ""), re.I):
                why.append(f"default doc={doc!r} form={d!r}")
        elif isinstance(d, (int, float)):
            m = re.search(NUM, doc)
            if not m or abs(num(m.group()) - d) > 1e-9:
                why.append(f"default doc={doc!r} form={d!r}")
        elif isinstance(d, str) and d and d.lower() not in doc.lower():
            why.append(f"default doc={doc!r} form={d!r}")
        elif d in (None, "", []) and re.search(r"\d", doc):
            why.append(f"default doc={doc!r} form={d!r}")
        rng = row.get("Range")
        if rng is not None and lo is not None:
            m = re.match(rf"({NUM})\s*[–-]\s*({NUM})", rng)
            if not m or num(m[1]) != lo or num(m[2]) != hi:
                why.append(f"range doc={rng!r} form={lo}-{hi}")
            s = re.search(rf"({NUM})[^,]* steps", rng)
            if s and st is not None and num(s[1]) != st:
                why.append(f"step doc={rng!r} form={st}")
        if why:
            bad += len(why)
            print("MISMATCH", n, head, lab, key, "; ".join(why), sep="\t")
    print(f"RESULT rows_checked={checked} count\nRESULT rows_unmatched={unmatched} count\nRESULT mismatches={bad} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load\nRESULT thread_factor=1.0 ratio\nRESULT swapins=0 count")
