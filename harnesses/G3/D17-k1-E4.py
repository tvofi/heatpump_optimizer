"""Lens-2 harness for D17-k1-E4 (independent).
Promise: strings.json options.step.thermal_model.description "with Two-zone model set to
  Automatic, saving a zone value turns the two-zone model on"; thermal_model_zones two_zone_mode
  "Automatic uses two-zone as soon as any zone value has ever been saved"; the heat-loss fields'
  own help "Two-zone systems only. How fast the upper/lower floor loses heat ...".
Driving (differs from the finder's): an entry with hot water and a single-zone house; the user
  enters BOTH per-floor heat losses together on the Two-zone model page (mode left at its
  shown value, Automatic), the natural way to give per-zone losses; then the entry is set up
  again (coordinator rebuilt from the saved entry).
Metrics: two_zone_enabled after the save; effect = whether any ThermalParameters field differs
  from the pre-save coordinator (i.e. whether the saved values reach the model at all).
Control: the same save with both per-floor thermal masses instead.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, dataclasses
sys.path[:0] = ["tests", "custom_components"]
import voluptuous as vol
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow, const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

ENTRY = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.i", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o",
         const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.p",
         const.CONF_DHW_TANK_VOLUME: 200.0}

def hass():
    h = FakeHass()
    for e, v in (("sensor.i", "21"), ("sensor.o", "-4"), ("sensor.p", "1")):
        h.states.set(e, FakeState(v))
    return h

def shown(schema):
    out = {}
    for m, v in schema.schema.items():
        k = str(getattr(m, "schema", m))
        inner = getattr(v, "schema", None)
        if isinstance(inner, vol.Schema):
            out[k] = shown(inner); continue
        d = getattr(m, "default", vol.UNDEFINED)
        if d is not vol.UNDEFINED:
            out[k] = d() if callable(d) else d
        else:
            s = (getattr(m, "description", None) or {}).get("suggested_value")
            if s is not None:
                out[k] = s
    return out

def params(entry):
    c = HeatPumpOptimizerCoordinator(hass(), FakeEntry(data=dict(entry.data), options=dict(entry.options)))
    p = c._ctx._thermal_params
    return {f.name: getattr(p, f.name) for f in dataclasses.fields(p)}

async def save(values):
    h = hass()
    entry = FakeEntry(data=dict(ENTRY), options={}, entry_id="l2e4")
    h.config_entries.entries.append(entry)
    before = params(entry)
    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry); flow.hass = h
    form = await flow.async_step_thermal_model_zones(None)
    body = shown(form["data_schema"])
    mode_shown = body.get("mode", {}).get(const.CONF_TWO_ZONE_MODE)
    body.setdefault("zones", {}).update(values)
    body["after_save"] = "menu"
    await flow.async_step_thermal_model_zones(body)
    after = params(entry)
    changed = sorted(k for k in after if after[k] != before[k])
    return mode_shown, {k: entry.options.get(k) for k in values}, after["two_zone_enabled"], changed

async def main():
    for name, vals in (("heat_loss_pair", {"upper_floor_heat_loss": 0.09, "lower_floor_heat_loss": 0.13}),
                       ("CONTROL thermal_mass_pair", {"upper_floor_thermal_mass": 3.5, "lower_floor_thermal_mass": 11.0})):
        mode, stored, on, changed = await save(vals)
        print(f"# {name}: mode shown={mode!r}; stored={stored}; two_zone_enabled={on}; ThermalParameters fields changed={changed}")
        tag = name.split()[-1]
        print(f"RESULT {tag}_two_zone_enabled={on}")
        print(f"RESULT {tag}_model_fields_changed={len(changed)}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")

asyncio.run(main())
