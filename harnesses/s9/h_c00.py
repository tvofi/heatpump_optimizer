exec(open(__file__.rsplit("/",1)[0]+"/h_lib.py").read())
@chk(0)
def _():
    g = take(E, "_p2_fails")
    row = ("f", [("m.py", 1, "owner")], [], [], [], False)
    idx = sorted({n.slice.value for n in ast.walk(func(E,"_p2_fails")) if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant)})
    return f"_p2_fails on a row with non-empty hits and all else empty -> {g['_p2_fails']([row])}; reads indices {idx} (index1=hits never read)"
@chk(1)
def _():
    gl = mod("gate_lock"); out = {}
    for label in ("expired-live", "expired-nopid", "dead-pid"):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)/"s"; pid = os.getpid()
            if label == "dead-pid":
                p = subprocess.Popen([sys.executable,"-c","pass"]); p.wait(); pid = p.pid
            gl.take_slot("a", lock_dir=d, slots=1, lease_seconds=(1800 if label=="dead-pid" else -5), wait=False, owner_pid=pid)
            if label == "expired-nopid":
                f = [x for x in d.rglob("*") if x.is_file() and "pid" in x.read_text()][0]
                f.write_text(re.sub(r"(?m)^pid.*\n?", "", f.read_text()))
            try: out[label] = gl.take_slot("b", lock_dir=d, slots=1, wait=False)[0] == 0
            except BlockingIOError: out[label] = False
    return f"second taker admitted: {out}"
@chk(2)
def _():
    return f"resource_r5.py files in tree: {[str(p) for p in ROOT.rglob('resource_r5.py')]}; docstring of _d308_pairs: {ast.get_docstring(func(E,'_d308_pairs'))!r}"
@chk(3)
def _():
    l = T("tests/nightly_ha.py").split("\n")
    at = [i for i,x in enumerate(l,1) if re.search(r'"log_file":', x)]
    fn = [n.name for n in ast.walk(tree("tests/nightly_ha.py")) if isinstance(n,(ast.FunctionDef,)) and n.lineno<=544<=n.end_lineno]
    return f"log_file set at {at}; line 544 = {l[543].strip()!r} inside {fn}; cited in comment: {bool(find(E, r'nightly_ha.py:544'))}"
@chk(4)
def _():
    g = take(E, "_cc_eval") if func(E,"_cc_eval") else None
    name = [n.name for n in tree(E).body if isinstance(n,ast.FunctionDef) and "each expression replaced by its" in (ast.get_docstring(n) or "")][0]
    f = take(E, name)[name]
    cases = ["${{ 1 != 2 }}", "${{ !true }}", "${{ !(github.x == 'a') }}", "${{ format('r-{0}', 7) }}", "${{ 3 }}", "${{ not True }}", "${{ startsWith('a','a') }}"]
    res = {}
    for c in cases:
        try: res[c] = f(c, {}) if f.__code__.co_argcount == 2 else f(c)
        except Exception as e: res[c] = "raise " + type(e).__name__
    return f"{name}: {res}"
@chk(5)
def _():
    vals = {p: assign(P+p+".py","PARALLEL_UPDATES").value for p in ("sensor","binary_sensor","button","switch","datetime","climate")}
    n = [p for p,v in vals.items() if v == 1]
    hits = [str(f.relative_to(ROOT)) for f in (ROOT/P).rglob("*.py") if "_optimization_running" in f.read_text()]
    return f"PARALLEL_UPDATES={vals}; declare-1={n}; _optimization_running in production: {hits}; coordinator: {find(P+'coordinator.py','optimization_running = property')}"
@chk(6)
def _():
    seg_ = T(E)[T(E).index("# The month figures and the counting-since date"):]
    seg_ = seg_[:seg_.index("# Where a platform finds")]
    return f"statements under comment: {[x.strip() for x in seg_.split(chr(10)) if x.strip() and not x.strip().startswith('#')]}; DATA literal key at {find(E, r'energy_totals_counting_since')}"
@chk(7)
def _():
    cf = hp("config_flow")
    return f"len(_OPTION_PAGES)={len(cf._OPTION_PAGES)}; comment says 21: {bool(find(E,'the options dialog offers 21 pages'))}; README {find('README.md','menu of \\d+ pages')}"
@chk(8)
def _():
    l = [x for x in find("README.md", r"License: MIT")]
    return f"README license badge: {l}"
@chk(9)
def _():
    st = hp("store")
    a = assign(E,"_store_suffixes"); w = assign(E,"_walked_suffixes")
    return f"_store_suffixes = {seg(E,a)}; _walked_suffixes = {seg(E,w)[:80] if w else None}; DOMAINS={sorted(st.DOMAINS)}"
@chk(10)
def _():
    calls = [n for n in ast.walk(tree(P+"services.py")) if isinstance(n,ast.Call) and getattr(n.func,"id",None)=="async_register_admin_service"]
    k = [c for c in calls if any(kw.arg=="supports_response" for kw in c.keywords)]
    return f"admin registrations={len(calls)} with supports_response={len(k)}"
@chk(11)
def _():
    import yaml
    d = yaml.safe_load(T(".github/workflows/tests.yml"))
    out = {}
    for j, b in d["jobs"].items():
        v = [s.get("with",{}).get("python-version") for s in b.get("steps",[]) if isinstance(s,dict) and "python-version" in s.get("with",{})]
        if v: out[j] = v[0] if "matrix" not in str(v[0]) else b["strategy"]["matrix"]
    return f"python per job={out}; README floor {find('README.md',r'Python 3\.\d+ or newer')}"
@chk(12)
def _():
    before = T(E)[:T(E).index("# docs-known-limitations (Gold, #952)")]
    return f"'widening' check named before comment about quality_scale/INERT: {[x for x in find(E,'quality_scale') if x[0]<1877][:6]}; closure.NEVER_WIDENED={mod('closure').NEVER_WIDENED}; in INERT={'custom_components/heatpump_optimizer/quality_scale.yaml' in mod('closure').INERT}; entities reads it at {code(E,'quality_scale')[:3]}"
run()
