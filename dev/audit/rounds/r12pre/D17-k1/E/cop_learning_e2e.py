"""D17-k1 E: thermal_model.cop_learning_enabled and heat_pump_cop_map against the learned COP correction.

Oracles (strings.json options.step.thermal_model.data_description):
 cop_learning_enabled: "Off, nothing is learned and the plan uses your map or the nominal COP at
   the configured COP scale".
 heat_pump_cop_map: "Changing the map restarts the learned COP correction."
A COP scale of 0.80 is learned and saved; the page is then saved through the options flow and a
coordinator rebuilt from the entry over the same store (a restart / the reload a save triggers).
RESULT violations=<arms where ThermalParameters.cop_scale in force differs from the oracle>;
arms: learning off -> configured scale; map changed -> configured scale; null arm (learning on,
map untouched) -> 0.80 kept.
Key: coord._ctx._thermal_params.cop_scale after _async_load_thermal_learning.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/cop_learning_e2e.py [--perturb]
Expected at 20d2f3a9: violations=0. --perturb makes coordinator.learns_cop answer True always:
violations=1 (the off arm).
Machine: shared sandbox, linux.
"""
import sys, asyncio
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post, options_flow, hass_with_states, tail, BASE
from heatpump_optimizer import coordinator as cm
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

if "--perturb" in sys.argv:
    cm.learns_cop = lambda cfg: True
MAP1 = "-7 2 7\n35 2.5 3.2 4.0\n45 2.0 2.6 3.2"
MAP2 = "-7 2 7\n35 2.7 3.4 4.2\n45 2.2 2.8 3.4"


async def main():
    viol = []
    for arm, change, want in (("null (on, map untouched)", {}, 0.80),
                              ("learning off", {"cop_learning_enabled": False}, None),
                              ("map changed", {"heat_pump_cop_map": MAP2}, None)):
        hass = hass_with_states()
        flow, entry, _ = options_flow(options={"heat_pump_cop_map": MAP1}, hass=hass)
        entry.entry_id = "cop_" + arm.split()[0]
        c = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(entry.data), options=dict(entry.options), entry_id=entry.entry_id))
        await c._async_load_thermal_learning()
        c._apply_cop_scale(0.80)
        c._cop_samples = 30
        await c._async_save_thermal_learning()
        shown = await flow.async_step_thermal_model(None)
        body = untouched_post(shown["data_schema"]); body.update(change); body["after_save"] = "menu"
        await flow.async_step_thermal_model(body)
        c2 = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(entry.data), options=dict(entry.options), entry_id=entry.entry_id))
        await c2._async_load_thermal_learning()
        got = c2._ctx._thermal_params.cop_scale
        configured = c2._ctx._config.cop_scale
        expect = configured if want is None else want
        ok = abs(got - expect) < 1e-9
        print(f"{arm}: cop_scale in force={got:.3f} expected={expect:.3f} (configured {configured})")
        if not ok:
            viol.append(arm)
    print(f"RESULT arms=3")
    print(f"RESULT violations={len(viol)}")
    tail()

asyncio.run(main())
