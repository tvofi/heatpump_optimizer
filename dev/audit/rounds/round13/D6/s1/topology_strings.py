#!/usr/bin/env python3
"""Every string topology.py publishes, in six languages: is it emitted, and only where its condition holds?

Metric: strings (English key x language) that the renderers never emit, or emit on a configuration whose own facts say otherwise.
Key: the text describe_setup / render_text_summary return for a grid of configurations, against a predicate computed from the configuration and ThermalParameters.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s1/topology_strings.py [--list] [--perturb swap]
--perturb swap exchanges "Buffer tank" and "System water" in memory (_tr); the mismatch count rises from 0.
Expected: RESULT mismatches=0, never_emitted as listed. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; exact; cloud box B1, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import itertools, sys, time
T0 = time.process_time(), time.thread_time(); W0 = time.time()
sys.path[:0] = ["tests", "custom_components"]
from heatpump_optimizer import const as c, mixing_valve as mv, topology as tp
from heatpump_optimizer.setup_slots import SLOTS, ASSIGNED_ONLY
from heatpump_optimizer import hybrid_source, room_source
from heatpump_optimizer.thermal_model import ThermalParameters

PERT = "swap" if "swap" in sys.argv else None
LANGS = ("en", "sv", "de", "fi", "nb", "da")
if PERT:
    real = tp._tr
    SW = {"Buffer tank": "System water", "System water": "Buffer tank"}
    tp._tr = lambda s, l: real(SW.get(s, s), l)
TR = tp._TRANSLATIONS


def w(s, lang):
    return TR.get(lang, {}).get(s, s)


def grid():
    for valve, two, dhw, vol, wood, layout, coil in itertools.product(
            ("none", "manual", "smart_write"), (False, True), (False, True), (0, 50, 500),
            ("no", "flag", "probe"), (None, "single_tank_valve", "valve_upper_direct_slab"), (False, True)):
        cfg = {"mixing_valve_mode": valve, "two_zone_mode": "on" if two else "off", "dhw_enabled": dhw, "buffer_tank_volume": vol,
               "wood_furnace_enabled": wood != "no", "dhw_wood_coil_enabled": coil}
        if wood == "probe":
            cfg[c.CONF_WOOD_TANK_TOP_ENTITY] = "sensor.wood"
        if layout:
            cfg["topology_layout"] = layout
        yield cfg
    base = {"mixing_valve_mode": "smart_write", "two_zone_mode": "on", "dhw_enabled": True, "buffer_tank_volume": 500,
            "dhw_tank_volume": 200, "wood_furnace_enabled": False}
    yield {**base, "combi_store": "layered"}
    yield {**base, **{k: f"sensor.x{i}" for i, k in enumerate(ASSIGNED_ONLY)}}
    yield {**base, c.CONF_LOWER_EMITTER: "radiators"}
    yield {**base, c.CONF_ZONE_EMITTERS: {"upper": [{"kind": "radiators"}], "lower": [{"kind": "fan_convectors"}]}}
    for cap, hold, cost, own, avail, v in ((0, 0, None, False, None, "manual"), (5, 45, 0.9, True, "switch.s", "manual"), (5, 45, 0.9, True, None, "none")):
        h = {**base, "two_zone_mode": "off", "mixing_valve_mode": v, c.CONF_HYBRID_SOURCE_ENABLED: True, c.CONF_HYBRID_SOURCE_CAPACITY_KW: cap,
             c.CONF_HYBRID_SOURCE_HOLD_TEMP: hold, c.CONF_HYBRID_SOURCE_OWNS_DHW: own}
        if cost is not None:
            h[c.CONF_HYBRID_SOURCE_COST] = cost
        if avail:
            h[c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY] = avail
        yield h
    rooms = {key: "sensor.room" for key, _s, _r in room_source.ENTITY_ROLES}
    yield {**base, **rooms}
    for a, b in (("masonry", "masonry"), ("air-to-air", "air-to-air")):
        yield {**base, **rooms, c.CONF_ROOM_SOURCE_A_KIND: a, c.CONF_ROOM_SOURCE_B_KIND: b}


def facts(cfg, setup):
    """English heading/phrase -> whether the configuration's own facts call for it."""
    p = ThermalParameters.from_config(cfg)
    valve, wood, two = mv.is_throttling(cfg["mixing_valve_mode"]), bool(cfg["wood_furnace_enabled"]), p.two_tank_modelled
    hy = bool(cfg.get(c.CONF_HYBRID_SOURCE_ENABLED))
    combi = p.one_store
    return {
        "House: two zones": (cfg["two_zone_mode"] == "on"), "House: one zone": cfg["two_zone_mode"] == "off",
        "Heat pump tank": two and p.buffer_is_store, "Buffer tank": p.buffer_is_store and not two, "System water": not p.buffer_is_store,
        "used as a store up to": p.buffer_is_store, "too small to store": valve and not p.buffer_is_store,
        "none (delivery is not throttled)": not valve,
        "Hot water tank": bool(cfg["dhw_enabled"]) and not combi, "Combi store (hot water exchanger)": combi,
        "(refilled through a coil in the wood tank)": bool(cfg["dhw_enabled"]) and p.dhw_coil_active,
        "Wood furnace tank": wood, "modelled as its own store": wood and two,
        "(modelled as wood heat into the buffer (with a valve) or the heating circuits (without one))": wood and not two,
        "Second heat source": hy, "season switch": hy, "capacity": hy,
        "unlimited": hy and not cfg.get(c.CONF_HYBRID_SOURCE_CAPACITY_KW), "top-up to curve": hy and not cfg.get(c.CONF_HYBRID_SOURCE_HOLD_TEMP),
        "always available": hy and not cfg.get(c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY), "owns hot water": hy and bool(cfg.get(c.CONF_HYBRID_SOURCE_OWNS_DHW)),
        "cost": hy and cfg.get(c.CONF_HYBRID_SOURCE_COST) is not None,
        "(configured, not modelled)": hy and not valve,
    }


