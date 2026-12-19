"""D10 entity-device-class (gold), every entity at the maximal feature configuration.

Metric: (a) temp_unit_without_temp_class = sensors whose delivered native unit is a
temperature unit (degC, degF, K) and whose device_class (public read) is neither
temperature nor temperature_delta; (b) closed_set_undeclared_states = states the
PredictiveInsightSensor's native_value delivers, driven over every branch of its own
code, that are not in a declared ENUM options list (key: the delivered state string vs
the entity's public device_class/options); (c) unit_mapped_no_class = sensors with a unit
that maps to an HA device class (currency->monetary, kWh->energy/energy_storage, kW/W->power,
Hz->frequency, L->volume*, W/m2->irradiance, temp) but device_class None (informational).
Command: cd <repo> && PYTHONPATH=tests/hastub python3 /tmp/claude-0/out/harnesses/g3_entity-device-class.py [--perturb]
Expected at baseline: entities=91, temp_unit_without_temp_class=1, closed_set_undeclared_states=5,
  closed_set_untranslated_state_entries=35, unit_mapped_no_class=9 (+-0, counts).
--perturb: RoomSpreadSensor._attr_device_class=sensor._TEMPERATURE_DELTA and PredictiveInsightSensor
  ENUM with its five options -> (a) 0, (b) 0.
Instrumented: heatpump_optimizer.sensor:async_setup_entry, RoomSpreadSensor, PredictiveInsightSensor.native_value
Machine: shared audit box (counts only, contention-immune).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import g3_enum as G
from unittest import mock

G.header(__doc__)
PERTURB = "--perturb" in sys.argv
from heatpump_optimizer import sensor as S
from homeassistant.components.sensor import SensorDeviceClass as DC

patches = []
if PERTURB:
    patches = [mock.patch.object(S.RoomSpreadSensor, "_attr_device_class", S._TEMPERATURE_DELTA, create=True),
               mock.patch.object(S.PredictiveInsightSensor, "_attr_device_class", DC.ENUM, create=True),
               mock.patch.object(S.PredictiveInsightSensor, "_attr_options",
                                 ["no forecast", "solar_anticipation", "pre_heating", "normal", "unknown"], create=True)]
for p in patches:
    p.start()

ents = G.collect_all()
print(f"RESULT entities={len(ents)}")
CURRENCY = {"SEK", "EUR", "NOK", "DKK", "USD", "GBP", "CHF", "PLN"}
UNITMAP = {"°C": "temperature", "°F": "temperature", "K": "temperature_delta", "kW": "power", "W": "power",
           "kWh": "energy", "Wh": "energy", "Hz": "frequency", "L": "volume", "W/m²": "irradiance"}
temp_bad, mapped = [], []
for p, e in ents:
    if p != "sensor":
        continue
    u = G.prop(e, "native_unit_of_measurement")
    dc = G.prop(e, "device_class")
    want = "monetary" if u in CURRENCY else UNITMAP.get(u)
    if u in ("°C", "°F", "K") and dc not in ("temperature", "temperature_delta"):
        temp_bad.append(G.tkey(e))
    if want and dc is None:
        mapped.append(f"{G.tkey(e)}[{u}->{want}?]")
print("  temp-unit sensors without a temperature class:", temp_bad)
print("  unit-mapped sensors without a class:", mapped)
print(f"RESULT temp_unit_without_temp_class={len(temp_bad)}")
print(f"RESULT unit_mapped_no_class={len(mapped)}")

# (b) drive PredictiveInsightSensor over every branch of its own native_value.
ins = [e for p, e in ents if p == "sensor" and isinstance(e, S.PredictiveInsightSensor)][0]
real = dict(ins.coordinator.data or {})
variants = [None, {**real, "predictive_info": {}},
            {**real, "predictive_info": {"solar_reduction_factor": 0.5, "pre_heat_urgency": 0.0}},
            {**real, "predictive_info": {"solar_reduction_factor": 1.0, "pre_heat_urgency": 0.9}},
            {**real, "predictive_info": {"solar_reduction_factor": 1.0, "pre_heat_urgency": 0.1}}, real]
states = set()
for v in variants:
    ins.coordinator.data = v
    st = ins.native_value
    if st is not None:
        states.add(st)
ins.coordinator.data = real
opts = set(G.prop(ins, "options") or []) if G.prop(ins, "device_class") == "enum" else set()
undeclared = sorted(states - opts)
print("  predictive_optimization_insight delivered states:", sorted(states), "device_class:", G.prop(ins, "device_class"))
print(f"RESULT closed_set_delivered_states={len(states)}")
print(f"RESULT closed_set_undeclared_states={len(undeclared)}")
cats = G.catalogues()
untr = sum(1 for cn, c in cats.items() for s in states
           if s not in (c["entity"]["sensor"].get("predictive_optimization_insight", {}).get("state") or {}))
print(f"RESULT closed_set_untranslated_state_entries={untr}")
# informational: every other non-enum sensor publishing a string state
strs = [G.tkey(e) for p, e in ents if p == "sensor" and G.prop(e, "device_class") is None
        and isinstance(G.prop(e, "native_value"), str)]
print("  non-enum sensors publishing a string state (open-text or counts, not enumerable):", strs)
for p in patches:
    p.stop()
G.footer()
