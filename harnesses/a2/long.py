# a2 own measure: steady-state delivered kW on a long run of partial steps, return-controlled pump, unit return.
# metric: mean measured space kW over the last 8 of N partial steps (plain index of power_schedule) minus booked.
import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round12pre/D16/k2"))
import m4_effect as m
from heatpump_optimizer import pump_arbiter
N = int(sys.argv[1]); m.UNIT[0] = sys.argv[2]; m.ENTITY_STEP[0] = float(sys.argv[3]); m.Pump.CV = "return"
m.Pump.KI = float(sys.argv[4]); fb = sys.argv[5] == "1"; w0 = float(sys.argv[6])
lvl = float(os.environ.get("LVL", "2.5"))
space = [0.0, 0.0] + [lvl] * N
plan, pump, _ = m.run(space, [0.0]*len(space), water=w0, feedback=fb)
means = [m.step_means(pump, k, 1) for k in range(len(space))]
tail = means[-8:]
print("per-step", [round(x, 2) for x in means])
print(f"RESULT own_tail8_mean_kw={sum(tail)/8:.3f} booked={plan.power_schedule[-1]} starts={pump.starts} water_end={pump.tw:.1f}")
