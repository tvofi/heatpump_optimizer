"""arms.py LIVE.py: adds the design's arms to the acceptance harness's live.py (d12_layered at 3cd943a77b)."""
import sys

f = sys.argv[1]
s = open(f).read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a)
    s = s.replace(a, b)


rep('''    "mean": (COMBI, lambda s: ((s.probe + s.low) / 2,) * 2),
''', '''    "mean": (COMBI, lambda s: ((s.probe + s.low) / 2,) * 2),
    # the design's two zones, on the spike tree, two probes or one; "whole1" gives the upper zone the whole coil and no preheat
    "zones2": (COMBI, lambda s: (s.probe, s.low)),
    "zones1": (COMBI, lambda s: (s.probe, s.low if carried is None else carried)),
    "whole1": (COMBI, lambda s: (s.probe, s.low if carried is None else carried)),
''')
rep('if (arm != "split") != bool(params.combi_tank_active):',
    'ZONES = arm in ("zones2", "zones1", "whole1")\n'
    'if params.dhw_effectiveness == 1.0 if ZONES else (arm != "split") != bool(params.combi_tank_active):')
rep('cfg = dataclasses.replace(', '''if arm == "whole1":
    params = dataclasses.replace(params, dhw_effectiveness=C["combi_dhw_effectiveness"], dhw_preheat_effectiveness=0.0)
carried = None
cfg = dataclasses.replace(''')
rep('''        t = time.process_time()
''', '''        if ZONES:
            params = dataclasses.replace(params, dhw_inlet_current=params.dhw_feed_temp(C["dhw_inlet_temp"], low))
        t = time.process_time()
''')
rep('''        if not m % 360:
''', '''        carried = float(plan.buffer_temp_trajectory[4]) if len(plan.buffer_temp_trajectory or ()) else None
        if not m % 360:
''')
open(f, "w").write(s)