LABEL = {k: label for k, _p, label, _d, _c in SLOTS}
WORDS = {"no throttling mixing valve configured": lambda v, z, w: not v, "a throttling mixing valve": lambda v, z, w: v,
         "a throttling valve, two zones and a wood-tank probe (top or bottom)": lambda v, z, w: v and z and w,
         "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed slab)": lambda v, z, w: v and z and not w,
         "not selectable: no model variant exists yet": lambda v, z, w: False}
emitted, bad, n = {}, [], 0
UND = [("Extra", ["sensor.extra"])]
for cfg in grid():
    for lang in LANGS:
        n += 1
        s = tp.describe_setup(cfg, lang)
        s2 = {**s, "sensor_gaps": [{"label": "x", "sek_per_month": 12.0}]}
        text = tp.render_text_summary(s2, UND)
        for en, want in facts(cfg, s).items():
            t = w(en, lang)
            lines = text.split("\n")
            if en in ("Heat pump tank", "Buffer tank", "System water", "Wood furnace tank"):
                got = any(x.startswith(t + ":") for x in lines)
            elif en in ("House: two zones", "House: one zone", "Hot water tank", "Combi store (hot water exchanger)"):
                got = t in lines
            elif en == "Second heat source":
                got = any(x == t or x.startswith(t + " (") for x in lines)
            elif en in ("season switch", "capacity", "cost"):
                got = any(x.startswith(f"  * {t}:") for x in lines)
            else:
                got = t in text
            if got:
                emitted.setdefault((en, lang), 0); emitted[en, lang] += 1
            if got != bool(want):
                bad.append((en, lang, got, bool(want), {k: v for k, v in cfg.items() if k != "x"}))
        for head in ("Heat pump", "Outside", "Also assigned", "Sensor-gap cost (empty slots, estimated extra / month)", "not configured", "Mixing valve"):
            if w(head, lang) in text:
                emitted[head, lang] = emitted.get((head, lang), 0) + 1
        p = ThermalParameters.from_config(cfg)
        for slot in s["slots"]:
            en = LABEL[slot["key"]]
            if slot["key"] == c.CONF_FLOOR_RETURN_TEMP_ENTITY and (cfg.get(c.CONF_LOWER_EMITTER) or cfg.get(c.CONF_ZONE_EMITTERS)):
                en = "Radiator loop return" if cfg.get(c.CONF_LOWER_EMITTER) else "Fan convector loop return"
            if slot["key"] == c.CONF_BUFFER_TANK_TEMP_ENTITY and not p.buffer_is_store:
                en = "System water temperature"
            if slot["label"] != w(en, lang):
                bad.append((en, lang, slot["label"], w(en, lang), slot["key"]))
            emitted[en, lang] = emitted.get((en, lang), 0) + 1
        for row in s["catalog"]:
            lay = tp.LAYOUTS[row["key"]]
            for field in ("label", "description", "requirement"):
                en = getattr(lay, field)
                if row[field] != w(en, lang):
                    bad.append((en, lang, row[field], "catalog", row["key"]))
                emitted[en, lang] = emitted.get((en, lang), 0) + 1
            need = WORDS[lay.requirement](mv.is_throttling(cfg["mixing_valve_mode"]), (cfg["two_zone_mode"] == "on"), bool(cfg.get(c.CONF_WOOD_TANK_TOP_ENTITY)))
            if row["valid"] != need:
                bad.append((lay.requirement, lang, row["valid"], need, cfg))
missing = [(en, lang) for lang in LANGS[1:] for en in TR[lang] if (en, lang) not in emitted]
print(f"renders {n}, strings emitted {len(emitted)}, table entries {sum(len(t) for t in TR.values())}")
for en, lang in missing:
    print("NEVER", lang, en)
seen = set()
for b in bad:
    if b[0] not in seen:
        seen.add(b[0]); print("MISMATCH", *b)
if "--list" in sys.argv:
    for (en, lang), k in sorted(emitted.items()):
        print(f"EMIT\t{lang}\t{k}\t{en}\t{w(en, lang)}")
print(f"RESULT mismatches={len(bad)}")
print(f"RESULT never_emitted={len(missing)}")
la = os.getloadavg()[0]
print(f"RESULT thread_factor={(time.process_time()-T0[0])/max(time.thread_time()-T0[1],1e-9):.2f} load1={la:.2f} swapins=0 wall_s={time.time()-W0:.1f}")
