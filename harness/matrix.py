"""Every cell of the space block's release test in one tree: out.json {cell: [plain, resume]}."""
import sys, json, itertools, collections
sys.path[:0] = ["tests", "custom_components"]
out = sys.argv[1]; sys.argv = sys.argv[:1]
from dataclasses import replace
from datetime import timedelta
from plants import _NH_NOW, _nh_cycle, _nh_plan
from heatpump_optimizer import boost, away, zone_groups as zg
from heatpump_optimizer.zone_solver import zone_comforts
rooms = [14 + .25 * i for i in range(37)]
plan = _nh_plan([21.0] * 8, start=_NH_NOW - timedelta(minutes=15))
def groups(spec):
    return tuple(zg.ZoneGroupSpec(f"z{i}", "Zone", emitter_share=s, comfort_min_c=f, comfort_day_c=f + 1., comfort_max_c=f + 4.) for i, (f, s) in enumerate(spec))
KINDS = {"one": None, "two_floor": "2z", "g_same": [(19., .5), (19., .5)], "g_low_first": [(17., .5), (21., .5)], "g_high_first": [(21., .5), (17., .5)],
         "g_unheated_first": [(12., 0.), (21., 1.)], "g_unheated_first_warm": [(21., 0.), (17., 1.)], "g_unheated_last": [(19., 1.), (12., 0.)]}
res = {}
def cells(c, tag):
    for room in rooms:
        ctx = c._ctx; st = replace(ctx._current_state, room_temperature=room)
        c._ctx = replace(ctx, _current_state=st)
        snap = c.arbiter_inputs()
        res[f"{tag}|{room}"] = [boost.block_release_reason(c, "space", _NH_NOW, snap, resume=r) for r in (False, True)]
        c._ctx = ctx
for (kind, spec), indoor, outdoor, aw in itertools.product(KINDS.items(), (20., None), (5., -15.), (None, 16.)):
    for floor in ((14., 15., 16., 16.5, 17., 18., 19., 20., 21., 22.5) if spec in (None, "2z") else (19.,)):
        c = _nh_cycle(indoor, None, two_zone=spec == "2z", outdoor=outdoor, plan=plan)
        ctx = c._ctx; opt, par = replace(ctx._opt_config, min_temp=floor), ctx._thermal_params
        if isinstance(spec, list):
            g = groups(spec); opt = replace(opt, zones=zone_comforts(g)); par = replace(par, zone_groups=g)
        c._ctx = replace(ctx, _opt_config=opt, _thermal_params=par)
        if aw: c._away_state = away.AwayState(active=True, target_temperature=aw)
        cells(c, f"{kind}|indoor={indoor}|out={outdoor}|away={aw}|floor={floor}")
json.dump(res, open(out, "w"))
print(len(res), "cells")
