"""The builder's lower figure: the plan's lowest room against the comfort floor of the same step (one and two zones, with a thermometer, 5 C swing)."""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import more, row1 as r1, numpy as np
cap = {}; orig = r1.so.make_hass_and_coord
def mk(cfg):
    h, c, x = orig(cfg); cap["c"] = c; return h, c, x
r1.so.make_hass_and_coord = mk
for z in (1, 2):
    for end in (13, -24):
        o = more.one(z, "live", "swing and sun", 4.0, end); c = cap["c"]; start = more.cm.plan_step_start(r1.so.NOW); room = c._optimization_result.room_temp_trajectory
        lim = [c._opt_config.get_temp_bounds((a := start + i * r1.H / 4).hour + a.minute / 60, when=a)[0] for i in range(len(room))]
        m = np.array(room) - np.array(lim); i = int(np.argmin(m)); tgt = c._opt_config
        print(f"{z} zone, forecast {'ended' if end > 0 else 'covers the plan'}: lowest room {o['min_in_true_weather']}, smallest margin over the floor {m.min():+.2f} C at step {i} (room {room[i]:.2f}, floor {lim[i]:.2f}); mean kW {o['space_kw']}; plan hash {o['hash']}")
