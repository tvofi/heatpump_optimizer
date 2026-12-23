"""D6-s11 probes: the texts of topology.py and setup_slots.py against the model and the pickers.

Metric: whether each published label/description holds for what describe_setup, the thermal model and the
slot consumers do. Command (export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_t.py [probe ...]
Expected: every probe HOLDS except combi_names_a_hot_water_tank; tolerance 0. Baseline 3b7bae2f.
Machine: 4-CPU Linux container. Perturbation: configure the same install without dhw_combi_tank_enabled.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe_lib import probe, main
import dataclasses
from heatpump_optimizer import const as c, hybrid_source, mixing_valve, setup_slots, topology as T
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

LANGS = ("sv", "de", "fi", "nb", "da")
ONE = {"two_zone_mode": "off"}
TWO = {"two_zone_mode": "on", "mixing_valve_mode": "manual", "buffer_tank_volume": 300.0, "mixing_valve_target": 21.0}
TT = {**TWO, "topology_layout": "two_tank_4way", "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.w", "dhw_enabled": True}
COMBI = {"mixing_valve_mode": "smart_write", "buffer_tank_volume": 504.0, "dhw_enabled": True,
         "dhw_combi_tank_enabled": True, "combi_dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0}


def P(cfg):
    return ThermalParameters.from_config(dict(cfg))


def step(p, n=1, power=0.0, out=-5.0, **st):
    m, s = ThermalModel(p), dataclasses.replace(ThermalState(), outdoor_temperature=out, **st)
    for _ in range(n):
        s = m.simulate_step(s, power, out)
    return m, s


def published(cfg, lang="en"):
    d = T.describe_setup(dict(cfg), lang)
    return {x["label"] for x in d["slots"]} | {y for l in d["catalog"] for y in (l["label"], l["description"], l["requirement"])}, d


@probe
def slot_labels_name_their_reading():
    """Each slot's label against the key it is assigned under: the key names the same reading."""
    words = {"temperature": ("temp", "wood_tank", "inlet", "humid"), "flow": ("flow",), "power": ("power", "production")}
    bad = []
    for key, _pl, label, _d, cls in setup_slots.SLOTS:
        low = label.lower()
        if "temperature" in low and cls not in ("temperature",):
            bad.append((key, label, cls))
        if low.endswith("power") and cls != "power" or "flow" in low.split() and cls != "volume_flow_rate":
            bad.append((key, label, cls))
        if "energy" in low and cls != "energy" or "humidity" in low and cls != "humidity" or "frequency" in low and cls != "frequency":
            bad.append((key, label, cls))
        if low.endswith(("return", "supply", "inlet", "top", "bottom")) and cls != "temperature":
            bad.append((key, label, cls))
        toks = {"upper": 0, "lower": 1, "wood": 1, "return": 1, "supply": 1, "house": 1, "outdoor": 1, "indoor": 1, "booster": 1, "disinfection": 1,
                "defrosting": 0, "fault": 1, "online": 1, "backup": 1, "buffer": 1, "bottom": 1, "top": 1}
        for t, on in toks.items():
            if on and t in low.replace("-", " ").split() and t not in key:
                bad.append((key, label, "key lacks " + t))
    return not bad, f"slots={len(setup_slots.SLOTS)} mismatches={bad}"


@probe
def tables_cover_the_published_set():
    base = set(T._TRANSLATIONS["sv"])
    par = all(set(t) == base for t in T._TRANSLATIONS.values())
    marks = [k for l in LANGS for k, v in T._TRANSLATIONS[l].items()
             if [d for d in re.findall(r"\d", v)] != re.findall(r"\d", k) and "4" in k or k.startswith("(") != v.startswith("(")
             or re.findall(r"source ([AB]) ", k) != re.findall(r" ([AB]) ", v)]
    labels = {r[2] for r in setup_slots.SLOTS} | {x for l in T.LAYOUTS.values() for x in (l.label, l.description, l.requirement)} \
        | {x for t in T._LAYOUT_TEXT_POSITIONAL.values() for x in t}
    return par and not marks and not (labels - base), f"keys={len(base)} parity={par} marks={marks} untranslated={labels - base}"


