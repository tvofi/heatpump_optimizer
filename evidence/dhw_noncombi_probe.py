"""Reviewer-built probe (not the finder's): non-combi install, DHW probe mapped at 60 degC, no buffer probe."""
import asyncio, os, sys
from datetime import datetime, timezone
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
       "outdoor_temp_entity": "sensor.outdoor", "wood_furnace_enabled": True, "external_heat_detection_enabled": True,
       "external_heat_entity": "input_boolean.stove", "wood_tank_top_entity": "sensor.wood_top",
       "wood_tank_bottom_entity": "sensor.wood_bottom", "valve_outlet_temp_entity": "sensor.outlet",
       "dhw_enabled": True, "dhw_temp_entity": "sensor.dhw"}
states = {"sensor.indoor": "21.0", "sensor.outdoor": "5.0", "sensor.wood_top": "75.0", "sensor.wood_bottom": "55.0",
          "sensor.outlet": "50.0", "sensor.dhw": "60.0"}
coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg)); coord._snapshots_loaded = True
now = datetime.now(timezone.utc)
for e, v in states.items():
    coord.hass.states.set(e, FakeState(v, last_updated=now, unit="°C"))
coord.hass.states.set("input_boolean.stove", FakeState("on", last_updated=now))
seen = []; real = coord._external_heat.update
coord._external_heat.update = lambda o: (seen.append(o), real(o))[1]
asyncio.run(coord._update_current_state())
p = getattr(coord, "_ctx", coord)._thermal_params; st = coord._external_heat.state
print(f"RESULT combi_active={p.combi_tank_active} two_tank={p.two_tank_modelled} hp_tank_temp={seen[-1].hp_tank_temp} "
      f"free_heat_kw={st.free_heat_kw:.3f} wood_energy_kwh={st.wood_energy_kwh}")
