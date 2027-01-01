from custom_components.heatpump_optimizer import inputs
from harness import FakeHass, FakeState
h=FakeHass({"number.z":FakeState("21.0",attributes={"step":0,"min":5,"max":30})})
print(inputs.setpoint_step(h,"number.z"))
try: print(inputs.on_entity_grid(h,"number.z",21.3))
except Exception as e: print(type(e).__name__)
