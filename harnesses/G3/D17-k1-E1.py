"""Lens-2 harness for D17-k1-E1 (independent).
Promise: strings.json options.step.quick_setup.description "Change an answer and submit, and the
  thermal model is re-derived from the questionnaire"; docs/setup.md:193-195 "each pre-filled with
  the entry's own recorded answer"; data_description.buffer_tank "On records a store-sized volume
  (500 litres; the shipped default of 35 litres models a small hydraulic separator...)";
  wood_buffer_tank "...without one this only records the tank".
Start state (unlike the finder's, which builds the 'yes' through the page itself): an entry whose
  stored data already says the answers -- buffer_tank_volume 500, wood furnace on, wood tank volume
  800 L with both probes -- as a hand-entered/older entry holds them. One answer is changed per
  case on the Configure page (as a user posts it: the page's suggested values, the changed
  answer, and a cleared optional selector omitted, as HA's frontend omits it), then:
  (a) the coordinator rebuilt from the saved entry: thermal_params.buffer_tank_volume /
      effective config wood probes / wood tank volume;
  (b) the answer the page suggests on its next render.
Metric: not_applied = cases where (a) still shows the old state or (b) suggests the old answer.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys
sys.path[:0] = ["tests", "custom_components"]
import voluptuous as vol
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow, const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

ENTRY = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.i", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o",
         const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.p",
         const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_BUFFER_TANK_VOLUME: 500.0,
         const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TANK_VOLUME: 800.0,
         const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt", const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wb"}

def hass():
    h = FakeHass()
    for e, v in (("sensor.i", "21"), ("sensor.o", "0"), ("sensor.p", "1"), ("sensor.wt", "75"), ("sensor.wb", "45")):
        h.states.set(e, FakeState(v))
    return h

def post_of(form):
    out = {}
    for m in form["data_schema"].schema:
        k = str(getattr(m, "schema", m)); d = getattr(m, "default", vol.UNDEFINED)
        if d is not vol.UNDEFINED:
            out[k] = d() if callable(d) else d
        else:
            s = (getattr(m, "description", None) or {}).get("suggested_value")
            if s is not None:
                out[k] = s
    return out

async def page(data, options):
    h = hass()
    entry = FakeEntry(data=dict(data), options=dict(options), entry_id="l2e1")
    h.config_entries.entries.append(entry)
    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry); flow.hass = h
    return flow, entry, await flow.async_step_quick_setup(None)

def model(entry):
    c = HeatPumpOptimizerCoordinator(hass(), FakeEntry(data=dict(entry.data), options=dict(entry.options)))
    eff = c.effective_config
    g = (lambda k: eff.get(k)) if hasattr(eff, "get") else (lambda k: getattr(eff, k, None))
    return {"buffer_L": c.thermal_params.buffer_tank_volume, "wood_top": g(const.CONF_WOOD_TANK_TOP_ENTITY),
            "wood_bottom": g(const.CONF_WOOD_TANK_BOTTOM_ENTITY), "wood_L": g(const.CONF_WOOD_TANK_VOLUME)}

async def case(name, change, drop, check_key, want_answer, model_ok):
    flow, entry, form = await page(ENTRY, {})
    before_sug = post_of(form)
    before = model(entry)
    post = post_of(form)
    for k in drop: post.pop(k, None)
    post.update(change); post["after_save"] = "menu"
    await flow.async_step_quick_setup(post)
    after = model(entry)
    _, _, form2 = await page(entry.data, entry.options)
    sug = post_of(form2).get(check_key)
    ok = model_ok(before, after) and (want_answer is None or sug == want_answer)
    print(("OK   " if ok else "FAIL ") + f"{name}: model {before} -> {after}; suggested {check_key}: {before_sug.get(check_key)!r} -> {sug!r}")
    return ok

async def main():
    res = []
    res.append(await case("buffer_tank yes->no", {"buffer_tank": False}, (), "buffer_tank", False,
                          lambda b, a: a["buffer_L"] < 100))
    res.append(await case("wood_buffer_tank yes->no (probes left on the page)", {"wood_buffer_tank": False}, (), "wood_buffer_tank", False,
                          lambda b, a: a["wood_L"] != b["wood_L"] or a["wood_top"] != b["wood_top"]))
    res.append(await case("wood_buffer_tank yes->no, both probes cleared", {"wood_buffer_tank": False},
                          (const.CONF_WOOD_TANK_TOP_ENTITY, const.CONF_WOOD_TANK_BOTTOM_ENTITY), "wood_buffer_tank", False,
                          lambda b, a: not a["wood_top"] and not a["wood_bottom"]))
    res.append(await case("wood top probe cleared", {}, (const.CONF_WOOD_TANK_TOP_ENTITY,), const.CONF_WOOD_TANK_TOP_ENTITY, None,
                          lambda b, a: not a["wood_top"]))
    # null control: an answer derive writes explicitly
    res.append(await case("CONTROL dhw_tank yes->no", {"dhw_tank": False}, (), "dhw_tank", False, lambda b, a: True))
    # yes from an entry with no wood tank recorded
    base2 = {k: v for k, v in ENTRY.items() if k not in (const.CONF_WOOD_TANK_VOLUME, const.CONF_WOOD_TANK_TOP_ENTITY, const.CONF_WOOD_TANK_BOTTOM_ENTITY)}
    global ENTRY_SAVE
    flow, entry, form = await page(base2, {})
    post = post_of(form); post.update({"wood_buffer_tank": True}); post["after_save"] = "menu"
    await flow.async_step_quick_setup(post)
    _, _, f2 = await page(entry.data, entry.options)
    s = post_of(f2).get("wood_buffer_tank")
    ok = s is True
    print(("OK   " if ok else "FAIL ") + f"wood_buffer_tank no-record->yes (no probe): stored wood_L={model(entry)['wood_L']}; next page suggests {s!r}")
    res.append(ok)
    ctrl = res[4]
    print(f"RESULT cases={len(res) - 1} (control excluded)")
    print(f"RESULT not_applied={sum(1 for i, r in enumerate(res) if not r and i != 4)}")
    print(f"RESULT control_ok={ctrl}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")

asyncio.run(main())
