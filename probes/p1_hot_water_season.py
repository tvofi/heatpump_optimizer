"""P1: the COP scale of a pump that draws the power it is asked for, in a season with hot water only.
Plant as the finder's (power-led, a constant gain between ask and meter); the plan re-prices its ask on the learned scale.
Real coordinator, draw_range.fold, _learn_cop."""
import sys, time
from datetime import datetime, timedelta, timezone
import numpy as np
import homeassistant.util.dt as dt
from plants import _t2_coord
from harness import learners_of
from heatpump_optimizer import draw_range as dr, thermal_model as tm
import heatpump_optimizer as pkg

DAYS = int(sys.argv[1])
GAINS = [float(g) for g in sys.argv[2].split(",")]
MODE = sys.argv[3] if len(sys.argv) > 3 else "dhw"
PLANT = sys.argv[4] if len(sys.argv) > 4 else "power"
real = dt.now


def run(gain, heat_led):
    c = _t2_coord(dhw_enabled=True, heat_pump_power_entity="sensor.kw")
    L = learners_of(c)
    p = c._thermal_params
    t = datetime(2026, 6, 1, tzinfo=timezone.utc)
    rng = np.random.default_rng(5)
    path, ref = [], {}
    for i in range(DAYS * 48):
        h = (i % 48) / 2
        out = 16 + 5 * np.sin((h - 9) / 24 * 2 * np.pi)
        space = dhw = 0.0
        cop = c._thermal_model.compute_cop(out)
        if MODE == "dhw" and (4 <= h < 5.5 or 13 <= h < 14.5):
            dhw = min(rng.uniform(6.0, 9.0) / cop, p.max_electrical_power)
        if MODE == "mild" and 4 <= h < 5.5 and i // 48 % 2 == 0:
            space = min(rng.uniform(6.0, 9.0) / cop, p.max_electrical_power)
        ask = space + dhw
        draw = gain * (ask * L.cop_scale if heat_led else ask)
        c._current_state = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=float(out),
                                           dhw_temperature=48.0, buffer_tank_temperature=35.0)
        c._current_action = {"power": space, "dhw_power": dhw}
        c._measured_power = draw
        dt.now = lambda now=t + timedelta(minutes=30 * i): now
        dr.fold(c._accuracy.draw, draw, (space, dhw), p, frozen=False, distorted=False, defrost=False)
        L._learn_cop(c._accuracy.draw)
        r = L.measured_cop.refusal
        if ask:
            ref[r] = ref.get(r, 0) + 1
        if i % (48 * 15) == 48 * 15 - 1:
            path.append(round(L.cop_scale, 3))
    dt.now = real
    return path, L.cop_samples, dr.ask_evidence(c._accuracy.draw), L.measured_cop.scale_response, len(c._accuracy.draw.samples), ref


print(pkg.__file__.split("/")[-4], "mode", MODE, "plant", PLANT, "days", DAYS, "; scale each 15 days, samples, evidence, probe, window samples, refusals")
for g in GAINS:
    t0 = time.time()
    print("gain", g, "->", run(g, PLANT == "heat"), f"{time.time()-t0:.0f}s", flush=True)
