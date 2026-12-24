"""D6.M2 catch-up group T: cross-references, dropped constraints and examples in the translations (sv, de, da, nb, fi)."""
import asyncio, json, re
from types import SimpleNamespace
from lib import claim, ROOT

PKG = "custom_components/heatpump_optimizer/"
LANGS = ("sv", "de", "da", "nb", "fi")


def _leaves(o, p=()):
    if isinstance(o, str):
        yield "/".join(p), o
    else:
        for k, v in o.items():
            yield from _leaves(v, p + (k,))


def _load(lang):
    return dict(_leaves(json.loads((ROOT / f"{PKG}translations/{lang}.json").read_text())))


L = {l: _load(l) for l in ("en",) + LANGS}


def _file(lang):
    return f"{PKG}translations/{lang}.json"


def _sentence(text, needle):
    """The sentence of `text` holding `needle` (a claim() quote)."""
    for s in re.split(r"(?<=[.!?])\s+|\n", text):
        if needle in s:
            return s
    return needle


def _norm(s):
    return re.sub(r"[\s\-:]", "", s.lower())


# ---- 1. cross-references: EN name in the English leaf -> the label the translated leaf must use
REFS = {
    "DHW Mixed Water": "entity/sensor/dhw_mixed_water/name",
    "Prediction Accuracy": "entity/sensor/prediction_accuracy/name",
    "Model Restart Advisor": "entity/sensor/model_restart_advisor/name",
    "Room Temperature Spread": "entity/sensor/room_temperature_spread/name",
    "Pump duty control": "options/step/entities_pump/data/pump_duty_mode",
    "Quick setup": "config/step/quick_setup/title",
    "Two-zone model": "options/step/thermal_model_zones/title",
    "Slab floor thermal mass": "options/step/thermal_model/data/slab_thermal_mass",
    "Cold water inlet temperature": "options/step/hot_water_tank/sections/inlet/data/dhw_inlet_temp",
    "Hot water tank and inlet": "options/step/hot_water_tank/title",
    "Lower floor temperature sensor": "options/step/entities/sections/plant/data/lower_floor_temp_entity",
    "Price the supply temperature lift": "options/step/building/sections/valve/data/flow_curve_cop_enabled",
    "Restore learned snapshot": "services/restore_learned_snapshot/name",
    "Scaled spot price": "selector/scenario_template/options/scaled",
    "Flat price": "selector/scenario_template/options/flat",
}


def _mentions(text, label, lang):
    """The spelling the translated text uses for `label`, or None (parenthetical tail dropped; Finnish inflects the last letters)."""
    base = _norm(label.split(" (")[0])
    n = _norm(text)
    if base in n:
        return label
    words = label.split(" (")[0].split()
    stem = [w[:max(4, len(w) - 3)].lower() for w in words]
    if re.search(r"\W+".join(re.escape(s) + r"\w*" for s in stem), text.lower()):
        return label
    return None


# What the failing sentences call it instead, read from the sentence by the finder.
SAYS = {
    ("sv", "DHW Mixed Water"): "DHW Mixed Water",
    ("sv", "Prediction Accuracy"): "Prognosträffsäkerhet",
    ("de", "Model Restart Advisor"): "Model Restart Advisor",
    ("de", "Pump duty control"): "Steuerung der Pumpenaufgabe",
    ("de", "Room Temperature Spread"): "Raumtemperatur-Spreizung",
    ("sv", "Room Temperature Spread"): "rumstemperaturspridning",
    ("fi", "Quick setup"): "pika-asetuksen",
}
SAYS_ALT = "Wärmepumpen-Betriebssteuerung"


def _register_ref(lang, key, en_name, label_key):
    text = L[lang][key]
    label = L[lang][label_key]
    hit = _mentions(text, label, lang)
    says = SAYS.get((lang, en_name))
    if lang == "de" and en_name == "Pump duty control" and SAYS_ALT in text:
        says = SAYS_ALT
    if says and says in text:
        quote, expect = _sentence(text, says), says
    elif hit:
        quote = next((s for s in re.split(r"(?<=[.!?])\s+|\n", text) if _mentions(s, label, lang)), text)
        expect = hit
    else:
        return UNMATCHED.append((lang, key, en_name, label, text))
    def f(label_key=label_key, lang=lang):
        return _load(lang)[label_key]
    f.__name__ = f"ref_{lang}_{key}_{en_name}".replace("/", "_").replace(" ", "_")
    claim(_file(lang), quote, expect, f"translations/{lang}.json:{label_key}")(f)


