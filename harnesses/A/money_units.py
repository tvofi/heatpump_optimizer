"""D4-k2 A / F3+I2 seam: money-denominated number fields that skip the currency helper.

Measures: over every number field rendered on every options page and on the
config flow's numeric pages, the money-labelled fields (English label matches
MONEY_LABEL) whose selector maximum does NOT scale with the figure currency
and whose unit names no currency. Rendered twice, hass.config.currency = SEK
and = HUF (money_scale 50); a field built by config_flow:_money scales and
carries "<CUR>..." as its unit.

Count's key: the NumberSelector config each page's data_schema delivers
(max and unit_of_measurement), never the label alone; the label only selects
which fields are money fields.
Probe: at HUF, each money field is submitted at 0.5 x SEK-max x 50 through the
page's own data_schema then its step (tests/hastub NumberSelector enforces
range like HA); refused_at_huf counts the ones the page refuses.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/money_units.py
Optional arg --perturb-route-pv rebuilds pv_export_price through _money (the
fix for one seam, in memory; unscaled_money_fields must fall by 1).
Optional arg --perturb-scale1 patches config_flow.money_scale -> 1 (every
field stops scaling; unscaled_money_fields must rise to money_fields).
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
Expected at baseline: money_fields=11 unscaled_money_fields=4 refused_at_huf=4 refused_at_sek_null=0 (+-0, counts).
RESULT lines: money_fields, unscaled_money_fields, refused_at_huf, refused_at_sek_null, thread_factor, load1, swapins.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _drive import *  # noqa: E402,F403
import re  # noqa: E402
from unittest import mock  # noqa: E402

# A money label: a cost, fee, surcharge, compensation, a charge per unit, or a
# price (singular). "prices" (plural) is the weights' and risk's wording, not
# an amount, and "Price scale factor" is a ratio: both are excluded.
MONEY_LABEL = re.compile(r"\bcost\b|\bfee\b|surcharge|compensation|\bcharge per\b|\bprice\b(?! scale)", re.I)
CONFIG_PAGES = ("temperature", "building_extras", "thermal", "zones", "dhw", "weather_sensitivity", "building_describe", "quick_setup")


def label(flow_tag, step, section, key):
    st = STRINGS[flow_tag]["step"].get(step, {})
    blk = st["sections"][section] if section and section in (st.get("sections") or {}) else st
    return (blk.get("data") or {}).get(key) or ""


#: tests/golden/config_flow.json's converged seed (every entity picker set,
#: every boolean on), so the gated blocks render too (the wood price, ...).
SEED = json.load(open("tests/golden/config_flow.json"))["_seed"]


def render_all(currency):
    out = {}
    pages = [("config", s, None) for s in CONFIG_PAGES] + [
        ("options", p.step, opts) for opts in ({}, SEED) for p in cf._OPTION_PAGES]
    for tag, step, opts in pages:
        fl = new_config() if tag == "config" else new_options(opts)
        fl.hass.config.currency = currency
        res = run(getattr(fl, f"async_step_{step}")(None))
        for sec, key, marker, val in fields(res.get("data_schema")):
            if kind(val) == "NumberSelector":
                out[(tag, step, key)] = (sec, dict(val.config))
    return out


def main():
    t0, c0 = time.time(), time.process_time()
    sek, huf = render_all("SEK"), render_all("HUF")
    money, unscaled, refused, refused_sek = [], [], [], []
    for (tag, step, key), (sec, cfg) in sorted(sek.items()):
        lab = label(tag, step, sec, key)
        if not MONEY_LABEL.search(lab):
            continue
        money.append((tag, step, key))
        hcfg = huf[(tag, step, key)][1]
        unit = str(hcfg.get("unit_of_measurement") or "")
        scales = hcfg.get("max") != cfg.get("max") and "HUF" in unit
        if not scales:
            unscaled.append((tag, step, key, lab, cfg.get("max"), hcfg.get("max"), unit or None))
            print(f"  unscaled: {tag}/{step}/{key} label={lab!r} max SEK={cfg.get('max')} HUF={hcfg.get('max')} unit={unit or None}")
        else:
            print(f"  scaled:   {tag}/{step}/{key} label={lab!r} max SEK={cfg.get('max')} HUF={hcfg.get('max')} unit={unit}")
        # Null control: the same probe without the currency factor, at SEK,
        # where money_scale is 1 and every field's range is SEK-sized.
        flc = new_config() if tag == "config" else new_options(SEED)
        if submit(flc, step, {key: 0.5 * float(cfg.get("max"))})[0] == "schema":
            refused_sek.append((tag, step, key))
        probe = 0.5 * float(cfg.get("max")) * 50
        fl = new_config() if tag == "config" else new_options(SEED)
        fl.hass.config.currency = "HUF"
        outcome = submit(fl, step, {key: probe})
        if outcome[0] == "schema":
            refused.append((tag, step, key, probe))
            print(f"    HUF probe {probe:g} refused by the page: {outcome[1]}")
    print(f"RESULT money_fields={len(money)} count")
    print(f"RESULT unscaled_money_fields={len(unscaled)} count")
    print(f"RESULT refused_at_huf={len(refused)} count")
    print(f"RESULT refused_at_sek_null={len(refused_sek)} count")
    footer(t0, c0)


def _route_pv_export_through_money():
    """The fix for one seam, in memory: pv_export_price built by _money."""
    fields_ = tuple(
        f._replace(widget=cf._ByHass(lambda hass, cur: cf._money(10, 0.01, hass, cur, "/kWh")))
        if f.key == "pv_export_price" else f
        for f in cf._OPTION_FIELDS
    )
    return mock.patch.object(cf, "_OPTION_FIELDS", fields_)


if __name__ == "__main__":
    if "--perturb-route-pv" in sys.argv:
        with _route_pv_export_through_money():
            main()
    elif "--perturb-scale1" in sys.argv:
        with mock.patch.object(cf, "money_scale", lambda currency: 1):
            main()
    else:
        main()
