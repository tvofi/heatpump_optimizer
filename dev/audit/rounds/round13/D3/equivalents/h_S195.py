from custom_components.heatpump_optimizer import fault_log as f
for e in ("sensor.a","binary_sensor.a"):
  for s in ("0","-0","0.0","1e-400","1","on","off","0x0","\u0660","-1","nan","","00","1e-320","4294967296"): print(e,s, f.flag_text(e, s))
