"""P1: heat-pump power meter has no upper bound -> persisted lifetime kWh/cost. usage: r_power.py [RAW=65535] [UNIT=W]."""
# Run from the repository root with PYTHONPATH=tests/hastub:tests:custom_components (common.py and coordkit.py beside it).
# Exit 1: the fault shows. Control (exit 0): r_power.py 2000 W
import sys, asyncio; sys.path[:0]=[__file__.rpartition("/")[0] or "."]
from common import *
from datetime import timedelta
raw = sys.argv[1] if len(sys.argv)>1 else "65535"; unit = sys.argv[2] if len(sys.argv)>2 else "W"
c = make({"sensor.p":FakeState(raw,unit=unit)},{"heat_pump_power_entity":"sensor.p"})
async def go():
    await READ(c)
    now = dt_util.now()
    c._pending_prediction = {"when": now-timedelta(minutes=30), "power":2.0, "split":(2.0,0.0), "space_power":2.0, "dhw_power":0.0, "spot_price":1.0, "grid_fee":0.0, "predicted_temp":21.0, "mode":None}
    c._record_accuracy()
    for t in list(asyncio.all_tasks()):
        if t is not asyncio.current_task(): t.cancel()
asyncio.run(go())
t=c._energy_totals
print(f"raw={raw} {unit}: measured_kw={c._measured_power} total_energy_kwh={t['total_energy_kwh']:.4g} total_cost={t['total_cost']:.4g} nameplate_kw={c._thermal_params.max_electrical_power}")
sys.exit(1 if t['total_energy_kwh'] > 4*c._thermal_params.max_electrical_power else 0)
