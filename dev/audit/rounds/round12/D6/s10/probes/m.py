"""Texts that repeat under several fields, each decided for every field that carries it, plus the parity of texts."""
import json, pathlib, sys
import voluptuous as vol
from types import SimpleNamespace as NS
sys.path.insert(0, "dev/audit/rounds/round12/D6/s10")
import pairs
from custom_components.heatpump_optimizer import config_flow as cf, modbus_prefill


def _where(text):
    return [p for _u, p, _e, f in pairs.rows() if f == text]


def _rows():
    return {(r.step, r.key): r for r in cf._OPTION_FIELDS}


def _leaf_markers():
    """(step, key) -> marker of the first screen's sensor fields, sections opened."""
    class H:
        states = NS(get=lambda *a: None, async_all=lambda *a: [])
        config = NS(currency="SEK", latitude=59.0, longitude=18.0)
        data = {}
    return {str(getattr(m, "schema", m)): m for m in cf._user_sensors_fields(H())}


def m_optional_everywhere():
    rows, first, bad, n = _rows(), _leaf_markers(), [], 0
    for p in _where("Valinnainen."):
        n += 1
        if p[0] == "options":
            r = rows.get((p[2], p[-1]))
            if r is None or r.required: bad.append(".".join(p))
        elif not isinstance(first.get(p[-1]), vol.Optional): bad.append(".".join(p))
    return not bad and n > 0, f"{n} fields marked optional, {len(bad)} not optional in the schema {bad[:4]}"


def m_flag_defaults():
    rows, bad, n = _rows(), [], 0
    for text, want in (("Oletuksena pois.", False), ("Oletuksena päällä.", True)):
        for p in _where(text):
            keys = [r for (s, k), r in rows.items() if k == p[-1]]
            d = keys[0].default if keys else None
            n += 1
            if getattr(d, "value", d) is not want: bad.append((p[-1], str(d)))
    return not bad and n > 0, f"{n} on/off defaults checked, contradictions {bad}"


def m_two_zone_only():
    rows, keys = _rows(), {p[-1] for p in _where("Vain kaksivyöhykejärjestelmille.")}
    steps = {k: sorted({s for (s, kk) in rows if kk == k}) for k in keys}
    return bool(keys) and all(v == ["thermal_model_zones"] for v in steps.values()), f"fields and the pages that hold them {steps}"


def m_register_scale():
    got = {a: modbus_prefill._scaled({f"r{a}": ("sensor.x", "480", modbus_prefill.SCALE.get(f"r{a}", 0.1) if hasattr(modbus_prefill, "SCALE") else 0.1)}, a) for a in (404, 405, 406)}
    return set(got.values()) == {48.0} and modbus_prefill._TENTHS == (404, 405, 406), f"raw 480 in registers 0194H, 0195H, 0196H gives {got}; tenths registers {modbus_prefill._TENTHS}"


#: probe -> (path suffix, the words that carry the wrong meaning, a wording that would state it right)
MISTRANSLATED = {
    "m_tr_per_degree_slab": ("thermal.data_description.slab_thermal_mass", "Asteeseen varastoitunut lämpö", "Astetta kohti varastoituva lämpö"),
    "m_tr_per_degree_upper": ("zones.data_description.upper_floor_thermal_mass", "Asteeseen varastoitunut lämpö", "Astetta kohti varastoituva lämpö"),
    "m_tr_per_degree_lower": ("zones.data_description.lower_floor_thermal_mass", "Asteeseen varastoitunut lämpö", "Astetta kohti varastoituva lämpö"),
    "m_tr_weather_curve": ("data_description.space_setpoint_unit", "säännöllinen käyrä", "säätökäyrä"),
    "m_tr_step_count": ("dhw_legionella_off_step.description", "ottaa vain {step} askelia", "muuttuu vain {step} °C:n askelin"),
    "m_tr_set_as_pump": ("dhw_setpoint_below_disinfection.fix_flow.step.confirm.title", "Aseta pumpuksi", "Aseta pumpun asetusarvoksi"),
    "m_tr_no_circuit_on": ("pump_mode_cooling_kept_cool.description", "Ei jäähdytyspiiriä on päällä", "Asetus \u201dEi jäähdytyspiiriä\u201d on päällä"),
    "m_tr_no_circuit_on_dhw": ("pump_mode_cooling_kept_cooldhw.description", "Ei jäähdytyspiiriä on päällä", "Asetus \u201dEi jäähdytyspiiriä\u201d on päällä"),
    "m_tr_floor_is_a_limit": ("plan_narrative.state.room_floor", "Nostetaan lattiaa", "Nostetaan alarajaa"),
}


def _tr_probe(name):
    suffix, wrong, _right = MISTRANSLATED[name]

    def probe():
        hit = [t for p, t in pairs.leaves(pairs.load(pairs.FI)) if ".".join(p).endswith(suffix)]
        return bool(hit) and not any(wrong in t for t in hit), f"fi.json {suffix} contains '{wrong}': {any(wrong in t for t in hit)}"
    return probe


globals().update({n: _tr_probe(n) for n in MISTRANSLATED})
PROBES = {n: f for n, f in globals().items() if n.startswith("m_") and callable(f)}
