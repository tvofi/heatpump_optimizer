exec(open(__file__.rsplit("/",1)[0]+"/h_lib.py").read())
def langs():
    g = sorted(p.stem for p in (ROOT/P/"translations").glob("*.json")); return g
def has(s): return bool(find(E, s))
@chk(33)
def _(): return f"translation files {langs()} + strings.json = {len(langs())+1}; _CATALOGUES built over SHIPPED_LANGS: {has(r'for _l in SHIPPED_LANGS')}"
@chk(34)
def _():
    cf = hp("config_flow"); s = json.loads(T(P+"strings.json"))["options"]["step"]
    return f"page titles: thermal_model={s['thermal_model']['title']!r}, thermal_model_zones={s['thermal_model_zones']['title']!r}; (derived split in h_c30 #32: 4 / 6)"
@chk(35)
def _():
    line = [l for l in T(E).split("\n") if "literal characters" in l][0]
    q = line.split('literal characters "')[1].split('"')[0] if 'literal characters "' in line else line
    nxt = T(E).split("\n")[[i for i,l in enumerate(T(E).split("\n")) if "literal characters" in l][0]]
    d = json.loads('"\\\\u00b0"')
    return f"quoted in comment: {q!r} (len {len(q)}); json.loads of \\\\u00b0 gives {d!r} len {len(d)}"
@chk(36)
def _():
    src = T(E); a = src.index("def _pt_placeholder_drift"); b = src.index("def _pt_literal_placeholders")
    res = {}
    for n in tree(E).body:
        if isinstance(n, ast.FunctionDef) and n.name.startswith("_pt_"): res[n.name] = [c.id for c in ast.walk(n) if isinstance(c, ast.Name) and c.id == "_PT_CARD"]
    loops = []
    for n in tree(E).body:
        if isinstance(n, ast.For) and "_pt_" in seg(E, n): loops.append((n.lineno, sorted({f for f in re.findall(r"_pt_\w+|_PT_\w+", seg(E,n))})))
    return f"rule loops and names: {loops}"
@chk(37)
def _(): return f"key-identity now compares strings.json with {len(langs())} translations; comment says 'compares the three files': {has('only compares the three files to each')}"
@chk(40)
def _():
    return f"coordinator calls: {[l for _,l in code(P+'coordinator.py', r'_comfort_learner\.record_(override|quiet_period)')]}; comfort_weight adapts in record_quiet_period: {bool(re.search('weight', seg(P+'comfort_learning.py', func(P+'comfort_learning.py','record_quiet_period'))))}"
@chk(41)
def _():
    return f"isinstance tuple: {[l for _,l in find(E, r'e, \(_InputGate, _DHWGate, sensor._MixingValveGate\)')]}; MixingValveGate explained in adjacent dict comment: {has('its rule landed .#1644. as sensor._MixingValveGate')}"
@chk(42)
def _():
    l = T(P+"coordinator.py").split("\n")
    return f"coordinator.py lines 2465-2475 begin {l[2466][:60]!r}; 'total_energy_kwh' plan dicts built at {[i for i,x in find(P+'coordinator.py', r'\"total_energy_kwh\": round\(sum\(raw')]}"
@chk(43)
def _():
    fn = [n for n in ast.walk(func(P+"sensor.py","PredictiveInsightSensor")) if isinstance(n, ast.FunctionDef) and n.name=="native_value"][0]
    return f"return literals: {[r.value.value for r in ast.walk(fn) if isinstance(r, ast.Return) and isinstance(r.value, ast.Constant)]}"
@chk(44)
def _():
    e = ast.literal_eval(assign(E,"_PUBLISHED_EMPTY")) if assign(E,"_PUBLISHED_EMPTY") else None
    sets = {}
    for n in tree(E).body:
        if isinstance(n, ast.Assign) and 15260 < n.lineno < 15330: sets[n.targets[0].id] = n.lineno
    g = {}
    for name in sets:
        try: g[name] = eval(compile(ast.Expression(assign(E,name)),E,"eval"), {"frozenset":frozenset, **g})
        except Exception as ex: g[name] = None
    return f"assigns {sets}; sizes {{k: len(v) for k,v in g.items() if v is not None}}={ {k:len(v) for k,v in g.items() if v is not None} }; line 751: {T(E).split(chr(10))[750][:60]!r}; value checks reading dhw_windows_spec at {[i for i,_ in find(E, r'extra_state_attributes.get\(\"dhw_windows_spec')]}"
