exec(open(__file__.rsplit("/",1)[0]+"/h_lib.py").read())
def has(s): return bool(find(E, s))
def around(s, n=900):
    i = T(E).index(s); return T(E)[i:i+n]
@chk(57)
def _():
    gl = mod("gate_lock"); g = {}
    for scr in ("tests/stress.py", "tests/harness_headers.py"):
        with tempfile.NamedTemporaryFile("w", delete=False) as f: f.write(scr + "\n")
        g[scr] = gl.needs_lease(f.name); os.unlink(f.name)
    return f"needs_lease -> {g}; run.sh leased() call sites: {[l for _,l in find('tests/run.sh', r'leased \"\$@\"')]}"
@chk(61)
def _(): return f"text 'for `docs/HANDOVER.md`: it is what keeps' present={has('for `docs/HANDOVER.md`: it is what keeps')}; check reads dev/programme/HANDOVER.md={has(r'_handovers == \[.dev/programme/HANDOVER.md')}; nightly_ha in NOT_A_TEST={any('nightly_ha' in x for x in mod('closure').NOT_A_TEST)}"
@chk(62)
def _(): return f"tools/audit/briefs/fixer.md exists={(ROOT/'tools/audit/briefs/fixer.md').exists()}; dev/governance/roles/fixer.md step 11 lines={[i for i,_ in find('dev/governance/roles/fixer.md', r'^11\.')]}"
@chk(63)
def _():
    s = around("_nightly_probe_reword, _ =", 200)
    imp = take(E)  # no-op
    rep = [l for _,l in find(E, r'_nightly_reword = ')]
    return f"reword planted: {' '.join(s.split())[:90]}; reword def: {rep}"
@chk(64)
def _():
    cl = mod("closure")
    return f"tools/audit/preflight.sh exists={(ROOT/'tools/audit/preflight.sh').exists()}; check runs tools/pr/preflight.sh; INERT covers tools/pr/: {any('tools/pr/' in str(x) for x in cl.INERT_PREFIXES) if hasattr(cl,'INERT_PREFIXES') else find('tests/closure.py', r'^ +\"tools/pr/\",')}"
@chk(65)
def _(): return f"GATE_FILES workflows={[f for f in mod('closure').GATE_FILES if 'workflows' in f]}"
@chk(66)
def _():
    hits = [str(p.relative_to(ROOT)) for p in (ROOT/"tests").glob("*.py") if code(str(p.relative_to(ROOT)), "SEAT_AUTHOR_TOKEN")]
    return f"SEAT_AUTHOR_TOKEN in non-comment test code: {hits}; in entities code lines: {code(E,'SEAT_AUTHOR_TOKEN')}"
@chk(67)
def _():
    load = [i for i,_ in find(E, r'spec_from_file_location\(\"(_)?stamp|_STAMP_PATH = ')]
    cm = [i for i,_ in find(E, r'as stamp.py is above|see stamp.py.s load above')]
    return f"comment lines {cm}; stamp load lines {load}"
@chk(68)
def _(): return f"same as #67: stamp load at {[i for i,_ in find(E, r'^_STAMP_PATH = ')]}, comment 'see stamp.py\\'s load above' at {[i for i,_ in find(E, 'load above')]}"
@chk(69)
def _():
    g = take(E, "_NON_GATE_WORKFLOWS"); cl = mod("closure")
    wfs = sorted(f".github/workflows/{p.name}" for p in (ROOT/".github/workflows").glob("*.yml"))
    listed = g["_NON_GATE_WORKFLOWS"] + [".github/workflows/governance.yml", ".github/workflows/release.yml"]
    miss = [w for w in wfs if w not in listed and w not in cl.GATE_FILES]
    return f"workflows={len(wfs)} non-gate not in the asserted list={miss}; their affected() case={ {w.split('/')[-1]: cl.affected([w])['case'] for w in miss} }"
@chk(70)
def _():
    return f"_AF8 asserts: {[l for _,l in find(E, r'_af8\[\"inert-reads\"\] ==')]}; comment still says 'must stay quiet': {has('which printed no UNDER-SCOPED and must stay quiet')}"
@chk(71)
def _():
    return f"merge_train dispatch text: {[l for _,l in find('tools/audit/seat/merge_train.py', r'recheck=true')][:2]}; ci.yml uses tests.yml: {bool(find('.github/workflows/ci.yml', r'uses: ./.github/workflows/tests.yml'))}; tests.yml on workflow_dispatch: {bool(find('.github/workflows/tests.yml', r'^  workflow_dispatch:'))}"
@chk(72)
def _():
    runs = sorted({m for p in (ROOT/".github/workflows").glob("*.yml") for m in re.findall(r"gh workflow run (\S+)", p.read_text())})
    return f"workflows dispatched by 'gh workflow run' anywhere: {runs}"
@chk(73)
def _():
    l = [l for _,l in find('.github/workflows/codeql.yml', r'paths-ignore: \$')]
    r = subprocess.run(["node","--input-type=module","--check"], input=(ROOT/"tests/features.py").read_bytes(), capture_output=True).returncode
    return f"expr: {l[0][:200]}; node --check of tests/features.py rc={r} (nonzero=unparseable as JS)"
