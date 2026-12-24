"""D4-k2 A / I1: related fields split by unrelated ones, config-flow wizard pages
and the options page sections.

Measures (arm W, the wizard): on every initial config-flow form page, each
field is labelled with the options-flow group that same key renders in
(options page + section(), from the options flow rendered with
tests/golden/config_flow.json's converged seed). A group is SPLIT on a wizard
page when its members there are not contiguous. split_groups counts them
over all wizard pages; the related pairs split are printed.
Arm S (an options section): within one options section, the keys holding the
token "freq" (the compressor-frequency family: entity, sensor, mode, range)
are contiguous; freq_split_sections counts sections where they are not.

Count's key: the order of the data_schema each page delivers (sections
flattened), labelled by the options flow's own rendered grouping.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/wizard_grouping.py
      ... --perturb-wizard-order  (config_flow._wizard_fields emits its keys in
      _OPTION_FIELDS row order; split_groups must fall to 0, freq unchanged)
      ... --perturb-freq-rows     (the entities_metering frequency rows of
      config_flow._OPTION_FIELDS moved ahead of the flow-meter rows;
      freq_split_sections must fall to 0, split_groups unchanged)
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
Expected at baseline: wizard_pages=10 split_groups=4 freq_split_sections=1.
RESULT lines: wizard_pages, wizard_fields, split_groups, freq_split_sections,
thread_factor, load1, swapins.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _drive import *  # noqa: E402,F403
from unittest import mock  # noqa: E402

SEED = json.load(open("tests/golden/config_flow.json"))["_seed"]
WIZARD_FORMS = ("user", "user_sensors", "quick_setup", "temperature", "building_describe",
                "building_extras", "thermal", "zones", "dhw", "weather_sensitivity")


def options_home():
    home = {}
    for page in cf._OPTION_PAGES:
        fl = new_options(SEED)
        res = run(getattr(fl, f"async_step_{page.step}")(None))
        for sec, key, _m, _v in fields(res.get("data_schema")):
            if key != "after_save":
                home.setdefault(key, (page.step, sec))
    return home


def main():
    t0, c0 = time.time(), time.process_time()
    home = options_home()
    split = 0
    nfields = 0
    for step in WIZARD_FORMS:
        fl = new_config()
        seq = [(k, home.get(k)) for _s, k, _m, _v in fields(run(getattr(fl, f"async_step_{step}")(None)).get("data_schema"))]
        nfields += len(seq)
        groups = {}
        for i, (k, g) in enumerate(seq):
            if g is not None and g[0] != step:
                groups.setdefault(g, []).append(i)
        for g, idx in groups.items():
            if idx[-1] - idx[0] + 1 != len(idx):
                split += 1
                between = [seq[j][0] for j in range(idx[0], idx[-1] + 1) if j not in idx]
                members = [seq[j][0] for j in idx]
                print(f"  SPLIT {step}: group {g[0]}/{g[1]} {members} interrupted by {between}")
        print(f"  page {step}: {len(seq)} fields")
    freq_split = 0
    for page in cf._OPTION_PAGES:
        fl = new_options(SEED)
        flat = fields(run(getattr(fl, f"async_step_{page.step}")(None)).get("data_schema"))
        bysec = {}
        for sec, key, _m, _v in flat:
            bysec.setdefault(sec, []).append(key)
        for sec, keys in bysec.items():
            idx = [i for i, k in enumerate(keys) if "freq" in k]
            if idx and idx[-1] - idx[0] + 1 != len(idx):
                freq_split += 1
                print(f"  FREQ SPLIT options/{page.step}/{sec}: {keys[idx[0]:idx[-1] + 1]}")
    print(f"RESULT wizard_pages={len(WIZARD_FORMS)} count")
    print(f"RESULT wizard_fields={nfields} count")
    print(f"RESULT split_groups={split} count")
    print(f"RESULT freq_split_sections={freq_split} count")
    footer(t0, c0)


def _wizard_order():
    rank = {f.key: i for i, f in enumerate(cf._OPTION_FIELDS)}
    real = cf._wizard_fields

    def ordered(marker, defaults):
        return real(marker, dict(sorted(defaults.items(), key=lambda kv: rank.get(kv[0], -1))))

    return mock.patch.object(cf, "_wizard_fields", ordered)


def _freq_rows_together():
    rows = list(cf._OPTION_FIELDS)
    freq = [f for f in rows if f.step == "entities_metering" and "freq" in f.key]
    rest = [f for f in rows if f not in freq]
    at = next(i for i, f in enumerate(rest) if f.step == "entities_metering" and f.group == "compressor")
    reordered = tuple(rest[:at] + freq + rest[at:])
    return mock.patch.object(cf, "_OPTION_FIELDS", reordered)


if __name__ == "__main__":
    import contextlib
    with contextlib.ExitStack() as stack:
        if "--perturb-wizard-order" in sys.argv:
            stack.enter_context(_wizard_order())
        if "--perturb-freq-rows" in sys.argv:
            stack.enter_context(_freq_rows_together())
        main()
