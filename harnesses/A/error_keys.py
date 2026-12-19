"""D4-k2 A / F3: every error key a config-flow or options page re-renders has a
string in that flow's error table in strings.json and in every translations/*.json.

Measures: config_entries.ConfigFlow.async_show_form (the stub base of both flows) is wrapped to record the
(flow, step, field, code) of every re-render with errors. Every options page
(rendered plain and with tests/golden/config_flow.json's converged seed) and
every initial numeric/text page is then fuzzed one field at a time:
numbers at min, max and 0; text fields at "zz", "", "25:00-26:00" and
"06:00-06:05"; booleans flipped; each select option; entity pickers at a
synthetic id. Codes are counted distinct; ``missing`` counts (flow, code) pairs
with no string in strings.json or any translation.

Count's key: the error codes the production steps hand to async_show_form.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/error_keys.py
      ... --perturb-drop-string <code>   (deletes that code from the loaded
      strings/translations tables in memory; missing must rise by >=1)
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
      ... --perturb-reword <code>   (appends " Keep it between {min} and {max}."
      to that code's strings.json text in memory: number_field_codes_without_range
      must fall by 1)
Content arm (F3 "naming ... an accepted value or range"): a code re-rendered
on a NumberSelector field whose strings.json text holds no digit and no
{placeholder}. Expected at baseline: missing=0, number_field_codes_without_range=6.
RESULT lines: submits, distinct_codes, missing, number_field_codes_without_range, thread_factor, load1, swapins.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _drive import *  # noqa: E402,F403
from homeassistant import config_entries  # noqa: E402

SEED = json.load(open("tests/golden/config_flow.json"))["_seed"]
LANGS = sorted(f[:-5] for f in os.listdir("custom_components/heatpump_optimizer/translations") if f.endswith(".json"))
CATALOGUES = {"strings": STRINGS, **{l: json.load(open(f"custom_components/heatpump_optimizer/translations/{l}.json")) for l in LANGS}}
CONFIG_PAGES = ("user", "temperature", "building_describe", "building_extras", "thermal", "zones", "dhw", "weather_sensitivity", "quick_setup")
SEEN = set()

def _install_recorder():
    base = config_entries.ConfigFlow  # OptionsFlow subclasses it in tests/hastub
    real = base.async_show_form

    def show(self, *a, **k):
        errs = k.get("errors") or {}
        tag = "options" if isinstance(self, OPTIONS_FLOW) else "config"
        for fld, code in errs.items():
            SEEN.add((tag, k.get("step_id"), fld, code))
        return real(self, *a, **k)

    base.async_show_form = show


def values_for(key, val):
    k = kind(val)
    if k == "NumberSelector":
        c = val.config
        return [c.get("min", 0), c.get("max", 100), 0]
    if k == "TextSelector" or val is str:
        return ["zz", "", "25:00-26:00", "06:00-06:05", "0,0,0\n1,2"]
    if k in ("BooleanSelector", "bool") or val is bool:
        return [True, False]
    if k == "SelectSelector":
        opts = val.config.get("options") or []
        return [o["value"] if isinstance(o, dict) else o for o in opts][:12]
    if k == "EntitySelector":
        return [f"sensor.synthetic_{key}"]
    return []


RANGE_TEXT = re.compile(r"\d|\{\w+\}")
KINDS = {}


def main(drop=None, reword=None):
    if reword:
        for fl in ("config", "options"):
            if reword in STRINGS[fl]["error"]:
                STRINGS[fl]["error"][reword] += " Keep it between {min} and {max}."
    if drop:
        for cat in CATALOGUES.values():
            for fl in ("config", "options"):
                cat[fl]["error"].pop(drop, None)
    _install_recorder()
    t0, c0 = time.time(), time.process_time()
    submits = 0
    pages = [("config", s, None) for s in CONFIG_PAGES] + [
        ("options", p.step, o) for o in ({}, SEED) for p in cf._OPTION_PAGES]
    for tag, step, opts in pages:
        fl = new_config() if tag == "config" else new_options(opts)
        try:
            schema = run(getattr(fl, f"async_step_{step}")(None)).get("data_schema")
        except Exception as exc:
            print(f"  not rendered {tag}/{step}: {type(exc).__name__}")
            continue
        for _s, key, _m, val in fields(schema):
            KINDS.setdefault((tag, step), {})[key] = kind(val)
            for v in values_for(key, val):
                fl = new_config() if tag == "config" else new_options(opts)
                try:
                    submit(fl, step, {key: v}, schema=schema)
                except Exception as exc:
                    print(f"  raised {tag}/{step} {key}={v!r}: {type(exc).__name__}: {str(exc)[:80]}")
                submits += 1
    codes = {(t, c) for t, _s, _f, c in SEEN}
    missing = []
    for t, c in sorted(codes):
        absent = [name for name, cat in CATALOGUES.items() if c not in cat[t].get("error", {})]
        if absent:
            missing.append((t, c, absent))
            print(f"  MISSING {t} error {c!r} in {absent}")
    for t, c in sorted(codes):
        print(f"  code {t}:{c}")
    # F3 content arm: a code re-rendered on a NUMBER field whose English
    # string carries no figure and no {placeholder} names no accepted value
    # or range for that number.
    no_range = set()
    for t, step, fld, c in sorted(SEEN):
        if KINDS.get((t, step), {}).get(fld) != "NumberSelector":
            continue
        text = STRINGS[t]["error"].get(c, "")
        if not RANGE_TEXT.search(text):
            if (t, c) not in no_range:
                print(f"  NO RANGE {t}:{c} (on {step}/{fld}): {text!r}")
            no_range.add((t, c))
    no_range_codes = {c for _t, c in no_range}
    print(f"RESULT submits={submits} count")
    print(f"RESULT distinct_codes={len(codes)} count")
    print(f"RESULT missing={len(missing)} count")
    print(f"RESULT number_field_codes_without_range={len(no_range_codes)} count")
    footer(t0, c0)


if __name__ == "__main__":
    reword = sys.argv[sys.argv.index("--perturb-reword") + 1] if "--perturb-reword" in sys.argv else None
    drop = sys.argv[sys.argv.index("--perturb-drop-string") + 1] if "--perturb-drop-string" in sys.argv else None
    main(drop, reword)
