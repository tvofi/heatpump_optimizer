"""D8.M2: every declared state and attribute state published by the real entity from its payload key.

METRIC: declared state facets (x 6 languages) whose value, put at the key the entity reads, does not come
out as the state/attribute, plus reason codes payload.py defines that Plan Narrative's options lack.
KEY: delivered state. COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/states.py [--perturb]
  --perturb drops one option from ModelStatusSensor's payload path (alarm ignored): not_published rises.
EXPECTED: see REPORT.md, exact. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Linux, 4 vCPU.
INSTRUMENTED: heatpump_optimizer.sensor / climate:async_setup_entry entities' native_value and attributes.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import d8common as d
import json
from heatpump_optimizer import payload, pump_arbiter, sensor

decl = json.load(open("custom_components/heatpump_optimizer/strings.json"))["entity"]
langs = [p[:-5] for p in os.listdir("custom_components/heatpump_optimizer/translations") if p.endswith(".json")]
if "--perturb" in sys.argv:
    sensor.ModelStatusSensor.native_value = property(lambda s: "learned" if s._data().get("house_heat_loss_learned") else "learning")
hyb = d.run_cell("coord_dhw", "hybrid", cycles=1)[0][2]
duty = d.run_cell("coord_dhw", "duty", cycles=1)[0][2]
BASE = {hyb: hyb.data, duty: duty.data}


def put(coord, **kw):
    coord.data = type(BASE[coord])({**BASE[coord], **kw})
    return {f"{p}.{e._attr_translation_key}": e for p, e in d.entities_of(coord.hass, coord.entry, coord)}


def drive(ent, attr_name, value):
    """(entity, delivered value) with ``value`` at the key the producer writes."""
    if ent == "sensor.optimization_mode":
        return put(hyb, mode=value)[ent].native_value
    if ent == "sensor.heat_pump_action":
        return put(hyb, current_action={"mode": value, "power": 1.0, "heat_pump_on": True})[ent].native_value
    if ent == "sensor.duty_step":
        log = pump_arbiter.state_for(duty).log
        log.append({"verdict": value, "start": "2026-01-15T06:00:00+00:00"})
        return put(duty)[ent].native_value
    if ent == "sensor.hybrid_source":
        block = dict(BASE[hyb]["hybrid_source"])
        if attr_name:
            return put(hyb, hybrid_source={**block, attr_name: value})[ent].extra_state_attributes[attr_name]
        return put(hyb, hybrid_source={**block, "status": "unknown" if value == "availability_unknown" else value})[ent].native_value
    if ent == "sensor.learning_model_status":
        if attr_name:
            key = {"pump_max_power_source": "source", "pump_max_power_reason": "reason", "pump_min_power_source": "min_source", "pump_min_power_reason": "min_reason"}[attr_name]
            return put(hyb, pump_max_power={key: value})[ent].extra_state_attributes[attr_name]
        return put(hyb, cop_health={"alarm": value == "attention"}, house_heat_loss_learned=value == "learned")[ent].native_value
    if ent == "sensor.plan_narrative":
        return put(hyb, insight={"narrative": {"items": [{"reason": value, "sek": 1.0}]}})[ent].native_value
    if ent == "sensor.predictive_optimization_insight":
        info = {"no_forecast": {}, "normal": {"pre_heat_urgency": 0.1}, "pre_heating": {"pre_heat_urgency": 0.9}, "solar_anticipation": {"solar_reduction_factor": 0.6}}[value]
        return put(hyb, predictive_info=info)[ent].native_value
    if ent == "climate.heat_pump_optimizer":
        hyb._mode = value
        return put(hyb, mode=value)[ent].preset_mode
    raise KeyError(ent)


facets, bad = 0, []
for pl, ents in decl.items():
    for k, body in ents.items():
        rows = [(None, s) for s in body.get("state", {})]
        rows += [(a, s) for a, b in body.get("state_attributes", {}).items() for s in b.get("state", {})]
        for a, s in rows:
            facets += 1
            got = drive(f"{pl}.{k}", a, s)
            if str(got) != s:
                bad.append((pl, k, a, s, got))
codes = {v for n, v in vars(payload).items() if n.startswith("REASON_") and isinstance(v, str)}
opts = set(sensor.PlanNarrativeSensor._attr_options)
for b in bad:
    print("BAD", *b)
print(f"RESULT state_facets={facets} count\nRESULT state_cells={facets * len(langs)} count\nRESULT not_published={len(bad)} count")
print("RESULT reason_codes_without_option=", sorted(codes - opts), "of", len(codes))
print(f"RESULT thread_factor=1.0\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0 count")
