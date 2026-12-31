"""D8.M4 enabled by default: what a fresh install gets, and what a feature turned on later leaves hidden.

metric: hidden_unannounced = entities that are available with a value after their feature is turned on in Options, yet stay
        registry-disabled, and that the card reads but offers no "enable to see" row for.
run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s3/m4_defaults.py [--perturb]
     --perturb: the same features stored before first registration (as if initial setup asked them); hidden_unannounced -> 0
expected: 1 (valve_target_recommendation), exact; perturbed 0. baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; linux x86_64, 4 cpu
hooks: heatpump_optimizer.sensor:_MixingValveGate.entity_registry_enabled_default (and every entity's default) via async_setup_entry
key: the registry's delivered disabled state plus the live value, not the class attribute.
registry model: Home Assistant reads entity_registry_enabled_default at FIRST registration only; an entry already there keeps its state.
"""
import re, sys
from datetime import timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from common import *  # noqa: F401,F403
from homeassistant.util import dt as dt_util
C = const
BASE = {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", C.CONF_DHW_TANK_VOLUME: 180.0}
STATES = {"sensor.indoor": "21.4", "sensor.outdoor": "-3.0"}
PW = {"sensor.hp_power": FakeState("2.1", unit="kW")}
FEATURES = {
    "none (control)": ({}, {}),
    "mixing valve, manual": ({C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_MIXING_VALVE_TARGET: 22.0}, {}),
    "mixing valve, smart_read": ({C.CONF_MIXING_VALVE_MODE: "smart_read", C.CONF_MIXING_VALVE_TARGET: 22.0}, {}),
    "mixing valve, smart_write": ({C.CONF_MIXING_VALVE_MODE: "smart_write", C.CONF_MIXING_VALVE_TARGET: 22.0}, {}),
    "power meter": ({C.CONF_POWER_ENTITY: "sensor.hp_power"}, PW),
    "capacity tariff": ({C.CONF_PEAK_TARIFF_ENABLED: True}, {}),
    "main fuse": ({C.CONF_MAIN_FUSE_A: 20}, {}),
    "PV": ({C.CONF_PV_ENABLED: True, C.CONF_PV_PEAK_KW: 6.0}, {}),
    "compressor frequency": ({C.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}, {"sensor.hz": FakeState("45", unit="Hz")}),
    "heat curve topics": ({C.CONF_ECL110_DISPLACE_SET_TOPIC: "a/set", C.CONF_ECL110_STATE_TOPIC: "a/state"}, {}),
    "wood furnace": ({C.CONF_WOOD_FURNACE_ENABLED: True, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt", C.CONF_WOOD_PRICE_SEK_M3: 900.0,
                      C.CONF_WOOD_TYPE: "birch", C.CONF_WOOD_PACKING: "packed", C.CONF_EXTERNAL_HEAT_ENABLED: True,
                      C.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vo"},
                     {"sensor.wt": FakeState("61", unit="°C"), "sensor.vo": FakeState("35", unit="°C")}),
    "probes added later": ({"lower_floor_temp_entity": "sensor.lf", "floor_return_temp_entity": "sensor.fr", "dhw_temp_entity": "sensor.dhw",
                            "buffer_tank_temp_entity": "sensor.bt"},
                           {f"sensor.{k}": FakeState(v, unit="°C") for k, v in (("lf", "22.1"), ("fr", "27.5"), ("dhw", "51.0"), ("bt", "37.0"))}),
    "room list": ({C.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.r1", "sensor.r2"]}, {"sensor.r1": FakeState("21", unit="°C"), "sensor.r2": FakeState("20", unit="°C")}),
}
CARD = (PKG / "www/heatpump-optimizer-card.js").read_text()
READS = {s for s in re.findall(r'"_([a-z0-9_]+)"', CARD) if any(s == k for p in STRINGS["entity"].values() for k in p)}
_opt = CARD[CARD.index("const ADVISOR_OPT_IN = {"):]; _opt = _opt[:_opt.index("\n};")]
OFFERED = set(re.findall(r'"_([a-z0-9_]+)"', _opt))


def house(cfg, states):
    hass, entry, coord = build({**BASE, **cfg}, {**STATES, **states})
    t0 = dt_util.now().replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "starts_at": (t0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    coord._weather_forecast = [{"datetime": (t0 + timedelta(hours=h)).isoformat(), "temperature": -3.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    coord._solar_radiation_forecast = [100.0] * 48
    coord.data = coord._build_data_dict()
    return collect(coord, entry, hass)


def value(e):
    for a in ("native_value", "is_on"):
        if isinstance(getattr(type(e), a, None), property):
            return getattr(e, a)
    return None


if __name__ == "__main__":
    perturb = "--perturb" in sys.argv
    hidden, silent, dead_gate = {}, {}, set()
    for name, (cfg, st) in FEATURES.items():
        registry = {e._attr_unique_id: enabled(e) for _, e in house(cfg if perturb else {}, st)}
        after = house(cfg, st)
        row = []
        for plat, e in after:
            k = e._attr_translation_key
            on = registry.setdefault(e._attr_unique_id, enabled(e))
            lit = bool(e.available) and value(e) is not None
            if enabled(e) and not on:
                dead_gate.add(k)
            if lit and not on and k != "upper_floor_temperature":
                row.append(k)
                hidden.setdefault(k, []).append(name)
                if k in READS and k not in OFFERED:
                    silent.setdefault(k, []).append(name)
        print(f"{name:26s} entities={len(after)} registry_on={sum(registry.values())} hidden_with_value={row}")
    for k, v in hidden.items():
        print(f"  {k}: card_reads={k in READS} card_offers_enable={k in OFFERED} features={v}")
    print(f"RESULT features={len(FEATURES)} count")
    print(f"RESULT hidden_with_value={len(hidden)} entities")
    print(f"RESULT gate_opens_too_late={len(dead_gate)} entities {sorted(dead_gate)}")
    print(f"RESULT hidden_unannounced={len(silent)} entities {sorted(silent)}")
    base = house({}, {})
    off = {e._attr_translation_key for _, e in base if not enabled(e)}
    print(f"RESULT fresh_default_off={len(off)} entities of {len(base)}")
    print(f"RESULT fresh_enabled_without_answer={sum(1 for _, e in base if enabled(e) and not e.available and not (e.extra_state_attributes or {}).get('waiting_for'))} entities",
          [e._attr_translation_key for _, e in base if enabled(e) and not e.available and not (e.extra_state_attributes or {}).get('waiting_for')])
    readme = (ROOT / "README.md").read_text()
    names = {b["name"]: k for p in STRINGS["entity"].values() for k, b in p.items()}
    week = readme[readme.index("### Your first week"):]; week = week[:week.index("\n## ")]
    first = {names[n] for n in re.findall(r"\*\*([^*]+)\*\*", week) if n in names}
    first |= {names[c[1].strip()] for c in (l.split("|") for l in readme.splitlines() if l.startswith("|") and ("Card headline" in l or "Backs the card" in l)) if c[1].strip() in names}
    print(f"RESULT first_hour_listed={len(first)} entities {sorted(first)}")
    print(f"RESULT first_hour_default_off={len(first & off)} entities")
    print("card reads that are off on a fresh install:", sorted(READS & off), "offered:", sorted(OFFERED))
    footer()
