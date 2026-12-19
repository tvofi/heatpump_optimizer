"""D4-k2 A coverage and per-page scoring: every step of both flows.

Enumerator (the universe, one item per line):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/pages.py --list
which prints "<flow>/<step>" for every async_step_* attribute of
HeatPumpOptimizerConfigFlow and HeatPumpOptimizerOptionsFlow.

Measures, for every item: whether it renders through tests/hastub (form, menu,
abort, redirect), its field count (sections flattened), required fields,
required free values with no default (not a picker), number fields with no
unit_of_measurement, and fields whose label or data_description is absent
in strings.json or in any translations/*.json (F4). Reauth and reconfigure
run against an entry added to FakeHass.config_entries; options pages render
both plain and with tests/golden/config_flow.json's converged seed, and the
larger field count is reported.

Count's key: the data_schema/menu each step method returns.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/pages.py
      ... --perturb-drop-description <key>  (removes that key's
      data_description from the loaded en translation; f4_missing must rise)
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
RESULT lines: universe, examined, not_reached, form_pages, menu_pages,
fields_total, required_free_no_default, numbers_without_unit, f4_missing,
thread_factor, load1, swapins.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _drive import *  # noqa: E402,F403

SEED = json.load(open("tests/golden/config_flow.json"))["_seed"]
LANGS = sorted(f[:-5] for f in os.listdir("custom_components/heatpump_optimizer/translations") if f.endswith(".json"))
CATS = {"strings": STRINGS, **{l: json.load(open(f"custom_components/heatpump_optimizer/translations/{l}.json")) for l in LANGS}}
PICKERS = {"EntitySelector", "DeviceSelector", "AreaSelector", "LocationSelector"}


def texts(cat, tag, step, sec, key):
    st = cat[tag]["step"].get(step, {})
    blk = st["sections"][sec] if sec and sec in (st.get("sections") or {}) else st
    return (blk.get("data") or {}).get(key), (blk.get("data_description") or {}).get(key)


def render(tag, step, opts):
    if tag == "config":
        fl = new_config()
        if step in ("reauth", "reauth_confirm", "reconfigure"):
            entry = FakeEntry(data=dict(ENTRY_DATA))
            entry.domain = cf.DOMAIN
            fl.hass.config_entries.entries.append(entry)
            fl._reauth_entry = entry
        return run(getattr(fl, f"async_step_{step}")(None))
    return run(getattr(new_options(opts), f"async_step_{step}")(None))


def main():
    t0, c0 = time.time(), time.process_time()
    uni = universe()
    examined, not_reached = [], []
    forms = menus = total = free = nounit = f4 = 0
    for tag, step in uni:
        best = None
        for opts in ({}, SEED) if tag == "options" else (None,):
            try:
                res = render(tag, step, opts)
            except Exception as exc:
                best = best or ("raised", f"{type(exc).__name__}: {str(exc)[:70]}")
                continue
            if best is None or best[0] != "ok" or len(fields(res.get("data_schema"))) > len(fields(best[1].get("data_schema"))):
                best = ("ok", res)
        if best[0] != "ok":
            not_reached.append((tag, step, best[1]))
            print(f"  {tag}/{step}: NOT RENDERED ({best[1]})")
            continue
        res = best[1]
        examined.append((tag, step))
        shown = res.get("step_id") or step
        if res.get("type") == "menu":
            menus += 1
            print(f"  {tag}/{step}: menu {list(res['menu_options'])}")
            continue
        if res.get("type") != "form":
            print(f"  {tag}/{step}: {res.get('type')} {res.get('reason', '')}")
            continue
        forms += 1
        fs = fields(res.get("data_schema"))
        total += len(fs)
        req = [k for _s, k, m, v in fs if is_required(m)]
        page_free = [k for _s, k, m, v in fs if is_required(m) and default_of(m) in (None, "") and kind(v) not in PICKERS]
        page_nounit = [k for _s, k, m, v in fs if kind(v) == "NumberSelector" and not v.config.get("unit_of_measurement")]
        page_f4 = []
        for sec, k, _m, _v in fs:
            for name, cat in CATS.items():
                lab, desc = texts(cat, tag, shown, sec, k)
                if not lab or not desc:
                    page_f4.append((k, name, "label" if not lab else "description"))
        free += len(page_free)
        nounit += len(page_nounit)
        f4 += len(page_f4)
        tail = f" -> step_id {shown}" if shown != step else ""
        print(f"  {tag}/{step}{tail}: form fields={len(fs)} required={len(req)} free_no_default={page_free} no_unit={len(page_nounit)} f4_missing={page_f4[:4]}")
    print(f"RESULT universe={len(uni)} count")
    print(f"RESULT examined={len(examined)} count")
    print(f"RESULT not_reached={len(not_reached)} count")
    print(f"RESULT form_pages={forms} count")
    print(f"RESULT menu_pages={menus} count")
    print(f"RESULT fields_total={total} count")
    print(f"RESULT required_free_no_default={free} count")
    print(f"RESULT numbers_without_unit={nounit} count")
    print(f"RESULT f4_missing={f4} count")
    footer(t0, c0)


if __name__ == "__main__":
    if "--list" in sys.argv:
        for tag, step in universe():
            print(f"{tag}/{step}")
        sys.exit(0)
    if "--perturb-drop-description" in sys.argv:
        key = sys.argv[sys.argv.index("--perturb-drop-description") + 1]
        for fl in ("config", "options"):
            for st in CATS["en"][fl]["step"].values():
                for blk in [st] + list((st.get("sections") or {}).values()):
                    (blk.get("data_description") or {}).pop(key, None)
    main()
