"""D4-s2: where a refusal or the card sends the user, against the places that exist.

METRIC: (error, language) texts that name a page or a control to go to, where no page title, menu label, field label or
  option label of that language's config and options flow contains the name; and card Configure paths whose steps are no menu label.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/places.py
EXPECTED: the RESULT lines in REPORT.md, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: config_flow:HeatPumpOptimizerOptionsFlow._page (the errors are raised through it), www/heatpump-optimizer-card.js:STRINGS
PERTURBATION: --perturb writes the real page title into the English frequency error -> dead_places drops by one.
"""
import pathlib, re, subprocess, json, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig
from rig import T, LANGS
if "--perturb" in sys.argv:
    e = T["en"]["options"]["error"]; e["freq_control_needs_modulating"] = e["freq_control_needs_modulating"].replace(
        "House and heating system", T["en"]["options"]["step"]["thermal_model"]["title"])
#: the place each text names, as that language writes it (read from the text; asserted to be in it)
PLACES = {
 "freq_control_needs_modulating": {"en": "House and heating system", "sv": "husets och värmesystemets inställningar", "da": "husets og varmesystemets indstillinger",
   "nb": "innstillingene for hus og varmesystem", "fi": "talon ja lämmitysjärjestelmän asetuksissa", "de": "Einstellungen zu Haus und Heizsystem"},
}
def names(lang):
    out = set()
    def walk(n):
        for k, v in n.items():
            if isinstance(v, dict): walk(v)
            elif k in ("title", "name"): out.add(v)
    for part in ("config", "options"):
        for p in T[lang][part]["step"].values():
            out.add(p.get("title", "")); out |= set((p.get("menu_options") or {}).values())
            for b in [p, *p.get("sections", {}).values()]:
                out |= set(b.get("data", {}).values()); out.add(b.get("name", ""))
    for s in T[lang]["selector"].values(): out |= set(s.get("options", {}).values())
    return {o.lower() for o in out if o}
dead = 0
for key, by in PLACES.items():
    for lang, place in by.items():
        text = T[lang]["options"]["error"][key]
        if place not in text: print("MOVED", key, lang); continue
        hit = any(place.lower() in n for n in names(lang))
        # a prose wording counts as found when a page title carries both of its nouns
        dead += not hit; print("PLACE", key, lang, repr(place), "exists" if hit else "NO SUCH PAGE; the setting is on",
                               "" if hit else repr(T[lang]["options"]["step"]["thermal_model"]["title"]))
# the errors themselves, raised through the page
def raised(step, conf, ans):
    f = rig.options_flow({**rig.BASE, **conf}); r = rig.run(getattr(f, f"async_step_{step}")(ans)); return r.get("errors") or {}
print("RAISED", raised("entities_metering", {"compressor_modulation": "on_off", "compressor_freq_entity": "number.f"}, {"compressor_freq_entity": "number.f", "freq_control_mode": "control"}))
from heatpump_optimizer import hybrid_source as hy, topology
layout_labels = 0
for code in ("hybrid_two_tank", "hybrid_direct_slab", "hybrid_slab_shunt"):
    text = T["en"]["options"]["error"][code]
    named = "single-tank valve layout" in text
    offered = any("layout" in n for n in names("en"))
    layout_labels += named and not offered
    print("LAYOUT", code, "names 'single-tank valve layout':", named, "| any label in the options flow with 'layout':", offered)
fields = {k for f in rig.option_pages(rig.FULL).values() for _g, k, _m, _w in rig.leaves(rig.sch(f))}
print("LAYOUT fields in the options flow holding a layout:", sorted(k for k in fields if "layout" in k))
# the card's Configure paths
js = (rig.CC / "www/heatpump-optimizer-card.js").read_text()
paths = bad = 0
for lang in LANGS:
    labels = names(lang)
    m = re.search(rf"^\s*{lang}: \{{$", js, re.M)
    block = js[m.start():] if m else ""
    for key in ("advisor.step_tuning", "advisor.step_building", "advisor.step_grid", "advisor.step_metering", "setup.page_find_setting",
                "setup.page_entities", "setup.page_entities_pump", "setup.page_building", "setup.page_hot_water_tank"):
        q = re.search(rf'"{re.escape(key)}":\s*((?:"(?:[^"\\]|\\.)*"\s*\+?\s*)+)', block)
        if not q: print("CARD-MISSING", lang, key); bad += 1; paths += 1; continue
        text = "".join(json.loads(s) for s in re.findall(r'"(?:[^"\\]|\\.)*"', q.group(1)))
        for hop in re.split(r"\s*→\s*", text)[1 if "→" in text else 0:]:
            for part in ([hop] if hop.lower() in labels else re.split(r",\s", hop, maxsplit=1)):
                part = re.sub(r"^(then|sedan|derefter|deretter|sitten|dann|danach)\s+", "", part.strip()).strip()
                paths += 1
                if part.lower() not in labels: bad += 1; print("CARD-DEAD", lang, key, repr(part))
print(f"RESULT dead_places={dead}/{sum(len(v) for v in PLACES.values())} count")
print(f"RESULT layout_errors_without_control={layout_labels}/3 count")
print(f"RESULT card_path_steps={paths} count")
print(f"RESULT card_path_steps_dead={bad} count")
rig.tail()