@probe
def no_english_leaks_in_any_language():
    leaks = []
    for cfg in (ONE, TWO, TT, COMBI, {**TWO, "topology_layout": "valve_upper_direct_slab"}, {**TT, "dhw_wood_coil_enabled": True}):
        en = published(cfg)[0]
        for l in LANGS:
            leaks += [(l, x) for x in en & published(cfg, l)[0]]
            text = T.render_text_summary(T.describe_setup(dict(cfg), l))
            leaks += [(l, k) for k, v in T._TRANSLATIONS[l].items() if v != k and len(k) > 9 and k in text]
    return not leaks, f"leaks={sorted(set(leaks))[:5]}"


@probe
def requirement_matches_validity():
    """Every layout's stated requirement against topology_layout_valid on all 8 configurations."""
    said = {"no_valve": lambda z, t, w: not t, "single_tank_valve": lambda z, t, w: t, "two_tank_4way": lambda z, t, w: z and t and w,
            "valve_upper_direct_slab": lambda z, t, w: z and t and not w, "slab_shunt": lambda z, t, w: False}
    n = bad = 0
    for k in T.LAYOUTS:
        for z in (0, 1):
            for t in (0, 1):
                for w in (0, 1):
                    n += 1
                    bad += bool(c.topology_layout_valid(k, two_zone=bool(z), throttling=bool(t), wood_probe=bool(w))) != bool(said[k](z, t, w))
    return not bad and not T.LAYOUTS["slab_shunt"].selectable, f"cells={n} disagreements={bad}"


@probe
def single_tank_requirement_named():
    return requirement_matches_validity()


@probe
def no_valve_tank_is_pass_through():
    """No valve: a hot tank holds nothing back (delivery is the pump's heat) and the tank still loses to its room."""
    two = P({"two_zone_mode": "on", "buffer_tank_volume": 300.0})
    seen = []
    for p in (P({**ONE, "buffer_tank_volume": 300.0}), two):
        rooms = [step(dataclasses.replace(p, buffer_tank_volume=v), 8, 2.0, buffer_tank_temperature=t)[1] for v in (300.0, 600.0) for t in (30.0, 45.0)]
        seen.append(max(abs(r.room_temperature - rooms[0].room_temperature) + abs(r.upper_floor_temperature - rooms[0].upper_floor_temperature) for r in rooms))
        seen.append(p.topology_layout == "no_valve" and not p.buffer_is_store)
    return max(seen[0], seen[2]) < 1e-9 and seen[1] and seen[3], f"house change over tank 300/600 L x 30/45 C: one zone {seen[0]:.1e} K, two zones {seen[2]:.1e} K"


@probe
def standing_loss_without_valve():
    two = {"two_zone_mode": "on", "buffer_tank_volume": 300.0}
    p = P(two)
    _, a = step(p, 8, 0.0, buffer_tank_temperature=40.0)
    _, b = step(dataclasses.replace(p, buffer_cooling_rate=0.5), 8, 0.0, buffer_tank_temperature=40.0)
    return b.buffer_tank_temperature < a.buffer_tank_temperature < 40.0, \
        f"tank after 2 h: {a.buffer_tank_temperature:.3f} vs 0.5 K/h rate {b.buffer_tank_temperature:.3f}"


@probe
def single_tank_one_shared_flow_and_wood_folded():
    p = P({**TWO, "topology_layout": "single_tank_valve"})
    m, s = ThermalModel(p), dataclasses.replace(ThermalState(), buffer_tank_temperature=40.0, outdoor_temperature=-5.0)
    a = m.simulate_step(s, 0.0, -5.0)
    b = m.simulate_step(s, 0.0, -5.0, external_heat_kw=5.0)
    return p.topology_layout == "single_tank_valve" and not p.two_tank_modelled and b.buffer_tank_temperature > a.buffer_tank_temperature + 0.5, \
        f"layout={p.topology_layout} tank with 5 kW wood +{b.buffer_tank_temperature - a.buffer_tank_temperature:.2f} K"


