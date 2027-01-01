"""S291: a full tank refuses heat; the re-solve is announced at debug level (the manifest's logger, switched on from the UI)."""
import logging
from hx import *
class H(logging.Handler):
    def emit(self, r):
        if "Buffer cap" in r.getMessage(): print("LOG", r.levelname, r.getMessage())
L = logging.getLogger("custom_components.heatpump_optimizer"); L.setLevel(logging.DEBUG); L.addHandler(H())
o = opt_of(house(dhw=False, mixing_valve_mode="manual", buffer_tank_volume=300.0), hours=24.0)
s = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=5.0, buffer_tank_temperature=60.0)
show("plan", o.optimize(inputs=inputs(s, 48, 5.0, np.r_[np.full(8, .05), np.full(40, 5.)])))
