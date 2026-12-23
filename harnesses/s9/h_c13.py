exec(open(__file__.rsplit("/",1)[0]+"/h_lib.py").read())
@chk(13)
def _():
    D = hp("thermal_model").ThermalState()
    return f"ThermalState() lower={D.lower_floor_temperature} indoor={getattr(D,'indoor_temperature',None)}; check compares lower with: {[l for _,l in find(E, r'_blind\[\"lower_floor_temperature\"\] == ')]}; comment names 'lower floor' as published default: {bool(find(E,'or the lower floor, what gets published IS the dataclass'))}"
@chk(14)
def _():
    return f"flow DEFAULT_DHW_ENABLED={hp('const').DEFAULT_DHW_ENABLED}; in-file assert: {bool(find(E,'untouched wizard answers the presence question no'))}; _FLOW_CONFIG dhw_enabled check: {find(E, r'_FLOW_CONFIG.get\(const.CONF_DHW_ENABLED\) is False')}"
@chk(15)
def _():
    return f"comment says 'so hot water is on': {bool(find(E,'so hot water is on'))}; same file asserts dhw_enabled False for untouched flow: {find(E, r'_FLOW_CONFIG.get\(const.CONF_DHW_ENABLED\) is False')}"
@chk(16)
def _():
    cf = hp("config_flow"); hc = mod("harness") if False else None
    f = cf.HeatPumpOptimizerConfigFlow()
    import asyncio
    from homeassistant.core import HomeAssistant
    r = asyncio.run(f.async_step_user(None))
    return f"first screen markers: {[(str(k), type(k).__name__) for k in r['data_schema'].schema]}"
@chk(17)
def _():
    g = take(E, "_p2_fence_args", "_P2_FENCED")
    fenced = set().union(*[g["_p2_fence_args"](T(str(p.relative_to(ROOT)))) for p in (ROOT/P).glob("coordinator.py")])
    return f"coordinator fences {len(fenced)}; _P2_FENCED {len(g['_P2_FENCED'])}; fenced but not listed: {sorted(fenced - g['_P2_FENCED'])}"
@chk(18)
def _():
    d = ast.literal_eval(assign(E, "_P2_CENSUSES"))
    return f"census entries={len(d)}; pointing at tests/entities.py itself: {[k for k,v in d.items() if v[0]==E]}"
@chk(20)
def _():
    d = ast.literal_eval(assign(E, "_P2_CHANNEL_SPELLINGS"))
    return f"channel spelling plants={len(d)}: {list(d)}"
@chk(21)
def _():
    ec = hp("entry_config"); import dataclasses
    fields = [f.name for f in dataclasses.fields(ec.EntryConfig)]
    keys = {f.metadata.get("key", f.name) for f in dataclasses.fields(ec.EntryConfig)}
    rd = sorted({k for k in re.findall(r"CONF_\w+", seg(P+"presets.py", func(P+"presets.py","preset_from_config")))})
    c = hp("const"); vals = {getattr(c,k) for k in rd if hasattr(c,k)}
    return f"preset_from_config reads {sorted(vals)}; of these declared by EntryConfig: {sorted(vals & (set(fields)|keys))}"
@chk(22)
def _():
    return f"services.py reads {find(P+'services.py', r'\{\*\*entry.data, \*\*entry.options\}')}; listed in _EC_NOT_ENTRY={'services.py' in ast.literal_eval(assign(E,'_EC_NOT_ENTRY'))}"
@chk(23)
def _():
    c = hp("const"); m = c.INPUT_MAX_AGE_MINUTES
    return f"age 600 min; limits >=600: {({k: v for k,v in m.items() if v >= 600})}; max={max(m.values())}; return-temp limit={m[c.CONF_FLOOR_RETURN_TEMP_ENTITY]}; QUIET={c.QUIET_STORE_MAX_AGE_MINUTES}"
@chk(24)
def _():
    return f"hacs.json={json.loads(T('hacs.json'))['homeassistant']}; comment: {[l for _,l in find(E,'2025.2.0 floor hacs.json declares')]}"
@chk(25)
def _():
    s = hp("setup_slots"); c = hp("const")
    g = assign(E,"_PUMP_ONLY_KEYS"); keys = [getattr(c, e.attr) for e in g.elts]
    t = hp("topology")
    slotkeys = {r[0] for r in t._SLOTS}
    return f"{keys}: in topology._SLOTS={[k in slotkeys for k in keys]}; ASSIGNABLE={[k in s.ASSIGNABLE_KEYS for k in keys]}"
@chk(26)
def _():
    s = hp("setup_slots"); c = hp("const"); t = hp("topology")
    keys = [getattr(c, e.attr) for e in assign(E,"_PUMP_TEMP_KEYS").elts]
    return f"{keys}: in _SLOTS={[k in {r[0] for r in t._SLOTS} for k in keys]}; ASSIGNABLE={[k in s.ASSIGNABLE_KEYS for k in keys]}; comment 'same not a card slot': {bool(find(E,'owe the same \"not a card slot\"'))}"
@chk(27)
def _():
    return f"_sig_values entries={len(assign(E,'_sig_values').keys)}"
@chk(28)
def _():
    t = hp("topology"); g = take(E)
    call = assign(E, "_dc_setup")
    res = eval(compile(ast.Expression(call), E, "eval"), {"topology": t, "const": hp("const")})
    got = {s["key"] for s in res["slots"]}; allk = {r[0] for r in t._SLOTS}
    return f"_SLOTS={len(t._SLOTS)} returned={len(res['slots'])} missing={len(allk-got)} e.g. {sorted(allk-got)[:6]}"
@chk(29)
def _():
    fn = func(P+"sensor.py", "_numeric_samples")
    return f"_numeric_samples isinstance calls={sum(getattr(n.func,'id',None)=='isinstance' for n in ast.walk(fn) if isinstance(n,ast.Call))}; body={seg(P+'sensor.py', fn.body[-1])}"
@chk(30)
def _():
    t = hp("topology")
    r = t.rank_sensor_gaps({}, {}) if True else None
    r2 = t.rank_sensor_gaps({}, {hp('const').CONF_DHW_TEMP_ENTITY: "sensor.x", hp('const').CONF_OUTDOOR_TEMP_ENTITY: "sensor.y"})
    return f"keys ranked={[x['key'] for x in r]}; configured values={[(x['key'], x.get('value_sek')) for x in r2][:4]}; comment: {[l for _,l in find(E,'CONFIGURED sensors. absence costs')]}; docstring={ast.get_docstring(func(P+'topology.py','rank_sensor_gaps'))[:400]!r}"
@chk(31)
def _():
    return f"errors.setdefault in entities.py code: {code(E, r'errors\.setdefault')}; in config_flow.py: {code(P+'config_flow.py', r'errors\.setdefault')} shown.setdefault: {code(P+'config_flow.py', r'shown\.setdefault')}; comment says 'compose through `errors.setdefault` above'"
@chk(32)
def _():
    cf = hp("config_flow"); pr = hp("presets")
    g = take(E, "_derived")
    d = g["_derived"](pr.STRUCTURE_MASONRY, pr.ERA_PRE_1960, pr.FOUNDATION_BASEMENT, 180.0, pr.EMITTER_RADIATORS, pr.EMITTER_FLOOR, True, 0.5) if "_derived" in g else None
    return f"_derived in take={bool(d)}"
run()
