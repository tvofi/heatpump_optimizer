exec(open(__file__.rsplit("/",1)[0]+"/h_lib.py").read())
@chk(14)
def _():
    c = hp("const")
    return f"flow stores dhw_enabled False per in-file check {find(E, r'_FLOW_CONFIG.get\(const.CONF_DHW_ENABLED\) is False')}; comment present tense 'the config flow produces ... (hot water on with a 200 L tank)': {bool(find(E,'thermometer; hot water on with a 200 L tank'))}"
@chk(30)
def _():
    t = hp("topology"); c = hp("const")
    a = {x["key"]: x for x in t.rank_sensor_gaps({})}
    cfg = {c.CONF_DHW_TEMP_ENTITY: "sensor.x", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.y", c.CONF_HOUSE_POWER_ENTITY: "sensor.z"}
    b = {x["key"]: x for x in t.rank_sensor_gaps(cfg, hp_kw=[3]*96, house_kw=[5]*96)}
    nm = [k for k in next(iter(a.values())) if "sek" in k.lower() or "value" in k or "cost" in k]
    return f"value fields {nm}; configured rows: {[(k, [b[k][n] for n in nm]) for k in cfg if k in b]}; docstring: {ast.get_docstring(func(P+'topology.py','rank_sensor_gaps')).split(chr(10))[0]!r}"
@chk(32)
def _():
    pr = hp("presets"); cf = hp("config_flow")
    g = take(E, "_derived"); g["presets"] = pr; g["const"] = hp("const")
    d = g["_derived"](pr.STRUCTURE_MASONRY, pr.ERA_PRE_1960, pr.FOUNDATION_BASEMENT, 180.0, pr.EMITTER_RADIATORS, pr.EMITTER_FLOOR, True, 0.5)
    pages = {}
    for f in cf._OPTION_FIELDS:
        if f.key in d: pages.setdefault(getattr(f, "step", getattr(f,"page",None)), []).append(f.key)
    return f"derived keys={len(d)}; by page={ {k: len(v) for k,v in pages.items()} }"
run()
