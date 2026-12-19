import sys; sys.path[:0]=["tests","custom_components"]
from heatpump_optimizer import config_flow as cf
from heatpump_optimizer.entry_config import EntryConfig
for unit in ("flow","return"):
    c = {"pump_duty_mode":"control","space_setpoint_entity":"number.m4_set","space_setpoint_unit":unit,
         "heat_pump_return_temp_entity":"sensor.m4_return","heat_pump_power_entity":"sensor.m4_power",
         "heat_pump_mode_entity":"select.m4_mode","dhw_setpoint_entity":"number.m4_dhw",
         "space_setpoint_power_feedback":True,"heat_pump_min_power":1.0,"heat_pump_max_power":4.0,
         "dhw_hysteresis_entity":"sensor.hyst"}
    e = EntryConfig.from_mapping(c)
    print(unit, "parsed unit", e.space_setpoint_unit, "fb", e.space_setpoint_power_feedback,
          "feedback field offered", cf._water_space_setpoint(c),
          "power_errors", cf._power_errors(c, {}), "partload", cf._partload_errors(c, {}),
          "collision", cf._written_entity_collision(c))
f = {"freq_control_mode":"control","compressor_freq_entity":"number.freq"}
print("freq needs number rule satisfied:", bool(f.get("compressor_freq_entity")))
