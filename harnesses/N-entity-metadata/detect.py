#!/usr/bin/env python3
"""N-entity-metadata detector (D14).

Command (from a tree root):
  PYTHONPATH=tests/hastub python3 harnesses/N-entity-metadata/detect.py --repo .
Property: every sensor the platform adds (driven through the real
  heatpump_optimizer.sensor.async_setup_entry, so an unlisted entity cannot be missed)
  declares metadata that Home Assistant accepts AND that describes the value it delivers:
  R1 (device_class, state_class) in the stub's mirror of HA's DEVICE_CLASS_STATE_CLASSES;
  R2 native_unit_of_measurement is one HA allows for the device class (HA's
     DEVICE_CLASS_UNITS, subset for the classes the package uses; monetary: an ISO-4217-shaped
     3-letter code; non-numeric classes: no unit);
  R3 a sensor with a state_class (or a numeric device class) delivers a number or None,
     never a string / bool, under both payloads (tests/entities.py DATA, and the real
     coordinator itself after one input-read cycle, as tests/entities.py:_honest_coordinator);
  R4 a temperature DIFFERENCE never takes device_class TEMPERATURE (HA converts it as an
     absolute for a Fahrenheit user): translation key token in DELTA_TOKENS with dc temperature.
Count's key: the public properties HA reads off the instantiated entity
  (device_class, state_class, native_unit_of_measurement, native_value) -- one seam per sensor
  entity; instance = a sensor breaking any rule; guarded = none broken.
Expected at baseline 20d2f3a9e5: see RESULT line (exact count). Machine: any.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, ast, asyncio, datetime, re, sys

UNITS = {
    "temperature": {"°C", "°F", "K"},
    "temperature_delta": {"°C", "°F", "K"},
    "power": {"mW", "W", "kW", "MW", "GW", "TW", "BTU/h"},
    "energy": {"J", "kJ", "MJ", "GJ", "mWh", "Wh", "kWh", "MWh", "GWh", "TWh", "cal", "kcal", "Mcal", "Gcal"},
    "energy_storage": {"J", "kJ", "MJ", "GJ", "mWh", "Wh", "kWh", "MWh", "GWh", "TWh", "cal", "kcal", "Mcal", "Gcal"},
    "irradiance": {"W/m²", "BTU/(h⋅ft²)"},
    "battery": {"%"},
    "frequency": {"Hz", "kHz", "MHz", "GHz"},
    "volume_storage": {"L", "mL", "gal", "fl. oz.", "m³", "ft³", "CCF", "MCF"},
}
NON_NUMERIC = {"enum", "timestamp", "date"}
DELTA_TOKENS = ("delta", "displace", "accuracy", "error", "offset", "lift", "rise", "spread",
                "deviation", "difference", "bias", "margin", "shortfall", "excess")


def numeric(v):
    return v is None or (isinstance(v, (int, float)) and not isinstance(v, bool))


def _val(e):
    try:
        return e.native_value
    except Exception:  # noqa: BLE001
        return "<raised>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    a = ap.parse_args()
    repo = os.path.abspath(a.repo)
    sys.path[:0] = [os.path.join(repo, "tests"), os.path.join(repo, "custom_components"), os.path.join(repo, "tests/hastub")]
    os.chdir(repo)
    import logging
    logging.disable(logging.CRITICAL)
    from harness import FakeCoordinator, FakeEntry, FakeHass, FakeState
    from homeassistant.components.sensor import DEVICE_CLASS_STATE_CLASSES
    FakeCoordinator._mold_floor_series = lambda self, outdoor, target_cap=None: None
    tree = ast.parse(open("tests/entities.py", encoding="utf-8").read())
    DATA = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "DATA" for t in node.targets):
            DATA = eval(compile(ast.Expression(node.value), "DATA", "eval"), {"datetime": datetime.datetime})
    from heatpump_optimizer import sensor, const
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

    def honest():
        hass = FakeHass()
        hass.states.set("sensor.indoor", FakeState("21.4"))
        hass.states.set("sensor.outdoor", FakeState("-3.0"))
        cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
               const.CONF_DHW_TANK_VOLUME: 180.0}
        coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
        asyncio.run(coord._update_current_state())
        coord.data = coord._build_data_dict()
        return coord

    def build(data):
        hass = FakeHass(); entry = FakeEntry()
        coord = data if isinstance(data, HeatPumpOptimizerCoordinator) else FakeCoordinator(data)
        entry.runtime_data = coord
        added = []

        def add(es):
            for e in es:
                e.hass = hass
            added.extend(es)
        asyncio.run(sensor.async_setup_entry(hass, entry, add))
        return added

    payloads = {"DATA": DATA, "honest": honest()}
    built = {k: build(v) for k, v in payloads.items()}
    for k, ents in built.items():
        print(f"payload {k}: {len(ents)} sensors, {sum(1 for e in ents if _val(e) is not None)} with a value")
    seams = inst = 0
    keys = {}
    for k, ents in built.items():
        for e in ents:
            keys.setdefault((type(e).__name__, str(getattr(e, "_attr_translation_key", ""))), {})[k] = e
    for (cls, tk), per in sorted(keys.items()):
        seams += 1
        problems = []
        for pname, e in per.items():
            dc = e.device_class and str(e.device_class)
            sc = e.state_class and str(e.state_class)
            try:
                unit = e.native_unit_of_measurement
            except Exception as err:  # noqa: BLE001
                unit = f"<raised {err}>"
            try:
                val = e.native_value
            except Exception as err:  # noqa: BLE001
                val = f"<raised {type(err).__name__}>"
            if dc and sc:
                allowed = DEVICE_CLASS_STATE_CLASSES.get(dc)
                if allowed is not None and sc not in {str(x) for x in allowed}:
                    problems.append(f"R1 {dc}+{sc}")
            if dc in NON_NUMERIC and unit:
                problems.append(f"R2 unit {unit!r} on non-numeric {dc}")
            elif dc == "monetary" and not (isinstance(unit, str) and re.fullmatch(r"[A-Z]{3}", unit or "")):
                problems.append(f"R2 monetary unit {unit!r}")
            elif dc in UNITS and unit not in UNITS[dc]:
                problems.append(f"R2 unit {unit!r} not allowed for {dc}")
            if (sc or (dc and dc not in NON_NUMERIC)) and not numeric(val):
                problems.append(f"R3 [{pname}] non-numeric {val!r} with dc={dc} sc={sc}")
            if dc == "temperature" and any(t in tk.lower() for t in DELTA_TOKENS):
                problems.append(f"R4 difference {tk} as temperature")
        problems = sorted(set(problems))
        e = next(iter(per.values()))
        meta = f"dc={e.device_class} sc={e.state_class}"
        if problems:
            inst += 1
            print(f"instance\t{cls}\t{tk}\t{meta}\t{'; '.join(problems)}")
        else:
            print(f"guarded\t{cls}\t{tk}\t{meta}")
    print(f"RESULT seams={seams} instances={inst}")


if __name__ == "__main__":
    main()
