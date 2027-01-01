"""A house on holiday dates with the mold guard on: how many floors the cold watch keeps, and how often it writes them.

usage: mold_floors.py <spike dir> <tree>   (ten days away at 16, outdoor from -8 to 4, humidity 55 %, a cycle of 10 min)
"""
import json, sys
spike, tree = sys.argv[1:3]; sys.path[:0] = [spike, tree+'/tests/hastub', tree+'/custom_components']
import numpy as np
from datetime import datetime, timedelta, timezone
import cold_watch as cw
from heatpump_optimizer import away, whatif
from heatpump_optimizer.optimizer import OptimizationConfig
rng = np.random.default_rng(3); z = datetime(2026, 1, 20, tzinfo=timezone.utc)
opt = OptimizationConfig(target_temp=21., min_temp=19., max_temp=23., comfort_temp_day=21., comfort_temp_night=19.5)
gone = away.AwayState(active=True, setback_temperature=16., target_temperature=16.)
for guard in (False, True):
    s = cw.Cold(); saved = 0; most = 0; seen = []
    for i in range(1440):
        out = round(-2+6*np.sin(2*np.pi*i/144)+rng.normal(0, .2), 1)
        mold = (lambda o: np.minimum(whatif.mold_floors_for(o, 55., 17.5, .7), 21.)) if guard else (lambda o: None)
        f = away.delivered_floor_c(opt, gone, z+timedelta(minutes=10*i), frozenset(), out, mold); seen.append(f)
        s2 = cw.step(s, z+timedelta(minutes=10*i), f-.8, f); saved += cw.worth_keeping(s, s2); s = s2; most = max(most, len(s.floors))
    print(f"mold guard {guard}: floor {min(seen):.2f}..{max(seen):.2f}, {len(set(seen))} values, floors kept at most {most}, stored {saved} times in 1440 cycles, {len(json.dumps(cw.dump(s)))} bytes")
