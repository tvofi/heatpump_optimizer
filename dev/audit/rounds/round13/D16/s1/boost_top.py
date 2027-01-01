"""D16-s1-03 (this round). Metric: K between the space water set-point delivered under a live space boost and the
top a full-power plan step gets on the same entity, by the entity's own maximum.
Key: the delivered number.water value. Run:
PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/boost_top.py
Expected: exact values in REPORT.md. Baseline 9b111749. Machine: 4-core Linux container.
Hooks heatpump_optimizer.pump_arbiter:_boost_ceiling_c through pump_arbiter:apply. Perturbation: FLOW_HEAT_C_MAX
raised to 90 in pump_arbiter -> to_zero. Null control: entity maximum 60 and 70. Also reads the known open ids."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from rig import *  # noqa: F401,F403
from unittest import mock
from heatpump_optimizer import boost as B
c0, t0 = time.process_time(), time.thread_time()


def got(under, high, boost, unit="flow", overlay=True):
    c = coordinator(under, unit=unit, water_max=high)
    dt_util.freeze(at(2))
    if boost:
        asyncio.run(B.set_channel(c, B.CHANNEL_SPACE, True, refresh=False))
        if overlay:
            c._overlay_boost()
    w = run(c, at(2)); settle(c, w)
    return readings(c)[2]


for high in (60, 70, 71, 75, 80):
    full = got("full", high, False)
    for under in ("idle", "partial"):
        b = got(under, high, True)
        print(f"RESULT boost_over_{under}_max{high}={b} degC (full step {full}, shortfall {max(0.0, full - b)} K)")
with mock.patch.object(pump_arbiter, "FLOW_HEAT_C_MAX", 90.0):
    for under in ("idle", "partial"):
        b = got(under, 75, True)
        print(f"RESULT perturbed_over_{under}_max75={b} degC")
for ov in (True, False):
    print(f"RESULT known_open_03_indoor_overlay_{ov}={got('partial', 60, True, 'indoor', ov)} degC (entity max 30, max_temp 23.0)")
c = coordinator("partial", options=MODBUS, mode="Heat + DHW", tank=20.0, dhw_min=30)
w = run(c, at(2)); settle(c, w)
print(f"RESULT known_open_02_gate_over_cold_tank={readings(c)[1] - 20.0} K")
footer(c0, t0)
