"""D4-s2: the EV blueprint's default 5/2 kW thresholds against a charger whose own draw is in the headroom it reads.

METRIC: (fuse, constant house load, charger) cells in which the charger starts and is then switched 4+ times in 48 sensor
  updates (24 h at the 30 min cycle) though nothing in the house changes; of the cells in which it starts.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/ev_cycle.py
EXPECTED: the RESULT lines in REPORT.md, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: coordinator:HeatPumpOptimizerCoordinator._power_headroom, blueprints/automation/charge_ev_from_grid_headroom.yaml
PERTURBATION: --perturb raises the start threshold to charger power + stop + 0.1 kW -> cycling cells go to zero.
NULL CONTROL: a 0 kW charger: the same loop, no switching after the start.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig, bp
from harness import FakeEntry, FakeHass
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
WIDE = "--perturb" in sys.argv
def day(fuse_a, base, charger, coord):
    auto = bp.load("charge_ev_from_grid_headroom", charger_switch="switch.ev",
                   **({"start_above_kw": charger + 2.1} if WIDE else {}))
    above, below = float(auto["trigger"][0]["above"]), float(auto["trigger"][1]["below"])
    stop = float(auto["action"][0]["choose"][0]["conditions"][0]["above"])
    on, toggles, last, started = False, 0, None, False
    for _ in range(48):
        coord._measured_house_power = base + (charger if on else 0.0)
        out = coord._power_headroom(); h = out["headroom_kw"]
        # numeric_state fires on entering its range; the first reading counts as entering
        fired = (h > above and not (last is not None and last > above)) or (h < below and not (last is not None and last < below))
        if fired:
            want = h > stop
            toggles += want != on; started |= want; on = want
        last = h
    return started, toggles
cells = {}
for fuse in (16, 20, 25):
    coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={**rig.BASE, "main_fuse_amperes": fuse, "main_fuse_phases": 3}))
    for base in (0.5, 1.5, 3.0, 4.5):
        for charger in (0.0, 3.7, 7.4, 11.0):
            cells[fuse, base, charger] = day(fuse, base, charger, coord)
for f in (16, 20, 25):
    print(f"CELL fuse {f} A:", {(b, c): t for (ff, b, c), (s, t) in cells.items() if ff == f})
real = {k: v for k, v in cells.items() if k[2]}
start = [k for k, v in real.items() if v[0]]; cyc = [k for k in start if real[k][1] >= 4]
print(f"RESULT cells_started={len(start)}/{len(real)} count")
print(f"RESULT cells_cycling={len(cyc)}/{len(start)} count")
for c in (3.7, 7.4, 11.0):
    print(f"RESULT cycling_{c}kW={sum(k[2] == c for k in cyc)}/{sum(k[2] == c for k in start)} count")
print(f"RESULT worst_switches_per_day={max(real[k][1] for k in start)} count")
print(f"RESULT control_0kW_cycling={sum(v[1] >= 4 for k, v in cells.items() if not k[2])} count")
fl = [(sum(1 for k in cyc if k[0] != f) / max(1, sum(1 for k in start if k[0] != f))) for f in (16, 20, 25)] + [
      (sum(1 for k in cyc if k[2] != c) / max(1, sum(1 for k in start if k[2] != c))) for c in (3.7, 7.4, 11.0)]
print("RESULT leave_one_out_share=" + ",".join(f"{x:.2f}" for x in fl) + " ratio")
rig.tail()