@chk(74)
def _():
    g = assign(E, "_CODEQL_PY_IGNORED")
    rx = r"""\|\| '\[.*tests/features"""
    return f"_CODEQL_PY_IGNORED={ast.literal_eval(g)}; codeql.yml non-PR branch of the expression lists features.py: {bool(find('.github/workflows/codeql.yml', rx))}"
@chk(75)
def _():
    import yaml; d = yaml.safe_load(T(".github/workflows/tests.yml"))["jobs"]
    return f"typing runs pip install: {[s.get('name') for s in d['typing']['steps'] if 'pip install' in s.get('run','')]}"
@chk(76)
def _(): return f"run.sh: {[ (i,l) for i,l in find('tests/run.sh', r'env_drift.py --claims-only')]}; wrapper run_always (cannot be scoped out)"
@chk(77)
def _():
    f = func("tests/env_drift.py","main"); s = seg("tests/env_drift.py", f)
    calls = [m.start() for m in re.finditer(r"check_claims_hygiene\(", s)]
    wt = s.find("worktree")
    return f"check_claims_hygiene call sites in main={len(calls)} (claims-only branch and --all branch); first at {calls[:1]}; 'claims hygiene: ' print present in claims-only: {'claims hygiene:' in s}"
@chk(78)
def _():
    l = [l for _,l in find('.github/workflows/tests.yml', r'gh workflow run ci.yml')]
    return f"autofix dispatch lines: {set(l)}"
@chk(79)
def _(): return f".gitattributes ledgermerge paths={[l.split()[0] for _,l in find('.gitattributes', 'merge=ledgermerge')]}"
@chk(80)
def _():
    h = T("dev/programme/HANDOVER.md"); return f"'trap 11' in handover: {bool(re.search(r'[Tt]rap 11', h))}; shallow-clone bullet: {[l.strip()[:70] for l in h.split(chr(10)) if 'shallow' in l.lower()][:2]}"
@chk(81)
def _(): return f"entities.py lines={len(T(E).split(chr(10)))}"
@chk(82)
def _():
    cf = hp("config_flow"); c = hp("const")
    steps = [n.name for n in ast.walk(tree(P+"config_flow.py")) if isinstance(n, ast.AsyncFunctionDef) and n.name in ("async_step_user","async_step_user_sensors","async_step_temperature")]
    s = seg(P+"config_flow.py", func(P+"config_flow.py","async_step_user_sensors"))
    return f"user_sensors mentions CONF_TARGET_TEMP: {'CONF_TARGET_TEMP' in s}; temperature step does: {'CONF_TARGET_TEMP' in seg(P+'config_flow.py', func(P+'config_flow.py','async_step_temperature'))}; first screen mentions: {'CONF_TARGET_TEMP' in seg(P+'config_flow.py', func(P+'config_flow.py','async_step_user'))}"
@chk(83)
def _():
    d = ast.literal_eval(assign(E, "_multi_run_payload")); p = [x["dhw_power"] for x in d["dhw_schedule"]]
    runs = []; 
    for v in p:
        if v > 0: (runs.__setitem__(-1, runs[-1]+1) if prev else runs.append(1))
        prev = v > 0
    return f"schedule={p}; run lengths={runs}" 
@chk(84)
def _():
    d = ast.literal_eval(assign(E, "_ACTION_PRODUCERS")); n = sum(len(v) for v in d.values())
    return f"named producers={n}: {sorted(set().union(*d.values()))}"
@chk(85)
def _(): return f"translation-state loop langs: {[l for _,l in find(E, r'for .* in .*(\"sv\", \"fi\"|TRANSLATED_LANGS|SHIPPED_LANGS).*')][-1:]}; files={len(list((ROOT/P/'translations').glob('*.json')))+1}"
@chk(86)
def _():
    d = ast.get_docstring(func(P+"optimizer.py","_solver_status")); return f"docstring: {' '.join(d.split())[:420]!r}"
@chk(88)
def _():
    om = hp("optimizer")
    R = lambda x: type("_R", (), {"success": False, "message": "ABNORMAL", "x": x})()
    return f"ABNORMAL at not-worse point -> {om._solver_status(R(0.0), float, 1.0)!r}; at worse point -> {om._solver_status(R(1.0), float, 0.0)!r}"
@chk(87)
def _():
    d = json.loads(T(P+"icons.json"))["entity"]["sensor"]
    return f"icons.json sensors with state variants: {[k for k,v in d.items() if 'state' in v]}"
@chk(89)
def _():
    hp("sensor")
    n = [c.name for c in tree(P+"sensor.py").body if isinstance(c, ast.ClassDef) and "SensorDeviceClass.ENUM" in seg(P+"sensor.py", c)]
    return f"sensor classes with ENUM: {n}; in-test _ENUM_SENSORS: {' '.join(seg(E, assign(E,'_ENUM_SENSORS')).split())[:200]}"
run()
