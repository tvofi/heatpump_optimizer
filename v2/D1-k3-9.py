"""V2 for D1-k3-9: ticks_until_retry = boundary (step-tick) calls of the real
coordinator.async_publish_ecl110_command after a cycle publish the broker refused once, counted
over K=6 ticks: number of ticks that issued NO publish before the first retry (K means never within K).
Arms: (no_state) no ECL110 state message; (state_old) the device's state topic reports the OLD displace
(0) after the refused publish, as a subscribed ECL110 would; (null) broker accepts.
Run with --fixed after applying the one-line production edit (publish returns the topics' verdict)."""
import asyncio, logging, os, sys, tempfile
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="v2k39_"))
from types import SimpleNamespace as NS
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
logging.disable(logging.CRITICAL)
K = 6
def arm(name, fail_first, state_old):
    hass = FakeHass(); n = [0]
    hass.states.set("sensor.indoor", FakeState("21.0", unit="°C")); hass.states.set("sensor.outdoor", FakeState("-3.0", unit="°C"))
    async def pub(call):
        n[0] += 1
        if fail_first and n[0] == 1: raise RuntimeError("broker refused")
    hass.services.async_register("mqtt", "publish", pub)
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", const.CONF_ECL110_DISPLACE_SET_TOPIC: "e/set"}, entry_id="v2_"+name))
    coord._current_action = {"displace_value": -4.0, "heat_pump_on": True, "mode": "x"}
    async def go():
        await coord.async_publish_ecl110_command(-4.0, True, reason="cycle")
        if state_old:
            try: coord._async_handle_ecl110_state_message(NS(payload='{"displace": 0}'))
            except Exception as e: print("  state msg err", e)
        silent = 0; base = n[0]
        for _ in range(K):
            before = n[0]
            await coord.async_publish_ecl110_command(-4.0, True, reason="step", boundary=True)
            if n[0] > before: break
            silent += 1
        return silent, n[0] - base, coord._ecl110_current_displace
    s, extra, cur = asyncio.run(go())
    print(f"RESULT {name}: ticks_without_retry={s}/{K} boundary_publishes={extra} current_displace_after={cur}")
tag = "FIXED" if "--fixed" in sys.argv else "BASE"
arm(f"{tag} no_state", True, False)
arm(f"{tag} state_old", True, True)
arm(f"{tag} NULL accepts", False, False)