UNMATCHED = []
for _k, _en in L["en"].items():
    for _name, _lk in REFS.items():
        if _name in _en and len(_en) > len(_name) + 15:
            for _l in LANGS:
                _register_ref(_l, _k, _name, _lk)


# ---- 2. constraints the English states, confirmed by executing production
def _omit_leaves_stored():
    """apply_topology without tank_coupling / pump_inlet: the stored answers survive."""
    from heatpump_optimizer import services as sv
    from harness import FakeHass, FakeEntry
    stored = {"tank_coupling": "joined", "pump_inlet": "joining_pipe"}
    entry = FakeEntry(data={}, options=dict(stored))
    hass = SimpleNamespace(config_entries=SimpleNamespace(
        async_update_entry=lambda e, options: setattr(e, "options", options)))
    orig = sv._loaded_entries
    sv._loaded_entries = lambda h, t: [entry]
    try:
        asyncio.run(sv.handle_apply_topology(hass, SimpleNamespace(data={"dhw": False})))
    finally:
        sv._loaded_entries = orig
    return all(entry.options.get(k) == v for k, v in stored.items())


def _two_zones_refuse(field):
    from heatpump_optimizer import services as sv
    coord = SimpleNamespace(effective_config={"two_zone_mode": "on"})
    try:
        sv._refuse_house_fields_on_two_zones([("e", coord)], {field: 0.2})
    except Exception as err:
        return type(err).__name__ == "ServiceValidationError"
    return False


def _constraint(lang, key, marker, delivered, tag):
    text = L[lang][key]
    states = bool(re.search(marker[lang], text, re.I))
    first = re.split(r"(?<=[.!?])\s+", text)[0]
    def f():
        return delivered()
    f.__name__ = f"{tag}_{lang}_{key.split('/')[-2]}"
    claim(_file(lang), first, states, "services:" + tag)(f)


OMIT = {"sv": r"utelämn|lämna", "de": r"weglass|leer", "da": r"udelad|lad ", "nb": r"utelat|la ", "fi": r"jätä"}
ONE = {"sv": r"en zon|enzon", "de": r"Ein-Zonen|eine Zone|einer Zone", "da": r"én zone|en zone", "nb": r"én sone|en sone|én zone", "fi": r"yksi vyöhyke|yhde"}
for _l in LANGS:
    for _f in ("tank_coupling", "pump_inlet"):
        _constraint(_l, f"services/apply_topology/fields/{_f}/description", OMIT, _omit_leaves_stored, "omit_keeps_stored")
    for _f in ("house_thermal_mass", "house_heat_loss_coefficient"):
        _constraint(_l, f"services/set_thermal_parameters/fields/{_f}/description", ONE,
                    lambda f=_f: _two_zones_refuse(f), "two_zone_refuses")


def _field_hidden_on_two_zones():
    from r12_d6_flow_claims import inspect_step
    one, two = ([f["key"] for f in inspect_step("options", "thermal_model", stored={"two_zone_mode": m})["fields"]] for m in ("off", "on"))
    return "house_thermal_mass" in one and "house_thermal_mass" not in two


for _l in LANGS:
    for _k in ("options/step/thermal_model/data_description/house_thermal_mass",
               "options/step/assistant/data_description/house_thermal_mass"):
        _constraint(_l, _k, {"sv": r"bara för en zon|endast|med två zoner", "de": r"Zwei-Zonen|nur für eine", "da": r"to zoner|to-zoner|kun for",
                             "nb": r"to soner|tosone|bare for", "fi": r"Kaksivyöhyk|vain yhdelle"}, _field_hidden_on_two_zones, "field_one_zone_only")


# ---- 3. examples the text tells the user to type
def _parses(example):
    from heatpump_optimizer import grid_fee
    return len(grid_fee.parse_rules(example))


for _l in LANGS:
    for _k in ("options/error/invalid_grid_fee_rules", "options/step/grid_fees/data_description/grid_fee_rules"):
        _m = re.search(r"[A-Z][a-z]{2}-[A-Z][a-zå]{2} \S+ \d\d:\d\d-\d\d:\d\d = [\d.]+", L[_l][_k])
        if _m:
            def _f(x=_m.group(0)):
                return _parses(x)
            _f.__name__ = f"grid_example_{_l}_{_k.split('/')[-1]}"
            claim(_file(_l), _m.group(0), 1, "grid_fee:parse_rules")(_f)
