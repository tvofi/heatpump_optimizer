"""Reviewer's own: the setup overview (render_text_summary) and describe_setup of a grid of houses, printed as JSON.
usage: PYTHONPATH=tests:tests/hastub python3 topology_views.py <checkout> <out.json>"""
import sys, json, itertools
sys.path.insert(0, sys.argv[1] + "/custom_components")
from heatpump_optimizer import topology as t
out = {}
W = {"none": {}, "wood": {"wood_furnace_enabled": True, "wood_tank_volume": 750}, "wood+top": {"wood_furnace_enabled": True, "wood_tank_volume": 750, "wood_tank_top_temp_entity": "sensor.w"}, "wood+bottom": {"wood_furnace_enabled": True, "wood_tank_volume": 750, "wood_tank_bottom_temp_entity": "sensor.w"}}
for zones, valve, dhw, (wn, w), lang in itertools.product((1, 2), ("none", "manual"), ("off", "own", "combi"), W.items(), ("en", "sv", "de", "fi", "nb", "da")):
    c = {"mixing_valve_mode": valve, "buffer_tank_volume": 500, "dhw_enabled": dhw != "off", "dhw_combi_tank_enabled": dhw == "combi", **w}
    if zones == 2: c.update(two_zone_enabled=True, lower_floor_temp_entity="sensor.l")
    try: s = t.describe_setup(c, lang)
    except Exception as e: s = None; out[f"{zones}z {valve} dhw={dhw} {wn} {lang}"] = repr(e); continue
    out[f"{zones}z {valve} dhw={dhw} {wn} {lang}"] = [t.render_text_summary(s), json.dumps(s, sort_keys=True, default=str)]
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1, sort_keys=True)