@probe
def two_tank_draws_wood_first():
    p = P(TT)
    base = dict(buffer_tank_temperature=50.0)
    m1, a = step(p, 1, 0.0, wood_tank_temperature=70.0, **base)
    m2, b = step(p, 1, 0.0, wood_tank_temperature=20.0, **base)
    dw_hot, dw_cold = 70.0 - a.wood_tank_temperature, 20.0 - b.wood_tank_temperature
    warmed = a.upper_floor_temperature != ThermalState().upper_floor_temperature and a.lower_floor_temperature != ThermalState().lower_floor_temperature
    drop_hot, drop_cold = 50.0 - a.buffer_tank_temperature, 50.0 - b.buffer_tank_temperature
    return p.two_tank_modelled and m1._step_wood_draw_kw > 0 and m2._step_wood_draw_kw == 0 and drop_hot < drop_cold and warmed, \
        f"wood draw usable={m1._step_wood_draw_kw:.2f} kW unusable={m2._step_wood_draw_kw:.2f} kW; pump tank drop {drop_hot:.2f}/{drop_cold:.2f} K"


@probe
def direct_slab_bypasses_the_valve():
    """Tank 40 -> 60 C: the valve holds the radiator circuit at its set-point, the slab takes tank water."""
    p = P({**TWO, "topology_layout": "valve_upper_direct_slab"})
    q = P({**TWO, "topology_layout": "single_tank_valve"})
    d = lambda pp, f: getattr(step(pp, 2, 0.0, buffer_tank_temperature=60.0)[1], f) - getattr(step(pp, 2, 0.0, buffer_tank_temperature=45.0)[1], f)
    slab, slab_shared = d(p, "slab_temperature"), d(q, "slab_temperature")
    up = d(p, "upper_floor_temperature")
    return p.topology_layout == "valve_upper_direct_slab" and slab > 5 * max(abs(slab_shared), abs(up), 1e-6), \
        f"slab response direct={slab:.3f} K shared={slab_shared:.3f} K; upper (valved)={up:.3f} K"


@probe
def store_ceiling_is_buffer_max():
    p = P({**TWO, "buffer_max_temperature": 60.0})
    _, s = step(p, 200, p.max_electrical_power, out=10.0, buffer_tank_temperature=58.0)
    text = T.render_text_summary(T.describe_setup({**TWO, "buffer_max_temperature": 60.0}))
    return p.buffer_is_store and s.buffer_tank_temperature <= 60.0 + 1e-6 and "used as a store up to 60 °C" in text, f"tank reached {s.buffer_tank_temperature:.2f} C at full power"


@probe
def too_small_and_not_throttled_words():
    small = T.render_text_summary(T.describe_setup({**TWO, "buffer_tank_volume": 35.0}))
    none = T.render_text_summary(T.describe_setup(ONE))
    ps = P({**TWO, "buffer_tank_volume": 35.0})
    from heatpump_optimizer.thermal_model import BUFFER_STORE_MIN_VOLUME as V
    return "too small to store" in small and "System water" in small and ps.buffer_tank_volume < V and not ps.buffer_is_store \
        and "none (delivery is not throttled)" in none and not mixing_valve.is_throttling(P(ONE).mixing_valve_mode), f"min volume={V} L, 35 L store={ps.buffer_is_store}"


@probe
def zones_and_tanks_titles():
    f = lambda cfg: T.render_text_summary(T.describe_setup(dict(cfg)))
    one, two, tt, folded = f(ONE), f(TWO), f(TT), f({**TT, "topology_layout": "single_tank_valve"})
    ok = "House: one zone" in one and "House: two zones" in two and "Heat pump tank" in tt and "modelled as its own store" in tt and "Buffer tank" in two \
        and "(modelled as heat into the heat-pump tank)" in folded and "(modelled as heat into" not in tt and "Outside" in one and "Heat pump\n" in one and "not configured" in one
    return ok and P(TT).two_tank_modelled and not P({**TT, "topology_layout": "single_tank_valve"}).two_tank_modelled, "six title/caption states follow the model's predicates"


@probe
def coil_refills_from_wood_tank():
    cfg = {**TT, "dhw_wood_coil_enabled": True}
    p = P(cfg)
    lift = p.dhw_coil_active and not P(TT).dhw_coil_active
    return lift and "(refilled through a coil in the wood tank)" in T.render_text_summary(T.describe_setup(cfg)) and "(refilled" not in T.render_text_summary(T.describe_setup(TT)), \
        f"coil active with option={p.dhw_coil_active}, without={P(TT).dhw_coil_active}"


