"""D17-k1 E: Options > Thermal model (expert), every field, end to end.

Metric: per field, a value changed on the page (strings.json options.step.thermal_model data /
data_description) must change the ThermalParameters / EntryConfig of a coordinator rebuilt from
the saved entry (a restart); a later untouched submit ("A field left empty keeps its current
value and is never saved") must leave it. RESULT no_effect=<fields whose change moved nothing>,
RESULT lost_on_resubmit=<fields an untouched resubmit changed>.
Key: vars(coord._ctx._thermal_params) and coord.effective_config after rebuild.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/thermal_model_e2e.py [--perturb]
Expected at 20d2f3a9: no_effect=0, lost_on_resubmit=0. --perturb drops every thermal_model key from
the entry the coordinator is built from (a save that never reaches the model): no_effect=12.
Machine: shared sandbox, linux.
"""
import sys, asyncio, dataclasses
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post, options_flow, hass_with_states, tail
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

PERTURB = "--perturb" in sys.argv
MAP = "-7 2 7\n35 2.5 3.2 4.0\n45 2.0 2.6 3.2"
FIELDS = {
    "house_thermal_mass": 7.5, "house_heat_loss_coefficient": 0.21, "slab_thermal_mass": 3.3,
    "slab_heat_transfer": 0.55, "heat_pump_cop_nominal": 4.4, "heat_pump_max_power": 4.2,
    "heat_pump_min_power": 0.9, "compressor_modulation": "on_off", "heat_pump_cop_partload_derate": 0.08,
    "heat_pump_cop_map": MAP, "heat_pump_cop_map_includes_defrost": False, "cop_learning_enabled": False,
}


def snapshot(entry):
    opts = dict(entry.options)
    if PERTURB:
        opts = {k: v for k, v in opts.items() if k not in FIELDS}
    c = HeatPumpOptimizerCoordinator(hass_with_states(), FakeEntry(data=dict(entry.data), options=opts))
    p = {f.name: repr(getattr(c._ctx._thermal_params, f.name)) for f in dataclasses.fields(c._ctx._thermal_params)}
    cfg = c.effective_config
    e = {k: repr(cfg.get(k) if hasattr(cfg, "get") else None) for k in FIELDS}
    return {**{"p." + k: v for k, v in p.items()}, **{"c." + k: v for k, v in e.items()}}


async def post(entry_opts, change):
    flow, entry, hass = options_flow(options=entry_opts)
    shown = await flow.async_step_thermal_model(None)
    body = untouched_post(shown["data_schema"])
    body.update(change)
    body["after_save"] = "menu"
    res = await flow.async_step_thermal_model(body)
    return entry, res


async def main():
    _, base_entry = None, options_flow()[1]
    base = snapshot(base_entry)
    no_effect, lost = [], []
    for key, val in FIELDS.items():
        entry, res = await post({}, {key: val})
        if res.get("type") != "menu":
            print(f"REFUSED {key}: {res.get('errors')}")
        s1 = snapshot(entry)
        moved = sorted(k for k in s1 if s1[k] != base.get(k))
        entry2, _ = await post(dict(entry.options), {})
        s2 = snapshot(entry2)
        drift = sorted(k for k in s1 if s1[k] != s2[k])
        print(f"{key}: moved={[m for m in moved if not m.startswith('c.')][:6]} resubmit_drift={drift}")
        if not [m for m in moved if m.startswith("p.")] and not [m for m in moved if m == "c." + key]:
            no_effect.append(key)
        if drift:
            lost.append(key)
    # second-order reach: the declared modulation and the defrost flag over a map
    from heatpump_optimizer.thermal_model import declared_modulation
    reach_bad = 0
    for mode, want in (("on_off", False), ("modulating", True), ("auto", None)):
        entry, _ = await post({}, {"compressor_modulation": mode})
        cfg = {**entry.data, **({} if PERTURB else entry.options)}
        got = declared_modulation(cfg)
        print(f"compressor_modulation={mode}: declared_modulation={got}")
        reach_bad += got != want
    e_t, _ = await post({}, {"heat_pump_cop_map": MAP, "heat_pump_cop_map_includes_defrost": True})
    e_f, _ = await post({}, {"heat_pump_cop_map": MAP, "heat_pump_cop_map_includes_defrost": False})
    m_t, m_f = snapshot(e_t)["p.cop_map"], snapshot(e_f)["p.cop_map"]
    print(f"includes_defrost over a map changes the law in force: {m_t != m_f}")
    reach_bad += m_t == m_f
    print(f"RESULT reach_bad={reach_bad}")
    print("NO_EFFECT", no_effect)
    print(f"RESULT fields={len(FIELDS)}")
    print(f"RESULT no_effect={len(no_effect)}")
    print(f"RESULT lost_on_resubmit={len(lost)}")
    tail()

asyncio.run(main())
