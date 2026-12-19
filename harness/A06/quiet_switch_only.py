"""quiet_windows module docstring says a silent row is holdable only through a switch; test a GCHV (binary_sensor) install."""
import sys, os, re; sys.path.insert(0, os.path.dirname(__file__)); from _common import setup
a, root = setup()
from custom_components.heatpump_optimizer import quiet_windows as qw
from custom_components.heatpump_optimizer.const import CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, CONF_QUIET_SILENT_WINDOWS
cfg = {CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "binary_sensor.gchv_night_mode_frequency_reduction_active",
       CONF_QUIET_SILENT_WINDOWS: "22:00-06:00"}
enforceable = int(not qw.silent_unenforceable(cfg, lambda eid: "5"))
claim = 1 if re.search(r"which today is the capacity-limited slot\s+being a ``switch``", qw.__doc__ or "") else 0
print(f"RESULT non_switch_install_enforceable={enforceable}")
print(f"RESULT docstring_claims_switch_only={claim}")
print(f"RESULT contradiction={enforceable * claim}")