@probe
def loop_return_follows_emitter():
    r = published({**TWO, "lower_floor_emitter": "radiators"})[0]
    s = published({**TWO, "lower_floor_emitter": "floor"})[0]
    pos = published({**TWO, "upper_floor_emitter": "floor"})[0]
    return "Radiator loop return" in r and "Floor loop return" in s and "System water temperature" in published(ONE)[0] and "Buffer tank temperature" in published(TWO)[0] \
        and "Valve on the upper floor, lower floor fed direct" in pos and "Separate lower floor shunt" in pos, "labels follow lower/upper emitter answers and buffer_is_store"


@probe
def sensor_gap_unit():
    """'estimated extra / month': rank_sensor_gaps' field is per month and lists only empty slots."""
    g = T.rank_sensor_gaps({}, house_kw=[5.0] * 96, hp_kw=[2.0] * 96, peak_price=45.0)
    f = T.rank_sensor_gaps({"house_power_entity": "sensor.h"}, house_kw=[5.0] * 96, hp_kw=[2.0] * 96, peak_price=45.0)
    v = {x["key"]: x["sek_per_month"] for x in g}[c.CONF_HOUSE_POWER_ENTITY]
    return v == 45.0 and {x["key"]: x["sek_per_month"] for x in f}[c.CONF_HOUSE_POWER_ENTITY] == 0.0, f"empty={v} configured=0.0 (monthly peak price 45 x 3 kW / 3 peaks)"


@probe
def hybrid_summary_words():
    base = {**{k: v for k, v in TWO.items()}, "topology_layout": "single_tank_valve", c.CONF_HYBRID_SOURCE_ENABLED: True, c.CONF_HYBRID_SOURCE_COST: 1.0}
    t = lambda cfg: T.render_text_summary(T.describe_setup(cfg))
    a = t(base); b = t({**base, "mixing_valve_mode": "none"})
    full = t({**base, c.CONF_HYBRID_SOURCE_CAPACITY_KW: 9.0, c.CONF_HYBRID_SOURCE_HOLD_TEMP: 45.0, c.CONF_HYBRID_SOURCE_OWNS_DHW: True, c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "switch.s"})
    st = hybrid_source.source_step(base, hybrid_source.HybridFlags(), None, cooling=False)
    ok = "unlimited" in a and "top-up to curve" in a and "always available" in a and "(configured, not modelled)" not in a and "(configured, not modelled)" in b \
        and "capacity: 9 kW, 45 °C" in full and "owns hot water" in full and "season switch: switch.s" in full
    return ok and hybrid_source.refusal(base) is None and hybrid_source.refusal({**base, "mixing_valve_mode": "none"}) is not None and st is not None, f"available with no switch={st is not None}; no-valve refusal={hybrid_source.refusal({**base, 'mixing_valve_mode': 'none'})}"


@probe
def combi_names_a_hot_water_tank():
    """'Hot water tank' heads the summary's hot-water section only where a separate tank is modelled."""
    text = T.render_text_summary(T.describe_setup(COMBI))
    d = T.describe_setup(COMBI)
    said = sum(l == "Hot water tank" for l in text.splitlines())
    return not (said and d["dhw_source"] == "combi"), f"RESULT false_tank_headings={int(said and d['dhw_source'] == 'combi')} (dhw_source={d['dhw_source']}, combi_tank_active={P(COMBI).combi_tank_active}, caption about the buffer store: {'store' in text.split('Hot water tank')[-1]})"


@probe
def separate_tank_is_named():
    cfg = {k: v for k, v in COMBI.items() if k != "dhw_combi_tank_enabled"}
    return "Hot water tank" in T.render_text_summary(T.describe_setup(cfg)) and T.describe_setup(cfg)["dhw_source"] == "tank", "separate tank: heading present, dhw_source=tank"


@probe
def unknown_layout_raises():
    try:
        T.layout_edges("bogus", two_zone=True, wood=False)
    except KeyError as e:
        return "unknown layout 'bogus'" in str(e), str(e)
    return False, "no error"


if __name__ == "__main__":
    sys.exit(main())
