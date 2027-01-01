from custom_components.heatpump_optimizer import fault_log as f
for s in ("4294967295","4294967294"): print(s, f.flag_text("sensor.pump_fault", s))