@chk(45)
def _(): return f"translations={langs()}; comment names en.json, sv.json and 'all three files': {has('so checking strings.json covers all three files')}; strings.json is what the roster check reads: {has('_ENTITY_STRINGS = json.loads')}"
@chk(46)
def _(): return f"ids in file: {[l for _,l in find(E, 'lifetime_cost_total_heating')][:2]}"
@chk(47)
def _():
    hv = hp("const")
    return f"SHIPPED_LANGS loop over contiguity: {has(r'^for _lang in SHIPPED_LANGS:')}; langs={langs()}; comment says 'English and Swedish name sorts': {has('run in the English and Swedish name sorts')}"
@chk(48)
def _():
    i = T(E).index("_FAM_SPLIT_ALLOWED = frozenset()"); s = T(E)[i:i+200]
    return f"pins loop 'for _lang in SHIPPED_LANGS': {'for _lang in SHIPPED_LANGS:' in s}; langs={len(langs())}"
@chk(49)
def _():
    g = assign(E,"_bad_ids")
    return f"check predicate: {' '.join(seg(E,g).split())[:260]}; plan ids moved: {has('#1333 moved these two deliberately')}; no v4.x id table consulted by this check"
@chk(50)
def _():
    i = T(E).index("# Spot-pins against the pre-v5.0.0 slugs"); s = T(E)[i:i+1500]
    return f"tuple includes 'moved deliberately' comments: {s.count('moved') }; plan_ slugs pinned {s.count('optimizer_plan_')}"
@chk(51)
def _(): return f"loops over _tr_entities (all translated langs): {has('for _lang, _lang_ents in _tr_entities.items')}; TRANSLATED_LANGS={[l for l in langs() if l!='en']}"
@chk(52)
def _():
    i = T(E).index("# No entity class pins _attr_icon any more"); s = T(E)[i:i+900]
    return f"check code after comment: {' '.join(s.split(chr(10),4)[-1].split())[:300]}; platforms in _named: {[l for _,l in find(E, r'sensor, binary_sensor, button|_climate_platform, 1\)')][:3]}"
@chk(53)
def _():
    cf = hp("config_flow")
    return f"code: {[l for _,l in find(E, r'_bare_sensors = _sensors_form')]} (schema called with empty dict: no fields supplied)"
@chk(54)
def _():
    si = hp("settings_index")
    return f"settings_index.translated_menu exists={hasattr(si,'translated_menu')}; _translated_menu anywhere: {[str(p.relative_to(ROOT)) for p in (ROOT/P).glob('*.py') if '_translated_menu' in p.read_text()]}"
@chk(55)
def _(): return f"error-key loop: {[l for _,l in find(E, r'for _name, _data in _CATALOGUES')][:2]}; catalogues={len(langs())+1}; comment says 'all three string files': {has('exists in all three string files')}"
@chk(56)
def _():
    d = assign(E,"_config_flow_minimums"); ks=[k.value for k in d.keys]
    return f"pinned slots {ks}; forms={sorted({k.split('/')[0] for k in ks})}; comment says 'two config-flow forms': {has('the two config-flow forms that ask')}"
@chk(57)
def _():
    gl = mod("gate_lock")
    return f"MACHINE_MEASURING={gl.MACHINE_MEASURING}; needs_lease of harness_headers={gl.needs_lease} ; comment: {has('run.sh leases stress.py alone: with')}; test holds the lease and watches which lanes: {[l for _,l in find(E, r'_first\b|fast.*start|waited for')][:0]}"
@chk(58)
def _(): return f"resource_r5.py present={bool(list(ROOT.rglob('resource_r5.py')))}; predicate runs in _d308_pairs={func(E,'_d308_pairs') is not None}"
@chk(59)
def _():
    cl = mod("closure")
    o = cl.orphan_files()
    import json as j
    c = j.loads(T("tests/closures.json"))
    inclos = set().union(*[set(v) for v in c.values() if isinstance(v, list)]) if not isinstance(c.get("closures"), dict) else set().union(*[set(v) for v in c["closures"].values()])
    gf = [f for f in inclos if any(f == g or (g.endswith('/') and f.startswith(g)) for g in cl.GATE_FILES)]
    return f"orphans={len(o)}; files both in a closure and in GATE_FILES: {len(gf)} e.g. {sorted(gf)[:3]}; orphan_files src tests exclusivity: {'exactly' in seg('tests/closure.py', func('tests/closure.py','orphan_files').body[-1])}"
@chk(60)
def _(): return f"docs/HANDOVER.md exists={(ROOT/'docs/HANDOVER.md').exists()}; check reads {[l for _,l in find(E, r'_handovers == \[')]}; CLAUDE.md has 'One living handover': {'One living handover' in T('CLAUDE.md')}"
run()
